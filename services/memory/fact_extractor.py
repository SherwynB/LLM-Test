"""Extract explicit profile facts in Aurora's supported languages."""

from __future__ import annotations

import re


class FactExtractor:
    """Save direct statements without asking the LLM to infer personal data."""

    _value_end = r"([^,.!?，。！？]+)"
    _patterns = {
        "name": (
            re.compile(r"\b(?:my name is|call me)\s+" + _value_end, re.IGNORECASE),
            re.compile(r"\b(?:меня зовут|можешь звать меня)\s+" + _value_end, re.IGNORECASE),
            re.compile(r"(?:我叫|我的名字是|你可以叫我)\s*" + _value_end),
        ),
        "languages": (
            re.compile(r"\b(?:i am|i'm) studying\s+" + _value_end, re.IGNORECASE),
            re.compile(r"\bя изучаю\s+" + _value_end, re.IGNORECASE),
            re.compile(r"我在学习\s*" + _value_end),
        ),
        "pets": (
            re.compile(r"\bmy dog's name is\s+" + _value_end, re.IGNORECASE),
            re.compile(r"\bмою собаку зовут\s+" + _value_end, re.IGNORECASE),
            re.compile(r"我的狗叫\s*" + _value_end),
        ),
        "interests": (
            re.compile(r"\bi (?:really )?(?:like|love|enjoy)\s+" + _value_end, re.IGNORECASE),
            re.compile(r"\b(?:мне нравится|я люблю)\s+" + _value_end, re.IGNORECASE),
            re.compile(r"我喜欢\s*" + _value_end),
        ),
        "facts": (
            re.compile(r"\bremember(?: that)?\s+" + _value_end, re.IGNORECASE),
            re.compile(r"\bзапомни(?:,? что)?\s+" + _value_end, re.IGNORECASE),
            re.compile(r"请记住\s*" + _value_end),
        ),
    }

    @staticmethod
    def _clean(value: str) -> str:
        return " ".join(value.strip(" \t\r\n\"'“”«»").split())

    @classmethod
    def _add_unique(cls, profile: dict, field: str, value: str) -> None:
        value = cls._clean(value)
        if not value:
            return
        values = profile.setdefault(field, [])
        if value.casefold() not in {item.casefold() for item in values}:
            values.append(value)

    def extract(self, text: str, profile: dict) -> dict:
        """Return the profile with facts explicitly stated in one message."""
        for field, patterns in self._patterns.items():
            for pattern in patterns:
                match = pattern.search(text)
                if match is None:
                    continue
                value = self._clean(match.group(1))
                if field == "name":
                    profile["name"] = value or profile.get("name")
                else:
                    self._add_unique(profile, field, value)
                break
        return profile
