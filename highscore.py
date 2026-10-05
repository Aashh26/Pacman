from dataclasses import dataclass, asdict
import json


@dataclass
class HighscoreEntry:
    name: str
    score: int


class HighscoreTable:
    def __init__(self, filepath: str) -> None:
        self.filepath = filepath
        self.entries: list[HighscoreEntry] = []

    def load(self) -> None:
        """Lire les score deja present dans le fichier JSON"""
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            for i in data:
                entry = HighscoreEntry(**i)
                self.entries.append(entry)
        except FileNotFoundError:
            pass
        except json.JSONDecodeError:
            pass

    def save(self) -> None:
        data = []
        for entry in self.entries:
            data.append(asdict(entry))
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(data, f)

    def add_score(self, name: str, score: int) -> None:
        if not is_valid_name(name):
            return
        if not (isinstance(score, int) and score >= 0):
            return
        value = HighscoreEntry(name, score)
        self.entries.append(value)
        tri = sorted(self.entries, key=lambda entry: entry.score, reverse=True)
        self.entries = tri
        self.entries = self.entries[:10]


def is_valid_name(name: str) -> bool:
    if len(name) > 10:
        return False
    if len(name) <= 0:
        return False
    for i in name:
        if not (i.isalnum() or i.isspace()):
            return False
    return True
