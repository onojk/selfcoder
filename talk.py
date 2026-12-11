#!/usr/bin/env python3
"""talk.py: talk with selfcoder.

  python3 talk.py                              open the window (shows its newest question)
  python3 talk.py "keep the pieces quieter"    send a message straight away, no window
  python3 talk.py --question talk/question-0022.md   open the window on that question

Whatever you send reaches its next round: it is put in the prompt, recorded in
talk/CONVERSATION.md, and the round's journal page says how it responded.
Messages wait in logs/talk/inbox/ (gitignored), so a discarded round never loses them.
"""
import argparse, datetime, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent
TALK = ROOT / "talk"
INBOX = ROOT / "logs" / "talk" / "inbox"


def send(text, replying_to=None):
    """Drop a message in the inbox for the next round. Returns its path, or None if it was empty."""
    text = text.strip()
    if not text:
        return None
    INBOX.mkdir(parents=True, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    path = INBOX / f"jonathan-{stamp}.md"
    if replying_to:
        text = f"(replying to {pathlib.Path(replying_to).stem}) {text}"
    path.write_text(text + "\n")
    return path


def newest_question():
    qs = sorted(TALK.glob("question-*.md")) if TALK.exists() else []
    return qs[-1] if qs else None


def window(question=None):
    import tkinter as tk
    from tkinter import scrolledtext

    root = tk.Tk()
    root.title("selfcoder")
    root.configure(bg="#0e1116")
    root.attributes("-topmost", True)
    prompt = (f"selfcoder asks ({question.stem}):\n\n{question.read_text().strip()}"
              if question else "Say something to selfcoder. It will hear you next round.")
    tk.Label(root, text=prompt, justify="left", wraplength=620, bg="#0e1116", fg="#e6e6e6",
             font=("DejaVu Sans", 13), padx=16, pady=14).pack(fill="x")
    box = scrolledtext.ScrolledText(root, width=70, height=8, wrap="word", font=("DejaVu Sans", 12),
                                    bg="#161b22", fg="#ffffff", insertbackground="#ffffff")
    box.pack(padx=16, pady=(0, 10))
    box.focus_set()
    status = tk.Label(root, text="Ctrl+Enter sends", bg="#0e1116", fg="#5ad2e1")
    status.pack(side="left", padx=16, pady=(0, 14))

    def do_send(_=None):
        if send(box.get("1.0", "end"), replying_to=question):
            root.destroy()
        else:
            status.config(text="type something first")
        return "break"

    tk.Button(root, text="Send", command=do_send, padx=18).pack(side="right", padx=16, pady=(0, 14))
    box.bind("<Control-Return>", do_send)
    root.mainloop()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("message", nargs="*", help="send this without opening the window")
    ap.add_argument("--question", help="open the window on this question")
    a = ap.parse_args(argv)
    if a.message:
        path = send(" ".join(a.message))
        print(f"sent: {path.relative_to(ROOT)}" if path else "nothing to send")
        return 0
    q = pathlib.Path(a.question) if a.question else newest_question()
    window(q if q and q.exists() else None)
    return 0


if __name__ == "__main__":
    sys.exit(main())
