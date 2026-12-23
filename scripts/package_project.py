"""Собрать полные архивы проекта для GitHub и Google Drive."""
from pathlib import Path
import hashlib
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
GITHUB_ZIP = DIST / "KODA_GitHub.zip"
DRIVE_ZIP = DIST / "KODA_Google_Drive.zip"
REQUIRED = {
    "PROJECT_GUIDE.md",
    "docs/DOCUMENTATION_INDEX.md",
    "docs/mini/FUNCTIONAL_SPEC.md",
    "docs/mini/TECHNICAL_DESIGN.md",
    "docs/mini/IMPLEMENTATION_PLAN.md",
    "docs/mini/TEST_AND_ACCEPTANCE.md",
    "docs/mini/RISKS_AND_OPEN_QUESTIONS.md",
    "procurement/COMPACT.csv",
    "procurement/COMPACT_TOOLS.csv",
    "docs/mini/COMPACT.md",
    "procurement/MINI_N8R2.csv",
    "procurement/MINI_TOOLS.csv",
    "docs/mini/N8R2.md",
    "procurement/KODA_MINI_PURCHASE_PLAN.md",
    "references/koda_visual.png",
    "docs/index.html",
    "docs/.nojekyll",
    "app/package.json",
    "app/src/main.js",
    ".gitignore",
}


def included(path: Path) -> bool:
    relative = path.relative_to(ROOT)
    parts = set(relative.parts)
    excluded = {".git", "dist", ".tools", ".upload", ".checks", "node_modules", "__pycache__", ".pytest_cache", ".pio", ".venv"}
    if parts & excluded:
        return False
    if path.suffix in {".pyc", ".pyo"}:
        return False
    return path.is_file()


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    DIST.mkdir(exist_ok=True)
    files = sorted((p for p in ROOT.rglob("*") if included(p)), key=lambda p: p.as_posix())
    names = {p.relative_to(ROOT).as_posix() for p in files}
    missing = REQUIRED - names
    assert not missing, f"Не хватает файлов: {sorted(missing)}"

    with zipfile.ZipFile(GITHUB_ZIP, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in files:
            archive.write(path, arcname=f"KODA/{path.relative_to(ROOT).as_posix()}")
    shutil.copyfile(GITHUB_ZIP, DRIVE_ZIP)

    for path in (GITHUB_ZIP, DRIVE_ZIP):
        with zipfile.ZipFile(path) as archive:
            assert archive.testzip() is None, f"Повреждён архив {path.name}"
            archived = set(archive.namelist())
            for name in REQUIRED:
                assert f"KODA/{name}" in archived, f"{path.name}: нет {name}"
            assert len(archived) == len(files), f"{path.name}: изменилось число файлов"

    lines = [
        "Полные архивы проекта KODA",
        f"Файлов проекта в каждом архиве: {len(files)}",
        "Корневая папка внутри архива: KODA/",
        "",
    ]
    for path in (GITHUB_ZIP, DRIVE_ZIP):
        lines.extend([
            f"Файл: {path.name}",
            f"Размер: {path.stat().st_size} байт",
            f"SHA-256: {digest(path)}",
            "",
        ])
    (DIST / "SHA256SUMS.txt").write_text("\n".join(lines), encoding="utf-8")
    (DIST / "CONTENTS.txt").write_text("\n".join(sorted(names)) + "\n", encoding="utf-8")
    print(f"Файлов в архиве: {len(files)}")
    for path in (GITHUB_ZIP, DRIVE_ZIP):
        print(f"{path}: {path.stat().st_size} байт; SHA-256 {digest(path)}")


if __name__ == "__main__":
    main()
