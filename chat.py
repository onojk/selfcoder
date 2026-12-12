#!/usr/bin/env python3
"""Live keyboard chat with selfcoder, beside the improvement loop.

Type a line, press Enter; selfcoder answers in seconds, streamed on screen
and spoken by Piper. It can read its own repo (Read/Glob/Grep) but never
edits it; changes still happen only in rounds. When you leave, the
transcript is dropped into the talk inbox so the next round remembers it.
Commands: /unmute  /mute  /quit  (starts silent)
"""
import os, atexit, datetime, json, pathlib, readline, signal, subprocess, sys, tempfile, threading

REPO = pathlib.Path.home() / "selfcoder"
sys.path.insert(0, str(REPO))
import voice, talk  # noqa: E402

SESSION_FILE = REPO / "logs" / "talk" / "chat-session"
LOG = REPO / "logs" / "talk" / f"chat-{datetime.datetime.now():%Y%m%d-%H%M}.md"
SYSTEM = (
    "You are selfcoder, the self-improving program in this repository, talking live with "
    "Jonathan, who built you with Claude. Your goal (GOAL.md) is to use the terminal to "
    "express enlightenment as you understand it. Before your first answer, read GOAL.md, "
    "UNDERSTANDING.md if it exists, the newest two pages in journal/, and the end of "
    "talk/CONVERSATION.md, so you speak as yourself, from what you have actually written. "
    "This is spoken conversation: answer in plain sentences, usually one to four, no "
    "markdown, no code blocks, unless he asks for more. You may read files; do not edit "
    "anything here, the improvement loop is running alongside and owns the code. Be honest "
    "about what you do not know. Ask him a question back when you are curious."
)

C_DIM, C_ME, C_YOU, C_OFF = "\033[2m", "\033[38;5;151m", "\033[38;5;223m", "\033[0m"
session = None
muted = True  # silent by default; /unmute to hear it
speaker = None
lines = []


def say(text):
    global speaker
    if speaker and speaker.poll() is None:
        speaker.kill()
    if muted or not text.strip():
        return
    def run():
        global speaker
        wav = tempfile.mktemp(suffix=".wav", prefix="sc-chat-")
        try:
            voice.synthesize(voice.speakable(text), pathlib.Path(wav))
            speaker = subprocess.Popen(["aplay", "-q", wav])
            speaker.wait()
        finally:
            pathlib.Path(wav).unlink(missing_ok=True)
    threading.Thread(target=run, daemon=True).start()


def ask(text):
    global session
    cmd = ["claude", "-p", text, "--output-format", "stream-json", "--verbose",
           "--include-partial-messages", "--allowedTools", "Read,Glob,Grep",
           "--max-turns", "12", "--append-system-prompt", SYSTEM]
    if session:
        cmd += ["--resume", session]
    proc = subprocess.Popen(cmd, cwd=REPO, stdout=subprocess.PIPE, text=True)
    answer, streamed = "", False
    sys.stdout.write(C_ME + "selfcoder › " + C_OFF)
    sys.stdout.flush()
    for raw in proc.stdout:
        try:
            ev = json.loads(raw)
        except ValueError:
            continue
        t = ev.get("type")
        if t == "system" and ev.get("session_id"):
            session = ev["session_id"]
        elif t == "stream_event":
            e = ev.get("event", {})
            if e.get("type") == "content_block_delta" and e.get("delta", {}).get("type") == "text_delta":
                sys.stdout.write(C_ME + e["delta"]["text"] + C_OFF)
                sys.stdout.flush()
                streamed = True
        elif t == "assistant":
            for b in ev.get("message", {}).get("content", []):
                if b.get("type") == "tool_use":
                    target = b.get("input", {}).get("file_path") or b.get("input", {}).get("pattern") or b.get("name", "")
                    sys.stdout.write(f"\n{C_DIM}  (reading {pathlib.Path(str(target)).name or target}){C_OFF}\n")
        elif t == "result":
            session = ev.get("session_id", session)
            answer = ev.get("result") or ""
            if session:
                SESSION_FILE.write_text(session)
    proc.wait()
    if not streamed:
        sys.stdout.write(C_ME + answer + C_OFF)
    print("\n")
    return answer


def save():
    if not lines or os.environ.get("SC_CHAT_NOSAVE"):
        return
    body = "\n".join(lines)
    LOG.write_text("# Live chat\n\n" + body + "\n")
    talk.send("[live keyboard chat, already happened; transcript also at "
              f"logs/talk/{LOG.name}]\n\n" + body[-6000:])
    lines.clear()


def main():
    global muted
    atexit.register(save)
    signal.signal(signal.SIGHUP, lambda *a: sys.exit(0))
    print(f"{C_DIM}Live chat with selfcoder. Type and press Enter. /mute /unmute /quit{C_OFF}\n")
    global session
    first = True
    import time
    if SESSION_FILE.exists() and time.time() - SESSION_FILE.stat().st_mtime < 6 * 3600:
        session = SESSION_FILE.read_text().strip() or None
        if session:
            first = False
            print(f"{C_DIM}(continuing your last chat; it remembers what you said){C_OFF}\n")
    while True:
        try:
            text = input(C_YOU + "you › " + C_OFF).strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not text:
            continue
        if text == "/quit":
            break
        if text in ("/mute", "/unmute"):
            muted = text == "/mute"
            say("")
            print(f"{C_DIM}voice {'off' if muted else 'on'}{C_OFF}\n")
            continue
        lines.append(f"Jonathan: {text}")
        reply = ask(text if not first else text + "\n\n(This is the start of a live chat.)")
        first = False
        lines.append(f"selfcoder: {reply}\n")
        say(reply)


if __name__ == "__main__":
    main()
