// One-shot bootstrap retry2 (2026-12-24): runs the resources/ -> mods/
// unification script, which rewrites this file with the real
// generator before committing. See commit history if this remains.
const { execFileSync } = require('child_process');
execFileSync('python3', ['unify-mods.py'], { stdio: 'inherit' });
