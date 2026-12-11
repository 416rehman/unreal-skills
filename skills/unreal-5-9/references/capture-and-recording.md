# Capture a viewport or render a sequence

Match the image source to the question. These are reflected provider and function names. Inspect the live tool schema for argument names and object references.

| Evidence needed | Source |
| --- | --- |
| Player camera with HUD or menus | `SceneCaptureToolset.ListWorlds`, then `CaptureGameViewport` with the intended PIE or game world. Inspect warnings. A failed Slate readback can fall back to a scene-only image. |
| Level or asset editor viewport | `ListEditorViewports`, then `CaptureEditorViewport` with the returned viewport ID. During possessed PIE this still captures the editor view. |
| Depth, normals or other diagnostic buffer | `ListModes`, `DescribeMode` and `Capture`. Select the world and camera. Inspect availability, warnings and reported dimensions. |
| Timed evidence of an interactive event | `RecordViewport` for a finite duration, or `StartViewportRecording` and `StopViewportRecording` using the returned recording ID. Await finalization. |
| Frame-indexed cinematic output | Movie Render Queue (MRQ) with a sequence, camera cut track, explicit output settings and frame range. |

**Still comparison.** Keep the actual viewport aspect ratio, camera, exposure, quality level, renderer and simulation state consistent. Record the returned width and height. Render at the target aspect ratio for a HUD or safe-area comparison. Cropping a screenshot changes the composition. A game viewport screenshot is an 8-bit display image and can clip HDR highlights. For a brief action, use recording and inspect frames around the event.

**Viewport recording.** The installed `r.MediaToolsetVideo.Backend` setting defaults to `auto`, which selects Media Foundation where built in and FFmpeg elsewhere. For an FFmpeg failure, inspect the reported executable and available H.264 encoder. Check the finalized result's file path, frame count, achieved frame rate and warnings, then open the file. Only one viewport recording runs at a time. Real-time capture can drop frames. Use MRQ for exact sequence timing.

**MRQ.** MovieRenderPipelineToolset ships editor-Python guidance. Inspect the editor's active queue and its jobs before editing. `unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem).get_queue()` returns a **transient working queue**. Its origin identifies the persistent queue asset, if any. Choose an isolated job or queue for one-off renders. Set the map, sequence, enabled shots, output resolution and output folder. Check the graph or preset that supplies the rest. Verify the first and last expected frames, frame count, camera cuts and warmup at the first shot. Judge throughput on a separate run if the recording itself affects frame time.

Installed source under `Engine/`: `Plugins/Experimental/Toolsets/SceneCaptureToolset/Source/SceneCaptureToolset/Internal/SceneCaptureToolset.h`, `Plugins/Experimental/Toolsets/MediaToolset/Source/MediaToolsetVideo/Private/VideoBackendSelection.cpp` and `Plugins/Experimental/Toolsets/MovieRenderPipelineToolset/Content/Python/movie_render_pipeline_toolset/skills/movie_render_queue.py`.
