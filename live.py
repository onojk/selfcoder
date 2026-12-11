#!/usr/bin/env python3
"""live.py: watch selfcoder work, like a big compile scrolling past.

Follows logs/stream.jsonl, the event stream agent.py records from Claude Code, and
shows everything: the files it reads scroll by, edits are diffs in red and green,
commands in yellow, test output, and its own words in white.

  python3 live.py            follow from now on (Ctrl+C to leave)
  python3 live.py --replay   play the whole history first, then follow
  python3 live.py --speed 0  no pacing, as fast as the terminal can draw
  python3 live.py --once     print what's there and exit (used by the tests)
"""
import argparse, json, pathlib, sys, time

ROOT = pathlib.Path(__file__).resolve().parent
STREAM = ROOT / "logs" / "stream.jsonl"

RESET, DIM, BOLD = "\033[0m", "\033[2m", "\033[1m"
RED, GREEN, YELLOW, CYAN, MAGENTA, WHITE = (f"\033[{c}m" for c in (31, 32, 33, 36, 35, 97))
MAX_LINES = 400  # per block; enough to fly, not enough to drown


class Out:
    def __init__(self, speed, stream=None):
        self.delay = 1.0 / speed if speed > 0 else 0.0
        self.stream = stream or sys.stdout

    def line(self, text, color=""):
        self.stream.write(f"{color}{text}{RESET}\n" if color else text + "\n")
        self.stream.flush()
        if self.delay:
            time.sleep(self.delay)

    def block(self, text, color="", prefix=""):
        lines = str(text).splitlines()
        for ln in lines[:MAX_LINES]:
            self.line(prefix + ln, color)
        if len(lines) > MAX_LINES:
            self.line(f"{prefix}... {len(lines) - MAX_LINES} more lines", DIM)


def result_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(c.get("text", "") for c in content if isinstance(c, dict))
    return ""


def show_tool(out, name, inp):
    if name == "Read":
        out.line(f">> read   {inp.get('file_path', '')}", CYAN + BOLD)
    elif name == "Edit":
        out.line(f">> edit   {inp.get('file_path', '')}", MAGENTA + BOLD)
        out.block(inp.get("old_string", ""), RED, "- ")
        out.block(inp.get("new_string", ""), GREEN, "+ ")
    elif name == "Write":
        out.line(f">> write  {inp.get('file_path', '')}", MAGENTA + BOLD)
        out.block(inp.get("content", ""), GREEN, "+ ")
    elif name == "Bash":
        out.line(f"$ {inp.get('command', '')}", YELLOW + BOLD)
    else:
        out.line(f">> {name.lower():6} {json.dumps(inp)[:160]}", CYAN)


def show(out, ev):
    kind = ev.get("type")
    if kind == "round":
        out.line("")
        out.line(f"{'=' * 22}  ROUND {ev.get('n')}  {ev.get('at', '')}  {'=' * 22}", WHITE + BOLD)
    elif kind == "assistant":
        for c in ev.get("message", {}).get("content", []):
            if c.get("type") == "text" and c.get("text", "").strip():
                out.block(c["text"], WHITE)
            elif c.get("type") == "tool_use":
                show_tool(out, c.get("name", "?"), c.get("input", {}))
    elif kind == "user":
        for c in ev.get("message", {}).get("content", []):
            if isinstance(c, dict) and c.get("type") == "tool_result":
                out.block(result_text(c.get("content")), RED if c.get("is_error") else DIM)
    elif kind == "result":
        secs = (ev.get("duration_ms") or 0) / 1000
        out.line(f"-- round finished in {secs:.0f}s, {ev.get('num_turns', '?')} turns --", WHITE + BOLD)


def handle(out, raw):
    try:
        ev = json.loads(raw)
    except ValueError:
        if raw.strip():
            out.line(raw.rstrip(), DIM)
        return
    if isinstance(ev, dict):
        show(out, ev)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--replay", action="store_true", help="play the whole history first")
    ap.add_argument("--speed", type=float, default=600, help="lines per second (0 = unpaced)")
    ap.add_argument("--once", action="store_true", help="print what's there and exit")
    ap.add_argument("--file", default=str(STREAM), help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    path = pathlib.Path(a.file)
    out = Out(0 if a.once else a.speed)

    if a.once:
        if path.exists():
            for raw in path.read_text().splitlines():
                handle(out, raw)
        return 0

    while not path.exists():
        out.line("waiting for selfcoder to start a round...", DIM)
        time.sleep(2)
    try:
        with path.open() as f:
            if not a.replay:
                f.seek(0, 2)
                out.line("following selfcoder live; Ctrl+C to leave", DIM)
            while True:
                raw = f.readline()
                if raw:
                    handle(out, raw)
                else:
                    time.sleep(0.2)
    except KeyboardInterrupt:
        out.line("")
        return 0


if __name__ == "__main__":
    sys.exit(main())
