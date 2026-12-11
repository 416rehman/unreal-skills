---
name: unreal-5-9
description: Connect an agent to Unreal Engine 5.9's editor MCP, discover installed tools, run editor Python, and verify editor, PIE, import, capture and packaging tasks. Use for setup, cross-domain operations and troubleshooting.
---

# Unreal Engine 5.9 editor workflows

Identify the project and build first. The MCP initialization result includes the project file, engine changelist and process ID. Compare them with the intended target, particularly when multiple editors are running. On disk the build is recorded in `Engine/Build/Build.version`.

## Find the operation

1. Inspect `tools/list`. In tool-search mode, use `list_toolsets`, then `describe_toolsets` for the relevant families and `describe_tools` for the full names you intend to call. In native mode use the names and schemas advertised directly. Plugin descriptors show what an installation can load. Live discovery shows what this process exposes.
2. For Epic's built-in instructions, describe `ToolsetRegistry.AgentSkillToolset.ListSkills` and `GetSkills`. List once and request the specific returned path in `skillPaths`. The engine ships guidance for Niagara modules, material authoring, PCG debugging, Sequencer, MetaSounds and other domains. These are separate from the skills installed in your agent.
3. Use the relevant editor tool or reflected Python API. Check required fields, reference shapes, coordinate spaces and units on the specific operation. A nullable argument may still be a required JSON key. For Python, read the tool's current instructions, return a small result and await asynchronous work. See [editor Python](references/editor-python.md).

## Make the change observable

- Confirm the package, object class, world and intended persistent state. A PIE actor is a duplicate of an editor-world actor. Apply runtime changes in the game world and authoring changes in the editor world.
- Before creating or retrying, read the target. After an import, disconnect or timeout, look for the expected package and compare its contents before repeating a write. Use stable object paths and asset references for ownership. Actor labels can be duplicated or changed.
- Compile the changed graph or asset where applicable, read diagnostics, and save the affected packages. Read the result back. If serialization, cooking or runtime behavior is part of the request, also verify that boundary. A graph can compile while using the wrong material slot, input mapping or world.
- Use the session lifecycle that the task calls for. Start or stop PIE, restart the editor, or use another process when appropriate. Before a restart, account for dirty packages and the requested save/discard choice. Reconnect and confirm the project and build afterward.

## Open the guide for the task

| Task | Guide |
| --- | --- |
| Start or reach an MCP server, choose a client or diagnose a failed connection | [Setup and lifecycle](references/setup-and-lifecycle.md) |
| Choose a tool family, including engine-supplied skills | [Toolset map](references/toolset-map.md) |
| Script editor operations and read back asynchronous work | [Editor Python](references/editor-python.md) |
| Stage gameplay checks and make assertions | [Gameplay automation](references/drivable-game.md) |
| Import meshes, assign assets and validate scale or sockets | [Asset import](references/import-and-materials.md) |
| Validate clips, rig compatibility and animation transitions | [Animation](references/animation.md) |
| Trace input through the HUD and widgets | [HUD and input](references/hud-and-input.md) |
| Import and diagnose audio or MetaSounds | [Sound](references/sound.md) |
| Capture frames or footage with the intended camera and UI | [Capture and recording](references/capture-and-recording.md) |
| Cook, stage, package and smoke-test the requested target | [Packaging](references/packaging.md), [iOS](references/ios.md), [Web](references/web.md) |

For focused work, this bundle also provides `unreal-5-9-niagara`, `unreal-5-9-materials`, `unreal-5-9-pcg`, `unreal-5-9-blueprints`, `unreal-5-9-world` and `unreal-5-9-profiling`. Select the one matching the requested asset or outcome.
