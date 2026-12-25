# SNEK Dashboard — Agent Instructions (`AGENTS.md`)

> Keep under 60 lines (20k-token rules budget). Deep domain SOPs live in `.agents/skills/`.

## Architecture & Separation of Concerns
- `index.html`, `s/*.html`, `manifest.webmanifest`, `sw.js` — Static GitHub Pages PWA shell (`sw.js` caches `SHELL` only; never cache `assets/snapshot.json` or live API responses).
- `assets/{app,live,history,indicators,wallets,phist,layout,settings,share,fx,extras}.js` & `assets/style.css` — Zero-build vanilla JS & CSS (`assets/vendor/` holds pinned Lightweight Charts, SortableJS, and d3-hierarchy + licenses).
- `scripts/{update_snapshot,update_history}.py` & `.github/workflows/` — Python 3.12 updaters maintaining `assets/snapshot.{json,js}` (30m) and append-only 500-candle chunks in `assets/history/<interval>/` (daily).
- `assets/labels.json` — Publicly sourced top-holder labels (every entry requires a verified public source).

## Verification Commands
- `./.agents/scripts/verify.sh` — Mandatory check (`node --check` on all JS, `py_compile` on Python scripts, JSON & `sw.js` `SHELL` path integrity, safety & attribution checks; enforced by `.agents/hooks.json` `Stop` hook).
- Visual QA — Render via local static server (`python3 -m http.server`) and inspect both desktop (`1440x900`, 12-col grid) and mobile (`390x844`, 5-tab bottom bar, `>=44px` tap targets) with zero console errors.

## Model & Skill Routing
| Task | Model / Skill | Mode |
|---|---|---|
| Architecture, complex wallet/PnL math, debugging | `Orchestrator` (`Gemini 4 Neon High` -> `Gemini Helium High`) | Auto-handoff |
| Daily JS/CSS/Python edits & widget polish | `Gemini 4 Neon` (`Medium`) + `snek-ui-and-pwa-qa` | Single session |
| Feed rate-limits, IndexedDB, or candle updaters | `Gemini 4 Neon` (`Medium`/`High`) + `snek-feeds-and-history` | Single session |
| UI craft & cold-eyes adversarial diff review | `anti-slop-ui-ratchet` + `cross-lab-review` (Claude Opus / Codex) | Adversarial pass |

## Non-Negotiable Rules
1. **Read-only & zero-build**: Never add npm build steps/bundlers, wallet connections, transaction signing, seed inputs, ads, or trackers.
2. **Never truncate history or interpolate prices**: `assets/history/` is strictly append/merge-only; missing historical price days must remain uninterpolated with explicit gap reasons.
3. **Preserve SW & legal invariants**: Bump `CACHE` in `sw.js` whenever shell assets change, keep every `SHELL` entry valid on disk, and keep the fan-made non-affiliation disclaimer + TradingView attribution intact.
