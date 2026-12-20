"""Create the corresponding application source ZIP for the public release."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
SOURCE_FILES = [
    "LICENSE",
    "README.md",
    "requirements.txt",
    "main.py",
    "converter.py",
    "ffmpeg_manager.py",
    "psp_validator.py",
    "run.bat",
    "build.bat",
    "installer.iss",
    "ui/__init__.py",
    "ui/blue_wave.py",
    "ui/handheld_controls.py",
    "ui/handheld_skin.py",
    "ui/main_window.py",
    "ui/segment_display.py",
    "assets/video-loop.png",
    "assets/video-loop.ico",
    "packaging/INSTALL-NOTES.txt",
    "packaging/release-requirements.txt",
    "packaging/create_source_archive.py",
]


def main():
    files = [ROOT / name for name in SOURCE_FILES]
    files.extend(sorted((ROOT / "packaging" / "licenses").glob("*.txt")))
    if any(not path.is_file() for path in files):
        raise FileNotFoundError("A required release source file is missing.")
    destination = ROOT / "dist" / "Pocket-Video-Converter-Source.zip"
    destination.parent.mkdir(exist_ok=True)
    with ZipFile(destination, "w", compression=ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, path.relative_to(ROOT).as_posix())
    print(f"Created {destination}")


if __name__ == "__main__":
    main()
