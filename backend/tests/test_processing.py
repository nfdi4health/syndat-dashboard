import numpy as np
import pandas as pd
import pytest

from api import classification, processing
from api.data_loader import encode_categorical_columns


@pytest.fixture
def dataset_dir(tmp_path, monkeypatch):
    """Create a minimal aligned dataset pair and run inside the temp tree."""

    def build(real, virtual, name="default"):
        patients = tmp_path / "datasets" / name / "patients"
        patients.mkdir(parents=True, exist_ok=True)
        real.to_csv(patients / "real.csv", index=False)
        virtual.to_csv(patients / "synthetic.csv", index=False)
        return name

    monkeypatch.chdir(tmp_path)
    return build


def _frames(real_rows=20, virtual_rows=30, real_missing=2):
    rng = np.random.default_rng(0)
    real = pd.DataFrame(
        {
            "age": rng.integers(20, 70, real_rows),
            "sex": rng.choice(["female", "male"], real_rows),
        }
    )
    real.loc[: real_missing - 1, "age"] = np.nan
    virtual = pd.DataFrame(
        {
            "age": rng.integers(20, 70, virtual_rows),
            "sex": rng.choice(["female", "male"], virtual_rows),
        }
    )
    return real, virtual


def test_load_and_clean_keeps_all_usable_rows(dataset_dir):
    real, virtual = _frames()
    name = dataset_dir(real, virtual)

    real_clean, virtual_clean = processing.load_and_clean(name)

    assert real_clean.shape[0] == len(real) - 2
    # The synthetic frame is not truncated to the size of the real one.
    assert virtual_clean.shape[0] == len(virtual)
    assert list(real_clean.columns) == list(virtual_clean.columns)


def test_load_and_clean_keeps_rows_when_dropping_everything(dataset_dir):
    real, virtual = _frames()
    real["age"] = np.nan
    name = dataset_dir(real, virtual)

    real_clean, virtual_clean = processing.load_and_clean(name)

    # Instead of crashing or returning an empty frame, the missing values stay
    # in the data and are treated as a level.
    assert real_clean.shape[0] == len(real)
    assert virtual_clean.shape[0] == len(virtual)
    assert not real_clean.isna().any().any()


def test_load_and_encode_maps_labels_to_shared_codes(dataset_dir):
    real, virtual = _frames()
    name = dataset_dir(real, virtual)

    real_clean, virtual_clean = processing.load_and_clean(name)
    real_enc, virtual_enc = processing.load_and_encode(name)

    female_codes = set(real_enc.loc[real_clean["sex"] == "female", "sex"])
    male_codes = set(real_enc.loc[real_clean["sex"] == "male", "sex"])
    assert female_codes.isdisjoint(male_codes)
    assert female_codes | male_codes == {0, 1}
    assert set(virtual_enc.loc[virtual_clean["sex"] == "female", "sex"]) == female_codes
    assert set(virtual_enc.loc[virtual_clean["sex"] == "male", "sex"]) == male_codes


def test_encode_categorical_columns_uses_union_of_levels():
    real = pd.DataFrame({"sex": ["female", "male"]})
    virtual = pd.DataFrame({"sex": ["female", "male", "diverse"]})

    real_enc, virtual_enc = encode_categorical_columns(real, virtual)

    # Codes follow the sorted union, so a level that occurs in only one frame
    # does not shift the codes of the other one.
    assert real_enc["sex"].tolist() == [1, 2]
    assert virtual_enc["sex"].tolist() == [1, 2, 0]


def test_auc_is_reproducible_after_reseeding():
    rng = np.random.default_rng(1)
    real = pd.DataFrame({"a": rng.normal(size=200), "b": rng.normal(size=200)})
    virtual = pd.DataFrame({"a": rng.normal(size=200), "b": rng.normal(size=200)})

    processing._reset_random_state()
    first = classification.get_auc(real, virtual)
    processing._reset_random_state()
    second = classification.get_auc(real, virtual)

    assert first == pytest.approx(second)
