#!/usr/bin/env node
// The render gate (a Stop hook): when Claude is about to finish a turn in
// which it changed how Parallax slides look, and hasn't looked at them since
// (render_slide or render_deck, or a deck-reviewer or figure-builder run),
// it is sent back once to look. Set PARALLAX_RENDER_GATE=off to skip it.
//
// Reads the hook's JSON on stdin ({ transcript_path, stop_hook_active }) and
// prints {"decision":"block","reason":…} to send Claude back, or nothing.
// Any problem reading the transcript lets Claude finish: the gate never
// stands in the way of a session.

const fs = require('fs')

// Changes that alter what a slide shows
const VISUAL = new Set(['add_slide', 'update_slide', 'add_element', 'update_element', 'apply_edits', 'add_image', 'import_beamer', 'update_deck'])
// Looking at slides
const LOOKS = new Set(['render_slide', 'render_deck'])
// Subagents that look at what they changed
const LOOKING_AGENTS = /deck-reviewer|figure-builder/

const parallaxTool = name => {
  const m = /^mcp__(.+)__([a-z_]+)$/.exec(name || '')
  return m && /parallax/.test(m[1]) ? m[2] : null
}

// Whether a transcript entry is something the person typed (not a tool's
// result, and not a message the harness added)
function typedByPerson(entry) {
  if (entry.type !== 'user' || entry.isMeta || entry.isCompactSummary) return false
  const content = entry.message && entry.message.content
  if (typeof content === 'string') return true
  return Array.isArray(content) && content.some(b => b && b.type === 'text') && !content.some(b => b && b.type === 'tool_result')
}

// { changed: [tool names], looked: bool } for the transcript since the
// person last typed
function sinceLastPrompt(lines) {
  let events = []
  for (const line of lines) {
    let entry
    try { entry = JSON.parse(line) } catch { continue }
    if (typedByPerson(entry)) { events = []; continue }
    if (entry.type !== 'assistant') continue
    for (const block of (entry.message && entry.message.content) || []) {
      if (!block || block.type !== 'tool_use') continue
      const tool = parallaxTool(block.name)
      if (tool && VISUAL.has(tool)) events.push({ change: tool })
      else if (tool && LOOKS.has(tool)) events.push({ look: true })
      else if ((block.name === 'Task' || block.name === 'Agent') && LOOKING_AGENTS.test(JSON.stringify(block.input || {}))) events.push({ look: true })
    }
  }
  const lastLook = events.map(e => !!e.look).lastIndexOf(true)
  const changed = events.slice(lastLook + 1).filter(e => e.change).map(e => e.change)
  return { changed, looked: lastLook >= 0 }
}

function main(input) {
  if (process.env.PARALLAX_RENDER_GATE === 'off') return
  let hook
  try { hook = JSON.parse(input) } catch { return }
  if (!hook || hook.stop_hook_active || !hook.transcript_path) return
  let text
  try { text = fs.readFileSync(hook.transcript_path, 'utf8') } catch { return }
  const { changed } = sinceLastPrompt(text.split('\n'))
  if (!changed.length) return
  const tools = [...new Set(changed)].join(', ')
  process.stdout.write(JSON.stringify({
    decision: 'block',
    reason: `You changed Parallax slides (${tools}) after last looking at them. Before finishing, render the slides you changed with render_slide (or the whole deck with render_deck) and fix anything that overflows, overlaps or is too small to read. If slides can't be drawn on this server, say so and finish.`,
  }))
}

if (require.main === module) {
  let input = ''
  process.stdin.setEncoding('utf8')
  process.stdin.on('data', chunk => { input += chunk })
  process.stdin.on('end', () => {
    try { main(input) } catch {}
    process.exit(0)
  })
}

module.exports = { sinceLastPrompt, parallaxTool }
