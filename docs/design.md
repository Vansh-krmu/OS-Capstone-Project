# OS Resource Management Simulator Design

## 1. Problem statement

Operating system resource management contains several algorithms whose
behavior is difficult to understand from formulas alone. Students need a
small, consistent environment in which they can enter workloads, observe
execution order or resource decisions, compare metrics, and connect the
results to the underlying algorithm.

This project defines an integrated terminal simulator for CPU scheduling,
memory page replacement, deadlock avoidance, and disk scheduling. It accepts
validated data, runs selected algorithms, records activity, and produces
human-readable results and Matplotlib charts.

## 2. Objectives

1. Provide a single terminal entry point for all simulator areas.
2. Implement readable versions of FCFS, non-preemptive SJF, Round Robin, FIFO,
   LRU, Banker's Algorithm, disk FCFS, and SSTF.
3. Calculate useful educational metrics such as waiting time, turnaround time,
   response time, page faults, safe sequence, and head movement.
4. Separate algorithm logic from input handling, reporting, and application
   navigation.
5. Validate user input and handle expected errors without crashing the menu.
6. Save reproducible results, charts, and activity logs.
7. Support automated regression tests with `unittest`.

## 3. Modular architecture

`main.py` owns the application loop and routes a user's choice to a module.
The modules contain focused algorithm functions and simple data structures.
`reporting.py` consumes result dictionaries and produces text or chart files.
Datasets are optional input files; `output/` stores generated artifacts and
`logs/` stores activity records.

```mermaid
flowchart TD
    User[Terminal user] --> Main[main.py menu and validation]
    Main --> Scheduling[modules/scheduling.py]
    Main --> Memory[modules/memory.py]
    Main --> Deadlock[modules/deadlock.py]
    Main --> Storage[modules/storage.py]
    Scheduling --> Reporting[modules/reporting.py]
    Memory --> Reporting
    Deadlock --> Reporting
    Storage --> Reporting
    Reporting --> Results[output/results]
    Reporting --> Charts[output/charts]
    Main --> Log[logs/activity.log]
    Datasets[datasets/] --> Main
```

## 4. Workflow

```mermaid
flowchart TD
    Start([Start]) --> Configure[Configure logging and paths]
    Configure --> Menu[Display main menu]
    Menu --> Choice{Valid choice?}
    Choice -- No --> Error[Show validation error and log event]
    Error --> Menu
    Choice -- Exit --> End([End])
    Choice -- Module --> Input[Collect and validate module input]
    Input --> Algorithm[Run selected algorithm]
    Algorithm --> Metrics[Calculate metrics]
    Metrics --> Report[Save result and optional chart]
    Report --> Summary[Display summary in terminal]
    Summary --> Menu
```

## 5. Data structures

| Area | Main input structure | Main output structure |
|---|---|---|
| CPU scheduling | `Process` records with ID, arrival time, and burst time; quantum for Round Robin | Ordered execution records with start/end times and waiting, turnaround, and response metrics |
| Memory | Reference string as `list[int]`; positive frame count | Frame history, page fault count, hit count, and fault rate |
| Deadlock | Allocation, maximum, and available integer matrices/vectors | Safety flag, remaining need matrix, and safe sequence when available |
| Disk | Request queue as `list[int]`; starting head position | Service order, per-request movement, and total head movement |
| Reporting | Result dictionaries from modules | `.txt` or `.json` result files and `.png` charts |

The implementation uses dictionaries for result records because they are easy
to print and serialize. Type hints and the `Process` dataclass improve clarity
without hiding the algorithm.

## 6. Input and output design

### Input

The terminal menu asks the user to select a resource area and algorithm. Each
flow then accepts values such as process rows, a time quantum, a page
reference string, a frame count, matrices, disk requests, and a head start
position. Input helpers should reject blank values, malformed integers,
negative times, zero frame counts, and inconsistent matrix dimensions.

Sample datasets are stored in `datasets/` as JSON. The core algorithms receive
Python values so they remain independent of terminal parsing.

### Output

The terminal shows the selected algorithm, normalized input summary, result
metrics, and a readable comparison when multiple algorithms are run. Detailed
results are saved in `output/results/`; charts such as Gantt-style timelines,
page-fault comparisons, and disk-head movement plots are saved in
`output/charts/`. Every session records important actions and errors in
`logs/activity.log`.

## 7. Error handling and logging

Input validation happens before algorithm calls. Expected problems use clear
messages and return the user to the main menu. Module functions raise normal
Python exceptions for invalid programmatic inputs, while `main.py` handles
user-facing recovery. Logging includes startup, algorithm selection,
validation failures, successful runs, output paths, and unexpected exceptions.

## 8. Implementation plan and completion record

1. Added shared input helpers and validation rules in the terminal layer.
2. Implemented CPU scheduling and tests for ordering and timing metrics.
3. Implemented FIFO and LRU page replacement and tests for page faults.
4. Implemented Banker's safety check and tests for safe and unsafe states.
5. Implemented disk FCFS and SSTF and tests for service order and movement.
6. Completed reporting tables, result serialization, and Matplotlib charts.
7. Connected every module to the main menu and added integration checks.
8. Added sample datasets and documented example runs; screenshots remain a
   manual demonstration task.

## 9. Scope decisions

The first version is deliberately terminal-based and uses the Python standard
library plus Matplotlib. It has no GUI, database, web server, or framework.
This keeps the control flow visible for a university viva and makes each
algorithm independently testable.

