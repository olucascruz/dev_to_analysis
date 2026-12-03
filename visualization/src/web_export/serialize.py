"""JSON writing for the static site."""
import json
import math
import os
import shutil

import numpy as np
import pandas as pd


def clean(value):
    """A value ready for JSON: numpy -> Python, NaN/NaT -> None, floats rounded to keep files small."""
    if isinstance(value, dict):
        return {str(key): clean(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, np.ndarray, pd.Series)):
        return [clean(item) for item in value]
    if value is None or value is pd.NaT:
        return None
    if isinstance(value, (bool, np.bool_)):
        return bool(value)
    if isinstance(value, (int, np.integer)):
        return int(value)
    if isinstance(value, (float, np.floating)):
        value = float(value)
        if math.isnan(value) or math.isinf(value):
            return None
        return int(value) if value.is_integer() else round(value, 4)
    if isinstance(value, pd.Timestamp):
        return value.isoformat()
    return value


def write_json(path: str, payload) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as file:
        # allow_nan=False: fail here instead of writing a file the browser cannot parse
        json.dump(clean(payload), file, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def replace_folder(new: str, target: str) -> None:
    """Swaps `target` for the freshly built `new` folder, so a failed build never leaves a half site.

    `new` is only complete when this runs. On Windows a folder that another process holds open
    (OneDrive syncing, a local server) cannot be renamed; then the files are copied over instead.
    """
    old = target + ".old"
    if os.path.exists(old):
        shutil.rmtree(old)
    try:
        if os.path.exists(target):
            os.replace(target, old)
        os.replace(new, target)
    except PermissionError:
        if os.path.exists(old) and not os.path.exists(target):
            os.replace(old, target)  # undo the first rename
        _sync_folder(new, target)
        shutil.rmtree(new)
    if os.path.exists(old):
        shutil.rmtree(old)


def _sync_folder(source: str, target: str) -> None:
    """Makes `target` hold exactly the files of `source`: copies every file, removes the extra ones."""
    shutil.copytree(source, target, dirs_exist_ok=True)
    for root, dirs, files in os.walk(target, topdown=False):
        relative = os.path.relpath(root, target)
        for name in files:
            if not os.path.exists(os.path.join(source, relative, name)):
                os.remove(os.path.join(root, name))
        for name in dirs:
            path = os.path.join(root, name)
            if not os.path.exists(os.path.join(source, relative, name)) and not os.listdir(path):
                os.rmdir(path)
