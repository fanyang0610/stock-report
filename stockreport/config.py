"""Paths, config.toml and logging."""

import logging
import os
import tomllib
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("STOCKREPORT_DATA") or ROOT / "data")  # another data root: backtest/bench.py's frozen inputs
REPORTS = ROOT / "reports"
LOGS = ROOT / "logs"

with open(ROOT / "config.toml", "rb") as f:
    CONFIG = tomllib.load(f)


def setup_logging(console: bool = True) -> None:
    LOGS.mkdir(exist_ok=True)
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s", "%H:%M:%S")
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    handlers = [logging.FileHandler(LOGS / f"{date.today().isoformat()}.log", encoding="utf-8")]
    for handler in handlers + ([logging.StreamHandler()] if console else []):
        handler.setFormatter(fmt)
        root.addHandler(handler)
    logging.getLogger("httpx").setLevel(logging.WARNING)
