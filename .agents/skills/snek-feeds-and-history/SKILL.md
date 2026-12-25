---
name: snek-feeds-and-history
description: >-
  Use this skill whenever modifying live WebSocket/REST market feeds, wallet/PnL
  calculations, IndexedDB caching, assets/labels.json, or Python snapshot/candle
  updater scripts in snek-dashboard.
---

# SNEK Live Feeds, Wallet PnL & History Updaters (`snek-feeds-and-history`)

## Keyless Rate-Limit & Resilience Rules (`assets/live.js`, `assets/wallets.js`, `assets/phist.js`)
1. **Strict Free-Tier Budgets**:
   - All browser feeds must remain 100% keyless, pause polling/timers when `document.hidden` is true, and resume with exponential backoff (`2s` -> `60s` for WebSockets).
   - **GeckoTerminal**: Space requests `>= 4s` apart and enforce the rolling hard cap of `<= 7 req/min` per visitor (free tier is ~10/min/IP).
   - **DexScreener**: Keep as `0 req/min` fallback only when DexHunter fails.
   - **Koios**: Browser CORS blocks bulk enrichment on Koios keyless tier—keep top-holder 24h enrichment in `scripts/update_snapshot.py` (GitHub Actions) and use Yoroi's public backend + Handle.me for browser wallet history/staking.
2. **Portfolio History & PnL Accounting (`assets/phist.js`)**:
   - **Zero price interpolation**: Any day missing a price for an enabled held token must emit no portfolio total and list the gap reason explicitly.
   - Rebuild historical daily balances backwards from current on-chain balance by undoing transactions (skipping failed script txs), and top up incrementally in IndexedDB from the newest chain anchor.
3. **Python Updaters (`scripts/update_snapshot.py`, `scripts/update_history.py`)**:
   - `update_snapshot.py` must preserve the previous section value from `load_prev()` whenever an upstream endpoint fails so `assets/snapshot.{json,js}` never goes blank.
   - `update_history.py` must **never truncate or drop existing candles** in `assets/history/<interval>/` (`500`-candle chunks `[time, open, high, low, close, volumeUSD, source]`, where `source 0` = on-chain Minswap DEX wins over `source 1` = Gate.io CEX).
4. **Community Labels (`assets/labels.json`)**:
   - Zero guessed wallet identities: every entry in `assets/labels.json` requires a verifiable public source.

## Verification
- Always run `./.agents/scripts/verify.sh` after editing any JS feed or Python script.
