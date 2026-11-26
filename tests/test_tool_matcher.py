import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from tool_matcher import find_tools  # noqa: E402


def test_basic_matches():
    assert find_tools("Try ChatGPT or Claude AI for this.") == {"chatgpt", "claude"}


def test_once_per_text():
    assert find_tools("chatgpt chatgpt ChatGPT") == {"chatgpt"}


def test_gpt_variants_resolve():
    assert find_tools("gpt-4o is newer than GPT 3.5") == {"gpt_4", "gpt_3_5"}


def test_github_copilot_not_double_counted():
    assert find_tools("Use GitHub Copilot in VS Code") == {"github_copilot"}


def test_gate_blocks_everyday_words():
    assert find_tools("We reached a consensus after the make-up exam.") == set()
    assert find_tools("The cursor moved across the screen.") == set()


def test_gate_allows_ai_context():
    assert find_tools("Cursor is an AI code editor for developers") == {"cursor"}


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
