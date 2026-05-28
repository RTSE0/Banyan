import os
import sys
import threading
import queue
from collections import defaultdict

dir_sizes = defaultdict(int)
stats_lock = threading.Lock()
path_queue = queue.Queue()

# Track how many active threads are working
active_workers = 0
workers_lock = threading.Lock()

def worker_scandir(root_dir):
    global active_workers
    while True:
        try:
            # Look for a path in the queue. Timeout quickly if empty
            # to check if all other threads are done
            current_dir = path_queue.get(timeout=0.1)
        except queue.Empty:
            with workers_lock:
                if active_workers == 0:
                    break # No paths left
                continue
        
        with workers_lock:
            active_workers += 1
        
        try:
            with os.scandir(current_dir) as entries:
                local_file_total = 0

                for entry in entries:
                    if entry.is_dir(follow_symlinks = False):
                        # Feed subdriectories right back into the queue 
                        # for available worker thread to pick up
                        path_queue.put(entry.path)
                    elif entry.is_file(follow_symlinks=False):
                        try:
                            local_file_total += entry.stat().st_size
                        except OSError:
                            continue
                # If we found files, safely roll their size up the lineage tree
                if local_file_total > 0:
                    with stats_lock:
                        scan_path = current_dir
                        while scan_path.startswith(root_dir):
                            dir_sizes[scan_path] += local_file_total
                            parent_dir = os.path.dirname(scan_path)
                            if parent_dir == scan_path:
                                break
                            scan_path = parent_dir
        except (PermissionError, FileNotFoundError):
            pass # skip OS protected folders
        finally:
            with workers_lock:
                active_workers -= 1
            path_queue.task_done()
def run_banyan_engine(root_dir, num_threads=4):
    absolute_root = os.path.abspath(root_dir)
    print(f"[*] Initializing Banyan Engine with {num_threads} threads...")
    print(f"[*] Scanning Target: {absolute_root}\n")
    
    # Bootstrap the queue with our initial target folder
    path_queue.put(absolute_root)

    # Launch worker threads
    threads = []
    for _ in range(num_threads):
        t = threading.Thread(target=worker_scandir, args=(absolute_root,))
        t.start()
        threads.append(t)

    # Wait for all threads to exhause the queue and finish execution
    for t in threads:
        t.join()
    
def display_top_hogs(threshold_gb=1.0,limit=10):
    threshold_bytes = threshold_gb * 1024 * 1024 * 1024

    with stats_lock:
        filtered_dirs = [
            (path, size) for path, size in dir_sizes.items()
            if size >= threshold_bytes
        ]
    sorted_dirs = sorted(filtered_dirs, key=lambda x: x[1], reverse = True)

    print(f"{'RANK':<4} | {'DIRECTORY PATH':<50} | {'SIZE':<10}")
    print("-" * 72)
    for i, (path, size) in enumerate(sorted_dirs[:limit], 1):
        size_gb = size/(1024*1024*1024)
        print(f"#{i:<3} | {path:<50} | {size_gb:.2f} GB")

if __name__ == "__main__":
    target_path = sys.argv[1] if len(sys.argv) > 1 else "."
    run_banyan_engine(target_path, num_threads=8)
    display_top_hogs(threshold_gb=0.5, limit=10)