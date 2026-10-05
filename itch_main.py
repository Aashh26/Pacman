"""Entry point used by the packaged build."""
from pacman.render.assets import resource_path
from pacman.render.window import run

if __name__ == "__main__":
    run(resource_path("config.json"))
