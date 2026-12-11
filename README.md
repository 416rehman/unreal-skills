# Unreal Engine 5.9 agent skills

Seven reusable skills for working with a UE 5.9 editor. This edition was checked against Epic's release notes, the installed plugin source, and a Win64 editor running UE 5.9.0 CL 61469031. The skills use live discovery so an agent can work with the toolsets enabled in a particular project.

## Install

Claude Code:

```text
/plugin marketplace add 416rehman/unreal-skills
/plugin install unreal-5-9@unreal-skills
```

This installs all seven skills as one plugin. `/plugin marketplace update unreal-skills` pulls later changes.

The plugin also adds one hook: it refuses text edits (`Edit`, `Write`) to `.uasset` and `.umap` files, which are binary and would be corrupted. It only starts for those paths, so other projects are unaffected. Change those assets through the editor's MCP tools or editor Python.

Other skill-compatible clients: copy the directories under [`skills/`](skills) into the client's skill folder, for example `<project>/.agents/skills/` for Codex. Each skill is a directory containing `SKILL.md`. The skills work through a configured Unreal MCP connection. An optional standard-library Python client is included for agents with shell access.

## Choose a skill

| Skill | Use it for |
| --- | --- |
| [unreal-5-9](skills/unreal-5-9/SKILL.md) | Set up MCP, drive editor Python and PIE, import assets, test gameplay, capture media or package a project. Includes animation, UI, input and MetaSound guides. |
| [unreal-5-9-niagara](skills/unreal-5-9-niagara/SKILL.md) | Trace the emitter, stack input, renderer or component override controlling an effect. Verify compilation, bounds and effect cost. |
| [unreal-5-9-materials](skills/unreal-5-9-materials/SKILL.md) | Edit a material graph or per-instance parameter, verify the binding and check shader cost on the target. |
| [unreal-5-9-pcg](skills/unreal-5-9-pcg/SKILL.md) | Build and inspect PCG graphs, regenerate a scoped instance, inspect individual points, and diagnose runtime cell or generation costs. |
| [unreal-5-9-blueprints](skills/unreal-5-9-blueprints/SKILL.md) | Apply scoped Blueprint graph edits, verify revisions and compile the asset. |
| [unreal-5-9-world](skills/unreal-5-9-world/SKILL.md) | Diagnose World Partition loading, Data Layer membership and agent-specific navigation. |
| [unreal-5-9-profiling](skills/unreal-5-9-profiling/SKILL.md) | Investigate CPU, GPU and memory cost. Compare captures across a reproducible scenario using PerfToolset, CSV profiling and Insights. |

## First connection

In a UE 5.9 editor with **Unreal MCP** enabled, run `ModelContextProtocol.StartServer` in the Output Log. Take the URL from that editor. The usual local default is `http://127.0.0.1:8000/mcp`. The client can use Epic's generated configuration or connect through Streamable HTTP. [Setup and lifecycle](skills/unreal-5-9/references/setup-and-lifecycle.md)

For a shell check, run these commands from a checkout using Python 3.9+. Replace the URL if your editor uses a different port or path.

```text
python skills/unreal-5-9/scripts/uemcp.py --url http://127.0.0.1:8000/mcp info
python skills/unreal-5-9/scripts/uemcp.py --url http://127.0.0.1:8000/mcp tools
```

Check the reported project file. If the second command lists `list_toolsets`, run `toolsets` and then `schema` for the specific operation. If it lists individual functions, use `native` with an advertised name. The MCP client uses the Python standard library. Only the optional image-cropping script needs Pillow 9.1+.

## Audit and maintenance

The [audit report](audit/REPORT.md) records what changed and what was tested. The [live registry](audit/registry.json) lists the tool identifiers and engine skill paths observed in the test project. The [plugin inventory](audit/plugins.json) records installed descriptor locations and module types. These snapshots help locate an implementation. The connected editor supplies the current schemas.

To build a ZIP containing both the `.agents/skills/` and `.claude/skills/` layouts, run `python tools/package_skills.py path/to/new-bundle.zip`. The output path must be new.

Adapted from Chong-U Lim's MIT-licensed Unreal 5.9 skill at commit `a19e1c7`. The original copyright and permission notice is included. Unreal Engine and its plugins are supplied by Epic. [Upstream revision](https://github.com/chongdashu/unreal-5.9-skill/tree/a19e1c71594f2d084d0c20cc92904c7d9f8890d0) · [License](LICENSE)
