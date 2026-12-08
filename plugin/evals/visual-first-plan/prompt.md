---
max_turns: 8
allowed_tools: [Read, Glob, Grep, Skill]
---

Turn this 3-paragraph rollout note into a visual-first plan for an autonomous deployment pipeline: Stage 1 runs lint and unit tests (takes 2 min, 98% pass rate). Stage 2 opens a draft PR and gets one fresh AI review (takes 4 min). Stage 3 squash-merges at the reviewed SHA and deploys to Cloudflare Workers (takes 1 min, $0 overage cap). Delete any mention of our old manual FTP archive step.
