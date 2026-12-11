# Local input, HUD and UI routing

First establish where the input goes. An Enhanced Input action, a physical key mapping and a focused Slate widget exercise different code paths. Select the intended local player, particularly for split screen and multiplayer PIE.

| Task | Action and evidence |
| --- | --- |
| Test a gameplay handler | Find `InputToolset.ApplyInput` in an active PIE or standalone game. Each request entry contains one action or key and a nonzero value. Use the axis components matching the action type. The async result reports which world received it and the per-entry handled tick count. Also read the gameplay outcome. |
| Test a physical gameplay mapping | Supply the key instead of the action so the player's mapping participates. An action injection skips the physical binding. In either case the tool injects into player input, bypassing viewport-routed UI handlers. |
| Test a menu, editable field or CommonUI binding | Inspect the live widget tree using `SlateInspectorToolset.Snapshot`, then drive the referenced widget or focused key path using the advertised Slate tools. Verify a change in focus, selection, active widget or typed value. Canvas-painted HUD elements generally have no widget reference. Exercise their actual controller or hit-box path. |
| Trace unexpected focus or input mode | If present, use `CommonUIToolset.GetActivatableTree`, `GetInputRoutingState`, `GetActionBindings` and `GetFocusState` for the same local player before and after opening the menu. |
| Debug a stale bound label | In the optional `MVVMToolset`, inspect `ListWidgetViewModels` and `ListWidgetViewBindings` on the widget blueprint. Check the runtime context, binding mode and change notification. Re-run with the source property changed. |

For a gameplay input probe on a single local player, the source accepts this request shape. Validate the current advertised schema and pass a specific world from `SceneCaptureToolset.ListWorlds` when multiple players' worlds are present.

```json
{"request":{"entries":[{"key":{"keyName":"SpaceBar"},"value":{"x":1,"y":0,"z":0}}],"durationSeconds":0.2}}
```

Wait for release before reusing the same key. A PIE client in another process requires its own accessible session. For touch, cover press, move and release near the playfield edges in device coordinates. Inspect the actual viewport with HUD, safe zone, DPI scale, orientation and text size. For gamepad navigation, traverse a complete path into and back out of a menu and check where focus returns.

In 5.9, CommonUI activatable widgets can control Enhanced Input modes. Inspect the project's configured mapping and active stack before adding a second mode switch in the controller. [UE 5.9 release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)

Installed source under `Engine/Plugins/Experimental/Toolsets/`: `InputToolset/Source/InputToolset/Private/InputToolset.h`, `SlateInspectorToolset/Source/SlateInspectorToolset/Public/SlateInspectorToolset.h`, `CommonUIToolset/Source/CommonUIToolset/Private/CommonUIToolset.h` and `MVVMToolset/Source/MVVMToolset/Private/MVVMToolset/MVVMToolset.h`.
