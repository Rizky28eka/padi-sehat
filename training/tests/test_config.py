from pathlib import Path

import pytest

from padi_training.config import load_config

BASE = Path(__file__).resolve().parents[1] / "configs" / "baseline.yaml"


def test_baseline_config_loads():
    cfg = load_config(BASE)
    assert cfg.split_by == "source"
    assert "healthy" in cfg.classes
    assert 0 < cfg.test_fraction < 1


def test_duplicate_classes_rejected(tmp_path):
    bad = tmp_path / "bad.yaml"
    bad.write_text(
        BASE.read_text(encoding="utf-8").replace("  - blast", "  - healthy"), encoding="utf-8"
    )
    with pytest.raises(ValueError):
        load_config(bad)
