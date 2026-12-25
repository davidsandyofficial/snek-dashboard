---
name: snek-ui-and-pwa-qa
description: >-
  Use this skill whenever editing index.html, sw.js, assets/style.css, layout/widget
  dragging, charts, share cards, themes, or mobile navigation in snek-dashboard.
---

# SNEK Dashboard UI, Layout & PWA Craft (`snek-ui-and-pwa-qa`)

## Architectural Invariants
1. **Zero-Build Static Shell**: Keep everything vanilla HTML/CSS/JS with zero build step. If you add, rename, or change any shell file in `assets/` or `index.html`, bump `const CACHE = "snek-shell-v<N+1>"` in `sw.js` and ensure every path in `SHELL` exists on disk.
2. **Backwards-Compatible Local State**:
   - Preserve `localStorage` schemas for `snek-layout` (including keeping the `"Built by @DavidSandy"` card pinned by default and shrinking—not hiding—on `"Not now"`), `snek-ind`, tracked wallets, and `#cfg=` / `#layout=` share links (incoming config links must always prompt before overwriting user state).
3. **Motion & Performance Floor**:
   - Throttle all scroll/pointer handlers via `requestAnimationFrame` with `{ passive: true }` where possible.
   - Respect `prefers-reduced-motion` and `Settings -> Effects & animations` (disable tilt, parallax, confetti, and rolling animations cleanly).
   - Never trigger auto-reload while the user is mid-drag, inside the layout editor, or typing in an input.
4. **Brand & Legal Compliance**:
   - Retain the fan-made / unofficial non-affiliation label (`Not affiliated with or endorsed by SNEK`, `Not financial advice`) across the UI and generated `1200x675` canvas share cards, plus TradingView Lightweight Charts attribution.

## Mandatory Dual-Viewport Verification
1. Run `./.agents/scripts/verify.sh`.
2. Serve locally (`python3 -m http.server 8123`) and visually inspect:
   - **Mobile (`390x844`)**: 1-column full-width cards, 5-target bottom bar (`Overview`, `Chart`, `Wallets`, `Trades`, `More`), `>= 44px` tap targets, zero horizontal overflow, vertical page scroll preserved while inspecting charts.
   - **Desktop (`1440x900`)**: 12-column grid resize snapping (`3`–`12` cols, `10px` height steps), spotlight/glass polish, and zero console errors across Dark, Light, OLED, and SNEK themes.
