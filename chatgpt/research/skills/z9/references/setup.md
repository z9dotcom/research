# Installing z9 into a project or Codex setup

Templates live in this skill's `assets/` folder. Before writing anything, list the changes for the user; never overwrite an existing file — merge.

## 1. Custom agents
Copy the four files from `assets/codex-agents/` to:
- `~/.codex/agents/` — personal, available in every project (recommended), or
- `<project>/.codex/agents/` — this project only.

| File | Model | Effort | Role |
|---|---|---|---|
| `z9_builder.toml` | `gpt-6-luna` | high | one implementation subtask within owned files |
| `z9_researcher.toml` | `gpt-6-luna` | high | one research lane, sourced findings, read-only |
| `z9_specialist.toml` | `gpt-6.2-sol` | high | judgment-heavy work and escalations |
| `z9_editor.toml` | `gpt-6-luna` | high | writing mode: rewrites one document or section, gated by `scripts/tells.py` |

If a file with the same name exists, show the difference and ask before replacing it. If the user's plan or client doesn't offer one of these models, swap in the closest model from their picker and keep the same roles. Agent files can't create a separate read-only sandbox — the researcher stays read-only by instruction; sandbox and approvals come from the main session.

## 2. AGENTS.md
Append `assets/agents-md-section.md` to `<project>/AGENTS.md` (create it if missing). If a z9 section already exists, update it in place.

## 3. Config (optional — ask first)
Merge `assets/config.toml` into `~/.codex/config.toml` or `<project>/.codex/config.toml`:

| Key | Value | Effect |
|---|---|---|
| `agents.max_concurrent_threads_per_session` | `8` | lets a full z9 wave run at once |
| `agents.default_subagent_model` | `gpt-6-luna` | subagents default to the cheap fast model instead of inheriting the planner's |
| `agents.default_subagent_reasoning_effort` | `high` | OpenAI's recommended starting effort for Luna |

Keep every existing key; if one of these already has a different value, ask which to keep. Project config only loads for trusted projects.

## 4. Lessons file
Create `<project>/.z9/lessons.md` with a one-line header (`# z9 lessons for this project — edited by z9's RETRO step, safe to edit by hand`). Ask whether `.z9/` should be committed (team lessons) or git-ignored (personal).

## 5. Confirm
Tell the user what was added and where, that Codex picks up new skills/agents automatically (restart if something doesn't appear), and end with: "`$z9 <big task>` to run it, `$z9` alone for the guide."
