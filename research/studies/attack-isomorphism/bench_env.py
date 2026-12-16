"""Environment for the IsoFlaw scripts: keys from the repo's .env, or from the file named by ISOFLAW_ENV
(used on the home router, where the scripts run without the repo)."""

from __future__ import annotations

import os
from pathlib import Path


def load_env() -> dict:
    f = Path(os.environ.get("ISOFLAW_ENV") or Path(__file__).resolve().parents[3] / ".env")
    env = {}
    for line in f.read_text().splitlines() if f.exists() else []:
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    return env
