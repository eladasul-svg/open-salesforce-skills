# Contributing

Contributions are welcome: fixes, new rules with a real failure behind them, new skills.

## How

1. Fork the repo and open a pull request. Nobody pushes to `main` directly.
2. One skill or one topic per pull request. Describe the failure or experience behind each new rule: a rule with no story is hard to judge.
3. Keep skills generic: use placeholders such as `TICKET-123` and `<org>`; put project facts in a `references/project-profile.template.md` with empty fields.
4. The maintainer reviews every pull request, including ones drafted by an AI agent, and merges only after approval. An agent may open a pull request but never merges.

## Never include

Real names, email addresses, org ids or usernames, record ids, ticket keys, internal URLs, customer or resident data, credentials of any kind. If you are unsure, leave it out and say so in the pull request.

## Skill format

`skills/<name>/SKILL.md` with front matter (`name`, `description` that says when to use it), rules as pass/fail checks where possible, optional `references/`. Skills must stay readable as plain Markdown for agents other than Claude.
