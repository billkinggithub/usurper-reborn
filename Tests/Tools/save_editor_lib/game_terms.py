"""Read the localized ability and spell names out of the game's language files.

Saves keep ability ids (``power_strike``) and spell slots by level. The editor
still edits those ids, but shows the player-facing name beside them so a Chinese
save reads as 强力打击 rather than a raw key.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .game_data_loc import localization_file

# CharacterClass enum order in Scripts/Core/Character.cs.
CLASS_KEYS = [
    "alchemist", "assassin", "barbarian", "bard", "cleric", "jester", "magician",
    "paladin", "ranger", "sage", "warrior", "tidesworn", "wavecaller", "cyclebreaker",
    "abysswarden", "voidreaver", "mysticshaman",
]


class GameTerms:
    def __init__(self, language: str = "zh"):
        self.language = language
        self.terms: dict[str, str] = {}
        try:
            data = json.loads(localization_file(language).read_text(encoding="utf-8"))
            if isinstance(data, dict):
                self.terms = {str(k): str(v) for k, v in data.items()}
        except (OSError, ValueError):
            pass

    def class_key(self, value: Any) -> str:
        if isinstance(value, int) and 0 <= value < len(CLASS_KEYS):
            return CLASS_KEYS[value]
        name = str(value or "").strip().lower()
        return name if name in CLASS_KEYS else ""

    def ability_name(self, ability_id: Any) -> str:
        if not isinstance(ability_id, str) or not ability_id:
            return ""
        return self.terms.get(f"ability.{ability_id}.name", "")

    def spell_name(self, class_value: Any, level: int) -> str:
        class_key = self.class_key(class_value)
        if not class_key or level < 1:
            return ""
        return self.terms.get(f"spell.{class_key}.{level}.name", "")

    def quickbar_name(self, class_value: Any, slot_id: Any) -> str:
        if not isinstance(slot_id, str):
            return ""
        if slot_id.startswith("spell:"):
            try:
                level = int(slot_id[6:])
            except ValueError:
                return ""
            return self.spell_name(class_value, level)
        return self.ability_name(slot_id)

    def note(self, raw: Any, name: str) -> str:
        """The shown value with the localized name after it, when they differ."""
        text = "" if raw is None else str(raw)
        if not name or name == text:
            return text
        return f"{text}（{name}）" if self.language == "zh" else f"{text} ({name})"

    def spell_row_label(self, class_value: Any, row_index: int, column: int) -> str:
        level = row_index + 1
        name = self.spell_name(class_value, level)
        state = "已学" if column == 0 else "已精通"
        if self.language == "zh":
            return f"法术 {level}" + (f" · {name}" if name else "") + f" · {state}"
        state = "Known" if column == 0 else "Mastered"
        return f"Spell {level}" + (f" · {name}" if name else "") + f" · {state}"
