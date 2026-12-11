#!/usr/bin/env python3
"""Call Unreal Engine 5.9's Streamable HTTP MCP endpoint from the shell."""
from __future__ import annotations

import argparse
import base64
import http.client
import json
import math
import os
import sys
import urllib.error
import urllib.request
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile


DEFAULT_URL = "http://127.0.0.1:8000/mcp"
VERSIONS = ("2025-11-25", "2025-06-18", "2024-11-05")
PYTHON_TOOL = "editor_toolset.toolsets.python_scripting.PythonScriptingTools.execute_python"
MEDIA_EXTENSIONS = {
    "image/png": ".png", "image/jpeg": ".jpg", "audio/wav": ".wav", "audio/ogg": ".ogg",
}


class McpError(Exception):
    pass


def read_reply(response, request_id):
    if response.headers.get_content_type() == "text/event-stream":
        data = []
        for raw in response:
            line = raw.decode("utf-8").rstrip("\r\n")
            if line.startswith("data:"):
                data.append(line[5:].removeprefix(" "))
            elif not line and data:
                message = json.loads("\n".join(data))
                data.clear()
                if message.get("id") == request_id:
                    return message
        raise McpError(f"Event stream ended before reply {request_id}.")
    message = json.load(response)
    if message.get("id") != request_id:
        raise McpError(f"Expected reply {request_id}, received id {message.get('id')!r}.")
    return message


class Client:
    def __init__(self, url, timeout):
        self.url = url
        self.timeout = timeout
        self.headers = {"Accept": "application/json, text/event-stream", "Content-Type": "application/json"}
        self.request_id = 0

    def send(self, method, params=None, *, notification=False):
        body = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            body["params"] = params
        if not notification:
            self.request_id += 1
            body["id"] = self.request_id
        request = urllib.request.Request(self.url, json.dumps(body).encode(), self.headers)
        with urllib.request.urlopen(request, timeout=self.timeout) as response:
            if method == "initialize":
                session_id = response.headers.get("Mcp-Session-Id")
                if session_id:
                    self.headers["Mcp-Session-Id"] = session_id
            if notification:
                return
            reply = read_reply(response, self.request_id)
        if "error" in reply:
            raise McpError(json.dumps(reply["error"]))
        if "result" not in reply:
            raise McpError("Missing JSON-RPC result.")
        return reply["result"]

    @contextmanager
    def session(self, version, project):
        try:
            info = self.send("initialize", {
                "protocolVersion": version, "capabilities": {},
                "clientInfo": {"name": "uemcp.py", "version": "2"},
            })
            selected = info.get("protocolVersion")
            if selected not in VERSIONS:
                raise McpError(f"Unsupported protocol version {selected!r}.")
            self.headers["MCP-Protocol-Version"] = selected
            if project:
                instance = info.get("_meta", {}).get("com.epicgames.unrealengine/instance", {})
                actual = instance.get("projectFile")
                if not actual or Path(actual).resolve() != Path(project).resolve():
                    raise McpError(f"Expected project {project!r}, server reported {actual!r}.")
            self.send("notifications/initialized", notification=True)
            yield info
        finally:
            if "Mcp-Session-Id" in self.headers:
                close = urllib.request.Request(self.url, headers=self.headers, method="DELETE")
                try:
                    with urllib.request.urlopen(close, timeout=min(self.timeout, 5)):
                        pass
                except (OSError, http.client.HTTPException) as error:
                    print(f"Could not release the MCP connection: {error}", file=sys.stderr)

    def call(self, name, arguments):
        return self.send("tools/call", {"name": name, "arguments": arguments})

    def list_tools(self):
        params = {}
        cursors = set()
        while True:
            page = self.send("tools/list", params)
            yield from page["tools"]
            cursor = page.get("nextCursor")
            if not cursor:
                return
            if cursor in cursors:
                raise McpError("Server repeated a tools/list cursor.")
            cursors.add(cursor)
            params = {"cursor": cursor}


def print_text(text, limit):
    if limit > 0 and len(text) > limit:
        print(text[:limit])
        print(f"Truncated {len(text) - limit} characters. Use --max 0 for full output.", file=sys.stderr)
    else:
        print(text)


def show_result(result, args):
    failed = bool(result.get("isError"))
    for block in result.get("content", []):
        kind = block.get("type")
        if kind == "text":
            text = block["text"]
            try:
                wrapped = json.loads(text)
            except ValueError:
                wrapped = None
            if isinstance(wrapped, dict):
                if args.command in {"describe", "schema"} and wrapped.get("errors"):
                    failed = True
                if wrapped.keys() == {"returnValue"} and isinstance(wrapped["returnValue"], str):
                    text = wrapped["returnValue"]
            print_text(text, args.max)
        elif kind in {"image", "audio"}:
            mime = block["mimeType"]
            if args.media_dir is None:
                print(f"[{kind}, {mime}; pass --media-dir DIR to save]")
                continue
            content = base64.b64decode(block["data"], validate=True)
            args.media_dir.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile(dir=args.media_dir, prefix="mcp-", suffix=MEDIA_EXTENSIONS.get(mime, ".bin"),
                                    delete=False) as handle:
                handle.write(content)
            print(f"[{kind} saved: {handle.name}]")
        else:
            print_text(json.dumps(block), args.max)
    if not result.get("content") and "structuredContent" in result:
        print_text(json.dumps(result["structuredContent"], indent=2), args.max)
    return int(failed)


