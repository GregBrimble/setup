---
name: mise-setup
description: Maintain Greg's Mac setup using mise bootstrap, tracked dotfiles, and native age encryption. Use for changes to the personal setup repository or its recovery and publishing workflow.
---

# Mac setup with mise

Edit live files: `~/.config/mise/`, `~/setup.sh`, and the paths declared in
`[dotfiles]`. mise captures them into its Git history; this is not a conventional
checkout. The public origin is `GregBrimble/setup`; the bare repository is
`~/.local/state/mise/history/repo.git`.

Shared declarations live in `config.toml`; `config.cloudflare.toml` adds work
setup. `config.bootstrap.toml` defines prompts. Use `~/setup.sh` for full setup:
it selects profiles and handles prerequisites and recovery. Prefer targeted
commands when validating changes; full bootstrap includes authentication,
downloads, and System Settings automation. Inspect installed CLI help rather
than guessing subcommands.

Use additive blocks for shared Git/SSH files and merges for application-owned
configuration. Keep generated state out of tracking. `config.local.toml` is
machine-local; its omission warning is expected.

Private plaintext lives in `~/.local/share/private-assets/`, declared
`encrypt = true`. Saved contents are encrypted; filenames remain public.
The untracked local identity is `~/.local/share/mise/private-assets/identity.txt`.
Recover it with `mise run private:unlock` using the passphrase-encrypted,
tracked `~/.config/mise/private-identity.age`. Never include the plaintext
identity in history or request the passphrase in chat.

Edits save automatically; `mise dot save` checkpoints explicitly. Publishing is
manual: run `mise dot sync` only when requested. `mise dot pull` applies fetched
changes. Inspect secret warnings before overriding them; removing a plaintext
secret from today's file does not remove saved versions.
