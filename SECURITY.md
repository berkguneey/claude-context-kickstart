# Security policy

## Scope

This repository contains Markdown, JSON and a Python validation script. The
plugin has no hooks, no MCP servers and no executables. Its skills instruct
Claude to read files in the user's project and to write documents only after
the user confirms.

Reports that matter most:

- A skill instruction that could make Claude write, overwrite or delete files
  without confirmation.
- A skill that reads secrets (`.env*`, key files) or sends project content
  anywhere.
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
