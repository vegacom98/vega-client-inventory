"""Create a temporary, synthetic library, print its inventory and remove it."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from inventory import scan


def demo():
    with TemporaryDirectory() as tmp:
        library = Path(tmp) / "steamapps"
        game = library / "common" / "Example Game"
        game.mkdir(parents=True)
        # A text marker for the filename check, never executed.
        (game / "sample.exe").write_text("test fixture", encoding="ascii")
        manifest = "appmanifest_101.acf"
        (library / manifest).write_bytes((Path(__file__).parent / "examples" / manifest).read_bytes())
        return scan([library], "desk-a", ["101", "202"])


if __name__ == "__main__":
    print(json.dumps(demo(), indent=2))
