---
name: unreal-5-9-niagara
description: Author, inspect, and profile Niagara VFX in Unreal Engine 5.9. Use for system templates, emitter stacks, user parameters, renderer bindings, compile diagnostics, and effect scalability.
---

# Niagara effects

Check the connected editor's engine version and project. In tool-search mode, use `list_toolsets` and `describe_tools` for the fully qualified functions below. The experimental `NiagaraToolsets` plugin registers `NiagaraToolset_System`, `_Assets`, `_Info`, `_Component`, and `_Blueprint` under the `NiagaraToolsets.` prefix. If a tool is missing, inspect the enabled plugins and available editor APIs. Lightweight emitter and Data Channel authoring fall outside this toolset's documented coverage.

## Start from the effect on screen

Resolve the level component and its system asset. Check whether a value belongs to the system default, a Blueprint binding, or a component override before editing. For a new effect, look for a project template with the right duration, renderer, coordinate space, effect type and target hardware. `CreateNiagaraSystem` takes a short asset name, destination folder and template system reference. Edit the project copy when using plugin content as a template.

These are arguments to `call_tool` in tool-search mode. This read-only example uses a system shipped with Niagara Toolsets.

```json
{
  "toolset_name": "NiagaraToolsets.NiagaraToolset_System",
  "tool_name": "GetSystemSummary",
  "arguments": {"system": {"refPath": "/NiagaraToolsets/Templates/NS_Fire.NS_Fire"}}
}
```

The summary reports named emitters, enabled state, simulation targets, renderer classes and user variables. To inspect the smoke stack, pass the same system reference and the returned emitter name.

```json
{
  "toolset_name": "NiagaraToolsets.NiagaraToolset_System",
  "tool_name": "GetEmitterTopology",
  "arguments": {
    "emitterRef": {
      "system": {"refPath": "/NiagaraToolsets/Templates/NS_Fire.NS_Fire"},
      "emitterName": "Smoke"
    }
  }
}
```

## Edit the parameter that drives the result

1. Identify the execution stage and module instance in the returned topology. Put one-time initialization in Spawn. Put changes that depend on age, forces or movement in Update. Attachment controls where an effect starts. Emitter space determines how existing particles respond when the owner moves.
2. For an existing input, build the stack reference using the returned system, emitter, script and module names, plus the `inputNameStack` shown by the schema. Inspect `GetStackInputSchema` and `GetStackInputData`. Follow `GetDynamicInputChain` when a dynamic input drives the value. With a linked user parameter, check component overrides before changing the asset default.
3. Use `SetStackInputData` with the input's actual type and value mode. Niagara's converter represents typed values with a struct reference and a matching payload. Preserve unaffected bindings and read back the edited input. For instance-specific changes, `NiagaraToolset_Component.GetUserVariables` and `SetVariable` operate on a component. Rediscover stack references after changing topology.
4. To add a module, inspect `NiagaraToolset_Assets.FindNiagaraScripts` with the target stack usage and `GetNiagaraScriptDigest` for a candidate. Check simulation-target support and the order in which attributes are written and consumed. The 5.9 module descriptions include configuration details. [Epic's UE 5.9 release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)

For example, the shipped `NS_Fire` exposes no `User.Wind*` parameter. In Smoke's Particle Update stack, `WindForce` reads `System.WindDirection` for wind speed and uses a dynamic Multiply for its scale. For a single component, trace the writer of the linked value and the Multiply inputs. If adding an instance control fits the asset design, multiply the existing scale by a user scalar with default 1 and override it on that component. Alternatively, assign that component a dedicated project copy.

When every user of the project copy should lose Smoke's wind influence, disable its `WindForce` module. Pass the actual copy path and the names returned by topology to `NiagaraToolset_System.SetModuleEnabled`. Re-read the enabled flag. Editing a shared system affects every component using it.

```json
{
  "moduleRef": {
    "system": {"refPath": "/Game/FX/NS_Campfire.NS_Campfire"},
    "emitterName": "Smoke", "scriptName": "ParticleUpdateScript", "moduleName": "WindForce"
  },
  "bEnabled": false
}
```

## Verify the result

- Await `GetSystemCompileState` and `GetStackIssues` for the edited system. Check stale/error flags, per-script diagnostics and stack issue severities. Read the issue and available fix before using `ApplyStackIssueFix`. Save the intended package and verify the system path and effective input again.
- Preview the actual renderer, material usage flag and parameter bindings on the target effect. Move the owner and camera. Check bounds at peak spread, deactivation, culling and reactivation. Validate the requested behavior at the target quality tier.
- Measure concurrent instances, emitter count, peak particles, CPU simulation time, GPU time and translucent overdraw in the intended scene. GPU simulation can reduce CPU particle work while its per-system overhead and rendering cost remain. Choose an effect type and distance/significance limits based on that workload. For replicated gameplay, carry the authoritative event or seed over the network and evaluate the cosmetic particles locally where appropriate.

Inspect installed implementations under `Engine/Plugins/Experimental/Toolsets/NiagaraToolsets/Source/NiagaraToolsets/Private/`, especially `NiagaraToolsetsModule.cpp`, `NiagaraToolset_System.h` and `NiagaraToolsetJsonConverters.cpp`. Stack references and result structs are defined in `Engine/Plugins/FX/Niagara/Source/NiagaraEditor/Public/NiagaraExternalSystemEditorUtilities.h`.
