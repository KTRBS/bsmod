// One-shot bootstrap resume2 (2026-12-24): runs the resources/ -> mods/
// unification script, which rewrites this file with the real
// generator before committing. On failure, writes the error to
// mods/unify-error.txt so the auto-commit step publishes it.
const { execFileSync } = require('child_process');
const fs = require('fs');
try {
  execFileSync('python3', ['unify-mods.py'], { stdio: 'pipe' });
} catch (e) {
  const out = [e.stdout, e.stderr].filter(Boolean).map(String).join('\n');
  fs.writeFileSync('mods/unify-error.txt', out || String(e));
  console.error(out);
}
