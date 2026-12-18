---
name: opencode-plugin-v2
description: Migrate or write OpenCode V2 local plugins (TypeScript). Use when a plugin fails to load with a schema error, when converting a V1 plugin, or when writing new plugins that use tool hooks, event subscriptions, or session commands.
---

# OpenCode V2 Local Plugin Playbook

## Discovery rules

- OpenCode loads local plugins from `.opencode/plugin/` and `.opencode/plugins/` (both spellings work).
- Configured local plugin paths must name a **directory**, not a single file.
- The host provides `@opencode/plugin` and `effect` modules to local plugin files. No `node_modules` or `package.json` is needed.

## V1 → V2 migration

A V1 plugin exported a plain object (`{ name, onEvent, ... }`). The V2 loader rejects it with:

> Plugin must export a default definition with an id and an effect or setup function

V2 requires a default export built by `Plugin.define` with an `id` plus a `setup` (or `effect`) function:

```ts
import { Plugin } from '@opencode/plugin'

export default Plugin.define({
  id: 'my-plugin',
  async setup(ctx) {
    // wire hooks, subscriptions, commands here
    return () => {
      // cleanup: abort controllers, close handles
    }
  },
})
```

## Core ctx APIs

- **Tool hooks**: `await ctx.tool.hook('execute.before', async ({ sessionID, tool, input }) => { ... })`. The event carries `sessionID`, `tool`, and `input`.
- **Events**: `ctx.event.subscribe({ types: ['session.idle'], signal })`. Known event types include `session.idle` (`{ sessionID }`), `session.created`, `session.deleted`, `session.error`, `config.updated`, `file.edited`, `message.updated`, `permission.asked`. Prefer tool hooks for counting activity.
- **Commands**: trigger a command with `ctx.session.command({ sessionID, name: 'learn', text: '' })`.

## Pitfalls

- Do not reuse V1 export shapes; the loader schema-checks the default export.
- Always return a cleanup function from `setup` and abort any `AbortController` you pass as `signal`.
- Guard against feedback loops: when a plugin triggers a command that writes files, the writes themselves can re-trigger the plugin. Track visited `sessionID`s in a `Set` and skip already-processed sessions.
- Verify a load after editing: check `~/.local/share/opencode/log/opencode.log` for `loading plugin` (good) vs `failed to load plugin` (bad), and run `opencode plugin list`. Config changes apply live; no restart needed.