def read_args(args):
    if args.args_file:
        value = json.loads(args.args_file.read_text(encoding="utf-8-sig"))
    else:
        value = json.loads(args.arguments or "{}")
    if not isinstance(value, dict):
        raise McpError("Tool arguments must be a JSON object.")
    return value


def dispatch(client, info, args):
    command = args.command
    if command == "info":
        print_text(json.dumps(info, indent=2), args.max)
        return 0
    if command == "tools":
        for tool in client.list_tools():
            print(json.dumps(tool) if args.schemas else tool["name"])
        return 0
    if command == "raw":
        if args.method == "initialize" or args.method.startswith("notifications/"):
            raise McpError("The helper manages initialization and accepts request methods here.")
        result = client.send(args.method, json.loads(args.params))
        print_text(json.dumps(result, indent=2), args.max)
        return int(bool(isinstance(result, dict) and result.get("isError")))
    if command == "toolsets":
        result = client.call("list_toolsets", {})
    elif command == "describe":
        result = client.call("describe_toolsets", {"toolset_names": args.names, "include_schemas": args.schemas})
    elif command == "schema":
        result = client.call("describe_tools", {"tool_names": args.names})
    elif command == "native":
        result = client.call(args.tool, read_args(args))
    else:
        if command == "py":
            source = args.source if args.source is not None else args.script.read_text(encoding="utf-8-sig")
            tool = os.environ.get("UE_MCP_PYTHON_TOOL", PYTHON_TOOL)
            arguments = {"script": {"content": source}}
        else:
            tool = args.tool
            arguments = read_args(args)
        toolset, _, name = tool.rpartition(".")
        payload = {"tool_name": name, "arguments": arguments}
        if toolset:
            payload["toolset_name"] = toolset
        result = client.call("call_tool", payload)
    return show_result(result, args)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default=os.environ.get("UE_MCP_URL", DEFAULT_URL))
    parser.add_argument("--timeout", type=float, default=os.environ.get("UE_MCP_TIMEOUT", "300"),
                        help="socket timeout in seconds")
    parser.add_argument("--project", help="verify a local .uproject path during this command's handshake")
    parser.add_argument("--protocol", choices=VERSIONS, default=os.environ.get("UE_MCP_PROTOCOL", VERSIONS[0]))
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--max", type=int, default=0, help="limit displayed text per block (default: unlimited)")
    common.add_argument("--media-dir", type=Path, help="save returned image and audio blocks here")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("info", parents=[common], help="show the connected Unreal instance")
    tools = commands.add_parser("tools", parents=[common], help="list all advertised MCP tools")
    tools.add_argument("--schemas", action="store_true", help="print each full tool definition as JSON")
    commands.add_parser("toolsets", parents=[common], help="list registered toolsets in tool-search mode")
    describe = commands.add_parser("describe", parents=[common], help="describe named toolsets")
    describe.add_argument("names", nargs="+")
    describe.add_argument("--schemas", action="store_true")
    schema = commands.add_parser("schema", parents=[common], help="describe specific Toolset.Tool schemas")
    schema.add_argument("names", nargs="+")
    for name, help_text in (("call", "dispatch Toolset.Tool in tool-search mode"),
                            ("native", "call an exact name advertised by tools/list")):
        call = commands.add_parser(name, parents=[common], help=help_text)
        call.add_argument("tool")
        arguments = call.add_mutually_exclusive_group()
        arguments.add_argument("arguments", nargs="?", help="JSON object (default: {})")
        arguments.add_argument("--args-file", type=Path, help="read the JSON object from a UTF-8 file")
    py = commands.add_parser("py", parents=[common], help="run editor Python in tool-search mode")
    source = py.add_mutually_exclusive_group(required=True)
    source.add_argument("script", nargs="?", type=Path, help="UTF-8 script file")
    source.add_argument("-c", dest="source", help="inline Python")
    raw = commands.add_parser("raw", parents=[common], help="send a JSON-RPC request and print the result")
    raw.add_argument("method")
    raw.add_argument("params", nargs="?", default="{}")
    args = parser.parse_args()
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("--timeout must be a positive finite number")
    try:
        client = Client(args.url, args.timeout)
        with client.session(args.protocol, args.project) as info:
            return dispatch(client, info, args)
    except urllib.error.HTTPError as error:
        detail = error.read(2048).decode(errors="replace")
        print(f"HTTP {error.code} from {args.url}: {detail}", file=sys.stderr)
    except (McpError, OSError, http.client.HTTPException, ValueError, KeyError) as error:
        print(f"MCP request failed: {error}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
