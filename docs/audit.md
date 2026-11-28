# Capstone Examination Audit

**Audit date:** 2026-11-28  
**Scope:** Complete project source, datasets, tests, generated evidence, Bash launcher, and documentation.

## Executive assessment

The project is a working, modular terminal simulator with four implemented resource-management areas. The algorithms are readable and suitable for a university viva. The repository contains actual execution evidence: all sample simulations completed, report generation completed, 75 PNG charts and four CSV comparison tables are present, and the latest test run completed 52 tests with zero failures and zero errors.

The only implementation-adjacent issue found during this audit was stale future-tense wording in [docs/design.md](design.md). It has been corrected so the design document describes the delivered implementation. No algorithm rewrite was necessary.

## Rubric assessment

| Phase | Assessment | Indicative marks | Evidence |
|---|---|---:|---|
| 1. System Design and Planning | Clear problem, objectives, modular architecture, Mermaid workflow, data structures, input/output design, and implementation record | 20/20 | [design.md](design.md) |
| 2. Core Resource-Management Modules | Four major modules implemented with reusable functions, validation, menu integration, and Bash entry point | 20/20 | [modules/](../modules/), [main.py](../main.py), [run.sh](../run.sh) |
| 3. Analysis and Comparison | Common datasets, calculated metrics, comparison CSVs, labelled charts, and dataset-specific observations | 20/20 | [analysis.md](../output/results/analysis.md), [output/charts/](../output/charts/), [output/results/](../output/results/) |
| 4. Testing and Reliability | 52 independent unittest cases, input validation, exception handling, logging, CLI checks, and report integration test | 20/20 | [testing.md](testing.md), [test_results.txt](../output/results/test_results.txt), [activity.log](../logs/activity.log) |
| 5. Documentation and Demonstration | Complete README, report, demo guide, actual traces, and test evidence; screenshots and originality require student presentation evidence | 17/20* | [README.md](../README.md), [report.md](report.md), [demonstration.md](demonstration.md) |
| **Total** |  | **97/100*** |  |

\*The final three marks cannot be verified from source files alone. They depend on the student's manually captured screenshots, live demonstration, explanation, and original contribution statement. The technical documentation and execution evidence satisfy the submitted-project portion of this phase.

## Requirements satisfied

### Phase 1: design and planning

- [docs/design.md](design.md) contains the problem statement, objectives, modular architecture, Mermaid architecture and workflow diagrams, data structures, input/output design, validation/logging strategy, implementation record, and scope decisions.
- The design matches the current modules and terminal workflow after the wording correction applied during this audit.

### Phase 2: core modules

- CPU scheduling implements FCFS, non-preemptive SJF, and arrival-aware Round Robin with deterministic ties, response metrics, and idle trace segments.
- Memory implements FIFO and LRU with per-reference frame snapshots, hit/fault status, replacement information, and rates.
- Deadlock implements Need calculation and Banker's safety evaluation with safe sequence, Work trace, and an explicit distinction between unsafe and confirmed deadlock.
- Disk implements FCFS and SSTF with deterministic equal-distance ties, duplicate requests, initial-head matches, per-request movement, and totals.
- [main.py](../main.py) integrates all four areas through repeatable submenus and persistent structured result records.
- [run.sh](../run.sh) resolves its own project directory, checks Python 3, creates `.venv`, installs dependencies locally, creates directories, and dispatches interactive, demo, test, report, and help commands.

### Phase 3: analysis and comparison

- The same sample inputs are used to compare algorithms within each domain.
- CPU metrics are waiting, turnaround, and response time; memory metrics are faults, hits, and rates; disk metrics are service order and cylinder movement; deadlock output includes matrices and safety state.
- [modules/reporting.py](../modules/reporting.py) uses saved result records and does not reimplement the algorithms or hardcode metrics.
- The audit report run generated four CSV tables and 75 PNG files under the output directories. The generated analysis includes actual observations and algorithm trade-offs.

### Phase 4: testing and reliability

- The latest command was `./run.sh --test`; [test_results.txt](../output/results/test_results.txt) records `Ran 52 tests` and `OK`.
- Tests cover normal, invalid, and boundary inputs: CPU idle periods, simultaneous arrivals, negative burst times, empty process lists, zero quantum, page replacement counts, one frame, zero frames, repeated pages, safe and unsafe resource states, matrix errors, allocation limits, disk duplicates, head matches, out-of-range cylinders, missing files, malformed JSON, invalid menus, JSON round trips, and report generation.
- [logs/activity.log](../logs/activity.log) contains timestamped INFO and WARNING entries for startup/shutdown, dataset loading, algorithm selection/completion, invalid inputs, and report generation.
- Normal users receive concise error messages; unexpected command-line failures are logged with exception details and return a nonzero status.

