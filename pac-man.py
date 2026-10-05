"""Entry point for the game: python3 pac-man.py config.json"""
import sys


def main() -> int:
    """Check the command line, then run the game.

    Returns:
        0 on a clean exit, 1 on a usage or configuration error
    """
    if len(sys.argv) != 2:
        print("usage: python3 pac-man.py config.json", file=sys.stderr)
        return 1
    path = sys.argv[1]
    if not path.endswith(".json"):
        print("error: the configuration file must be a .json file",
              file=sys.stderr)
        return 1
    try:
        from pacman.render.window import run
        run(path)
    except KeyboardInterrupt:
        return 0
    except Exception as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
