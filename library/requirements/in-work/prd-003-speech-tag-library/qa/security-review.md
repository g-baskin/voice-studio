# Security review — PRD-003 speech tag library (Ship Gate 1)

Scope: `git diff feature/desktop-ui-redesign` plus untracked files. Local loopback FastAPI app + plain JS.

## Verdict: pass — no medium-or-higher findings, no code changes made

## Findings

### Low
- `src/naturalvoice/tags_api.py:52` — preview 503 includes the exception text (`{e}`), which may expose local paths. Only reachable from loopback/same-origin (`local_request` router dependency), so impact is minimal. Optional: return a generic message and log the detail.
- `src/naturalvoice/tags_api.py:43` — every preview runs a full TTS render with no rate limit. Inputs are bounded (voice ≤60, tag ≤40 and must resolve to a known tag, text ≤500) and the endpoint is local only, so this is accepted.
- `src/naturalvoice/scriptgen.py:339` — tags the LLM produces are only filtered against the allow-list when `emotion_tags` is on. When it's off, unknown bracket text passes through to the script. The tag parser treats unknown tags safely (they're not executed), so this is about output quality, not security.

### Verified OK
- Voice id: `_voice` checks it against `studio.VOICE_ID` before any use (`tags_api.py:16`). Tag ids resolve against the fixed catalog.
- Cache paths (`tag_sounds.py` `_reference`, `stock_sound`, `cache_key`): file names are SHA-256 hex digests, so voice and tag ids never reach the filesystem path, which rules out traversal. Writes go to a uuid temp file followed by `replace` (atomic). Before any engine call, the tag must be in `clone.EMOTION_TAGS`. The clone worker gets a JSON request, not a shell command.
- Regex DoS: `parse_tagged` on 50,000-char adversarial inputs (`[`×50k, `[a`×25k, `[pause 1`×6k, `a.`×25k, 39-char tag bodies, `[laugh] `×6k, plain words) took ≤0.1 s each. `TAG` is length-bounded and has no nested quantifiers.
- `engines/media/worker.py` transcribe: the app supplies the path (a temp PCM file written by `sample_library.py`), not the user. It requires PCM16 and caps length at 121 s.
- `scripts/download_media_models.py`: pinned ASR URL with SHA-256 check, a size cap (120 MB), and extraction of named members only via `getmember`/`extractfile` to fixed output names. Archive paths are never used, so tar traversal is not possible.
- `rewrite.py` naturalize: `strip_unlisted_tags` keeps only tags from the original text plus the allow-list.
- Web JS: no new `innerHTML` in `studio.js` / `voicelab.js` diffs.
- Docs and PRD files: no absolute local paths or secrets found (grep for `/Users/`, key patterns).
- Dependency files unchanged: package.json, package-lock.json, pyproject.toml, uv.lock, engines/*/pyproject.toml, engines/*/uv.lock.

## Checks
- `npm run check`: pass.
- Fast tests (`pytest -m 'not slow'`): 210 passed, 3 skipped, 66 deselected (exit 0).
