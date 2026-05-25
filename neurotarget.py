#!/usr/bin/env python3
"""
NeuroTarget v0.1 — CLI entry point.
Evidence-informed design exploration for targeting brain regions.

Usage:
  neurotarget recommend <effect>
  neurotarget analyze <asset>
  neurotarget compare <asset_a> <asset_b> [--effect <effect>]
  neurotarget warn <effect>
  neurotarget rewrite-css <file.css> <effect>
  neurotarget fix <file.css> [target_effect] [--save | --apply]
  neurotarget brainscan <video.mp4> [--out <output.mp4>] [--seconds N]
  neurotarget list-effects
"""
import sys
from pathlib import Path

# Force UTF-8 stdout/stderr so emoji output works on Windows consoles (cp1252 default).
# reconfigure() exists on Python 3.7+; guard for safety.
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

# Add tools/ to path
sys.path.insert(0, str(Path(__file__).parent / "tools"))


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)

    cmd = sys.argv[1].lower()
    args = sys.argv[2:]

    if cmd in ("recommend", "rec"):
        from recommend import main as run
        sys.argv = ["recommend"] + args
        run()

    elif cmd in ("analyze", "analyse"):
        from analyze import main as run
        sys.argv = ["analyze"] + args
        run()

    elif cmd == "compare":
        from compare import main as run
        sys.argv = ["compare"] + args
        run()

    elif cmd == "warn":
        from warn import main as run
        sys.argv = ["warn"] + args
        run()

    elif cmd in ("rewrite-css", "rewrite_css", "rewrite"):
        from rewrite_css import main as run
        sys.argv = ["rewrite-css"] + args
        run()

    elif cmd == "fix":
        from fix import main as run
        sys.argv = ["fix"] + args
        run()

    elif cmd in ("brainscan", "scan"):
        from brainscan import main as run
        sys.argv = ["brainscan"] + args
        run()

    elif cmd in ("list-effects", "list", "effects"):
        from recommend import load_kb, list_effects
        effects_by_id, _, _ = load_kb()
        print("\nAvailable effects:")
        print(list_effects(effects_by_id))

    else:
        print(f"Unknown command: {cmd}", file=sys.stderr)
        print("Run 'neurotarget --help' for usage.")
        sys.exit(1)


if __name__ == "__main__":
    main()
