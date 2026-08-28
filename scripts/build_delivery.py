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
    "tmp",
}
EXCLUDED_NAMES = {".env", "app.log"}
EXCLUDED_SUFFIXES = {".log", ".pyc"}


def should_include(path: Path) -> bool:
    relative = path.relative_to(ROOT)
    return (
        path.is_file()
        and path.name not in EXCLUDED_NAMES
        and path.suffix.lower() not in EXCLUDED_SUFFIXES
        and not any(part in EXCLUDED_PARTS for part in relative.parts)
    )


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(OUTPUT, "w", ZIP_DEFLATED) as archive:
        for path in sorted(ROOT.rglob("*")):
            relative = path.relative_to(ROOT)
            if not should_include(path):
                continue
            archive.write(path, Path("clima-seguro") / relative)
    print(OUTPUT)


if __name__ == "__main__":
    main()
