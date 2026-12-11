# Exercise gameplay and verify a build

Use an existing automation test or functional test when it exercises the behavior. For a move, interact or menu action, drive the actual input path and assert the resulting world or UI state. A successful tool call alone gives no evidence that a player could complete the action.

## Run focused tests

With the optional `AutomationTestToolset` enabled and its provider registered, await `DiscoverTests`, then `ListTests` with a narrow name or tag filter. Compare its total and returned counts when the limit is reached. Pass discovered full names to `RunTests` and await the result. `GetTestStatus` and `GetTestResults` expose the controller and per-test outcomes. Check failures, skipped work, warnings and the number of tests executed. If the plugin is loaded but its provider is missing, inspect `AutomationTestToolset.Enable`.

For a separate process, use the editor executable for the selected engine build. The following are **arguments** to that executable. Replace the paths and test name before running.

```text
"/path/to/Game.uproject" -unattended -ExecCmds="Automation RunTests Project.ExactTest;Quit" -ReportExportPath="/path/to/test-results"
```

Use a new report directory. Read `index.json`, verify that the expected test ran and inspect the log and exit status. Use a rendering-capable session for viewport, shader or UI rendering tests. Compile the game's editor or game target matching the test. An isolated translation-unit compile cannot validate linking, module loading or a staged executable.

## Reproduce an intermittent gameplay failure

- Drive a bounded scenario through normal player input or the authority-owned gameplay entry point. For in-process PIE, the [input guide](hud-and-input.md) covers gameplay input versus UI focus. For multiplayer, record which world, local player and network role observed each assertion.
- Capture the initial map, settings, seed when applicable, action sequence, simulation times and the first divergent state. For repeated rounds, give each run a distinct identity. Compare state at the same simulation tick or event. Physics, async streaming and networking can introduce variation even with the same seed.
- Keep test progress in a separate save slot, test profile or temporary project. Use development-only test fixtures for invulnerability, grants and time controls if the project provides them. For a soak, save the failing seed and action trace, then replay the shortest failure before widening the batch again.
- Verify user-visible results in a rendered run. A log confirming a jump request cannot show a clipped camera, a stalled pose or a client correction.

Installed source under `Engine/`: `Plugins/Experimental/Toolsets/AutomationTestToolset/Source/AutomationTestToolset/Public/AutomationTestToolset.h`, `Source/Developer/AutomationController/Private/AutomationCommandline.cpp` and `Source/Developer/AutomationController/Private/AutomationControllerManager.cpp`.
