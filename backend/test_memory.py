"""Safe standalone memory diagnostic: never accesses production data."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from backend import memory


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def main() -> None:
    with TemporaryDirectory(prefix="jarvis-memory-check-") as temp:
        root = Path(temp)
        with patch.object(memory, "DATA_DIR", root), patch.object(memory, "DB_PATH", root / "scratch.db"):
            fact = "TEST ONLY: I prefer Java for DSA practice."
            require(memory.save_memory(fact)["ok"], "Memory save failed.")
            require(any(item["content"] == fact for item in memory.search_memories(
                "What language do I prefer for DSA?")), "Memory search failed.")
            memory.add_conversation_turn("user", "TEST ONLY: hi JARVIS")
            memory.add_conversation_turn("assistant", "TEST ONLY: Hello sir!")
            history = memory.recent_conversation(2)
            require(len(history) == 2 and history[-1]["role"] == "assistant", "History read failed.")
            require(memory.forget_memory(contains=fact)["deleted"] >= 1, "Memory delete failed.")
            memory.clear_conversation_history()
            require(not memory.recent_conversation(2), "Scratch history clear failed.")
            require(not any(item["content"] == fact for item in memory.list_memories()), "Scratch memory retained.")
    print("PASS: scratch memory and conversation history; production data untouched.")


if __name__ == "__main__":
    main()
