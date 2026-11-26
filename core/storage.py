from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from .models import Project
from .naming import file_label


class SaveError(ValueError):
    pass


def resolve_folder(folder: str) -> Path:
    """The save folder as an absolute, existing directory, or SaveError."""
    text = (folder or "").strip().strip('"')
    if not text:
        raise SaveError("Enter a folder.")
    path = Path(text).expanduser()
    if not path.is_absolute():
        raise SaveError("Use a full path, for example C:\\Users\\you\\Documents\\Drawers.")
    if not path.is_dir():
        raise SaveError(f"Folder not found: {path}")
    return path.resolve()


def save_project(data: dict, folder: str, overwrite: bool = False) -> Path:
    """Write the project as <drawer name>.json into folder. Raises FileExistsError unless overwrite."""
    project = Project.model_validate(data)  # never write something Open project would reject
    target = resolve_folder(folder) / f"{file_label(project.name, 'griddrawer-project')}.json"
    if target.exists() and not overwrite:
        raise FileExistsError(str(target))
    target.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return target


# Runs in its own process so the dialog never touches the server's threads.
_PICKER = r"""
import sys, tkinter
from tkinter import filedialog
root = tkinter.Tk()
root.withdraw()
root.attributes("-topmost", True)  # open above the browser
folder = filedialog.askdirectory(parent=root, title="Choose where Save project puts files",
                                 initialdir=sys.argv[1] or None, mustexist=True)
root.destroy()
sys.stdout.write(folder or "")
"""


def pick_folder(initial: str = "", runner=subprocess.run, timeout: int = 600) -> str | None:
    """Show the system folder picker on this PC. Returns the chosen folder, or None if cancelled."""
    start = initial if initial and Path(initial).is_dir() else ""
    result = runner([sys.executable, "-c", _PICKER, start], capture_output=True, text=True, timeout=timeout,
                    encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})  # Korean folder names
    if result.returncode != 0:
        raise SaveError(f"Could not open the folder picker: {(result.stderr or '').strip()[-300:]}")
    chosen = (result.stdout or "").strip()
    return str(Path(chosen).resolve()) if chosen else None
