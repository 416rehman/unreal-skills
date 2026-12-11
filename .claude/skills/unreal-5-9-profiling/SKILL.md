---
name: unreal-5-9-profiling
description: Diagnose UE 5.9 frame-time, GPU-pass and memory regressions with PerfToolset, CSV Profiler and Unreal Insights. Use for baselines, before/after captures, busy-scene or multiplayer performance checks.
---

# Performance investigation

Choose the build, process, device, resolution, scalability, frame cap, camera path and population that reproduce the issue. Record whether streaming and shader compilation should be cold or warm. Measure server simulation in the server process and rendering on a client with the target RHI. A throttled background editor can give a substantially different frame time from a running game.

| Question | Operation to discover | How to interpret it |
| --- | --- | --- |
| Which part of a frame is limiting throughput? | `PerfToolset.StatsToolset.GetFrameTimings` with `{}` | Compare wall, game, render, RHI and GPU milliseconds. Threads overlap. A single sample can catch idle time or a transient stall. |
| Which CPU scopes or counters contribute? | `GetFrameTree`, `ListStatGroups`, `GetStatCounters` on the stats toolset | Bound tree depth, minimum inclusive time and counter group. Inspect children and exclusive time before attributing a parent scope's full cost. |
| Which GPU passes are expensive? | `PerfToolset.GpuProfilerToolset.TriggerGPUProfile` | Await a rendered frame. Inspect queue, pass and view. An empty result can indicate unavailable GPU profiling. Compare like-for-like frames at the target resolution. |
| Is process memory growing? | `PerfToolset.MemoryToolset.GetProcessMemory` | Compare at the same lifecycle points over several repetitions. Use a memory trace and asset references for attribution. |
| Is the regression persistent or a hitch? | `PerfToolset.CsvProfilerToolset.GetCsvInfo`, `ReduceStat`, `ListEvents` | Supply a virtual capture path such as `/Saved/Profiling/CSV/Run.csv`. Inspect available stat names and events, then reduce matched frame windows. Frame start is inclusive and frame end exclusive. |

Run a repeatable baseline through the affected interval, change one contributing factor and rerun. Record the capture name, process, units, sample window, median, upper percentile and the visible or gameplay result. For a hitch, keep the individual frame and nearby events. Use actor/component counts, draws, shader permutations, particle counts, PCG cell churn or net traffic only where they test the suspected cause.

For time-correlated traces, Unreal Insights MCP is a separate program. Discover its own server tools, select the correct trace/session and enable the needed channels at capture time. An editor MCP connection does not select a trace. Keep trace identifiers with the comparison so another developer can inspect the same spike. If the relevant hardware or process is unavailable, identify the measurement that remains open.

**Source in the installation.** See `Engine/Plugins/Experimental/Toolsets/PerfToolset/Source/PerfToolset/Private/` for `StatsToolset.h`, `GpuProfilerToolset.h`, `MemoryToolset.h` and `CsvProfilerToolset.h`. The separate Insights server is supplied for supported hosts in `Engine/Binaries/<host>/`.
