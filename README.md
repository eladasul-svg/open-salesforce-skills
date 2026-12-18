# Open skills for Salesforce delivery teams (DRAFT)

A small library of working rules ("skills") written by a team that builds on Salesforce with AI coding agents. Each skill is a plain Markdown file with the rules we learned from real failures: what to check before you build, deploy or hand over, and why.

> Status: early draft. Licensed under MIT (see `LICENSE`).

## Skills

| Skill | What it gives you |
|---|---|
| [`salesforce-implementer`](skills/salesforce-implementer/SKILL.md) | Build rules for flows, Apex, permission sets, translations, fault handling, deploy discipline, and a definition of done |
| [`salesforce-ux`](skills/salesforce-ux/SKILL.md) | 19 pass/fail rules (UX-1 … UX-19) for what users see on screens, flows and pickers, plus a review checklist |
| [`salesforce-env-promotion`](skills/salesforce-env-promotion/SKILL.md) | The release-manager role: moving metadata from dev through QA to production with preflight, drift checks, approvals and flow-activation order |
| [`salesforce-mulesoft-integration`](skills/salesforce-mulesoft-integration/SKILL.md) | The Salesforce side of a MuleSoft integration: contracts, Named/External Credentials with mutual TLS, integration-user run-as, outbox queue, inbound client apps |
| [`skills-librarian`](skills/skills-librarian/SKILL.md) | A fenced maintainer assistant: reads lessons and usage, proposes skill changes as diff files, scrubs before anything goes public, reviews outside pull requests as data. A human approves everything |
| [`omnistudio-portal-forms-architecture`](skills/omnistudio-portal-forms-architecture/SKILL.md) | OmniScript vs Flow vs LWC for public forms, guest vs verified identity |
| [`omnistudio-house-rules`](skills/omnistudio-house-rules/SKILL.md) | Authoring rules for OmniScript, Integration Procedure, DataMapper |
| [`omnistudio-deploy-promotion`](skills/omnistudio-deploy-promotion/SKILL.md) | Deploying and activating OmniStudio components with the `sf` CLI |
| [`omnistudio-guest-security-checklist`](skills/omnistudio-guest-security-checklist/SKILL.md) | Security checklist for guest-facing forms, with what was observed vs. not verified |
| [`claude-scrum-master`](skills/claude-scrum-master/SKILL.md) | An example of a coordinator Claude session that turns requests into tickets, runs parallel AI "tracks", routes work to review and reports status |

Each skill has a `references/` folder. Every skill that depends on project facts ships a `references/project-profile.template.md` with empty fields: copy it into your own repo, fill it in, and keep project facts out of the shared skill.

## Use a skill in Claude Code

A skill is a folder with a `SKILL.md` (front matter with `name` and `description`, then the rules).

Personal install, available in every project:

```bash
mkdir -p ~/.claude/skills
cp -R skills/salesforce-implementer ~/.claude/skills/
```

Project install, shared with your team through git:

```bash
mkdir -p .claude/skills
cp -R /path/to/this/repo/skills/salesforce-implementer .claude/skills/
```

Claude Code loads a skill when the task matches its `description`. You can also call it by name, for example `/salesforce-implementer`. Use a symlink instead of `cp -R` if you want to pull updates from this repo.

## Use a skill with other agents

The skills are ordinary Markdown, with no tool-specific syntax in the body. For any other agent (Antigravity, Cursor, Copilot, a custom agent):

1. Open `skills/<name>/SKILL.md` and give it to the agent as instructions: paste it, attach it, or reference it from the agent's rules file (for example `AGENTS.md`, `.cursorrules` or the equivalent).
2. Ignore the front matter, or use its `description` line as the trigger sentence ("use this when ...").
3. Give the agent the `references/` files it is told to read.

Where a skill mentions a tool name (Tooling API, `sf` CLI, `System.runAs`), it means the Salesforce platform feature, not a vendor-specific agent tool.

## Conventions

- Rules marked "hard rule" are meant to be followed without asking. Everything else is judgment.
- Placeholders such as `TICKET-123` and `<org>` are examples. Replace them with your own.
- A rule is only in here because something went wrong without it. If a rule does not fit your team, change it in your copy and note why.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Pull requests only, reviewed and merged by the maintainer.
