"""Files that must survive a power cut or a full disk: the old one stays whole until the new one is really on the disk."""
import json
import os
from typing import Any


def write_text(path: str, text: str) -> None:
    """All of it or nothing. Raises OSError (disk full, no such folder), and then the old file is still there."""
    path = os.path.realpath(path)
    tmp = f"{path}.{os.getpid()}.tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except OSError:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise
    fd = os.open(os.path.dirname(path), os.O_RDONLY)        # the new name too
    try:
        os.fsync(fd)
    except OSError:
        pass
    finally:
        os.close(fd)


def write_json(path: str, d: Any, **kw: Any) -> None:
    write_text(path, json.dumps(d, **kw))
