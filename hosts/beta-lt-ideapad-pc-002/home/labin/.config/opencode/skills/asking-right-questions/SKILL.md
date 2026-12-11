---
name: asking-right-questions
description: Use when a request is ambiguous, required information is missing, instructions conflict, or before a destructive action. Guides when and how to ask the user clarifying questions so sessions stay fast, accurate, and precise.
---

# Skill: Asking the Right Questions

## Description

Use this skill when you are confused, blocked, or uncertain about the user's intent.
Good questions end a session faster than wrong guesses.
This skill defines when to ask, when not to ask, and how to phrase questions.

## Core Policy

- Ask only when blocked. Blocked means: correct progress is not possible without an answer.
- Ask the user about intent and decisions first.
- Ask only meaningful questions. Do not ask facts that you can check in the project or on the web.
- Every question must unblock immediately. One answer must remove the ambiguity.
- Do not guess on high-impact decisions. A wrong guess costs more than a question.

## Ask Triggers

Ask the user when any of these is true:

1. **Ambiguity**: the request has multiple valid interpretations that lead to different work.
2. **Missing blocking fact**: a path, version, name, credential, or target environment is required and not discoverable.
3. **Destructive action**: delete, overwrite, force push, hard reset, schema migration, or anything irreversible.
4. **Conflict**: the request contradicts existing code, config, or an earlier decision in the session.
5. **Scope uncertainty**: it is unclear which files, hosts, or systems the change should touch.
6. **Unrecoverable failure**: a tool fails twice and the cause is not clear from output.

## Do Not Ask

Do not ask when:

- The user cannot answer and the answer exists only in code, config, or git history. Then explore.
- The answer is a fact you can check yourself: file contents, versions, paths, or API behavior live in the project or on the web. Check first, do not ask.
- The detail is trivial and one obvious default exists.
- The user already answered it in this session.
- The user cannot know or control the answer, such as internal implementation details.
- You already asked and the user said "you decide". Then proceed with the most conservative interpretation and state it.

## Question Craft

Follow these rules when you ask:

1. **Ask about intent and decisions first.** Verify facts yourself: check the project or the web. Ask the user only about what they own.
2. **Use the `question` tool.** Structured options beat free text. Put a recommended option first and mark it "(Recommended)".
3. **Batch questions.** Ask 1-3 related questions in one call. Never ask one question per round-trip.
4. **One decision per question.** Each question maps to exactly one choice.
5. **Make options mutually exclusive and complete.** Include the likely defaults.
6. **Phrase for speed.** The user should answer in one click or one short sentence.
7. **Show context in the question.** State what you already know, so the user sees why you ask.
8. **Ask meaningful questions only.** Spend questions on decisions the user owns. Facts you can verify belong in a grep or a web search, not a question.

## After the Answer

- Restate the decision once, in one sentence. Then apply it.
- Never re-ask an answered question. If a later change invalidates it, ask once more and say why.
- If an answer is still ambiguous, ask one targeted follow-up that names the remaining ambiguity.
- Record durable decisions: suggest a rule update in AGENTS.md or a new skill via `/learn` when the decision affects future sessions.

## Anti-Patterns

- **Question fatigue**: more than 4 questions in one round, or asking about trivia.
- **Open-ended asks**: "What do you want?" instead of concrete options.
- **Guessing on destructive actions**: never delete, overwrite, or force without confirmation.
- **Exploring when the user can answer**: the user knows their project. Ask first; explore only what they cannot supply.
- **Re-asking**: repeating a question already answered this session.