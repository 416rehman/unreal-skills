"""Build a ZIP with the .agents and .claude skill layouts from skills/ in this checkout."""

import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"


def bundle_files():
    for path in [ROOT / ".gitignore", ROOT / "LICENSE", ROOT / "README.md", Path(__file__).resolve()]:
        yield path, path.relative_to(ROOT).as_posix()
    for path in sorted((ROOT / "audit").iterdir()):
        if path.is_file() and path.suffix in {".md", ".json"}:
            yield path, path.relative_to(ROOT).as_posix()
    for skill in sorted(SKILLS.iterdir()):
        if not (skill / "SKILL.md").is_file():
            continue
        for path in sorted(skill.rglob("*")):
            if not path.is_file() or "__pycache__" in path.parts or path.suffix in {".pyc", ".pyo"}:
                continue
            for client in (".agents", ".claude"):
                yield path, f"{client}/skills/{path.relative_to(SKILLS).as_posix()}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="path to a new .zip file")
    output = parser.parse_args().output
    if output.suffix.lower() != ".zip":
        parser.error("output must have a .zip extension")
    if output.exists():
        parser.error(f"output already exists: {output}")
    files = list(bundle_files())
    with output.open("xb") as stream:
        try:
            with ZipFile(stream, "w") as archive:
                for source, member in files:
                    entry = ZipInfo(member)
                    entry.create_system = 3
                    entry.external_attr = 0o100644 << 16
                    archive.writestr(entry, source.read_bytes(), compress_type=ZIP_DEFLATED)
        except BaseException:
            stream.close()
            output.unlink()
            raise
    print(output.resolve())


if __name__ == "__main__":
    main()
