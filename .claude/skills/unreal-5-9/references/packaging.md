# Package and check a playable build

Use the project's existing Launch Profile or CI command when available. Record the project path, engine build, platform, configuration, entry map and intended output folder. Read the log from a successful editor package to recover the actual AutomationTool flags.

## Build, cook, stage and archive

Locate `Engine/Build/BatchFiles/RunUAT.bat` on Windows or `RunUAT.sh` on Linux/macOS. The following blocks are argument lists for that launcher. Substitute absolute paths and a supported target platform. `Turnkey` can verify the SDK before starting a cook.

```text
Turnkey -command=VerifySdk -platform=Win64
```

Example desktop client build with a project's Pak and IoStore configuration:

```text
BuildCookRun -project="/path/to/Game.uproject" -platform=Win64 -clientconfig=Development -build -cook -stage -pak -iostore -package -archive -archivedirectory="/path/to/new-output" -unattended
```

Choose the flags for the project's container format and actual target. A server build has a different target and test scenario. Keep the archive outside the source and use an empty destination for each distinct build. Stop at the **first failing stage**. Compiler errors belong to build, missing packages or shaders to cook, and missing staged files or platform signing to their corresponding stages. Compare the first specific error and the complete command with the project's working profile. [Epic’s packaging guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/packaging-your-project)

## Exercise the archive

- Check Game Default Map, target-specific settings, startup packages and the paths reached by soft references. Verify assets that appeared in PIE actually cooked for the target. Check plugin and module target eligibility, including whether editor automation is intended for this build.
- Launch the archived game from its delivered directory or unpacked archive. Test startup, the first map transition, input and one asset or feature introduced by the change. On a server/client target, connect a remote client and verify the same authoritative action from both ends.
- Record build and cook status separately from whether the archived game launched and played. Keep the archive path, platform, config, size, log and failed asset path if any. For a distributed archive, record its hash so the recipient can confirm the exact file. Compare frame time and memory on target hardware at a matched map, scalability and resolution.

[WebAssembly](web.md) and [iOS](ios.md) have additional target requirements. Installed source under `Engine/`: `Source/Programs/AutomationTool/Scripts/BuildCookRun.Automation.cs`, `Source/Programs/AutomationTool/Turnkey/Commands/VerifySdk.cs`, `Source/Developer/DeveloperToolSettings/Classes/Settings/ProjectPackagingSettings.h` and `Source/Runtime/EngineSettings/Classes/GameMapsSettings.h`.
