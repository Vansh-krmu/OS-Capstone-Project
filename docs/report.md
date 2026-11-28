# Operating System Resource Management Simulator: Academic Project Report

## 1. Abstract

This project implements a terminal-based simulator for CPU scheduling, memory page replacement, deadlock avoidance, and disk scheduling. It uses Python 3, Bash, JSON datasets, formatted tables, traces, automated tests, and Matplotlib reports. The implementation separates algorithms from input/output code so calculations can be reused and tested. Actual sample runs show that performance changes with workload order, locality, arrival times, quantum size, and resource distribution.

## 2. Introduction

Operating systems share processors, memory, storage devices, and resource instances among competing activities. The policy selected for each resource affects waiting time, responsiveness, page faults, head movement, and whether processes can complete safely. A simulator makes these effects visible without requiring a real kernel.

## 3. Problem Statement

Students need one explainable environment in which they can load or enter resource data, observe algorithm steps, compare results, and preserve evidence for analysis. This project provides that environment as an integrated terminal application.

## 4. Project Objectives

The objectives are to implement FCFS, SJF, Round Robin, FIFO, LRU, Banker's Algorithm, and SSTF from scratch; validate input; report metrics; generate visual analysis; log activity; and verify behavior with independent `unittest` expectations.

## 5. System Architecture

`run.sh` prepares a local Python environment and invokes [main.py](../main.py). `main.py` coordinates the menu and command-line modes. The algorithm modules under [modules/](../modules/) expose reusable functions. [reporting.py](../modules/reporting.py) consumes structured records and writes charts, CSV tables, and Markdown observations. JSON inputs are under [datasets/](../datasets/), and generated evidence is under [output/](../output/).

```mermaid
flowchart LR
    Bash[run.sh] --> App[main.py]
    App --> CPU[scheduling.py]
    App --> MEM[memory.py]
    App --> DL[deadlock.py]
    App --> DISK[storage.py]
    App --> REP[reporting.py]
    Data[datasets JSON] --> CPU
    Data --> MEM
    Data --> DL
    Data --> DISK
    REP --> Charts[PNG charts]
    REP --> Tables[CSV and Markdown]
    App --> Logs[activity.log]
```

## 6. Data Structures and Workflow

CPU processes are dictionaries containing `process_id`, `arrival_time`, and `burst_time`; results add completion, waiting, turnaround, and response values plus a trace. Memory uses a reference list, frame count, snapshots, hit/fault status, and replacement page. Deadlock uses vectors and matrices for Available, Maximum, Allocation, and Need. Disk uses a request list, head position, cylinder limit, service order, movement values, and trace.

The common workflow is: validate input, load sample or manual values, run the algorithm, calculate metrics, display tables and traces, save a JSON record, and optionally pass records to reporting.

## 7. Implementation Methodology

The implementation uses ordinary functions, lists, dictionaries, sorting, queues, and matrix arithmetic. CPU choices use arrival time and original input order; SSTF equal distances use original request order. Validation rejects empty inputs, negative values, invalid dimensions, and out-of-range requests. Logging records startup, dataset loading, algorithm selection, completion, invalid inputs, exceptions, and report generation.

## 8. CPU Scheduling

FCFS runs the next process in arrival/input order and records idle segments when no process has arrived. SJF selects the shortest burst among available processes and is non-preemptive. Round Robin maintains an arrival-aware ready queue and runs each process for at most the configured quantum.

For the supplied five-process dataset with quantum 2, the actual comparison is FCFS: 5.2 waiting, 9.4 turnaround, and 5.2 response time units; SJF: 4.0, 8.2, and 4.0; Round Robin: 6.2, 10.4, and 1.6. SJF was best for waiting and turnaround on this workload, while Round Robin had the lowest response time. The full trace is [sample_cpu_trace.txt](../output/results/sample_cpu_trace.txt), and Gantt charts are in [output/charts/](../output/charts/).

## 9. Memory Management

FIFO stores pages in insertion order and advances a replacement pointer. LRU stores recent-use information and replaces the least recently used resident page. Each request records the page, frame contents, hit/fault result, and replacement page.

