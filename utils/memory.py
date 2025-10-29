import json
from pathlib import Path
from typing import List, Dict


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
MEMORY_FILE = DATA_DIR / "memory.json"


def _ensure_storage() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not MEMORY_FILE.exists():
        MEMORY_FILE.write_text("[]", encoding="utf-8")


def load_memory() -> List[Dict[str, str]]:
    _ensure_storage()
    try:
        raw = MEMORY_FILE.read_text(encoding="utf-8")
        data = json.loads(raw) if raw else []
        if isinstance(data, list):
            return [x for x in data if isinstance(x, dict)]
        return []
    except Exception:
        return []


def save_memory(history: List[Dict[str, str]]) -> None:
    _ensure_storage()
    MEMORY_FILE.write_text(json.dumps(history, ensure_ascii=False, indent=2), encoding="utf-8")


def append_exchange(user_text: str, assistant_text: str) -> List[Dict[str, str]]:
    history = load_memory()
    history.append({"user": user_text, "assistant": assistant_text})
    # If len reaches/exceeds 100, delete oldest 10
    if len(history) >= 100:
        history = history[10:]
    save_memory(history)
    return history


def clear_memory() -> None:
    save_memory([])


def build_prefix() -> str:
    history = load_memory()
    if not history:
        return ""
    lines: List[str] = ["Previous conversation:"]
    for item in history:
        u = item.get("user", "").strip()
        a = item.get("assistant", "").strip()
        if u:
            lines.append(f"user: {u}")
        if a:
            lines.append(f"assistant: {a}")
    lines.append("---")
    return "\n".join(lines)


