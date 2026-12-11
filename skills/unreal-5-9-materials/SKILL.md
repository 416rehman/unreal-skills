---
name: unreal-5-9-materials
description: Create and debug Unreal Engine 5.9 materials, material functions, and material instances. Use for shader graph wiring, overrides, compile errors, and target-platform shader cost.
---

# Materials and instances

Check that the editor exposes `EditorToolset.MaterialToolset` and `EditorToolset.MaterialInstanceToolset`. Both come from the experimental `EditorToolset` plugin. Use `describe_tools` for the specific operations in tool-search mode. For an editor without these toolsets, inspect the reflected `unreal.MaterialEditingLibrary` for equivalent graph and instance functions.

## Choose the asset to change

Trace the material slot on the actual mesh or renderer, including component overrides and the instance's parent chain. Check the material domain, blend mode, shading model, target feature level and any existing project material functions. A scalar, color or texture variation often needs only an instance override. Change a shared parent or function when the requested behavior should reach its dependents.

This read-only `call_tool` example lists a stock parent's exposed parameters. On the audited installation the result includes a scalar named `Roughness` and a vector named `Color`.

```json
{
  "toolset_name": "EditorToolset.MaterialInstanceToolset",
  "tool_name": "ListParameters",
  "arguments": {"material": {"refPath": "/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"}}
}
```

On a project material, check the actual parameter list. If it lacks a `Roughness` scalar, inspect the parent's Roughness output and follow its source. A packed texture channel or a constant may supply the effective value. Use an existing controlling parameter, select a suitable parent, or expose a parameter in the intended parent while preserving its current appearance. For a change on one component at runtime, create and assign a dynamic material instance (MID) for that slot and set the exposed parameter on the MID.

For a persistent roughness variant of the stock parent, pass a project destination `folderPath`, a new `assetName` and this `parent` reference to `MaterialInstanceToolset.Create`. Use the returned instance object for `SetScalarParameter(instance, name, value)`. Check `GetScalarParameter`, assign the instance to the intended slot and save the affected packages. On a retry, inspect the existing asset and its parent before creating another. Turning off an override via `SetParameterOverride` discards the stored value for scalar, vector and texture parameters. Capture the old value if it needs to be restored later.

For example, if the newly created instance is `/Game/Art/MI_Painted.MI_Painted`, these are the arguments to `SetScalarParameter`. Substitute the returned instance path. Omit `value` when reading the scalar back with `GetScalarParameter`.

```json
{"instance": {"refPath": "/Game/Art/MI_Painted.MI_Painted"}, "name": "Roughness", "value": 0.65}
```

## Build or repair a graph

1. Read `GetExpressions`, `GetExpressionInputs` and `GetPropertyInput` on the intended graph. For a function change, `GetReferencingMaterials` identifies candidate parent materials to validate.
2. Use `ListExpressionClasses(materialOrFunction, search)` to find a class supported in this graph. Pass its class reference to `AddExpression`. Inspect the returned expression's reflected properties before changing defaults, parameter names or groups. Expression defaults and graph links are separate.
3. Read `GetExpressionInputNames` and `GetExpressionOutputNames` on the two endpoints. Connect nodes with `ConnectExpressions(fromExpression, fromOutputName, toExpression, toInputName)`. For a material root use `ConnectToOutput(expression, outputName, materialProperty)` with the schema's enum. Check the previous occupant of a pin before replacing its link. For a function, wire a function output expression.
4. Call `Recompile` once after a coherent graph edit. The material path reports compile errors against expressions. The function path updates the function, so also compile and inspect a representative referencing material. Re-read the affected links, save and inspect the assigned asset from the gameplay camera.

## Check appearance and cost together

- Check texture import settings against the data in each channel. Base color generally uses sRGB. Packed masks and normal data need the appropriate linear sampling and compression. Verify the result with the intended mesh UVs, tangent basis, lighting and LOD.
- Static switches specialize the shader and can multiply permutations across used combinations. Use scalar or vector parameters for continuous variation. Compare the relevant target platform and shader quality tier in Platform Stats.
- `GetStatistics` reports instruction and texture sample counts, samplers and interpolators for the queried material. Measure overdraw, section/slot draw calls, GPU time and texture residency separately in a representative view. Validate mobile or other target shaders in the corresponding preview or cooked build.
- For custom expressions in 5.9, the `Preamble` property holds helper declarations inserted after includes. Inspect the class on the installed build and recompile on every intended shader target when code depends on shader language or feature level. [Epic's UE 5.9 release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)

Implementation and tests are under `Engine/Plugins/Experimental/Toolsets/EditorToolset/Source/EditorToolset/Private/`. See `EditorToolsetModule.cpp`, `MaterialToolset.cpp`, `MaterialInstanceToolset.cpp`, and the corresponding files in `Tests/`.