On `classic-fifo-lru-difference`, the actual run produced 10 FIFO faults and 9 LRU faults. On `repeated-pages`, both produced 3 faults. On `small-working-set`, LRU produced 4 faults against FIFO's 6. The complete trace is [sample_memory_trace.txt](../output/results/sample_memory_trace.txt).

## 10. Deadlock Management

The module calculates `Need = Maximum - Allocation`, initializes Work from Available, and repeatedly completes a process whose Need is no greater than Work. A complete sequence is safe; failure to finish all processes is unsafe. The sample data contains one safe and one unsafe scenario. Unsafe means no complete safe sequence was found; it does not by itself confirm a current deadlock. See [sample_deadlock_trace.txt](../output/results/sample_deadlock_trace.txt).

## 11. Disk Scheduling

FCFS services the request queue directly. SSTF repeatedly chooses the pending request closest to the current head, preserving original order for equal distances. For `representative-queue`, actual totals were 522 cylinders for FCFS and 236 for SSTF. For `duplicates-and-head-match`, SSTF moved 190 cylinders versus 379 for FCFS. See [sample_disk_trace.txt](../output/results/sample_disk_trace.txt).

## 12. Python and Bash Integration

The Bash entry point resolves its own directory, checks Python 3, creates `.venv`, installs local dependencies, creates output/log directories, and returns useful exit codes. `argparse` maps `--demo`, `--test`, `--report`, and `--help` to non-interactive operations. The menu provides the same functionality interactively.

## 13. Performance Analysis

The generated [analysis.md](../output/results/analysis.md) derives observations from saved records. Comparison tables are [CPU](../output/results/cpu_scheduling_comparison.csv), [memory](../output/results/memory_management_comparison.csv), [deadlock](../output/results/deadlock_management_comparison.csv), and [disk](../output/results/disk_scheduling_comparison.csv). Charts include CPU Gantt and averages, memory fault/hit comparisons, disk movement plots, and deadlock safety summaries.

The observations are dataset-specific. SJF can reduce waiting when short jobs are available but delay long jobs. Round Robin can improve response time, depending on quantum and arrivals. LRU can benefit from locality, while another reference sequence can favor FIFO. SSTF can reduce movement for clustered requests while postponing distant ones. Banker's outcomes depend on Available, Allocation, and Maximum claims.

## 14. Testing and Reliability

The suite contains 52 tests across scheduling, memory, deadlock, storage, integration, and project structure. It covers normal, invalid, boundary, idle CPU, simultaneous arrivals, duplicate disk requests, malformed and missing datasets, menu handling, logging, and report generation. [test_results.txt](../output/results/test_results.txt) ends with `Ran 52 tests` and `OK`, with zero failures and zero errors. The detailed table is [testing.md](testing.md).

## 15. Limitations and Future Improvements

The simulator models discrete algorithm behavior rather than hardware timing. It does not include context-switch cost, disk rotation details, multi-level queues, advanced page allocation, a GUI, or a database. Future work could add more scheduling policies, configurable overhead, randomized workloads, interactive chart viewing, and presentation-ready export.

## 16. Conclusion

The project provides an explainable environment for comparing operating system resource-management algorithms. Its modular functions, validation, logging, persistent records, analytical outputs, and 52-test suite support a university capstone demonstration. The measured results show why algorithm performance must be interpreted in relation to the workload.

## 17. References

1. Abraham Silberschatz, Peter Baer Galvin, and Greg Gagne, *Operating System Concepts*, 10th ed., Wiley, 2018.
2. Andrew S. Tanenbaum and Herbert Bos, *Modern Operating Systems*, 4th ed., Pearson, 2015.
3. Python Software Foundation, [`unittest` documentation](https://docs.python.org/3/library/unittest.html).
4. Python Software Foundation, [`logging` documentation](https://docs.python.org/3/library/logging.html).
5. Matplotlib Development Team, [Matplotlib documentation](https://matplotlib.org/stable/).
6. Free Software Foundation, [Bash Reference Manual](https://www.gnu.org/software/bash/manual/bash.html).
