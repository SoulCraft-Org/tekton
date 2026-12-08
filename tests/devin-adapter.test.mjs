// Validates the Devin Desktop/CLI/Cloud adapter templates, PreToolUse safety guard, and plugin manifest.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

const ROOT = fileURLToPath(new URL('..', import.meta.url));
const DEVIN_DIR = join(ROOT, 'adapters', 'devin');
const CONFIG_FILE = join(DEVIN_DIR, 'config.template.json');
const MCP_FILE = join(DEVIN_DIR, 'mcp_config.template.json');
const SCRIPT_FILE = join(DEVIN_DIR, 'scripts', 'safety_guard.py');
const README_FILE = join(DEVIN_DIR, 'README.md');
const MANIFEST_FILE = join(ROOT, 'plugin', '.devin-plugin', 'plugin.json');

test('devin safety_guard: --self-test passes all cases cleanly', () => {
  const out = execFileSync('python3', ['-I', SCRIPT_FILE, '--self-test'], { encoding: 'utf8' });
  assert.match(out, /\b27\/27 ok\b/);
});

test('devin adapter templates: valid JSON, smart mode, clean isolation, no personal paths or em dashes', () => {
  const cfgRaw = readFileSync(CONFIG_FILE, 'utf8');
  const mcpRaw = readFileSync(MCP_FILE, 'utf8');
  const readmeRaw = readFileSync(README_FILE, 'utf8');
  const scriptRaw = readFileSync(SCRIPT_FILE, 'utf8');
  const manifestRaw = readFileSync(MANIFEST_FILE, 'utf8');

  const cfg = JSON.parse(cfgRaw);
  const mcp = JSON.parse(mcpRaw);
  const manifest = JSON.parse(manifestRaw);

  assert.equal(cfg.permission_mode, 'smart');
  assert.equal(cfg.read_config_from.agents_standard, true);
  assert.equal(cfg.read_config_from.claude, false);
  assert.equal(cfg.hooks.PreToolUse[0].matcher, 'read|edit|write|exec');
  assert.ok(cfg.permissions.deny.includes('Exec(gh pr merge --admin)'));
  assert.ok(cfg.permissions.deny.includes('Read(/**/.env)'));
  assert.equal(mcp.mcpServers['chrome-devtools'].command, 'npx');
  assert.equal(manifest.name, 'tekton');
  assert.equal(manifest.license, 'Apache-2.0');

  const homeRe = /\/Users\/(?!example\b)[A-Za-z0-9._-]+/i;
  for (const text of [cfgRaw, mcpRaw, readmeRaw, scriptRaw, manifestRaw]) {
    assert.ok(!text.includes('\u2014'), 'no em dash');
    assert.ok(!/ \u2013 /.test(text), 'no spaced en dash');
    assert.doesNotMatch(text, homeRe);
  }
});
