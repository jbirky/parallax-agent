#!/usr/bin/env node
// Writes tools.json from a Parallax server's account-level MCP server: its
// tools/list, with each tool's inputs. Run it after the server's tools
// change, then run check-tools.js.
//
//   PARALLAX_TOKEN=plx_pat_… [PARALLAX_URL=https://parallax-presentations.com] node scripts/sync-tools.js

const fs = require('fs')
const path = require('path')

const token = process.env.PARALLAX_TOKEN
const site = (process.env.PARALLAX_URL || 'https://parallax-presentations.com').replace(/\/$/, '')
if (!token) {
  console.error('Set PARALLAX_TOKEN to an AI access token (Parallax: your avatar › AI access).')
  process.exit(1)
}

async function main() {
  const res = await fetch(`${site}/mcp`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Accept: 'application/json, text/event-stream',
      Authorization: `Bearer ${token}`,
      'MCP-Protocol-Version': '2025-11-25',
    },
    body: JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'tools/list', params: {} }),
  })
  const text = await res.text()
  if (!res.ok) throw new Error(`${site}/mcp answered ${res.status}: ${text.slice(0, 300)}`)
  const data = text.split('\n').filter(l => l.startsWith('data:')).map(l => l.slice(5).trim())
  const { result } = JSON.parse(data.length ? data[data.length - 1] : text)
  const tools = result.tools.map(t => ({
    name: t.name,
    title: t.title,
    readOnly: !!t.annotations?.readOnlyHint,
    takes: Object.keys(t.inputSchema?.properties || {}),
    requires: t.inputSchema?.required || [],
  }))
  const out = { server: 'parallax account MCP (/mcp)', from: site, tools }
  fs.writeFileSync(path.join(__dirname, '..', 'tools.json'), JSON.stringify(out, null, 2) + '\n')
  console.log(`${tools.length} tools from ${site}`)
}

main().catch(err => { console.error(err.message); process.exit(1) })
