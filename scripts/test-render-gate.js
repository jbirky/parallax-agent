#!/usr/bin/env node
// Tests for the render gate (plugins/parallax/hooks/render-gate.js): it runs
// the hook as Claude Code does, with a transcript on disk and the hook's JSON
// on stdin, and checks when it sends Claude back.
//
//   node scripts/test-render-gate.js

const assert = require('assert/strict')
const fs = require('fs')
const os = require('os')
const path = require('path')
const { execFileSync } = require('child_process')

const hook = path.join(__dirname, '..', 'plugins', 'parallax', 'hooks', 'render-gate.js')
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'render-gate-'))
const P = 'mcp__plugin_parallax_parallax__'

const typed = text => ({ type: 'user', message: { role: 'user', content: text } })
const result = () => ({ type: 'user', message: { role: 'user', content: [{ type: 'tool_result', tool_use_id: 'x', content: 'ok' }] } })
const call = (name, input = {}) => ({ type: 'assistant', message: { role: 'assistant', content: [{ type: 'tool_use', id: 'x', name, input }] } })

let n = 0
function run(entries, { active = false, env = {} } = {}) {
  const file = path.join(dir, `t${n++}.jsonl`)
  fs.writeFileSync(file, entries.map(e => JSON.stringify(e)).join('\n') + '\n')
  const out = execFileSync('node', [hook], {
    input: JSON.stringify({ hook_event_name: 'Stop', transcript_path: file, stop_hook_active: active }),
    env: { ...process.env, ...env },
  }).toString()
  return out ? JSON.parse(out) : null
}

const cases = [
  ['nothing changed', [typed('hi'), call(`${P}get_deck`), result()], null],
  ['a change, never looked at', [typed('make it'), call(`${P}add_slide`), result()], /add_slide/],
  ['a change, then a render', [typed('make it'), call(`${P}add_slide`), result(), call(`${P}render_slide`), result()], null],
  ['a render, then another change', [typed('x'), call(`${P}render_deck`), result(), call(`${P}update_element`), result()], /update_element/],
  ['changes in an earlier turn only', [typed('a'), call(`${P}add_slide`), result(), typed('thanks')], null],
  ['a change the reviewer looked at', [typed('x'), call(`${P}apply_edits`), result(), call('Task', { subagent_type: 'parallax:deck-reviewer' }), result()], null],
  ['changes that don\'t show', [typed('x'), call(`${P}update_outline`), result(), call(`${P}add_dataset`), result()], null],
  ['a per-deck link\'s tools', [typed('x'), call('mcp__parallax__add_element'), result()], /add_element/],
  ['another server\'s tools', [typed('x'), call('mcp__github__update_slide'), result()], null],
]
for (const [name, entries, expected] of cases) {
  const out = run(entries)
  if (expected === null) assert.equal(out, null, name)
  else { assert.equal(out.decision, 'block', name); assert.match(out.reason, expected, name) }
}

// Sent back once, never twice in a row; and off when asked
const changed = [typed('x'), call(`${P}add_slide`), result()]
assert.equal(run(changed, { active: true }), null, 'stop_hook_active')
assert.equal(run(changed, { env: { PARALLAX_RENDER_GATE: 'off' } }), null, 'PARALLAX_RENDER_GATE=off')
// A transcript it can't read lets Claude finish
assert.equal(execFileSync('node', [hook], { input: JSON.stringify({ transcript_path: path.join(dir, 'missing.jsonl') }) }).toString(), '')
assert.equal(execFileSync('node', [hook], { input: 'not json' }).toString(), '')

fs.rmSync(dir, { recursive: true, force: true })
console.log(`render gate: ${cases.length + 4} checks pass`)
