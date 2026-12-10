---
description: Distill recent session lessons, corrections, and workflows into AGENTS.md rules, project readme docs, or reusable SKILL.md playbooks
---
Review our recent conversation, tool outputs, and any errors or corrections encountered. Extract reusable knowledge and persist it using these rules:

- **Focus (if provided):** $ARGUMENTS
- **Scope:**
  - Universal habits, style rules, and cross-project tools -> `~/.config/opencode/AGENTS.md` or `~/.config/opencode/skills/<kebab-case-topic>/SKILL.md`
  - Repo-specific architecture, commands, and quirks -> `./AGENTS.md` or `./.opencode/skills/<kebab-case-topic>/SKILL.md`
  - Project overview, setup, and usage knowledge -> the project's existing `README.md` or `readme.org`; update the file that exists, never create a second doc file
- **Format:**
  - Single-line rules -> merge into the nearest existing section of the target document and rephrase surrounding text so the fact fits; never append a dedicated "Learned Rules" section or heading.
  - Multi-step workflows or debugging playbooks -> Create/update `<scope>/skills/<kebab-case-topic>/SKILL.md` with valid YAML frontmatter (`name` and `description`), concise steps, exact commands, and pitfalls.
- **Deduplicate:** Inspect existing rules and skills first; merge or refine rather than duplicating.
- **Output:** Summarize what was added/updated and where it was saved (or state if nothing new warranted saving).
