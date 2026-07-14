import unittest

from services.orchestrator.assistant_engine import AssistantEngine


class AssistantReplyTests(unittest.TestCase):
    def test_private_expression_tag_is_removed_from_spoken_text(self):
        reply = AssistantEngine._parse_reply("[[emotion:fun]]\nThat sounds like a great idea!")

        self.assertEqual(reply.emotion, "fun")
        self.assertEqual(reply.text, "That sounds like a great idea!")

    def test_missing_or_invalid_tag_falls_back_to_neutral(self):
        reply = AssistantEngine._parse_reply("[[emotion:excited]] Hello there!")

        self.assertEqual(reply.emotion, "neutral")
        self.assertEqual(reply.text, "Hello there!")
