# Testing Report

The simulator was tested with Python's `unittest` module through:

```bash
./run.sh --test
```

The actual console output is preserved in
[output/results/test_results.txt](../output/results/test_results.txt). The run
completed with **52 tests passed, 0 failures, and 0 errors**.

Expected values in the algorithm tests were calculated from the input by hand
before running the implementation. Tests do not call an alternative copy of
the algorithm to produce their expected values.

| Test ID | Description | Input | Expected result | Actual result | Pass/fail |
|---|---|---|---|---|---|
| SCH-01 | FCFS process metrics | P1(0,5), P2(1,3), P3(2,1) | Completion 5,8,9; waiting 0,4,6 | Same values returned | PASS |
| SCH-02 | Non-preemptive SJF selection | P1(0,8), P2(1,4), P3(2,2), P4(3,1) | Order P1,P4,P3,P2; completions 8,15,11,9 | Same order and completions | PASS |
| SCH-03 | Round Robin metrics | P1(0,5), P2(0,3), P3(0,1), quantum 2 | Trace P1,P2,P3,P1,P2,P1; completions 9,8,5 | Same trace and completions | PASS |
| SCH-04 | Single CPU process | P1(0,7) with each algorithm | Waiting and response 0; completion 7 | Same metrics for all algorithms | PASS |
| SCH-05 | Simultaneous arrival SJF tie | A(0,2), B(0,2), C(0,1) | C first, then A before B | C,A,B | PASS |
| SCH-06 | FCFS CPU idle periods | P1(3,2), P2(7,1) | IDLE 0–3, P1 3–5, IDLE 5–7, P2 7–8 | Same trace | PASS |
| SCH-07 | Round Robin arrival at slice boundary | P1(3,4), P2(5,2), quantum 2 | IDLE, P1, P2, P1 with stated intervals | Same trace | PASS |
| SCH-08 | Negative burst validation | Process P1 arrival 0, burst -1 | Raise ValueError mentioning burst time | ValueError raised | PASS |
| SCH-09 | Empty process list | `[]` | Raise ValueError | ValueError raised | PASS |
| SCH-10 | Zero Round Robin quantum | P1(0,1), quantum 0 | Raise ValueError | ValueError raised | PASS |
| SCH-11 | Duplicate process IDs | Two P1 records | Raise ValueError | ValueError raised | PASS |
| SCH-12 | Missing process dataset | Nonexistent JSON path | Raise dataset-not-found ValueError | ValueError raised | PASS |
| SCH-13 | Malformed process JSON | Temporary `{bad json` file | Raise invalid-JSON ValueError | ValueError raised | PASS |
| SCH-14 | Process sample loading | `datasets/processes.json` | Load five expected processes | Five loaded; P3 matches | PASS |
| MEM-01 | FIFO classic faults | Reference 7,0,1,2,0,3,0,4,2,3,0,3,2; 3 frames | 10 faults, 3 hits | 10 faults, 3 hits | PASS |
| MEM-02 | LRU classic faults | Same reference and frames | 9 faults, 4 hits | 9 faults, 4 hits | PASS |
| MEM-03 | Single memory frame | 1,2,1,2; 1 frame | 4 faults, 0 hits | 4 faults, 0 hits | PASS |
| MEM-04 | Zero memory frames | Reference 1; 0 frames | Raise ValueError | ValueError raised | PASS |
| MEM-05 | Repeated page requests | 4,4,4,4; 2 frames | 1 fault, 3 hits | 1 fault, 3 hits | PASS |
| MEM-06 | Page fault and hit rates | 1,2,1,3; 2 frames | Fault rate 3/4; hit rate 1/4 | Rates match | PASS |
| MEM-07 | Negative page validation | 1,-1; 2 frames | Raise ValueError | ValueError raised | PASS |
| MEM-08 | Empty reference validation | Empty list; 2 frames | Raise ValueError | ValueError raised | PASS |
| MEM-09 | FIFO replacement trace | 1,2,3; 2 frames | Third request replaces 1; frames [3,2] | Same replacement and frames | PASS |
| MEM-10 | Memory sample loading and missing file | `datasets/memory.json`, then missing path | Load 3; missing path raises ValueError | Both outcomes match | PASS |
| MEM-11 | Malformed memory JSON | Temporary `[` file | Raise invalid-JSON ValueError | ValueError raised | PASS |
| DDL-01 | Safe Banker's allocation | Standard 5-process, 3-resource example | Safe sequence P1,P3,P4,P0,P2 | Same sequence | PASS |
| DDL-02 | Need matrix calculation | Allocation [[1,0],[0,1]], maximum [[2,2],[1,3]] | Need [[1,2],[1,2]] | Same matrix | PASS |
| DDL-03 | Unsafe allocation | Three cyclic allocations, available [0,0,0] | UNSAFE, no safe sequence, no confirmed deadlock | Same state and flags | PASS |
| DDL-04 | Invalid matrix row count | Allocation one row, maximum two rows | Raise dimension ValueError | ValueError raised | PASS |
| DDL-05 | Invalid matrix column count | Explicit two resources but one-column rows | Raise dimension ValueError | ValueError raised | PASS |
| DDL-06 | Allocation exceeds maximum | Allocation 2, maximum 1 | Raise ValueError | ValueError raised | PASS |
| DDL-07 | Negative available resource | Available [-1] | Raise ValueError | ValueError raised | PASS |
| DDL-08 | Zero resource count | Explicit resource count 0 | Raise ValueError | ValueError raised | PASS |
| DDL-09 | Safe and unsafe sample loading | `datasets/deadlock.json` | Results SAFE and UNSAFE | Same states | PASS |
| DDL-10 | Missing and malformed deadlock JSON | Missing path and temporary `{` file | Appropriate ValueErrors | Both outcomes match | PASS |
| DSK-01 | FCFS head movement | [98,183,37,122,14,65,67], head 53, max 199 | Movements 45,85,146,85,108,51,2; total 522 | Same values | PASS |
| DSK-02 | SSTF head movement | Same queue, head 53, max 199 | Order 65,67,37,14,98,122,183; total 236 | Same order and total | PASS |
| DSK-03 | Duplicate and matching requests | [50,50,20,180,20,49], head 50 | Order retains all six requests; first movement 0 | Same behavior | PASS |
| DSK-04 | SSTF equal-distance tie | [40,60], head 50 | 40 selected before 60 | Same order | PASS |
| DSK-05 | Single disk request | [25], head 10, max 50 | Movement and average 15 | Both equal 15 | PASS |
| DSK-06 | Empty disk queue | `[]`, head 0, max 100 | Raise ValueError | ValueError raised | PASS |
| DSK-07 | Out-of-range cylinder | [101], head 50, max 100 | Raise ValueError | ValueError raised | PASS |
| DSK-08 | Negative cylinder | [-1], head 50, max 100 | Raise ValueError | ValueError raised | PASS |
| DSK-09 | Disk sample, missing, malformed files | `datasets/disk.json`, missing path, temporary invalid file | Load 2; invalid paths raise ValueError | All outcomes match | PASS |
| INT-01 | Load every sample dataset | Process, memory, deadlock, disk JSON files | Counts 5, 3, 2, 2 | Counts match | PASS |
| INT-02 | Invalid menu choice validation | Input `bad`, valid choices 0/1 | Clear ValueError | ValueError raised | PASS |
| INT-03 | Report generation | CPU and memory records in temporary output dirs | Markdown, CSV, Gantt, and memory PNG files | All files created | PASS |
| INT-04 | JSON result round trip | Disk result with requests [10,20], head 0 | Saved total movement 20 | Loaded total is 20 | PASS |
| INT-05 | Main help command | `python main.py --help` | Exit 0 and show `--demo` | Exit 0 and option shown | PASS |
| INT-06 | Main invalid-choice recovery | Inputs `bad`, then `0` | Print error, then exit normally | Recovery observed | PASS |
| INT-07 | CLI invalid-choice recovery | `main.py` stdin `9`, then `0` | Exit 0, show validation message and `Goodbye.`, no traceback | All conditions matched | PASS |
| STR-01 | Existing Process smoke test | Process P1(0,5) | Fields preserved | Fields preserved | PASS |

## Logging verification

The application uses the `os_simulator` logger and writes timestamped records
with levels to [logs/activity.log](../logs/activity.log). Logging covers
startup and shutdown, module and algorithm selection, dataset loading,
simulation completion, invalid inputs, recoverable exceptions, and report
generation. Normal user-facing error handling prints a concise message;
exception details are recorded in the log rather than shown as a traceback.

