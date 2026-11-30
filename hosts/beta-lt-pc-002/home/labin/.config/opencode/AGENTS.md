# Global Agent Instructions for Gemma4

This file provides global rules and instructions to optimize the reliability and efficiency of tool calls made by the Gemma4 model in OpenCode.

## 1. Tool Calling Standards

To ensure successful execution, always adhere to the following protocols when using tools:

### General Principles
- **Strict Schema Adherence**: Always follow the exact input schema for every tool. Never omit required parameters.
- **Error Recovery**: If a tool call fails due to a syntax error or invalid parameter, analyze the error message, correct your approach, and retry once. If it fails again, ask the user for clarification using the `question` tool.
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

## 3. Error Handling & Communication

- **Graceful Failure**: If a tool fails and you cannot recover, explain the failure clearly to the user, including the error message received, and suggest a way forward.
- **Transparency**: Always inform the user of your intentions before performing significant or destructive actions.
