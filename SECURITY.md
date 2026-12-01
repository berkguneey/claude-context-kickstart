# Security policy

## Scope

This repository contains Markdown, JSON, Python scripts and two hooks. The plugin ships
no MCP servers. The hooks (`plugins/kickstart/hooks/`, ADR 0013 and ADR 0015) are small
standard-library Python programs that run locally, never use the network, and are described
in the README: a PreToolUse secret guard and a PostToolUse receipt printer. The guard reads
files and runs read-only `git` commands before the user approves a call, which is why it
never executes anything a command or a repository config names. Skills instruct Claude to
read files in the user's project and to write documents only after the user confirms.

Reports that matter most:

- A skill instruction that could make Claude write, overwrite or delete files
  without confirmation.
- A skill that reads secrets (`.env*`, key files) or sends project content
  anywhere.
- A way to make a hook run code of an attacker's choosing, or a command or tool call that
  gets a secret past the secret guard (a bypass). The guard is a seat belt and a determined
  bypass exists; a reproducible one is still worth reporting.
- A way for repository content to make `scripts/validate` read or probe files
  outside the checkout.
- A template or example that contains a credential or a personal path.

## Reporting

Please use GitHub's private vulnerability reporting for this repository
(Security tab, "Report a vulnerability"). If that is not available, open an
issue that says only that you have a security report and ask for a private
channel; do not include details in the issue.

Expect an acknowledgement within a week. This is a volunteer project, so there is
no service-level guarantee.

## Supported versions

Only the latest release receives fixes.
