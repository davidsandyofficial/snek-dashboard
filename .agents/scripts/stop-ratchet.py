#!/usr/bin/env python3
"""
Antigravity Stop lifecycle hook (protojson stdin/stdout contract).
Runs lightweight project verification (custom .agents/scripts/verify.sh, guard, or typecheck)
once on normal turn completion so the agent self-heals broken builds before stopping.
"""
import json
import os
import subprocess
import sys


def detect_runner(cwd: str) -> str:
    if os.path.isfile(os.path.join(cwd, "bun.lock")) or os.path.isfile(os.path.join(cwd, "bun.lockb")):
        return "bun run"
    if os.path.isfile(os.path.join(cwd, "pnpm-lock.yaml")):
        return "pnpm run"
    if os.path.isfile(os.path.join(cwd, "yarn.lock")):
        return "yarn"
    return "npm run"


def main() -> None:
    raw = sys.stdin.read().strip()
    if not raw:
        print(json.dumps({"decision": "stop"}))
        return

    try:
        payload = json.loads(raw)
    except Exception:
        print(json.dumps({"decision": "stop"}))
        return

    # Guard against infinite loops: only run on normal completion and when not already in a forced continuation
    if payload.get("terminationReason") != "NO_TOOL_CALL" or payload.get("continuationActive"):
        print(json.dumps({"decision": "stop"}))
        return

    workspace_paths = payload.get("workspacePaths") or []
    cwd = payload.get("cwd") or (workspace_paths[0] if workspace_paths else ".")
    if not os.path.isdir(cwd):
        print(json.dumps({"decision": "stop"}))
        return

    commands_to_check: list[str] = []
    custom_verify = os.path.join(cwd, ".agents", "scripts", "verify.sh")
    pkg_json_path = os.path.join(cwd, "package.json")

    if os.path.isfile(custom_verify) and os.access(custom_verify, os.X_OK):
        commands_to_check.append(custom_verify)
    elif os.path.isfile(pkg_json_path):
        try:
            with open(pkg_json_path, "r", encoding="utf-8") as fh:
                scripts = (json.load(fh).get("scripts") or {})
            runner = detect_runner(cwd)
            if "guard" in scripts:
                commands_to_check.append(f"{runner} guard")
            if "typecheck" in scripts:
                commands_to_check.append(f"{runner} typecheck")
        except Exception:
            pass

    for cmd in commands_to_check:
        try:
            res = subprocess.run(
                cmd,
                shell=True,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=25,
            )
            if res.returncode != 0:
                combined = (res.stdout + "\n" + res.stderr).strip()[-1200:]
                print(json.dumps({
                    "decision": "continue",
                    "reason": f"Stop-hook verification ({cmd}) failed. Fix before finishing:\n{combined}",
                }))
                return
        except subprocess.TimeoutExpired:
            pass

    print(json.dumps({"decision": "stop"}))


if __name__ == "__main__":
    main()
