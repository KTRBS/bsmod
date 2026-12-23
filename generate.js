// One-shot bootstrap (2026-12-24): runs move-legacy.py, which
// restores the real generator before committing.
const { execFileSync } = require('child_process');
const fs = require('fs');
try {
  execFileSync('python3', ['move-legacy.py'], { stdio: 'pipe' });
} catch (e) {
  const out = [e.stdout, e.stderr].filter(Boolean).map(String).join('\n');
  fs.writeFileSync('mods/unify-error.txt', out || String(e));
  console.error(out);
}
