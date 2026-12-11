#!/bin/sh
# .uasset and .umap files are binary packages; a text tool that rewrites one
# corrupts it, and the editor only notices when it next loads the asset.
if grep -Eiq '"(file_path|notebook_path)"[[:space:]]*:[[:space:]]*"[^"]*\.(uasset|umap)"'; then
  echo "Unreal .uasset and .umap files are binary and a text edit corrupts them. Change the asset through the editor's MCP tools or editor Python instead (see the unreal-5-9 skill)." >&2
  exit 2
fi
exit 0
