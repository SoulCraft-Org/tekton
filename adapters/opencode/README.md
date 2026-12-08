# OpenCode Desktop and CLI Adapter

Configure OpenCode Desktop and CLI with shared `AGENTS.md` rules, flat progressive Tekton skills, open-weight model lanes, and loopback browser MCP.

```mermaid
flowchart LR
  I["node tools/install.mjs --clients opencode"] --> S["~/.config/opencode/skills/"]
  I --> M["~/.config/opencode/opencode.json (mcp)"]
  R["~/.config/opencode/AGENTS.md"] --> OC["OpenCode Desktop & CLI"]
  S & M --> OC --> GH["GitHub Draft PR + Pinned SHA Merge"]
```

## Config Paths

| Surface | Global Path | Project Path |
| --- | --- | --- |
| Rules | `~/.config/opencode/AGENTS.md` | `AGENTS.md` |
| Skills | `~/.config/opencode/skills/<name>/SKILL.md` (also `~/.agents/skills/`) | `.opencode/skills/` or `.agents/skills/` |
| MCP & Permissions | `~/.config/opencode/opencode.json` (`mcp` + `permission`) | `opencode.json` |
| Local Telemetry | `~/.local/share/opencode/opencode.db` | N/A |

## Quick Setup

```bash
node tools/install.mjs --clients opencode --with-browser-mcp
```

- Keep API keys out of `opencode.json`; inject them via OS Keychain or provider auth.
- Open PRs as drafts (`gh pr create --draft`), run single-file tests locally before push, and squash-merge at the reviewed SHA (`--match-head-commit`).
