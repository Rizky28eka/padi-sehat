from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True)
class TrainConfig:
    experiment: str
    architecture: str
    image_size: int
    epochs: int
    batch_size: int
    seed: int
    classes: tuple[str, ...]
    split_by: str
    test_fraction: float


def load_config(path: str | Path) -> TrainConfig:
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    classes = tuple(raw["classes"])
    if len(set(classes)) != len(classes):
        raise ValueError("daftar kelas tidak boleh berisi duplikat")
    if raw["split"]["by"] != "source":
        raise ValueError("pemisahan data harus menurut sumber foto")
    return TrainConfig(
        experiment=raw["experiment"],
        architecture=raw["architecture"],
        image_size=int(raw["image_size"]),
        epochs=int(raw["epochs"]),
        batch_size=int(raw["batch_size"]),
        seed=int(raw["seed"]),
        classes=classes,
        split_by=raw["split"]["by"],
        test_fraction=float(raw["split"]["test_fraction"]),
    )
