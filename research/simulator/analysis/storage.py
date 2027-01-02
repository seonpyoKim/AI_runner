"""Keep research writes on the drive selected in private checkout settings."""
import os
from pathlib import Path
import tempfile
import tomllib


LAB = Path(__file__).resolve().parents[1]
CONFIG = LAB / ".local" / "storage.toml"


def root():
    """Read local settings only when storage is needed, independent of the working directory."""
    try:
        settings = tomllib.loads(CONFIG.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        raise FileNotFoundError(
            "Copy storage.example.toml to .local/storage.toml and set storage.root."
        ) from None
    except (tomllib.TOMLDecodeError, UnicodeDecodeError):
        raise ValueError("Invalid TOML in .local/storage.toml") from None

    section = settings.get("storage")
    value = section.get("root") if isinstance(section, dict) else None
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Set storage.root in .local/storage.toml")
    path = Path(value)
    if os.name != "nt" or not path.is_absolute() or len(path.drive) != 2:
        raise ValueError("storage.root must be an absolute path on a local Windows drive")
    if not Path(path.anchor).is_dir():
        raise OSError("Configured research drive is unavailable")
    resolved = _on_drive(path, path.drive)
    if resolved.is_relative_to(LAB.parents[1]):
        raise ValueError("Keep storage.root outside the repository")
    return resolved


def _on_drive(path, drive):
    if path.drive.casefold() != drive.casefold():
        raise ValueError("Research output requires the configured drive")
    resolved = path.resolve()
    if resolved.drive.casefold() != drive.casefold():
        raise ValueError("Research output resolves outside the configured drive")
    return resolved


def output(path):
    """Check both the requested drive and the destination behind any junction."""
    return _on_drive(Path(path).absolute(), root().drive)


def data_path(*parts):
    base = root()
    return _on_drive(base.joinpath(*parts), base.drive)


def scratch():
    directory = data_path("tmp")
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def temporary_directory():
    return tempfile.TemporaryDirectory(dir=scratch())


def tool_env():
    temp = str(scratch())
    return dict(os.environ, TEMP=temp, TMP=temp, TMPDIR=temp)


if __name__ == "__main__":
    try:
        tools = data_path("tools")
        temp = scratch()
    except (ValueError, OSError) as error:
        raise SystemExit(str(error)) from None
    print(tools)
    print(temp)
