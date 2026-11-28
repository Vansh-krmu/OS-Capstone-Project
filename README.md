# OS Resource Management Simulator

## Project overview

The OS Resource Management Simulator is a Python 3 and Bash terminal application for studying CPU scheduling, memory page replacement, deadlock avoidance, and disk scheduling. Each module is available from the integrated menu, from sample JSON data, or with validated manual input.

It produces terminal tables, chronological traces, persistent JSON records, Matplotlib charts, CSV comparison tables, Markdown analysis, and activity logs.

## Objectives

- Implement standard resource-management algorithms from scratch.
- Show intermediate execution steps that can be explained in a viva.
- Compare algorithms using the same input data.
- Provide validation, error handling, logging, testing, and reproducible sample runs.

## Features

- CPU: FCFS, non-preemptive SJF, and Round Robin with arrival-aware traces and idle periods.
- Memory: FIFO and LRU page replacement with hit/fault traces.
- Deadlock: Banker's Algorithm with Need matrix and safe/unsafe classification.
- Disk: FCFS and SSTF with duplicate requests, initial-head matches, and movement traces.
- Interactive menu, command-line modes, sample JSON datasets, and reusable functions.
- Analytical charts in `output/charts/` and CSV/Markdown results in `output/results/`.
- Activity logging in `logs/activity.log` and 52 automated `unittest` cases.

## Technologies used

- Python 3.10+
- Bash
- `matplotlib` for charts
- `tabulate` for terminal tables
- `python-docx` for the final Word submission report
- Standard library modules including `argparse`, `json`, `logging`, `pathlib`, `csv`, and `unittest`

## Project architecture

`main.py` coordinates menu actions, dataset loading, result persistence, logging, and report generation. The algorithm modules contain reusable calculation functions and separate display/input helpers. `reporting.py` consumes the structured records saved by the application.

```mermaid
flowchart TD
    R[run.sh] --> M[main.py]
    M --> S[modules/scheduling.py]
    M --> MM[modules/memory.py]
    M --> D[modules/deadlock.py]
    M --> DS[modules/storage.py]
    M --> RP[modules/reporting.py]
    S --> J[datasets/*.json]
    MM --> J
    D --> J
    DS --> J
    RP --> C[output/charts]
    RP --> O[output/results]
    M --> L[logs/activity.log]
```

## Folder structure

```text
OS-Simulator/
├── main.py
├── run.sh
├── requirements.txt
├── README.md
├── modules/
│   ├── scheduling.py
│   ├── memory.py
│   ├── deadlock.py
│   ├── storage.py
│   └── reporting.py
├── datasets/
├── tests/
├── output/
│   ├── charts/
│   └── results/
├── logs/
└── docs/
```

## System requirements

- Linux or another Bash-compatible environment
- Python 3.10 or newer
- Internet access only when dependencies are not already installed locally
- Write access to the project directory

## Installation

The launcher creates `.venv`, installs `requirements.txt` locally, creates required directories, and starts the application:

```bash
chmod +x run.sh
./run.sh
```

Manual installation is also supported:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

No global packages or `sudo` are required.

## Execution instructions

```bash
./run.sh
```

The interactive menu supports repeated simulations. Each submenu offers sample data, custom input, and return to the main menu. Results are saved as structured JSON records under `output/results/`.

## Available Bash commands

| Command | Action |
|---|---|
| `./run.sh` | Launch the interactive simulator |
| `./run.sh --demo` | Run all sample simulations |
| `./run.sh --test` | Run the complete unittest suite |
| `./run.sh --report` | Generate charts, CSV comparisons, and `analysis.md` |
| `./run.sh --help` | Display command help |

## Algorithms

- **FCFS CPU:** processes execute in arrival/input order. A long early process can delay later processes.
- **Non-preemptive SJF:** the shortest burst among arrived processes runs to completion; ties use arrival time and input order.
- **Round Robin:** arrived processes receive repeated time slices; the quantum controls responsiveness and overhead.
- **FIFO memory:** replaces the page that entered memory earliest.
- **LRU memory:** replaces the page that has not been used for the longest time.
- **Banker's Algorithm:** repeatedly completes a process whose Need fits the current Work vector.
- **FCFS disk:** services requests in input order.
- **SSTF disk:** services the nearest pending cylinder; equal distances use original order.

## Sample input and actual output

The sample datasets are [processes.json](datasets/processes.json), [memory.json](datasets/memory.json), [deadlock.json](datasets/deadlock.json), and [disk.json](datasets/disk.json). Real traces generated from these files are stored in:

- [sample_cpu_trace.txt](output/results/sample_cpu_trace.txt)
- [sample_memory_trace.txt](output/results/sample_memory_trace.txt)
- [sample_deadlock_trace.txt](output/results/sample_deadlock_trace.txt)
- [sample_disk_trace.txt](output/results/sample_disk_trace.txt)

The generated analysis measured:

| Area | Actual observation |
|---|---|
| CPU | SJF average waiting time 4.0 units; Round Robin average response time 1.6 units with quantum 2 |
| Memory | On `classic-fifo-lru-difference`, LRU had 9 faults and FIFO had 10 |
| Disk | On `representative-queue`, SSTF moved 236 cylinders and FCFS moved 522 |
| Deadlock | One supplied scenario was safe and one was unsafe; the unsafe result did not confirm an active deadlock |

See [analysis.md](output/results/analysis.md), the exported comparison tables in `output/results/`, and charts in [output/charts/](output/charts/).

## Testing

Run:

```bash
./run.sh --test
```

The latest execution completed **52 tests with 0 failures and 0 errors**. The exact captured output is in [test_results.txt](output/results/test_results.txt), and the detailed case summary is in [testing.md](docs/testing.md).

## Known limitations

- The simulator is terminal based and does not provide a GUI or live chart viewer.
- Results use integer times, page numbers, frames, and cylinder positions.
- The report analyzes records available in `output/results/`; deleting records changes the comparison set.
- The simulator does not model context-switch cost, disk rotation latency, or real hardware behavior.
- Screenshots are not generated automatically; [demonstration.md](docs/demonstration.md) identifies screenshots to capture manually.

For design decisions see [design.md](docs/design.md). The academic report is [report.md](docs/report.md), and the viva guide is [demonstration.md](docs/demonstration.md).
