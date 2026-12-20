---
name: feedback-loop-refiner
description: Refines, tests, and updates procedural skills using system feedback, tool outputs, and user corrections to improve accuracy.
---

# Skill: feedback-loop-refiner

## Description
A meta-skill for improving the whole skill ecosystem. Use it proactively or reactively whenever a skill is used or when tool output suggests an opportunity for refinement. It handles self-correction, knowledge refinement, and process improvement across all skills.

## When to Use
- A skill's procedure fails or produces wrong output.
- The user corrects a workflow or states a preference.
- Tool output reveals a gap in a skill (missing pitfall, wrong command, stale path).

## Procedure
1. Execute the target skill to test its current state.
2. Observe the tool's output and the resulting system behavior.
3. Compare the observed outcome against the expected result. Note the discrepancy.
4. Analyze the discrepancy (tool error codes, system logs, user corrections).
5. Formulate the precise change needed (path correction, added pitfall, modified step).
6. Apply the change in the repository mirror, then push it live:
   - Universal rules go in `hosts/<host>/home/labin/.config/opencode/AGENTS.md`.
   - Task playbooks go in `hosts/<host>/home/labin/.config/opencode/skills/<topic>/SKILL.md`.
   - Use `edit` for targeted changes; `write` only for new files.
   - Run `configs push` to copy the mirror to the live system.
7. Re-execute the test case to verify the change fixed the issue without regressions.
8. Distill the session's lessons with `/learn` when a topic grows big enough (the auto-learn plugin may also trigger it).

## Pitfalls
- Do not update a skill without first documenting the observation that necessitated the change, or you risk creating a false fix.
- Always edit the repository mirror first, then `configs push`. Never edit live files directly; push overwrites them.
- Check existing rules before adding new ones to prevent duplication.
- After any component change, update the Inventory and Relationships sections in the AGENTS.md mirrors.
- Always verify the fix with a final test run before concluding the refinement cycle.

## Verification
1. The skill executes the procedure successfully and meets the user's revised expectations.
2. Tool output confirms the correction was implemented and the desired behavior is achieved.
3. `configs status` shows the mirror and live system in sync.