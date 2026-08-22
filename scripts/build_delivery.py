from __future__ import annotations

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "dist" / "clima-seguro-codigo-fonte.zip"
EXCLUDED_PARTS = {
    ".agents",
    ".claude",
    ".codex",
    ".git",
    ".venv",
    ".deps",
    ".task-temp",
    "__pycache__",
    "dist",
}
EXCLUDED_NAMES = {".env", "app.log"}


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(OUTPUT, "w", ZIP_DEFLATED) as archive:
        for path in sorted(ROOT.rglob("*")):
            relative = path.relative_to(ROOT)
            if not path.is_file():
                continue
            if path.name in EXCLUDED_NAMES or any(part in EXCLUDED_PARTS for part in relative.parts):
                continue
            archive.write(path, Path("clima-seguro") / relative)
    print(OUTPUT)


if __name__ == "__main__":
    main()
