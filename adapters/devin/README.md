# Devin Desktop, CLI, and Cloud Adapter

Run Tekton across Devin Desktop, Devin CLI, and Devin Cloud with compact `AGENTS.md` rules, progressive skills, clean cross-tool isolation, and a path-scoped `PreToolUse` safety guard.

```mermaid
flowchart LR
  P["plugin/.devin-plugin + skills"] --> DC["Devin Cloud / Desktop / CLI"]
  C["config.template.json (smart + lean deny)"] --> DC
  G["scripts/safety_guard.py (PreToolUse)"] --> DC
  DC --> GH["GitHub Draft PR + CI + Pinned SHA Merge"]
```

## Quick Setup

| Step | Action | Target |
| --- | --- | --- |
| 1 | Copy config template | `~/.config/devin/config.json` (Windows: `%APPDATA%\devin\config.json`) |
| 2 | Copy MCP template | `~/.config/devin/mcp_config.json` |
| 3 | Copy safety guard | `~/.config/devin/hooks/safety_guard.py` (mode `755`) |
| 4 | Install skills (local) | `node tools/install.mjs --clients devin` |
| 5 | Sync to Devin Cloud | `devin auth login && devin plugins install SoulCraft-Org/tekton` |

## Official Marketplace First

Pick plugins from `CognitionAI/devin-marketplace` or verified vendor plugins only.

```mermaid
flowchart LR
  Q["Need a connector"] --> A{"In CognitionAI/devin-marketplace?"}
  A -->|yes| I1["devin plugins install CognitionAI/devin-marketplace#plugins/id"]
  A -->|no| B{"Verified vendor plugin?"}
  B -->|yes| I2["Install vendor plugin"]
  B -->|no| X["Skip: zero unverified wrappers"]
```

| Rule | Why |
| --- | --- |
| Zero unverified wrappers | Provenance beats convenience |
| Zero Docker-only MCPs where local `npx` exists | Fewer moving parts |
| Prefer remote hosted MCP over stdio tokens | No hand-minted secrets |

## Devin Desktop Settings

| Setting | Value | Why |
| --- | --- | --- |
| `devin.cascade.readClaudeCodeConfig` | `false` | No legacy config bleed |
| `devin.acp.preferredAgent` | `"devin-cli"` | One canonical harness |
| `devin.agentNotifications` | `true` | Never miss a blocked worker |
| `devin.disableAutoOpenEditedFiles` | `true` | Keeps the editor quiet during parallel lanes |

## Native Primitive Mapping

| Tekton Skill | Devin Primitive | Behavior |
| --- | --- | --- |
| `plan` | Plan mode, `write_plan`, `run_subagent` | Visual plan first, 1-click approval, parallel isolated workers |
| `merge` | `run_subagent`, `exec` (`gh`, `git`) | Draft PR first (`gh pr create --draft`), fresh independent review at head SHA, squash-merge with `--match-head-commit` |
| `equip` | `devin mcp list`, `read_config_from` | Disables unused third-party tool bleed (`claude: false`, etc.) to cut baseline tokens |
| `find-plugin` | `devin plugins`, web search | Evaluates open-source, MCP, and plugin registries equally |
| `plain-voice` | Direct text transform | Visual-first prose, under 30 words per sentence, zero em dashes |
| `visibility` | `exec` (`gh`, `git`) | Audits repo visibility, private terms, and secret scanning |

## Safety Model

- `permission_mode: "smart"` auto-approves workspace edits and safe commands while checking unfamiliar commands.
- `read_config_from` keeps `agents_standard: true` and `cloud: true` while isolating legacy third-party configs to avoid duplicate skills, hooks, or heavy local MCP servers.
- `scripts/safety_guard.py` inspects only file paths and shell commands (never edit/write content bodies), returning exit code `2` with `{"decision": "block"}` on credential paths, secret printers, destructive one-way git/rm commands, or blocked local models (`machine.json` `allow_local_models: false`).
- `BYPASS_FLAG_RE` blocks permission-bypass flags in any argument order: the `--dangerously-skip-permissions` flag anywhere, and `opencode run` combined with `--auto` or `--yolo`. Normal `opencode run -w --archived` stays allowed. Denylist entries cannot express flag order, so the guard enforces it deterministically.
- A `PostToolUse` hook on `write|edit` can auto-sync visual plan HTML (for example a renderer turning `~/.devin/plans/*.md` into sibling HTML). Keep hook stdout clean JSON and fail open.
