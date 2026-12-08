---
name: visual-first
description: Turns plans, docs, apps, and reports into colorful visual-first artifacts with tables, charts, diagrams, metrics, and interactive HTML while cutting extra text and deleting obsolete files.
compatibility: Works across Devin, OpenCode, GitHub Copilot, Antigravity, Zed, Goose, and Claude with no required CLI. Interactive HTML previews open via local browser or Cloudflare Pages.
---

# Visual First

Lead every plan, doc, app, page, and report with visuals. Keep prose minimal and delete what is obsolete instead of archiving it.

Requires no CLI or external CDN; uses inline Markdown tables, Mermaid diagrams, Unicode gauges, and self-contained HTML/SVG.

```mermaid
flowchart LR
  I[Idea or Doc] --> V[Visual First<br/>Charts · Maps · Tables · HTML] --> C[Cut Extra Words] --> D[Delete Obsolete Files]
```

## Visual Surface Matrix

| Artifact | Primary Visuals | Style Contract |
| --- | --- | --- |
| Plan or Status | Colorful Mermaid (`flowchart`, `pie`, `gantt`), KPI table, bar gauges (`█████████░ 90%`), confidence scores | White background (`#FFFFFF`), rich high-contrast colors (`>= 4.5:1`), tabular numbers |
| Architecture / Process / Org / Repo Map | Mermaid `flowchart TB/LR` with `classDef` fills or inline SVG | Clear icons/symbols, directional flow, one-line captions |
| App / Dashboard / Page | Self-contained HTML/CSS/JS with interactive tabs, filters, buttons, and SVG charts | Zero external CDN failures, safe DOM `textContent`, `prefers-reduced-motion` guard |
| Media (Images / Video / 3D) | Cloud GPU generators (FIBO, LTX, Meshy, Comfy Cloud) | Route heavy GPU renders to cloud lanes, never local low-RAM laptops |

## Hard Editing Rules

| Rule | Do |
| --- | --- |
| Visual before text | Open every section with a diagram, chart, KPI strip, or table |
| Short plain sentences | One idea per sentence under 30 words; zero em dashes or spaced en dashes |
| Consolidate first | Edit and merge overlapping prose before creating new files |
| Delete, never archive | Remove superseded docs and unused assets cleanly; never add `archive/` folders |
