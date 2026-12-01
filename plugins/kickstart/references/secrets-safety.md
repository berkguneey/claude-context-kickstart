# Secrets safety

Passwords, tokens and keys must never reach a tracked file, a commit, a document, the
conversation or a command line. This applies to every skill, always.

## Rules

1. **Never write a secret** into any file that git tracks: source, documents, specs,
   ADRs, `CLAUDE.md`, examples, CI files. Use a placeholder name instead.
2. **Never read secret files**: `.env` and `.env.*` (except `.env.example`), private keys,
   `credentials*.json`, `service-account*.json`, `.netrc`, `.npmrc`. If you need to know a
   setting, ask for the variable **name**, never its value, or read `.env.example`.
3. **Never ask the user to paste a secret** into the conversation. If one appears anyway,
   do not repeat it, do not write it anywhere, and tell the user to rotate it.
4. **Real values live outside git**: in a git-ignored file such as `.env.local`, in the
   host's environment settings (set by the user in the dashboard or CLI), or in a secret
   manager. Documents name the variable and say where it is set.
5. **Public by prefix**: variables that the framework bundles into the client
   (`NEXT_PUBLIC_`, `EXPO_PUBLIC_`, `VITE_`, `PUBLIC_`) are public. Never put a secret there.
6. **No secret on a command line**: it lands in the transcript and the shell history.

## Provider keys that need care

- A Supabase **anon** (publishable) key is meant to be public and is safe only because row
  level security protects the data. A **service_role** (secret) key bypasses row level
  security and belongs only on a server, never in the client bundle or the repository.
- Host tokens (Vercel, Netlify, Cloudflare), database passwords and webhook signing secrets
  are secrets.
- Provider terms and key names change; check the provider's current documentation when a
  document names a specific key.

## Baseline to set up before any code

Ask once, then write after the usual confirmation:

1. `.gitignore` covers at least: `.env`, `.env.*` with `!.env.example`, `*.pem`, `*.key`,
   `*.p12`, `credentials*.json`, `service-account*.json`, local tool folders that hold
   tokens, and build output. If a `.gitignore` exists, add only what is missing.
2. `.env.example` lists every variable the project needs, by name, with an empty or
   placeholder value and a one-line comment saying where the real value comes from and
   whether it is public. See `${CLAUDE_PLUGIN_ROOT}/templates/env.example`.
3. The documents say where each secret is set; they never contain one.
4. Check that the ignore rules work: `git check-ignore .env.local` should print the path.
   Run it as its own command.

## What the plugin enforces, and what it does not

The plugin ships a guard (`hooks/secret_guard.py`) that runs before Write, Edit, Read and
Bash calls. It blocks: a secret written into a file git does not ignore, reading secret files,
`git add` of secret files, a `git commit` that adds something that looks like a secret, and
secrets on a command line. It only recognises well-known, high-confidence formats. It does not
see commits you make yourself outside Claude Code, secrets in formats it does not know,
or reads through other tools. It parses shell commands (separators, substitutions, redirects,
git's global options, interpreter one-liners) but a shell can always be made to read a file in
a way no simple parser predicts, so a determined bypass exists. It is a seat belt, not a vault.

So also: turn on secret scanning on the remote (availability and cost depend on the host and
the plan; check), and consider a pre-commit scanner such as gitleaks for your own commits. The
user installs it; this plugin does not install tools.

Set `KICKSTART_SECRET_GUARD=off` to switch the guard off for a session.

## If a secret was committed

Treat it as leaked. Rotate the value first; removing it from history comes second and does
not undo the exposure. Do not rewrite history or force-push without the user asking.
