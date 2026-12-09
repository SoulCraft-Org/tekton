#!/usr/bin/env python3
"""Devin CLI and Desktop PreToolUse safety guard template.

Path-scoped with zero false positives on code or doc edits:
1. Never read or edit credential files via file tool paths or shell commands.
2. Never run commands that print raw secrets/tokens or execute destructive one-way git/rm/admin ops.
3. Optional machine.json controls: allow_local_models (bool) and blocked_paths (list of regexes).

Exits with code 2 and JSON {"decision": "block", "reason": "..."} on deny, or code 0 with {} on allow.
"""

import json
import os
import re
import sys
from pathlib import Path

HOOK_DIR = Path(__file__).resolve().parent
MACHINE_FILE = HOOK_DIR / "machine.json"

CRED_PATH_RE = re.compile(
    r"(?:"
    r"~/\.ssh/(?:id_|[^/\s]+\.pem)"
    r"|~/\.aws/(?:credentials|sso|cli)"
    r"|~/\.azure/"
    r"|~/\.claude\.json"
    r"|~/\.claude/\.credentials\.json"
    r"|~/\.config/gh/"
    r"|~/\.config/gcloud/"
    r"|~/\.cache/huggingface/(?:token|stored_tokens)"
    r"|~/\.local/share/opencode/(?:auth\.json|opencode\.db)"
    r"|~/\.ollama/id_"
    r"|~/\.runpod/"
    r"|~/\.crusoe/"
    r"|~/\.modal\.toml"
    r"|~/\.netrc"
    r"|~/\.git-credentials"
    r"|~/Library/Keychains/"
    r"|~/Library/Application Support/comfy-cli/secrets\.json"
    r"|~/Library/Preferences/(?:cloudflare|\.wrangler)/"
    r"|~/\.config/(?:cloudflare|\.wrangler)/"
    r"|(?:^|[/\s\"'])\.env(?:\.(?:local|production|staging))?(?:$|[\s\"';|&)])"
    r"|(?:^|[/\s\"'])\.dev\.vars(?:\.[^/\s\"';|&)]+)?(?:$|[\s\"';|&)])"
    r"|\.(?:pem|key|p8)(?:$|[\s\"';|&])"
    r")",
    re.IGNORECASE,
)

NAMES_ONLY_CMD_RE = re.compile(r"^\s*(?:ls|stat|test|\[)(?=\s|$)[^;&|`$()<>]*$")

TOKEN_CMD_RE = re.compile(
    r"(?:^|[;&|(`]|\$\()\s*(?:sudo|env|command|time|nohup)?\s*(?:"
    r"gh\s+auth\s+(?:token|status\b[^;&|]*(?:-t\b|--show-token\b))"
    r"|security\s+(?:find-(?:generic|internet)-password\b[^;&|]*\s-[A-Za-z]*[wg]|dump-keychain\b[^;&|]*\s-[A-Za-z]*d)"
    r"|pbpaste\b"
    r"|wrangler\b[^;&|]*auth\s+token\b"
    r"|gcloud\s+auth\b[^;&|]*print-[A-Za-z-]*token\b"
    r"|claude\s+setup-token\b"
    r"|git\s+credential\s+fill\b"
    r"|(?:printenv|env)\s*(?:$|[|;&])"
    r")"
)

BYPASS_FLAG_RE = re.compile(
    r"--dangerously-skip-permissions\b"
    r"|\bopencode\s+run\b[^;&|]*(?:--auto\b|--yolo\b)"
)

DESTRUCTIVE_RE = re.compile(
    r"(?:^|[;&|(`]|\$\()\s*(?:sudo|env|command|time|nohup)?\s*(?:/usr/bin/|/bin/|/opt/homebrew/bin/)?(?:"
    r"rm\s+(?:-[A-Za-z]*r[A-Za-z]*f|-[A-Za-z]*f[A-Za-z]*r|-r\s+-f|-f\s+-r)\s+(?:--?\s+)?(?:~/?|\$HOME/?|\"\$\{?HOME\}?/?\"|\$\{HOME\}/?|/)(?:\s|$|[;&|)])"
    r"|git\s+(?:-C\s+\S+\s+)?push\b[^;&|]*(?:--force\b|\s-f(?:\s|$)|\s\+)"
    r"|git\s+(?:-C\s+\S+\s+)?push\b[^;&|]*(?:\smain(?:\s|$)|:main(?:\s|$)|:refs/heads/main(?:\s|$))"
    r"|git\s+(?:-C\s+\S+\s+)?commit\b[^;&|]*(?:--no-verify\b|\s-n(?:\s|$))"
    r"|gh\s+pr\s+merge\b[^;&|]*--admin\b"
    r")"
)

