---
name: unreal-5-9-pcg
description: Author and debug Unreal Engine 5.9 Procedural Content Generation graphs, graph instance overrides, and generated output. Use for node wiring, point inspection, runtime cells, and PCG performance.
---

# Procedural Content Generation

Identify the graph asset, its component or volume, the world and the intended generation mode. A graph shared by several instances can have different seeds, bounds and parameter overrides on each. For a local change, prefer an instance override or an authored input such as a spline or exclusion volume. Direct edits to generated instances can disappear on regeneration.

The experimental editor plugin `PCGToolset` registers `PCGToolset.PCGToolset` for graph and instance work and `PCGToolset.PCGSpatialToolset` for instant graph execution. Query the connected editor's toolsets and their schemas. The PCG editor subsystem also exposes graph authoring through editor scripting. Epic's installed guide at `Engine/Plugins/PCG/Skills/SKILL.md` links to runtime setup, runtime validation, manual editing, inspection and profiling recipes.

## Inspect and edit a graph

1. Inspect `GetGraphStructure` for nodes and edges and `GetGraphSchema` for exposed parameters and pins. Use `ListGraphInstances` to identify the actor and graph, then resolve the matching PCG component. Record the current bounds, seed and instance overrides for a repeatable comparison. For a new graph, `CreateGraph` picks a unique name and marks its package dirty. Use the returned asset path and save explicitly. Check for an existing graph before retrying a creation.
2. Query `ListNativeNodes` for the available native node names. Look up the node schema below. It gives pin labels and types, plus a property schema encoded as JSON text. `ListAvailableSubgraphs` enumerates subgraphs from the configured directories.
3. Use `AddNode` with a unique node name. Pass the requested property changes in `jsonParams`, encoded as a JSON **string**. Use `UpdateNode` when modifying an existing node. For example, a Density Filter with a lower threshold of 0.4 and an upper threshold of 1 uses `"{\"lowerBound\":0.4,\"upperBound\":1.0}"`. On 5.9.0 the native schema can show `upperBound` defaulting to 0, while the graph's override list omits an explicit 1 because it matches the class default. Inspect the generated points on the target instance to verify the effective interval.
4. Wire the returned node objects using `ConnectNodePins(fromNode, fromPinLabel, toNode, toPinLabel)`. Its return array contains any conversion/filter nodes inserted. An empty array is valid for a direct connection. Check the resulting edges in `GetGraphStructure`. Save the changed graph and, if applicable, the level or external actor package holding instance edits.

This is a read-only `call_tool` example in tool-search mode.

```json
{
  "toolset_name": "PCGToolset.PCGToolset",
  "tool_name": "GetNativeNodeSchema",
  "arguments": {"nodeName": "Density Filter"}
}
```

In 5.9, `Editor Switch` can select a different branch during a cook. For placement constrained to navigation, the node described as NavMesh Sampler in the release notes appears as `Navigation Mesh Sampler` in the 5.9.0 native node list. Discover nodes on the target install, then test the chosen branch with target data and the required navigation available. [Epic's UE 5.9 release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)

## Inspect a specific generation

- Pass an execution source, such as a PCG component, to `ExecuteGraphInstance`. If it is already generating, `WaitForGraphInstance` observes the active work. Await the result while the editor ticks. Inspect the per-node messages even when the outer async call succeeds.
- For partitioned graphs, query `GetExecutionSources` scoped to the component. Choose the registered cell by grid and coordinates. Allow its generation source to enter range when testing runtime generation.
- `GetNodeDataView` can enable inspection, schedule generation and trigger a GPU readback. Use it when regeneration is appropriate. Narrow the query to the actual output pin, attribute and an index interval such as `[0, 8)`. Interpret the status: `pending` needs time for ticks or readback, `selection_required` offers execution stacks to choose from and `unavailable` means there was no capture. A captured empty collection is returned as `[]`. Allow a bounded wait, then inspect the source, scheduler and node diagnostics if the result stays pending.
- A small test graph can connect Create Points → Density Filter → graph output. Give the two source points densities 0.2 and 0.8. Filter the interval [0.4, 1] with normalization off. On the filter output, inspect `$Density` and expect one point near 0.8. Repeat with the same input and seed. Check seams and cleanup when moving the generation source between cells. For shared gameplay objects, verify the designated server authority creates the same persistent outcome across a reconnect.

## Profile the intended workload

Record the generation mode, seed, cell sizes, input count, surviving points/instances, traversal speed, generation latency and peak frame cost. Time representative cold and warm runs. Filter points before expensive queries or spawning. Check repeated work across cells, CPU/GPU transfers and spikes from component or actor creation. Collect diagnostic readbacks separately from timing captures. Validate runtime settings in a game world since editor-world frame budgets differ.

Source is under `Engine/Plugins/Experimental/Toolsets/PCGToolset/Source/PCGToolset/`. `Public/PCGToolset.h` specifies generation and inspection results. `Private/PCGToolsetModule.cpp` registers both toolsets and `Private/PCGToolsetSkills.cpp` resolves bundled skills and configured graph examples.
