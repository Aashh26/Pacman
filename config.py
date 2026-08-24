from dataclasses import dataclass, field
import json
from typing import Any

class ConfigError(Exception):
    pass

@dataclass
class GameConfig:
      lives: int = 3
      seed: int = 42
      highscore_filename: str = "highscores.json"
      pacgum: int = 42
      point_per_pacgum: int = 10
      point_per_super_pacgum: int = 50
      point_per_ghost: int = 200
      level_max: int = 90
      levels: list[dict[str, int]] = field(default_factory=lambda: [{"width": 21, "height": 21}])


def strip_comments(text: str) -> str:
    """Retire tout les espaces et commentaires"""
    line: list[str] = text.splitlines()
    res: list[str] = []
    for i in line:
            if i.strip().startswith("#"):
                  pass
            else:
                  res.append(i)
    return "\n".join(res)


def validate_file(param: dict[str, Any]) -> GameConfig:
    """Verifie si le contenue du fichier JSON et complet et valide"""
    conf = GameConfig()
    if "lives" in param:
        value = param["lives"]
        if isinstance(value, int) and value > 0:
            conf.lives = value
        else:
            print(f"Config warning: invalid 'lives' value {value!r},"
                  f"using default {conf.lives}")
    if "seed" in param:
        value = param["seed"]
        if isinstance(value, int) and value > 0:
            conf.seed = value
        else:
            print(f"Config warning: invalid 'lives' value {value!r},"
                  f"using default {conf.seed}")
    if "highscore_filename" in param:
        value = param["highscore_filename"]
        if isinstance(value, str):
            conf.highscore_filename = value
        else:
            print(f"Config warning: invalid 'lives' value {value!r},"
                  f"using default {conf.highscore_filename}")
    if "pacgum" in param:
        value = param["pacgum"]
        if isinstance(value, int) and value > 0:
            conf.pacgum = value
        else:
            print(f"Config warning: invalid 'lives' value {value!r},"
                  f"using default {conf.pacgum}")
    if "point_per_pacgum" in param:
        value = param["point_per_pacgum"]
        if isinstance(value, int) and value > 0:
            conf.point_per_pacgum = value
        else:
            print(f"Config warning: invalid 'lives' value {value!r},"
                  f"using default {conf.point_per_pacgum}")
    if "point_per_super_pacgum" in param:
        value = param["point_per_super_pacgum"]
        if isinstance(value, int) and value > 0:
            conf.point_per_super_pacgum = value
        else:
            print(f"Config warning: invalid 'lives' value {value!r},"
                  f"using default {conf.point_per_super_pacgum}")
    if "point_per_ghost" in param:
        value = param["point_per_ghost"]
        if isinstance(value, int) and value > 0:
            conf.point_per_ghost = value
        else:
            print(f"Config warning: invalid 'lives' value {value!r},"
                  f"using default {conf.point_per_ghost}")
    if "level_max" in param:
        value = param["level_max"]
        if isinstance(value, int) and value > 0:
            conf.level_max = value
        else:
            print(f"Config warning: invalid 'lives' value {value!r},"
                  f"using default {conf.level_max}")
    if "levels" in param:
        value = param["levels"]
        if isinstance(value, list) and len(value) > 0:
            valid: bool = True
            for lvl in value:
                if (isinstance(lvl, dict) and "width" in lvl and
                isinstance(lvl["width"], int) and lvl["width"] > 0 and
                isinstance(lvl["height"], int) and lvl["height"] > 0):
                    pass
                else:
                    valid = False
            if valid:
                conf.levels = value
            else:
                print(f"Config warning: invalid 'lives' value {value!r},"
                      f"using default {conf.levels}")
    return conf



def load_config(path: str) -> GameConfig:
    """Renvoie un objet avec toute les valeurs verifier de JSON"""width, height), entry_cell=(0, 0), exit_cell=(-1, -1), perfect=False, seed=seed)
    try:
        with open(path, "r", encoding="utf-8") as f:
            contenue = f.read()
    except FileNotFoundError:
        raise ConfigError("Fichier inexistant ou non trouve")
    propre = strip_comments(contenue)
    try:
        data = json.loads(propre)
    except json.JSONDecodeError:
        raise ConfigError("JSON non valide ")
    conf = validate_file(data)
    return conf
