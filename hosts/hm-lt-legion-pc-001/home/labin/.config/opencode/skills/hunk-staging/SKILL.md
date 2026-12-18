---
name: hunk-staging
description: Stage specific changes (hunks) in a file without staging the entire file, for committing logical units of work one by one.
---

# Hunk Staging

Use this skill to stage specific changes (hunks) in a file without staging the entire file. This is useful for committing logical units of work one by one.

## Workflow

1.  **Generate a partial patch**:
    Export the diff for the specific file and use `sed` to extract only the desired hunks.
    ```bash
    git diff path/to/file > full.patch
    # To get a specific hunk, find its line numbers in full.patch and use sed
    sed -n 'START_LINE,END_LINEp' full.patch > target.patch
    ```
    *Alternatively, use a more precise `sed` command if you know the context*:
    ```bash
    git diff path/to/file | sed -n '/@@ -START,LEN +START,LEN @@/,/@@/p' | sed '$d' > target.patch
    ```

2.  **Apply the patch to the Git index**:
    Use `git apply --cached` to apply the extracted hunk(s) directly to the staging area.
    ```bash
    git apply --cached target.patch
    ```

3.  **Verify**:
    Check `git status` and `git diff --cached` to ensure only the intended changes are staged.

## Example

To stage changes in `srv/dash/editor/papers.py`:
```bash
git diff srv/dash/editor/papers.py | sed -n '/@@ -732,9 +732,9 @@ def dashEditor_editStatus/,/@@/p' | sed '$d' > target.patch
git apply --cached target.patch
```
(Note: The `sed '$d'` is used to exclude the last hunk if it's incomplete or if you're using a pattern that includes the next hunk's header.)
