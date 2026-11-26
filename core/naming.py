import re

from .models import BoxSpec

_RESERVED = re.compile(r'[<>:"/\\|?*\x00-\x1f]+')  # not allowed in Windows file names


def fmt_num(value: float) -> str:
    rounded = round(float(value), 3)
    return f"{rounded:.3f}".rstrip("0").rstrip(".")


def stl_filename(spec: BoxSpec) -> str:
    return f"{fmt_num(spec.width)}X{fmt_num(spec.length)}.stl"


def file_label(name: str | None, fallback: str = "") -> str:
    """A drawer name made safe for a file name: reserved characters become '_'."""
    label = _RESERVED.sub("_", name or "")
    label = re.sub(r"\s+", " ", label).strip(" .")[:60].strip(" .")
    return label or fallback
