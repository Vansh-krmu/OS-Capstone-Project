# Demonstration Guide

## Step-by-step demonstration procedure

1. Open a Bash terminal in the project directory.
2. Run `chmod +x run.sh` if required.
3. Run `./run.sh --demo` to execute all sample simulations.
4. Run `./run.sh --report` to create charts, CSV comparisons, and `output/results/analysis.md`.
5. Run `./run.sh --test` and show `output/results/test_results.txt`.
6. Start `./run.sh` and demonstrate the interactive main menu.
7. Run one sample simulation from every submenu.
8. Run one custom case, such as a CPU input with an initial idle period or a memory reference with one frame.
9. Select option 5 to regenerate the report.
10. Select option 6 to display activity logs, then exit with option 0.

## Commands

```bash
./run.sh --help
./run.sh --demo
./run.sh --report
./run.sh --test
./run.sh
```

Individual trace commands are also available:

```bash
.venv/bin/python modules/scheduling.py --json datasets/processes.json --algorithm all --quantum 2
.venv/bin/python modules/memory.py --json datasets/memory.json
.venv/bin/python modules/deadlock.py --json datasets/deadlock.json
.venv/bin/python modules/storage.py --json datasets/disk.json
```

## Expected demonstration flow

The demo prints CPU, memory, deadlock, and disk headings followed by algorithm metrics and step traces. The report command prints generated output locations. The test command ends with the unittest summary and `OK`. In interactive mode, invalid choices produce a readable message and return to the menu.

Current evidence is stored in [sample_cpu_trace.txt](../output/results/sample_cpu_trace.txt), [sample_memory_trace.txt](../output/results/sample_memory_trace.txt), [sample_deadlock_trace.txt](../output/results/sample_deadlock_trace.txt), [sample_disk_trace.txt](../output/results/sample_disk_trace.txt), and [test_results.txt](../output/results/test_results.txt).

## Screenshots to capture manually

No screenshots are fabricated or included. Capture these views during the demonstration:

1. Main menu after startup.
2. CPU submenu and FCFS table.
3. CPU trace showing execution order and an idle segment if using a custom case.
4. Memory FIFO trace showing a fault and replacement.
5. FIFO versus LRU comparison table.
6. Deadlock Need matrix and safe sequence.
7. Deadlock unsafe scenario and final state.
8. Disk SSTF movement table.
9. A generated chart in `output/charts/`.
10. Final unittest output ending in `OK`.

Suggested filenames under `docs/screenshots/` are `01-main-menu.png` through `10-test-results.png`. Capture them manually and verify values against the saved traces.

## 20 potential viva questions

1. **What is the purpose of the simulator?** It demonstrates and compares resource-management algorithms with visible traces.
2. **Why is FCFS simple?** It processes requests in input order without a selection calculation.
3. **What is FCFS's CPU weakness?** A long early process can delay all later processes.
4. **How does SJF choose?** It selects the shortest burst among processes already available.
5. **Why can SJF starve a long process?** Repeated short arrivals can be selected first.
6. **What does the Round Robin quantum control?** The maximum CPU time given per turn.
7. **What is response time?** Arrival to first CPU service.
8. **What is a CPU idle period?** Time when no arrived process is ready.
9. **How does FIFO replacement work?** It replaces the page that entered memory earliest.
10. **How does LRU choose a victim?** It replaces the least recently used resident page.
11. **Can FIFO outperform LRU?** Yes; results depend on the reference string.
12. **What is the Need matrix?** Maximum minus Allocation.
13. **What is a safe sequence?** An order in which all processes can obtain Need and finish.
14. **Does unsafe mean deadlocked?** No; it means no complete safe sequence was found from the declared state.
15. **How does SSTF choose?** It selects the nearest pending cylinder.
16. **How are SSTF ties handled?** Original request order makes equal-distance choices deterministic.
17. **Why save JSON records?** They preserve structured traces and metrics for reporting without a database.
18. **Why use Matplotlib's non-interactive backend?** Charts can be generated without a GUI.
19. **What does `run.sh` provide?** Local environment setup, dependency installation, directory setup, and command dispatch.
20. **How was correctness checked?** Fifty-one tests use independent expected values and cover normal, invalid, boundary, integration, logging, and report behavior.
