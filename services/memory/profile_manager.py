import json
from copy import deepcopy

from services.config import PROFILE_PATH


DEFAULT_PROFILE = {
    "name": None,
    "languages": [],
    "pets": [],
    "interests": [],
    "facts": [],
}

_LIST_FIELDS = ("languages", "pets", "interests", "facts")


class ProfileManager:
    """Load and save the small user profile next to Aurora's data."""

    def __init__(self) -> None:
        self.path = PROFILE_PATH

    def load(self) -> dict:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            return deepcopy(DEFAULT_PROFILE)
        with self.path.open(encoding="utf-8") as file:
            saved = json.load(file)
        if not isinstance(saved, dict):
            raise ValueError(f"Profile data must be a JSON object: {self.path}")

        profile = deepcopy(DEFAULT_PROFILE)
        name = saved.get("name")
        if isinstance(name, str) and name.strip():
            profile["name"] = name.strip()
        for field in _LIST_FIELDS:
            values = saved.get(field)
            if isinstance(values, list):
                profile[field] = [
                    value for value in values if isinstance(value, str) and value.strip()
                ]
        return profile

    def save(self, profile: dict) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("w", encoding="utf-8") as file:
            json.dump(profile, file, ensure_ascii=False, indent=2)
