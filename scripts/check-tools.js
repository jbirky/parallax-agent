#!/usr/bin/env node
// Every Parallax tool the plugin's skills and agents name must be one the
// server has. tools.json is the account server's tools/list (scripts/
// sync-tools.js writes it from a running server). A name in backticks that
// looks like a tool (snake_case) and isn't one fails the check, so a renamed
// or misspelled tool is caught before people meet it.
//
//   node scripts/check-tools.js

const fs = require('fs')
const path = require('path')

const root = path.join(__dirname, '..')
const { tools } = JSON.parse(fs.readFileSync(path.join(root, 'tools.json'), 'utf8'))
const names = new Set(tools.map(t => t.name))
// snake_case words in backticks that aren't tools (example and CSV column names)
const NOT_TOOLS = new Set(['user_config', 'period_days', 'x_err', 'y_err', 'x_lo', 'x_hi', 'y_lo', 'y_hi', 'x_left', 'x_right'])

function files(dir) {
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap(e => {
    const p = path.join(dir, e.name)
    return e.isDirectory() ? files(p) : e.name.endsWith('.md') ? [p] : []
  })
}

const problems = []
let seen = 0
for (const file of files(path.join(root, 'plugins'))) {
  const text = fs.readFileSync(file, 'utf8')
  const rel = path.relative(root, file)
  text.split('\n').forEach((line, i) => {
    for (const [, word] of line.matchAll(/`([a-z]+(?:_[a-z]+)+)`/g)) {
      if (NOT_TOOLS.has(word)) continue
      seen++
      if (!names.has(word)) problems.push(`${rel}:${i + 1}: \`${word}\` isn't a Parallax tool`)
    }
    // An agent's tools line names them with the plugin's MCP prefix
    for (const [, word] of line.matchAll(/mcp__plugin_parallax_parallax__([a-z_]+)/g)) {
      seen++
      if (!names.has(word)) problems.push(`${rel}:${i + 1}: ${word} isn't a Parallax tool`)
    }
  })
}

if (problems.length) {
  console.error(problems.join('\n'))
  console.error(`\n${problems.length} unknown tool name${problems.length === 1 ? '' : 's'}. Tools: ${[...names].join(', ')}`)
  process.exit(1)
}
console.log(`${seen} tool mentions checked against ${names.size} tools from ${JSON.parse(fs.readFileSync(path.join(root, 'tools.json'), 'utf8')).from}`)
