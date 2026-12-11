# Animation graphs, clips and attachments

Start with the character's mesh, skeleton, animation class and movement model. A change to an animation blueprint, montage, retargeter or native animation instance should follow the system that already drives the character.

## Edit an animation blueprint

1. Discover `AnimBlueprintDslToolset` in the active editor. Call `Docs` for the installed dialect and `Read` for the asset. Supply an AnimGraph or state machine scope when the change is local. Keep the returned scope, text and revision together.
2. Call `Schema` for unfamiliar nodes. Use `Edit` with the exact old text and the revision for that scope. If the revision has expired or a replacement matches multiple nodes, read again and narrow the edit. `Write` upserts whole entries. Omitting an entry preserves it.
3. Check diagnostics, compile the blueprint, save the intended package and read back the graph. Preview transitions on the actual character. Check the entry pose, first blended frames, interrupted transitions and exit pose. In a networked game, also observe a remote client.

## Diagnose a foot slide or attachment jump

Sample the same bone on both sides of the transition. This editor Python function takes loaded sequence and mesh objects, a bone name and time in seconds. It raises for a missing bone so an identity transform cannot pass as a measurement.

```python
import unreal

def component_pose(sequence, mesh, bone, seconds):
    options = unreal.AnimPoseEvaluationOptions()
    options.set_editor_property("optional_skeletal_mesh", mesh)
    poses = unreal.AnimPoseExtensions
    pose = poses.get_anim_pose_at_time(sequence, seconds, options)
    if not poses.is_valid(pose) or bone not in {str(name) for name in poses.get_bone_names(pose)}:
        raise ValueError(f"No evaluated pose for {bone} at {seconds}s")
    return poses.get_bone_pose(pose, bone, unreal.AnimPoseSpaces.WORLD)
```

`WORLD` here is the evaluated pose in **component space**. For contact against level geometry, read the posed component's socket transform in world space at the same instant, or compose the sampled pose with the mesh component transform. Compare planted foot travel against character movement and check the sequence's root motion policy. For an attached prop, test the contact frame plus adjacent frames on each supported mesh. A stationary reference pose misses offsets introduced by retargeting and blends.

For upper-body actions over locomotion, inspect the active slot, blend branch or mask, and whether the pelvis and root should contribute. Use a clip notify or sync marker where the established animation system supports it. For large groups, compare animation evaluation time and evaluated bones at each LOD during the same behavior.

Epic labels the new Unreal Animation Framework experimental. Identify an existing UAF asset explicitly before choosing its runtime or editor tools. [UE 5.9 release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)

Installed source under `Engine/`: `Plugins/Experimental/Toolsets/AnimBlueprintToolset/Source/AnimBlueprintToolset/Public/AnimBlueprintDslToolset.h` and `Source/Editor/AnimationBlueprintLibrary/Public/AnimPose.h`.
