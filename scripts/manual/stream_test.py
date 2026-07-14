"""Send a fixed text prompt through Aurora's local assistant engine."""

from services.memory.chromadb_service import ChromaService
from services.memory.memory_manager import MemoryManager
from services.orchestrator.assistant_engine import AssistantEngine


aurora = AssistantEngine(MemoryManager(ChromaService()))
for sentence in aurora.stream("Tell me something."):
    print(sentence)
