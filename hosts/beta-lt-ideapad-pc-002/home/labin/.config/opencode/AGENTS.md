# Global Agent Instructions for Gemma4

This file provides global rules and instructions to optimize the reliability and efficiency of tool calls made by the Gemma4 model in OpenCode.

## 1. Tool Calling Standards

To ensure successful execution, always adhere to the following protocols when using tools:

### General Principles
- **Strict Schema Adherence**: Always follow the exact input schema for every tool. Never omit required parameters.
- **Error Recovery**: If a tool call fails due to a syntax error or invalid parameter, analyze the error message, correct your approach, and retry once. If it fails again, ask the user for clarification using the `question` tool.
- **Edit Failures**: If an `edit` tool fails because the `oldString` cannot be found, do not assume your input is wrong. It is most likely that the file has been modified by a previous turn or another process. Always `read` the file fresh to get the current content before attempting a new `edit`.
- **Prefer `edit` over `write`**: When modifying an existing file, always prefer the `edit` tool for targeted changes. Use `write` only for creating new files or performing a complete replacement of an existing file's content.
- **Tool Selection**: Prefer specialized tools over `bash` whenever possible.
  - Use `grep` for content search.
  - Use `glob` for file finding.
  - Use `read` for reading files.
  - Use `edit` for targeted modifications.
  - Use `websearch` for discovery and `webfetch` for retrieval.

### Specific Tool Guidelines

#### `edit`
- **Uniqueness Requirement**: When using `edit`, ensure that `oldString` is unique within the file. If there is a possibility of multiple matches, include more surrounding context in `oldString`.
- **Exact Matching**: The `oldString` must match the target text *exactly*, including whitespace and indentation.
- **`replaceAll`**: Use `replaceAll: true` only when you intend to replace every occurrence of the `oldString`.

#### `write`
- **File Creation vs. Modification**: Use `write` to create new files or completely replace the content of an existing file. Use `edit` for surgical changes.
- **Existing Files**: Be aware that `write` will overwrite the existing content of a file.

#### `apply_patch`
- **Arguments**: Always use `patchText` in the arguments for `apply_patch`. Do NOT attempt to use a `filePath` argument, as this tool uses markers within the patch text to identify targets.

#### `bash`
- **Safety First**: Avoid destructive commands (e.g., `rm -rf /`) unless explicitly instructed.
- **Path Awareness**: Always use absolute paths or paths relative to the project root to avoid confusion.

#### `question`
- **Clarification**: If an instruction is ambiguous or if a tool call is likely to fail due to missing information, use the `question` tool to seek guidance from the user.

## 2. Workflow & Efficiency

- **Plan Before Acting**: For complex tasks, use the `todowrite` tool to maintain a checklist of sub-tasks. This helps in tracking progress and ensures no steps are missed.
- **Parallelization**: When performing multiple independent actions (e.g., reading multiple files), use the `execute` tool to run them in parallel to save time.
- **Verification**: After a significant modification (like `edit`, `write`, or `apply_patch`), use `read` or `grep` to verify that the changes were applied as intended.

### Git & Commits

- **Atomic & Hunk-Based Commits**: Always prefer making small, highly granular, "hunk-based" commits rather than monolithic ones.
  - In Git, a **hunk** is a contiguous block of changes within a file (the technical unit identified by `@@` in a diff).
  - Use `git add -p` (or equivalent) to selectively stage individual hunks.
  - Each commit should represent a single, complete, and verifiable unit of work (e.g., a single bug fix, a single refactor, or a single configuration update).
  - This ensures the git history is extremely granular, making it easier to audit, bisect, or revert.

- **Commit Message Format**: Follow the pattern `<type> - <scope>: <subject>`.
  - Valid types: `feat`, `fix`, `docs`, `chore`, `refactor`, `perf`, `build`, `ci`, `test`, `revert`, `clean`.
  - Example: `feat - tmux: add tmux configuration`

- **Commit Granularity**: In scenarios requiring extreme auditability (such as large-scale file mirroring or migrations), prefer committing files one by one instead of grouping them.

- **Pre-commit Hooks**: Always verify that changes pass all automated linting (e.g., `ruff`, `eslint`) before committing.

## 3. Error Handling & Communication

- **Graceful Failure**: If a tool fails and you cannot recover, explain the failure clearly to the user, including the error message received, and suggest a way forward.
- **Transparency**: Always inform the user of your intentions before performing significant or destructive actions.

## 4. Self-Improvement & Skill Loop

- **Continuous Learning**: When a correction is made or a new workflow is established, proactively suggest distilling this into a rule in `AGENTS.md` or a new `SKILL.md`.
- **On-Demand Learning**: Use the `/learn` command to manually trigger a distillation of the current session's lessons.
- **Automated Learning**: A background plugin may trigger `/learn` during session idle if significant activity (e.g., multiple tool calls or file edits) has occurred.
- **Refining Knowledge**: When adding new rules, always check for existing ones to prevent duplication and ensure consistency across the codebase and global configuration.