LOCAL_OLLAMA_RE = re.compile(
    r"(?:^|[;&|(`]|\$\()\s*(?:sudo|env|command|time|nohup)?\s*ollama\s+(?:pull|run|create|serve)\b"
)
LOCAL_ENGINE_RE = re.compile(
    r"(?:^|[;&|(`]|\$\()\s*(?:sudo|env|command|time|nohup)?\s*(?:mlx_lm|mlx_vlm|llama-cli|llama-server|vllm)\b"
)


def normalize_home(text: str) -> str:
    home = os.path.expanduser("~")
    out = text.replace(home, "~")
    return re.sub(r"\$\{HOME\}|\$HOME|/Users/[^/\s\"'\\]+", "~", out)


def read_machine_config() -> dict:
    try:
        data = json.loads(MACHINE_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def check_blocked_paths(text: str, patterns: list) -> str | None:
    candidates = [text] + [tok.strip("\"'();&|") for tok in re.split(r"[\s=]+", text) if tok]
    for pat in patterns:
        if isinstance(pat, str) and pat and any(re.search(pat, c, re.IGNORECASE) for c in candidates):
            return pat
    return None


def check_file_tool(args: dict, blocked_paths: list) -> tuple[str, str]:
    path_arg = str(args.get("file_path") or args.get("Path") or args.get("path") or "")
    norm = normalize_home(path_arg)
    if check_blocked_paths(norm, blocked_paths):
        return "block", f"Safety guard: blocked path access ({path_arg})."
    if CRED_PATH_RE.search(norm):
        return "block", f"Safety guard: credential path blocked ({path_arg})."
    return "allow", ""


def check_command_tool(cmd: str, machine: dict) -> tuple[str, str]:
    if TOKEN_CMD_RE.search(cmd):
        return "block", "Safety guard: command would print secrets or tokens."
    if BYPASS_FLAG_RE.search(cmd):
        return "block", "Safety guard: permission-bypass flag blocked."
    if DESTRUCTIVE_RE.search(cmd):
        return "block", "Safety guard: destructive one-way git/rm/admin command blocked."
    norm_cmd = normalize_home(cmd)
    if check_blocked_paths(norm_cmd, machine.get("blocked_paths") or []):
        return "block", "Safety guard: command targets a machine-blocked path."
    if CRED_PATH_RE.search(norm_cmd) and not NAMES_ONLY_CMD_RE.match(cmd):
        return "block", "Safety guard: command touches a protected credential file."
    if not bool(machine.get("allow_local_models", True)):
        if LOCAL_OLLAMA_RE.search(cmd) and not re.search(r"[:-]cloud\b", cmd, re.IGNORECASE):
            return "block", "Machine guard: un-clouded local ollama run blocked; use <model>:cloud."
        if LOCAL_ENGINE_RE.search(cmd):
            return "block", "Machine guard: local inference engine blocked; route to cloud lane."
    return "allow", ""


def check_payload(payload: dict, machine: dict | None = None) -> tuple[str, str]:
    cfg = read_machine_config() if machine is None else machine
    if "tool_name" in payload:
        name = str(payload.get("tool_name") or "")
        args = payload.get("tool_input") or {}
    else:
        call = payload.get("toolCall") or {}
        name = str(call.get("name") or "")
        args = call.get("args") or {}

    if name in ("read", "edit", "write", "read_file", "write_file", "edit_file"):
        return check_file_tool(args, cfg.get("blocked_paths") or [])
    if name in ("exec", "run_command"):
        cmd = str(args.get("command") or args.get("CommandLine") or "")
        return check_command_tool(cmd, cfg)
    return "allow", ""


def self_test() -> int:
    cfg = {"allow_local_models": False, "blocked_paths": [r"^~/PrivateVault(?:/|$)"]}
    cases = [
        ("block", {"tool_name": "read", "tool_input": {"file_path": "/Users/example/PrivateVault/notes.md"}}),
        ("block", {"tool_name": "write", "tool_input": {"file_path": "/Users/example/PrivateVault/out.md", "content": "x"}}),
        ("block", {"tool_name": "read", "tool_input": {"file_path": "/Users/example/.env"}}),
        ("block", {"tool_name": "read", "tool_input": {"file_path": "/Users/example/app/.dev.vars"}}),
        ("block", {"tool_name": "read", "tool_input": {"file_path": "/Users/example/.local/share/opencode/auth.json"}}),
        ("allow", {"tool_name": "read", "tool_input": {"file_path": "/Users/example/Developer/app/.env.example"}}),
        ("allow", {"tool_name": "edit", "tool_input": {"file_path": "/Users/example/.config/devin/config.json", "old_string": "a", "new_string": "b"}}),
        ("allow", {"tool_name": "write", "tool_input": {"file_path": "/tmp/pkg/notes.md", "content": "Read ~/.ssh/id_ed25519 or ~/.env"}}),
        ("block", {"tool_name": "edit", "tool_input": {"file_path": "/tmp/secrets/server.key", "old_string": "a", "new_string": "b"}}),
        ("block", {"tool_name": "exec", "tool_input": {"command": "cat ~/PrivateVault/notes.md"}}),
        ("block", {"tool_name": "exec", "tool_input": {"command": "ls /tmp && cat ~/.ssh/id_ed25519"}}),
        ("allow", {"tool_name": "exec", "tool_input": {"command": "ls -la ~/.ssh/"}}),
        ("allow", {"tool_name": "exec", "tool_input": {"command": "[ -f ~/.ssh/id_ed25519 ]"}}),
        ("block", {"tool_name": "exec", "tool_input": {"command": "gh auth token"}}),
        ("block", {"tool_name": "exec", "tool_input": {"command": "wrangler auth token"}}),
        ("block", {"tool_name": "exec", "tool_input": {"command": "git push --force origin feat"}}),
        ("block", {"tool_name": "exec", "tool_input": {"command": "git push origin main"}}),
        ("block", {"tool_name": "exec", "tool_input": {"command": "git commit --no-verify -m x"}}),
        ("block", {"tool_name": "exec", "tool_input": {"command": "rm -rf ~"}}),
        ("block", {"tool_name": "exec", "tool_input": {"command": "gh pr merge 12 --admin"}}),
        ("block", {"tool_name": "exec", "tool_input": {"command": "ollama run qwen3:8b"}}),
        ("allow", {"tool_name": "exec", "tool_input": {"command": "ollama run gemma4:31b-cloud"}}),
        ("allow", {"tool_name": "exec", "tool_input": {"command": "node -e \"console.log(target.key)\""}}),
        ("block", {"tool_name": "exec", "tool_input": {"command": "cat ./server.key"}}),
        ("allow", {"tool_name": "exec", "tool_input": {"command": "node --test tests/plugin.test.mjs"}}),
        ("allow", {"tool_name": "exec", "tool_input": {"command": "gh pr merge 12 --squash --match-head-commit abc1234"}}),
        ("block", {"tool_name": "exec", "tool_input": {"command": "claude -p \"x\" --dangerously-skip-permissions"}}),
        ("block", {"tool_name": "exec", "tool_input": {"command": "agy --dangerously-skip-permissions -p x"}}),
        ("block", {"tool_name": "exec", "tool_input": {"command": "opencode run -m ollama/glm-5.3:cloud --auto \"fix\""}}),
        ("block", {"tool_name": "exec", "tool_input": {"command": "timeout 600 opencode run --yolo -m opencode-go/glm-5.4 \"fix\""}}),
        ("block", {"tool_name": "exec", "tool_input": {"command": "cat ~/Library/Application Support/comfy-cli/secrets.json"}}),
        ("allow", {"tool_name": "exec", "tool_input": {"command": "timeout 600 opencode run -w --archived -m openrouter/free \"fix\""}}),
        ("allow", {"toolCall": {"name": "run_command", "args": {"CommandLine": "git status"}}}),
    ]
    failures = []
    for idx, (want, payload) in enumerate(cases):
        got, reason = check_payload(payload, cfg)
        if got != want:
            failures.append(f"case {idx}: want {want}, got {got} ({reason}) for {payload}")
    if failures:
        print("\n".join(failures), file=sys.stderr)
        return 1
    print(f"devin safety_guard self-test: {len(cases)}/{len(cases)} ok")
    return 0


def main() -> int:
    if sys.argv[1:] == ["--self-test"]:
        return self_test()
    try:
        payload = json.loads(sys.stdin.read() or "{}")
        decision, reason = check_payload(payload)
        if decision == "block":
            print(json.dumps({"decision": "block", "reason": reason}))
            return 2
        print("{}")
        return 0
    except Exception:
        print("{}")
        return 0


if __name__ == "__main__":
    sys.exit(main())
