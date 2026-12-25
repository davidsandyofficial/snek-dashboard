#!/usr/bin/env python3
"""
Antigravity PreToolUse safety hook (protojson stdin/stdout contract).
Note: Non-zero exits fail open in Antigravity user/workspace hooks, so this
script ALWAYS exits 0 and emits explicit {"decision": "deny" | "force_ask" | "allow"}.
"""
import json
import re
import sys

# 1. Hard-block unreviewed outbound outreach / messaging across all channels
OUTREACH_SEND_RE = re.compile(
    r"(gmail\s+.*\bsend\b|\bsendmail\b|nodemailer|\bsmtp\b|twilio.*messages|"
    r"api\.resend\.com/emails|sendgrid\.com/.*/mail/send|"
    r"graph\.facebook\.com/.*/messages|send-dm|send-sms)",
    re.IGNORECASE,
)

# 2. Force explicit human approval popup for destructive DB / cloud / git ops
PROD_DANGER_RE = re.compile(
    r"(prisma\s+migrate\s+reset|supabase\s+db\s+reset|"
    r"\bDROP\s+TABLE\b|\bDROP\s+DATABASE\b|\bTRUNCATE\s+TABLE\b|"
    r"terraform\s+destroy|pulumi\s+destroy|kubectl\s+delete|"
    r"git\s+push\s+.*(?:--force\b|-f\b)|rm\s+.*assets/history)",
    re.IGNORECASE,
)


def main() -> None:
    raw = sys.stdin.read().strip()
    if not raw:
        print(json.dumps({"decision": "allow"}))
        return

    try:
        payload = json.loads(raw)
    except Exception:
        print(json.dumps({"decision": "allow"}))
        return

    args = ((payload.get("toolCall") or {}).get("args") or {})
    cmd = str(args.get("CommandLine") or "")

    if OUTREACH_SEND_RE.search(cmd):
        print(json.dumps({
            "decision": "deny",
            "reason": (
                "Blocked by hooks.json: Outbound outreach/messaging is strictly draft-only. "
                "Export drafts or CSV to output/staged/ for human review."
            ),
        }))
        return

    if PROD_DANGER_RE.search(cmd):
        print(json.dumps({
            "decision": "force_ask",
            "reason": "High-impact DB, cloud infrastructure, or force-push command intercepted by hooks.json.",
        }))
        return

    print(json.dumps({"decision": "allow"}))


if __name__ == "__main__":
    main()
