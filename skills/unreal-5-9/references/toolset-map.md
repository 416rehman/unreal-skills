# Finding the owning toolset

Use these identifiers as search terms. One plugin can register several toolsets, and a toolset can come directly from a runtime module, editor subsystem or Python module. `AllToolsets.uplugin` is an aggregator with optional and platform-specific dependencies. Enabling it is one way to explore a disposable project. In an existing project use the providers needed for the task.

| Area | Look for in the live registry | Useful first step |
| --- | --- | --- |
| Project, assets, levels, PIE | `EditorToolset.AssetToolset`, `LevelToolset`, `EditorAppToolset` in the same module | Read the target and check `IsPIERunning` before choosing an editor world or a play world. |
| Output Log, cvars | `Engine.LogSubsystem`, `Engine.ConsoleSubsystem` | Filter the log for the owning category. Read a setting before temporarily overriding it. |
| Blueprint, animation Blueprint | `BlueprintToolsets.BlueprintToolset`, `BlueprintToolsets.BlueprintDslToolset`, `AnimBlueprintToolset.AnimBlueprintDslToolset` | Read the graph and revision before a scoped edit. |
| Niagara | `NiagaraToolsets.NiagaraToolset_System`, `_Component`, `_Assets`, `_Blueprint`, `_Info` | Get the system summary, then read the emitter or module schema. Component overrides affect a particular instance. |
| Materials, instances, texture graphs | `EditorToolset.MaterialToolset`, `EditorToolset.MaterialInstanceToolset`, `TextureGraphToolset.TextureGraphTools` | Distinguish a material parameter change from shader graph authoring or baking textures. For a Texture Graph read `GetGraph` and `GetGraphIssues` before export. |
| PCG | `PCGToolset.PCGToolset`, `PCGToolset.PCGSpatialToolset`, `PCGEditor.PCGEditorSubsystem` | Inspect graph structure, compatible pins and generation bounds. Select the component or execution source for readback. |
| World, navigation | `Engine.WorldPartitionBlueprintLibrary`, `NavMeshToolset.NavMeshToolset` | Start with the map, world and navigation agent. Use reflected Data Layer operations when direct discovery does not expose an edit. |
| Sequencer, rigs | `LevelSequenceEditor.LevelSequenceEditorSubsystem`, `SequencerScripting`, `IKRigEditor` | Resolve the sequence and binding before adding keys. Check display rate versus tick resolution. |
| Audio | `MetaSoundToolset.MetaSoundDiscoveryToolset`, `MetaSoundInspectionToolset`, `MetaSoundAuthoringToolset`, `EditorToolset.SoundWaveToolset` | Separate source decoding from graph topology and in-game playback. |
| Input, UI | `InputToolset.InputToolset`, `WidgetFinder.WidgetFinderSubsystem`, `CommonUIToolset.CommonUIToolset`, `MVVMToolset.MVVMToolset` | Decide whether the test needs the real widget focus route or direct gameplay input injection. |
| Gameplay and AI | `GameFeaturesToolset.GameFeaturesToolset`, `GASToolsets`, `state_tree_toolset.state_tree.StateTreeToolset`, `AIModuleToolset` | Query feature activation and the authoritative actor or state before changing data. |
| Profiling and tests | `PerfToolset`, `AutomationTestToolset.AutomationTestToolset`, `RewindDebuggerToolset.RewindDebuggerToolset` | Record a repeatable scenario, target process and capture window. |
| Content library and revision control | `FabToolset.FabToolset`, `SourceControl.SourceControlHelpers` | Use `SearchFabMyLibrary` for owned items. Check provider and asset status before an import or checkout. |

## Engine-provided skills

On the tested build the following read-only `call_tool` arguments retrieve Epic's PCG debugging instructions. On another build use a path returned by `ListSkills`.

```json
{"toolset_name":"ToolsetRegistry.AgentSkillToolset","tool_name":"GetSkills","arguments":{"skillPaths":["/Skills/PCG/debug-inspection"]}}
```

For source verification, start at `Engine/Plugins/Experimental/Toolsets/<plugin>/<plugin>.uplugin`, then check `Source/` and `Content/Python/`. Providers outside this directory include `Engine/Plugins/Fab/Source/FabToolset/` and the World Partition library under `Engine/Source/Runtime/Engine/`. Some plugin skills register through Python, others through C++ or content assets. Read the version supplied by the running editor.

A feature appearing in release notes does not establish that every method has a direct MCP binding. Use `describe_tools` for parameter casing, reference wrappers, asynchronous results and the required/optional keys on the actual server.
