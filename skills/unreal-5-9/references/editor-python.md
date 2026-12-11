# Editor Python through Unreal MCP

Prefer a registered domain tool when it provides the edit and a useful result. Use Python for a reflected API the toolset omits, for dependent calls in one editor context, or to return a smaller result. Query the connected editor's Python toolset first. Its registered name in the audited build is `editor_toolset.toolsets.python_scripting.PythonScriptingTools`.

## Inspect before scripting

Call `read_me` once per conversation for this interpreter's calling conventions and coordinate settings. Its `search_symbols` tool finds registered tools and reflected Python methods or properties. Pass an exact returned name to `get_symbol` for a signature, input shapes and return fields. An unavailable symbol can indicate a missing editor module, a disabled plugin or a different build. Check those before substituting an unrelated API.

Run the read-only probe from the core skill directory.

```text
python scripts/uemcp.py describe editor_toolset.toolsets.python_scripting.PythonScriptingTools
python scripts/uemcp.py call editor_toolset.toolsets.python_scripting.PythonScriptingTools.read_me
python scripts/uemcp.py schema editor_toolset.toolsets.python_scripting.PythonScriptingTools.execute_python
python scripts/uemcp.py py scripts/ue_script_template.py
```

The [editor probe](../scripts/ue_script_template.py) reports the editor world, game world and dirty package names. Use the [connection guide](setup-and-lifecycle.md) for nondefault ports and the `--project` argument.

## Write a script that returns evidence

`execute_python` accepts `{"script":{"content":"<Python source>"}}`. Each call gets a fresh namespace with `unreal`, `asyncio` and `call_tool`. A final expression is returned to the caller. Dictionaries and lists serialize as JSON, strings pass through, and `None` produces an empty result. `print()` writes to the editor Output Log. Let exceptions propagate so the caller can distinguish a failed edit from a successful result.

This example calls the asset tool using its registered signature.

```python
folders = await call_tool(
    "EditorToolset.AssetToolset.ListFolders", rootPath="/Game/", bRecursive=False
)
{"folders": folders, "count": len(folders)}
```

Inside Python, `await call_tool(...)` returns the underlying JSON-shaped value and raises on failure. In the outer MCP response, inspect `isError`, `content` and any `structuredContent`; a text block may wrap a single value in `returnValue`. Non-text payloads can arrive as separate media blocks.

Keep imports at module scope and use explicit names. The installed tool rejects nested or star imports and several blocking calls, including `time.sleep`. For asynchronous compilation, loading or simulation, wait for a supported completion callback or poll the actual condition with a monotonic deadline and `await asyncio.sleep(...)`. A single yield allows an editor tick; inspect completion independently. Keep UObject access on the editor thread. Resolve world and object references again after level travel, regeneration or PIE teardown.

The installed implementation wraps a synchronous script in one editor undo transaction. Top-level async code runs without that outer transaction. For a multi-step edit, gather dependencies before mutating, split work at recoverable boundaries, check operation returns, and save only the intended packages. A script that fails after its first edit can leave a dirty package. Compare persistent asset paths, properties, pins or compiler messages on readback. For a cooked or runtime outcome, verify it on the relevant target.

When working with levels, distinguish the authoring world from the PIE world. Use the appropriate subsystem, inspect the current map and dirty packages before level changes, and follow the requested save or discard decision. For reversible probes restore temporary settings in a `finally` block. Editor Python runs inside the editor process; its availability in that session establishes no runtime dependency for a packaged game.

The tool implementation and its script checks live at `Engine/Plugins/Experimental/Toolsets/EditorToolset/Content/Python/editor_toolset/toolsets/python_scripting.py`.
