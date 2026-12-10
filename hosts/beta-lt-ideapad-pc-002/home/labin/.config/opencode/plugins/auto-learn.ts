/**
 * OpenCode Plugin: auto-learn (V2 API)
 *
 * Counts tool activity per session. When a session goes idle after enough
 * activity, triggers the `/learn` command once for that session.
 *
 * V2 shapes used:
 * - `Plugin.define({ id, setup })` as the default export.
 * - `ctx.tool.hook("execute.before", ...)` to count tool calls.
 * - `ctx.event.subscribe({ types: ["session.idle"], signal })` to watch idles.
 * - `ctx.session.command({ sessionID, name, text })` to trigger `/learn`.
 */
import { Plugin } from '@opencode/plugin';

// Trigger /learn when a session accumulates this much activity before idling.
const TOOL_CALL_THRESHOLD = 6;
const FILE_EDIT_THRESHOLD = 2;

// Tools that modify files; counted separately from other tool calls.
const FILE_EDIT_TOOLS = new Set(['edit', 'write', 'apply_patch']);

export default Plugin.define({
  id: 'auto-learn',
  async setup(ctx) {
    const controller = new AbortController();
    const toolCalls = new Map<string, number>();
    const fileEdits = new Map<string, number>();
    const learned = new Set<string>();

    // Count every tool invocation per session.
    await ctx.tool.hook('execute.before', (event) => {
      const sessionID = event.sessionID;
      if (!sessionID) return;
      toolCalls.set(sessionID, (toolCalls.get(sessionID) ?? 0) + 1);
      if (FILE_EDIT_TOOLS.has(event.tool)) {
        fileEdits.set(sessionID, (fileEdits.get(sessionID) ?? 0) + 1);
      }
    });

    // When a session goes idle with enough activity, run /learn once for it.
    void (async () => {
      try {
        for await (const event of ctx.event.subscribe({
          types: ['session.idle'],
          signal: controller.signal,
        })) {
          const sessionID = event.sessionID;
          if (!sessionID || learned.has(sessionID)) continue;

          const calls = toolCalls.get(sessionID) ?? 0;
          const edits = fileEdits.get(sessionID) ?? 0;
          if (calls < TOOL_CALL_THRESHOLD && edits < FILE_EDIT_THRESHOLD) continue;

          // Mark the session as learned so the /learn run itself cannot
          // re-trigger the command in an infinite loop.
          learned.add(sessionID);
          toolCalls.delete(sessionID);
          fileEdits.delete(sessionID);

          try {
            await ctx.session.command({ sessionID, name: 'learn', text: '' });
          } catch (err) {
            console.error('auto-learn: failed to trigger /learn:', err);
          }
        }
      } catch (err) {
        // The stream aborts during plugin cleanup; log anything unexpected.
        if (!controller.signal.aborted) {
          console.error('auto-learn: event stream error:', err);
        }
      }
    })();

    return () => controller.abort();
  },
});
