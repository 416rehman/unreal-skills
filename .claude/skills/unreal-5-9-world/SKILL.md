---
name: unreal-5-9-world
description: Inspect World Partition actor descriptors, Data Layer membership and navigation queries in UE 5.9. Use for missing streamed actors, layer-state problems, editor versus PIE discrepancies and agent-specific path failures.
---

# World Partition, Data Layers and navigation

Identify the map, world type and net mode first. `NavMeshToolset.NavMeshToolset.ListWorlds` with `{}` returns world references, player counts, navigation-system presence and nav-data counts. Use the reference for the world you intend to query. In multiplayer PIE several worlds share one process.

## An actor is missing

1. Decide whether you need the saved actor descriptor, a loaded editor actor or a runtime instance. A loaded-actor enumeration skips unloaded cells. For a partitioned map, inspect a bounded region with the reflected `unreal.WorldPartitionBlueprintLibrary.get_intersecting_actor_descs`. Read the signature on the installed build. Record GUID, class, bounds and package before changing loading or pinning.
2. Discover `Engine.WorldPartitionBlueprintLibrary`. In the audited build its direct MCP operations are `PinActors` and `UnpinActors`. Bounds and descriptor reads are available through editor Python. Pin only the GUIDs actually needed for an edit. Unpinning changes a shared editor pin, including one established in the Outliner. These operations require the editor world outside PIE.
3. Resolve Data Layer **instances in the current world** for actor membership. A Data Layer asset can be used in multiple worlds. Obtain `unreal.DataLayerEditorSubsystem` with `get_editor_subsystem` if available. For a membership change, check the current membership, use `is_actor_valid_for_data_layer_instances` and `add_actor_to_data_layer`, then re-query the layer. Save the changed external actor or world packages. Inspect editor visibility, initial runtime state and effective runtime state separately.
4. Verify a streaming problem by moving the actual streaming source across a cell boundary, leaving and reentering the area, and observing load/activation and actor presence. Record layer state, location and time. In a network game verify server gameplay state and the relevant remote client's visibility independently.

This read-only editor Python returns the world and any available Data Layer instances. A missing subsystem or a non-partitioned map is useful evidence when diagnosing the target.

```python
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
layers = unreal.get_editor_subsystem(unreal.DataLayerEditorSubsystem)
{
    "world": world.get_path_name() if world else None,
    "layers": [item.get_path_name() for item in layers.get_all_data_layers()] if layers else None,
}
```

## A navigation query fails

- Select the world and agent with `ListWorlds`, `ListSupportedAgents` and `ListNavData`. If there is no matching nav data, check `ListNavBoundsVolumes`, `ListNavInvokers` and `GetNavMeshBuildStatus` before testing a route.
- Project the start and end onto that agent's nav mesh. Inspect projection distance and height. Then describe `FindPath` for the complete schema. This build requires fields for the area-cost overrides, excluded classes, partial-path policy and world/agent selector, among others. For a reachability requirement, check both the result and whether the path reaches its destination.
- For a gap, use `GetTileInfo`, `ListNavLinks` or a bounded `QueryNavOctree` near the first failing location. Record the filter, agent dimensions and loaded cells so the same path can be tested after an edit. The NavMesh toolset provides queries. Make the underlying bounds, collision, link or modifier change through its owning editor and rerun the same query after the build completes.

**Source in the installation.** See `Engine/Source/Runtime/Engine/Public/WorldPartition/WorldPartitionBlueprintLibrary.h`, `Engine/Source/Editor/DataLayerEditor/Public/DataLayer/DataLayerEditorSubsystem.h` and `Engine/Plugins/Experimental/Toolsets/NavMeshToolset/Source/NavMeshToolset/Private/NavMeshToolset.h`.
