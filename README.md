<h1 align="center">🌳 BANYAN</h1>
<h3 align="center"> Snip these storage hogs right in the bud...Or root.</h3>

## What it does

Banyan recursively walks a target directory using a pool of worker threads, accumulates file sizes, and rolls them up the full directory lineage so every folder reflects its true cumulative size. Results are ranked largest to smallest.

## Usage
 
```bash
python Banyan.py <target_directory>
```
 
**Example:**
```bash
python Banyan.py C:/Users/Ryan
```
 
If no directory is provided, Banyan defaults to the current directory.
 
## Example Output
 
```
[*] Initializing Banyan Engine with 8 threads...
[*] Scanning Target: C:/Users/Ryan
 
RANK | DIRECTORY PATH                                     | SIZE
------------------------------------------------------------------------
#1   | C:/Users/Ryan/Videos                               | 42.31 GB
#2   | C:/Users/Ryan/AppData                              | 12.87 GB
#3   | C:/Users/Ryan/Documents                            | 3.22 GB
```
 ## How it works
 
- **Work queue** — subdirectories are fed into a shared thread-safe queue rather than recursed directly, allowing multiple worker threads to pull and scan in parallel
- **Active worker tracking** — prevents premature termination; a thread won't exit just because the queue looks empty if other threads are still mid-scan and haven't pushed their subdirectories yet
- **Size rollup** — file sizes propagate up the full directory lineage so parent folders accurately reflect all nested content, not just immediate children
- **Graceful error handling** — silently skips protected OS folders and inaccessible paths
## Configuration
 
At the bottom of `Banyan.py` you can adjust:
- `num_threads` — number of worker threads (default: 8)
- `threshold_gb` — minimum directory size to display (default: 0.5 GB)
- `limit` — maximum number of results to show (default: 10)
## Requirements
 
- Python 3.x
- No external dependencies
