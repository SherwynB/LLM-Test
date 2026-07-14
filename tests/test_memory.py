from copy import deepcopy
import unittest
from unittest.mock import patch

from services.memory.fact_extractor import FactExtractor
from services.memory.history_manager import HistoryManager
from services.memory.memory_manager import MemoryManager
from services.memory.profile_manager import DEFAULT_PROFILE


class _FakeCollection:
    def __init__(self) -> None:
        self.add_calls: list[dict] = []
        self.query_calls: list[dict] = []

    def add(self, **kwargs) -> None:
        self.add_calls.append(kwargs)

    def count(self) -> int:
        return len(self.add_calls)

    def query(self, **kwargs) -> dict:
        self.query_calls.append(kwargs)
        return {"documents": [["User: I like chess\nAurora: Noted."]]}


class _FakeChroma:
    def __init__(self) -> None:
        self.collection = _FakeCollection()


class MemoryManagerTests(unittest.TestCase):
    def test_completed_turn_is_saved_with_a_timestamp(self):
        chroma = _FakeChroma()
        manager = MemoryManager(chroma)

        manager.store("I like chess", "Noted.")

        stored = chroma.collection.add_calls[0]
        self.assertEqual(stored["documents"], ["User: I like chess\nAurora: Noted."])
        self.assertIn("created", stored["metadatas"][0])

    def test_relevant_turns_are_returned_from_chroma(self):
        chroma = _FakeChroma()
        manager = MemoryManager(chroma)
        manager.store("I like chess", "Noted.")

        memories = manager.search("What game do I like?")

        self.assertEqual(memories, ["User: I like chess\nAurora: Noted."])
        self.assertEqual(chroma.collection.query_calls[0]["n_results"], 1)


class ProfileFactTests(unittest.TestCase):
    def setUp(self) -> None:
        self.extractor = FactExtractor()

    def test_explicit_english_facts_are_saved(self):
        profile = self.extractor.extract(
            "My name is Sam. I enjoy chess. Remember that I prefer short answers.",
            deepcopy(DEFAULT_PROFILE),
        )

        self.assertEqual(profile["name"], "Sam")
        self.assertEqual(profile["interests"], ["chess"])
        self.assertEqual(profile["facts"], ["I prefer short answers"])

    def test_explicit_russian_and_chinese_facts_are_saved(self):
        russian = self.extractor.extract("Меня зовут Анна. Я изучаю японский.", deepcopy(DEFAULT_PROFILE))
        chinese = self.extractor.extract("我叫小林。我喜欢编程。", deepcopy(DEFAULT_PROFILE))

        self.assertEqual(russian["name"], "Анна")
        self.assertEqual(russian["languages"], ["японский"])
        self.assertEqual(chinese["name"], "小林")
        self.assertEqual(chinese["interests"], ["编程"])


class HistoryManagerTests(unittest.TestCase):
    def test_configured_history_limit_is_used(self):
        with patch("services.memory.history_manager.MAX_HISTORY_MESSAGES", 2):
            history = HistoryManager()

        history.add("user", "one")
        history.add("assistant", "two")
        history.add("user", "three")

        self.assertEqual(
            history.get(),
            [
                {"role": "assistant", "content": "two"},
                {"role": "user", "content": "three"},
            ],
        )
