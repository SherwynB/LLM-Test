import uuid
from datetime import UTC, datetime

from services.config import MAX_MEMORY_RESULTS


class MemoryManager:
    """Store completed turns and retrieve relevant local conversation history."""

    def __init__(self, chroma) -> None:
        self.chroma = chroma

    def store(self, text: str, assistant: str) -> None:
        metadata = {
            "created": datetime.now(UTC).isoformat(),
        }

        self.chroma.collection.add(
            ids=[str(uuid.uuid4())],
            documents=[f"User: {text}\nAurora: {assistant}"],
            metadatas=[metadata],
        )

    def search(self, query: str) -> list[str]:
        """Return the most relevant stored turns, or nothing for a new profile."""
        if self.chroma.collection.count() == 0:
            return []
        results = self.chroma.collection.query(
            query_texts=[query],
            n_results=min(MAX_MEMORY_RESULTS, self.chroma.collection.count()),
        )
        return results.get("documents", [[]])[0] or []
