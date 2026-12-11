---
name: unreal-5-9-blueprints
description: Inspect and edit Unreal Engine 5.9 Blueprint graphs, variables, events and class settings with BlueprintToolsets. Use for targeted graph changes, DSL revision conflicts and Blueprint compile verification.
---

# Blueprint editing in UE 5.9

Discover `BlueprintToolsets.BlueprintToolset` and `BlueprintToolsets.BlueprintDslToolset` on the target editor. The first provides individual operations on graphs, variables and pins. The second reads graphs as a textual DSL and applies scoped edits. The DSL provider can be hidden in a restricted session. Use the available authoring surface for the request.

## Change one graph

1. Read the asset path, parent, graph list and relevant variables. A graph operation often takes a typed `{"refPath":"…"}` object, whereas a DSL read takes an `assetPath` string. A Level Blueprint has a subobject path under its map. Copy that path from the editor.
2. For a graph edit, call DSL `Docs` for this build and `Read` on the smallest useful scope (asset, graph, or graph/entry). Keep the returned canonical text and revision together. Use `FindNodeReferences` to look up the node's call head and `Schema` to check pins and properties.
3. For a targeted change, send `Edit` with the same asset and scope, the returned revision, and ordered `oldString`/`newString` pairs. Match a unique slice including enough context. On a stale revision read again, compare the current text and rebuild the edit. For a larger rewrite, `Write` upserts entries. An explicit tombstone deletes an entry. If the response sets `bDslOmitted`, retain the canonical input/replacements for the next edit or read back.
4. Use `BlueprintToolset.CompileBlueprint`, inspect diagnostics and save the changed asset. Read the graph back and exercise the changed execution path in the intended world. For replicated events, check the owning client and server separately. For a data-only change, a class-default read and a fresh instance can identify an instance override.

### Adding a variable

For an existing actor Blueprint, call `ListVariables` first. When the proposed member is absent, an example `BlueprintToolsets.BlueprintToolset.AddVariable` argument object is

```json
{"blueprint":{"refPath":"/Game/Examples/BP_Sensor.BP_Sensor"},"variableName":"ProbeRadius","typeName":"Float"}
```

Substitute the project's asset. Pass the same `blueprint` to `CompileBlueprint`, then `ListVariables`. Pass the object's path string as `assetPath` to `EditorToolset.AssetToolset.SaveAsset`. For an existing member, inspect its type, default and references before deciding whether any edit is necessary. A successful compile alone cannot tell whether a sensor ever reads the new variable.

For animation state machines, discover the separate `AnimBlueprintToolset.AnimBlueprintDslToolset`. For widget trees and bindings, inspect `UMGEditor.WidgetBlueprintEditorSubsystem` and `MVVMToolset.MVVMToolset`.

**Source in the installation.** Under `Engine/Plugins/Experimental/Toolsets/BlueprintToolsets/Source/BlueprintToolsets/`, see `Public/BlueprintDslToolset.h`, `Private/BlueprintDslToolset.cpp` and `Private/BlueprintToolset.h`.
