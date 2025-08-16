import sys
from pathlib import Path

# Adjust path to import project modules when run directly
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.modules.text.parser import ScriptParser, SectionType


def make_content():
    return """
# TITLE(size=60,color=#ffeeaa)
VideoCraft 概要

// コメント行は無視される
- 箇条書き1
* 箇条書き2
> 引用っぽい行

通常行  余分   スペース
""".strip()


def main():
    parser = ScriptParser()
    sections = parser.parse(make_content())

    # Basic assertions
    assert len(sections) >= 1, "At least one section should be parsed"
    assert sections[0].section_type in (SectionType.TITLE, SectionType.UNKNOWN)

    # Ensure cleaning rules applied
    all_text = "\n".join(s.content for s in sections if s.content)
    assert "コメント行" not in all_text
    assert "箇条書き1" in all_text and "箇条書き2" in all_text
    assert "引用っぽい行" in all_text
    assert "  " not in all_text, "Multiple spaces should be collapsed"

    print("OK: parser smoke test passed. sections=", len(sections))


if __name__ == "__main__":
    main()
