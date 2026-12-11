# Unreal Engine 5.9 skill audit

Audited December 11, 2026. This edition expands one upstream skill into seven. The upstream agent layouts contained duplicate copies of the same skill. The release archive provides both layouts from one source tree.

| Evidence | Revision and scope |
| --- | --- |
| Upstream | `main` at `a19e1c71594f2d084d0c20cc92904c7d9f8890d0`. Reviewed the entrypoint, 14 references, six scripts, README and licenses. [Source revision](https://github.com/chongdashu/unreal-5.9-skill/tree/a19e1c71594f2d084d0c20cc92904c7d9f8890d0) |
| Epic documentation | Reviewed the release changes affecting agent connections, content authoring, UI, navigation, profiling and target packaging. Used the installed implementation and live schema to resolve API names and arguments. [UE 5.9 release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes) |
| Installed source | Win64 UE 5.9.0, CL **61469031**, branch `++UE5+Release-5.9` in `Engine/Build/Build.version`. Inspected plugin descriptors, registration, reflected declarations, implementations and provider-specific instructions. |
| Live editor | Disposable project with `AllToolsets`, `ModelContextProtocol`, `PythonScriptPlugin`, `Niagara` and `PCG`. The first session used tool search. A fresh editor process reopened the saved assets with native tool registration enabled. |

## Changes to the upstream skill

| Upstream behavior or claim | Portable edition |
| --- | --- |
| Mac paths and launch commands, fixed timing expectations, foreground rules, capture notifications and an owner's shared-session policy | Removed the personal rules and three shell scripts. Session selection uses project path, process ID and changelist. Start, stop and restart are task decisions. Dirty-package inspection protects intended work across a restart. |
| Auto-start assumption, four universal meta-tools, remembered provider names and an approximate toolset count | Setup now distinguishes enabling the plugin, starting its server, and registering providers. Tool search and native registration have separate instructions. This build exposed cvars through `Engine.ConsoleSubsystem` and logs through `Engine.LogSubsystem`. |
| A game-specific script template, broad label-based cleanup and mandatory debug controls for every input | The template reads editor world, play world and dirty packages. The gameplay guide favors real inputs or existing test hooks and states which route a test actually exercises. |
| Fixed output truncation, implicit media writes and a client tied to search mode | Reworked the standard-library client. Added per-call project verification, individual schemas, direct native calls, paginated discovery, response and error handling, opt-in media output and MCP session release. The optional crop helper remains available for constrained captures. |
| Local shipping recipes, showcase media, stale 5.8 cross-links and prior branch-merging instructions | Kept targeted cook/package, iOS and Wasm guidance. Replaced the migration stubs and shared-editor document with a provider map. Removed eight separately licensed promotional images/clips. Retained the upstream MIT notice. |
| Asset import and animation observations tied to individual game projects | Retained the workflows and rewrote the verification: reimport and socket ownership, pose sampling in the correct coordinate space, Blueprint input versus UI routing, captured gameplay audio versus exported source audio, and the actual capture backend on the target host. |

## New authoring coverage

- **Niagara.** Trace an asset through its system, emitter, execution stage, module input and component override. Inspect dynamic inputs and the source of a linked parameter. Validate compile state, stack issues, bounds, scalability and translucent cost. The guide shows how a one-component request changes the choice of edit.
- **Materials.** Resolve slot and parent dependencies, choose a persistent instance or runtime override, inspect expression pins, wire graph outputs and recompile. Use shader statistics with the target feature level and a rendered check on the actual mesh.
- **PCG.** Inspect native node schemas, author nodes and edges, scope execution to the right component or partition cell, and sample generated points. The guide covers async capture states, stable seeds, overrides and runtime generation budgets.
- **Blueprints.** Discover node types, read canonical DSL and its revision, apply a scoped edit, compile and verify saved behavior. Typed object references and path-string parameters are illustrated separately.
- **World Partition, Data Layers and navigation.** Distinguish unloaded descriptors from live actors, editor pinning from runtime streaming, and Data Layer assets from instances. Select the correct world and agent for a path query.
- **Profiling.** Route a question to CPU scope trees, GPU passes, process memory, CSV distributions or a separate Insights trace. Record platform, process, warmup, workload and frame range for comparable measurements.

## Where the release notes changed the guidance

| Release area | Installed evidence and resulting decision |
| --- | --- |
| MCP and expanded editor Python | The server settings expose tool-search mode, configurable startup, path and port. The server implements Streamable HTTP; the stdio addition belongs to the editor acting as a **client** of a separate tool server. The Python implementation supports top-level await. The setup and scripting guides use the correct side of each interface. |
| Production and UI tooling | The registry exposes Input, Common UI, MVVM, MetaSound, Texture Graph, Fab, Source Control and Game Features providers. The core guide routes to the owner and explains the first readback for each. In this build World Partition's direct toolset lists two pin operations. Other descriptor and Data Layer operations are discoverable through reflection. |
| Procedural generation, rendering and VFX | Incorporates the Editor Switch's cook behavior, navigation sampling and the material custom-expression preamble. The release terminology “NavMesh Sampler” appears as “Navigation Mesh Sampler” in the live PCG node list. Niagara guidance uses the registered stacks and schemas to establish what can be edited. |
| Performance | The installed `PerfToolset` contains four providers for stats, GPU, memory and CSV. `UnrealInsightsMCP` is also present as a separate executable. The profiling skill identifies which process and capture to use. |
| Packaging and experimental systems | Epic's Web overview describes code projects while the SDK matrix also discusses content-only projects. The guide calls for a target-specific cook before proposing a conversion. Gaussian Splat, Doodle, Mass Characters and UAF descriptors exist in this installation. Their presence alone does not establish a callable authoring workflow. |

These comparisons draw on the named release sections and were checked against this engine installation. [Epic's release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)

## Source and live inventory

- The [descriptor inventory](plugins.json) contains all **47** plugin descriptors under `Engine/Plugins/Experimental/Toolsets`, plus six related descriptors, with engine-relative paths and module types. The `AllToolsets` descriptor declares **43** direct plugin dependencies; some are conditional, optional or outside that directory.
- The [live registry snapshot](registry.json) contains **120 toolsets**, **2,357 named tools** and **85 engine skill paths** from the disposable editor. Every listed toolset was described. After startup completed, the direct-registration session advertised the same 2,357 names. During startup, discovery returned fewer names as modules loaded. These counts describe this configuration on this build.
- To repeat the comparison, read `Build.version`, identify the connected project using `info`, run `tools`, and use `toolsets`, `describe` and `schema` in tool-search mode. Query the editor's `ToolsetRegistry.AgentSkillToolset.ListSkills` for engine instructions available in that project. The bundle includes identifiers and relative source locations. Epic supplies the plugin implementation, assets and built-in skill text with the engine.

## Verification

| Test | Observed result |
| --- | --- |
| Connection and failure handling | Verified initialization and instance identity, both registry modes, a mismatched project, a missing tool schema, a script error, an awaited result of 42 and a nested asset-tool call. Local HTTP fixtures exercised protocol downgrade, SSE progress, pagination, session release and exact media bytes. |
| Niagara system | Copied the stock fire system into the disposable project, disabled Smoke's WindForce module and re-read it. Compilation returned up to date with zero errors and warnings. After closing and reopening the editor, the module still reported disabled. |
| Material graph and instances | Created a material, connected a constant vector's RGB output to Base Color, recompiled and saved. After reopening, the root input referenced that expression and output. A separately saved material instance returned Roughness **0.65**. Also exercised an instance on a different parent with a different parameter list. |
| PCG output | Generated two points at densities 0.2 and 0.8, filtered at 0.4 and observed **one point at 0.8**. The two direct connections returned empty arrays and the graph readback contained both edges. The saved graph reopened with the same nodes, links and filter setting. Creation can choose a unique asset name and leave a dirty package, so the guide follows the returned path and saves explicitly. |
| Blueprint | Created an actor Blueprint, added a float member, applied a revision-checked DSL edit introducing an event, compiled and saved. The new process read back both the member and the event. |
| World and performance probes | Queried world type, nav-data count, frame timings and material statistics. The blank test map had zero nav data and the Data Layer subsystem was unavailable in the probe. The example handles that condition. |
| Independent workflow checks | Replayed three diagnostic requests against the guides and live schemas. Clarified the PCG default-value discrepancy, how to diagnose a parent without an exposed roughness scalar, and how to trace a Niagara linked value for a single component. |
| Distribution | Checked skill frontmatter, relative documentation links, embedded JSON, Python syntax, mirror equality and ZIP integrity. Rebuilt the archive from an extracted copy and compared its bytes. |

The end-to-end tests ran on Windows. macOS, Linux, mobile, Web, packaged multiplayer, device signing, runtime streaming stress, rendered VFX appearance and representative GPU performance remain unmeasured. The 2,357 tool names were inventoried; the table identifies the workflows actually executed. All test assets belonged to the disposable project.
