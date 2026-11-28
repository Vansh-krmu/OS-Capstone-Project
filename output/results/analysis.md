# OS Resource Management Simulator Analysis

Generated: `2026-11-28T16:26:14`

Simulation records analyzed: **8**

## Technical observations

- For CPU dataset **processes.json (quantum=2)**, SJF (Non-preemptive) had the lowest average waiting time (4.00 time units), SJF (Non-preemptive) had the lowest average turnaround time (8.20 time units), and Round Robin had the lowest average response time (1.60 time units).
- For memory dataset **classic-fifo-lru-difference**, LRU produced the fewest page faults (9) and LRU produced the highest page hit rate (30.77%).
- For memory dataset **repeated-pages**, FIFO produced the fewest page faults (3) and FIFO produced the highest page hit rate (66.67%).
- For memory dataset **small-working-set**, LRU produced the fewest page faults (4) and LRU produced the highest page hit rate (55.56%).
- For disk dataset **representative-queue**, SSTF generated the lower total head movement (236 cylinders). The result depends on request order, head position, cylinder range, and clustering of nearby requests.
- For disk dataset **duplicates-and-head-match**, SSTF generated the lower total head movement (190 cylinders). The result depends on request order, head position, cylinder range, and clustering of nearby requests.
- The supplied deadlock scenarios produced 1 safe result(s) and 1 unsafe result(s). An unsafe Banker's safety result indicates that no complete safe sequence was found; it does not by itself confirm a current deadlock.

## Algorithm trade-offs

- FCFS is simple and preserves arrival order, but a long early job can delay every later job.
- Non-preemptive SJF can reduce waiting for short jobs, while longer jobs may wait behind shorter work.
- Round Robin improves responsiveness through time slicing; its results depend on the quantum and queue arrivals.
- FIFO page replacement is easy to implement, whereas LRU uses recent history and can reduce faults on locality-heavy references.
- SSTF often reduces disk movement when requests cluster near the current head, but its benefit depends on request geometry and it can postpone distant requests.
- Banker's Algorithm evaluates whether a safe completion order exists; safe and unsafe outcomes depend on the available vector, current allocation, and declared maximum claims.

These observations describe the supplied datasets. They do not establish that any one algorithm is always superior, because workload order, arrival timing, locality, quantum size, and resource distribution change the measured results.

## Exported comparison tables

- [cpu_scheduling_comparison.csv](cpu_scheduling_comparison.csv)
- [memory_management_comparison.csv](memory_management_comparison.csv)
- [disk_scheduling_comparison.csv](disk_scheduling_comparison.csv)
- [deadlock_management_comparison.csv](deadlock_management_comparison.csv)
