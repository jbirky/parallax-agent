#!/usr/bin/env bash
# Packs the plugin for trying it against another Parallax site, such as a
# development server:
#
#   dist/parallax/            a copy whose MCP server is <site>/mcp, for
#                             `claude --plugin-dir dist/parallax`
#   dist/parallax-plugin.zip  that copy zipped, for claude.ai's
#                             Customize > Plugins > Add > Upload plugin
#
# With no site it packs the plugin as published, for parallax-presentations.com.
# The copy leaves out the eval cases, which only `claude plugin eval` reads.
#
#   scripts/pack-plugin.sh https://dev.example.com
set -euo pipefail

cd "$(dirname "$0")/.."
site="${1:-https://parallax-presentations.com}"
site="${site%/}"
if [[ ! "$site" =~ ^https://[A-Za-z0-9.-]+(:[0-9]+)?$ ]]; then
  echo "usage: $0 [https://site]" >&2
  exit 1
fi

out=dist/parallax
rm -rf "$out" dist/parallax-plugin.zip
mkdir -p dist
cp -R plugins/parallax "$out"
rm -rf "$out/evals"

SITE="$site" node -e '
const fs = require("fs")
const file = process.argv[1]
const config = JSON.parse(fs.readFileSync(file, "utf8"))
const server = config.mcpServers && config.mcpServers.parallax
if (!server || server.type !== "http") throw new Error(file + " has no http server named parallax")
server.url = process.env.SITE + "/mcp"
fs.writeFileSync(file, JSON.stringify(config, null, 2) + "\n")
' "$out/.mcp.json"

(cd dist && zip -qr parallax-plugin.zip parallax)
echo "dist/parallax and dist/parallax-plugin.zip use $site/mcp"
