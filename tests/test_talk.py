"""Talking with Jonathan: messages in, questions out, and the voice queue's order."""
import importlib.util, pathlib, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


agent, talk, voice = load("agent"), load("talk"), load("voice")


class Talk(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = pathlib.Path(self.tmp.name)
        self.saved = (agent.ROOT, agent.TALK, agent.INBOX, agent.READ, agent.JOURNAL,
                      talk.ROOT, talk.TALK, talk.INBOX, voice.QUEUE)
        agent.ROOT = talk.ROOT = base
        agent.TALK = talk.TALK = base / "talk"
        agent.INBOX = talk.INBOX = base / "logs" / "talk" / "inbox"
        agent.READ = base / "logs" / "talk" / "read"
        agent.JOURNAL = base / "journal"
        voice.QUEUE = base / "logs" / "voice" / "queue"

    def tearDown(self):
        (agent.ROOT, agent.TALK, agent.INBOX, agent.READ, agent.JOURNAL,
         talk.ROOT, talk.TALK, talk.INBOX, voice.QUEUE) = self.saved
        self.tmp.cleanup()

    def test_send_lands_in_inbox_and_empty_is_ignored(self):
        self.assertIsNone(talk.send("   "))
        p = talk.send("make the weather slower", replying_to="talk/question-0022.md")
        self.assertEqual(agent.inbox_messages(), [p])
        self.assertIn("(replying to question-0022) make the weather slower", p.read_text())

    def test_messages_reach_the_prompt(self):
        talk.send("hello from Jonathan")
        brief = agent.talk_brief(agent.next_page(), agent.inbox_messages())
        self.assertIn("hello from Jonathan", brief)
        self.assertIn("question-", brief)
        self.assertNotIn("has said this", agent.talk_brief(agent.next_page(), []))

    def test_record_and_mark_read(self):
        msgs = [talk.send("one"), talk.send("two")]
        for m in msgs:
            agent.record(f"**Jonathan** ({m.stem}): {m.read_text().strip()}")
        conv = (agent.TALK / "CONVERSATION.md").read_text()
        self.assertTrue(conv.startswith("# Conversation with Jonathan"))
        self.assertEqual(conv.count("# Conversation"), 1)
        self.assertIn(": one", conv)
        self.assertIn(": two", conv)
        agent.mark_read(msgs)
        self.assertEqual(agent.inbox_messages(), [])
        self.assertEqual(len(list(agent.READ.glob("*.md"))), 2)

    def test_question_pairs_with_page(self):
        self.assertEqual(agent.question_for(agent.JOURNAL / "round-0022.md").name, "question-0022.md")

    def test_queue_puts_questions_before_pages(self):
        voice.enqueue("journal/round-0022.md", priority=1)
        voice.enqueue("talk/question-0022.md", priority=0)
        first = voice.next_item()
        self.assertIn("question-0022", first.name)
        first.unlink()
        self.assertIn("round-0022", voice.next_item().name)


if __name__ == "__main__":
    unittest.main()
