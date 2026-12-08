# GitHub Copilot Desktop and CLI Adapter

Configure GitHub Copilot Desktop and CLI with portable `AGENTS.md` instructions, flat progressive Tekton skills, and loopback browser MCP.

```mermaid
flowchart LR
  I["node tools/install.mjs --clients github-copilot"] --> S["~/.copilot/skills/"]
  I --> M["~/.copilot/mcp-config.json"]
  R["~/.copilot/copilot-instructions.md"] --> CP["GitHub Copilot Desktop & CLI"]
  S & M --> CP --> GH["GitHub Draft PR + Pinned SHA Merge"]
```

## Config Paths

| Surface | Global Path | Project Path |
| --- | --- | --- |
| Instructions | `~/.copilot/copilot-instructions.md` | `AGENTS.md` & `.github/copilot-instructions.md` |
| Skills | `~/.copilot/skills/<name>/SKILL.md` | `.github/skills/<name>/SKILL.md` |
| MCP Servers | `~/.copilot/mcp-config.json` (`mcpServers`, `type: "local"`, `tools: ["*"]`) | `.github/mcp.json` or `.mcp.json` |
| Local Telemetry | `~/.copilot/session-store.db` | N/A |

## Quick Setup

```bash
node tools/install.mjs --clients github-copilot --with-browser-mcp
```

- Never commit credentials in `.github/mcp.json`; reference `${VAR}` environment variables instead.
- Open PRs as drafts (`gh pr create --draft`), verify single-file tests before push, and squash-merge only at the reviewed head SHA (`--match-head-commit`).