### Phase 5: documentation and demonstration

- [README.md](../README.md) documents setup, operation, architecture, algorithms, actual outputs, testing, and limitations.
- [docs/report.md](report.md) contains the requested 17 academic sections and references generated charts, tables, traces, and tests.
- [docs/demonstration.md](demonstration.md) provides commands, expected flow, a manual screenshot checklist, and 20 viva questions with concise answers.
- Actual sample traces are stored in [output/results/](../output/results/), including CPU, memory, deadlock, and disk transcripts.

## Issues discovered

1. **Historical invalid-menu traceback.** An older activity-log entry shows a direct `main()` invocation allowing menu choice `9` to escape. The current CLI entry point already routes through `cli_main()`; the audit added a subprocess regression test to verify the actual command-line path.
2. **Manual evidence cannot be verified automatically.** Screenshots, live viva explanation, and originality are student activities rather than repository facts.
3. **Generated output directories contain repeated timestamped artifacts.** This is a cleanliness limitation caused by repeated demo/report runs, not a correctness failure. The report deduplicates records by category and dataset when analyzing saved simulations.

No incorrect algorithm result, integration failure, Bash failure, or test failure was found during the audit.

## Fixes applied

- Updated [docs/design.md](design.md) to use completed implementation language and identify screenshot capture as a remaining manual task.
- Added `INT-07` to [docs/testing.md](testing.md), covering `main.py` with invalid input `9` followed by `0`; it confirms exit status `0`, recovery, and no traceback.
- Did not modify working algorithm, integration, reporting, or test code.
- Regenerated the sample demo, analytical report, charts, comparison tables, and test output after the documentation correction.

## Independent correctness checks

Independent spot checks were calculated separately from the implementation and then compared with runtime results:

- CPU sample FCFS completions: `7, 11, 12, 18, 21`.
- CPU sample SJF order: `P1, P3, P2, P5, P4`; average waiting time: `4.0`.
- CPU sample Round Robin quantum 2 average response time: `1.6`.
- Classic memory reference: FIFO faults `10`, LRU faults `9`.
- Representative disk queue: FCFS movement `522`, SSTF movement `236`.
- Standard safe Banker's example: safe sequence `P1, P3, P4, P0, P2`.

The focused independent check completed with `independent_spot_checks=PASS`.

## Actual execution results

The following commands were run from the project directory:

```text
bash -n run.sh                         PASS
.venv/bin/python -m compileall ...    PASS
./run.sh --demo                       PASS: All sample simulations completed.
./run.sh --report                     PASS: analysis.md, charts, and CSV tables saved.
./run.sh --test                       PASS: 52 tests, 0 failures, 0 errors.
```

The launcher was also invoked from `/tmp` using the absolute project path; `--help` returned status `0`. An unsupported command returned status `2`, as expected. The four direct trace files contain 623 combined output lines:

- [sample_cpu_trace.txt](../output/results/sample_cpu_trace.txt): 136 lines
- [sample_memory_trace.txt](../output/results/sample_memory_trace.txt): 229 lines
- [sample_deadlock_trace.txt](../output/results/sample_deadlock_trace.txt): 136 lines
- [sample_disk_trace.txt](../output/results/sample_disk_trace.txt): 122 lines

## Remaining limitations

- The simulator models discrete algorithm behavior, not context-switch cost, disk rotation latency, or hardware timing.
- It is terminal based and has no GUI or live chart viewer.
- The report summarizes records available in `output/results/`; deleting records changes the comparison set.
- Test coverage verifies the implemented paths but does not prove correctness for every possible input.
- Screenshot capture, live presentation, and originality evidence remain outside automated repository verification.

## Tasks requiring manual student involvement

1. Capture the ten screenshots listed in [demonstration.md](demonstration.md) under `docs/screenshots/`.
2. Run the interactive application during the viva and demonstrate both sample and custom input.
3. Explain one algorithm trace by hand, including why each tie-breaking decision was made.
4. Show the generated PNG chart, CSV comparison, Markdown analysis, and test output.
5. Explain the unsafe Banker's scenario without incorrectly calling it a confirmed deadlock.
6. State the student's original contribution and any changes made after the audit.
7. Optionally remove repeated generated artifacts before final submission if a clean output folder is preferred.
