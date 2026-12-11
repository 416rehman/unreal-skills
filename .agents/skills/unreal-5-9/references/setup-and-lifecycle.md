# Connect to the intended editor

Find the engine installation associated with the target `.uproject`. Launcher versions and source builds can share a version number. The installed changelist is in `Engine/Build/Build.version`. Use the project's normal editor launcher or an already-running instance. Use the current editor log or Output Log for diagnostics.

## Endpoint

1. In the Plugins browser, check **Unreal MCP** (`ModelContextProtocol`) and the plugins providing the tools you need. The server depends on `ToolsetRegistry`. The Python execution tool comes from `EditorToolset` and needs editor Python available. `AllToolsets` is an optional aggregate for broad discovery. Read its descriptor before changing a project's dependencies.
2. In the Output Log, run `ModelContextProtocol.StartServer` or `ModelContextProtocol.StartServer 8123` on an available port. The default address is `http://127.0.0.1:8000/mcp`. The current path and port come from the editor's Model Context Protocol settings. An editor launched for this job can instead receive `-ModelContextProtocolStartServer -ModelContextProtocolPort=8123`. Multiple editors need distinct listening ports.
3. Point the MCP client at the editor's Streamable HTTP URL. The editor command `ModelContextProtocol.GenerateClientConfig Codex` generates a client configuration for the project. Other supported selectors include `ClaudeCode`, `Cursor`, `Gemini` and `VSCode`. Use generation when the task includes configuring that client.
4. Check the initialization result at `_meta["com.epicgames.unrealengine/instance"]`. Compare its `projectFile`, `engineVersion` and `processId` with your target before editing. A successful connection to an occupied port can return a different project.

If the port refuses a connection, check the editor log for `LogModelContextProtocol` and `LogHttpListener`, confirm the configured URL, then start the server on the correct instance. If a modal dialog, startup registration or slow task blocks work, resolve it or wait with a deadline and repeat discovery. After a timeout on a write, inspect the target asset or package before retrying. A client timeout does not roll back an edit.

## Discover a tool

Start with `tools/list` in the connected client. In the default tool-search mode, follow these calls.

| Operation | Arguments |
| --- | --- |
| `list_toolsets` | `{}` |
| `describe_toolsets` | `{"toolset_names":["EditorToolset.AssetToolset"],"include_schemas":false}` |
| `describe_tools` | `{"tool_names":["EditorToolset.AssetToolset.ListFolders"]}` |
| `call_tool` | `{"toolset_name":"EditorToolset.AssetToolset","tool_name":"ListFolders","arguments":{"rootPath":"/Game/","bRecursive":false}}` |

Copy exact parameter names, value shapes and capitalization from the returned schema. Inspect the `errors` map for rejected names, including on a partially successful description. With tool search disabled, the server advertises tools individually. Page through `tools/list` using `nextCursor` and pass the exact advertised name and arguments to `tools/call`.

## Shell client

From this skill's directory, use Python 3.9 or newer on the host. The executable name can be `python`, `python3` or the interpreter's full path.

```text
python scripts/uemcp.py --url http://127.0.0.1:8123/mcp info
python scripts/uemcp.py tools
python scripts/uemcp.py toolsets
python scripts/uemcp.py describe EditorToolset.AssetToolset
python scripts/uemcp.py schema EditorToolset.AssetToolset.ListFolders
python scripts/uemcp.py --project "path/to/Project.uproject" call EditorToolset.AssetToolset.ListFolders --args-file args.json
```

The example JSON for `args.json` is `{"rootPath":"/Game/","bRecursive":false}`. Set `UE_MCP_URL` for several commands on a nondefault port, or supply `--url` before each subcommand. `--project` checks the local project path in the same handshake used for the operation. For direct registration, `tools --schemas` prints one definition per line and `native <advertised-name> --args-file args.json` calls it.

Use `--media-dir <directory>` after the subcommand to save image and audio results. Text output is complete by default. `--max N` limits displayed characters per text block. `raw` prints an unprocessed method result and is intended for protocol inspection. Errors from the transport or tool produce a nonzero exit code.

The helper initializes an MCP connection for each invocation, uses the negotiated protocol version, sends `notifications/initialized`, and releases that connection afterward. Its default initialization version is `2025-11-25`. `--timeout` or `UE_MCP_TIMEOUT` sets the socket timeout in seconds. Returning from the helper leaves editor and PIE lifecycle decisions to the workflow. When the task calls for restarting the editor or ending a play session, identify the exact instance, inspect dirty packages and use its normal shutdown and save path.

Source locations for this behavior are relative to the engine root under `Engine/Plugins/Experimental/ModelContextProtocol/Source/ModelContextProtocol`: `Public/ModelContextProtocolSettings.h`, `Private/ModelContextProtocolSettings.cpp`, `Private/ModelContextProtocolServer.cpp`, `Private/ModelContextProtocolVersion.cpp` and `Private/ModelContextProtocolToolSearch.cpp`. Client configuration generation lives in the sibling `ModelContextProtocolEngine` module.
