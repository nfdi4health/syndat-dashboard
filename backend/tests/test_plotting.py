import numpy as np
import pandas as pd
import pytest

from api import plotting


@pytest.fixture
def capture_heatmap(monkeypatch):
    calls = []
    import seaborn as sns

    original = sns.heatmap

    def spy(data, **kwargs):
        calls.append({"data": data, **kwargs})
        return original(data, **kwargs)

    monkeypatch.setattr(sns, "heatmap", spy)
    return calls


def test_correlation_plots_share_color_scale(capture_heatmap, tmp_path):
    rng = np.random.default_rng(0)
    real = pd.DataFrame({"a": np.arange(10.0), "b": np.arange(10.0)})
    virtual = pd.DataFrame(
        {"a": rng.normal(size=50), "b": rng.normal(size=50)}
    )

    plotting.create_correlation_plots(real, virtual, str(tmp_path))

    assert len(capture_heatmap) == 2
    assert capture_heatmap[0]["vmin"] == capture_heatmap[1]["vmin"]
    assert capture_heatmap[0]["vmax"] == capture_heatmap[1]["vmax"]
    assert (tmp_path / "dec_rp.png").exists()
    assert (tmp_path / "dec_vp.png").exists()


def test_correlation_plots_include_categorical_features(capture_heatmap, tmp_path):
    # Both heatmaps must cover the same columns, categorical features included,
    # so the two matrices can be read side by side.
    real = pd.DataFrame(
        {"age": [30.0, 40.0, 50.0, 60.0], "sex": ["female", "male", "female", "male"]}
    )
    virtual = pd.DataFrame(
        {"age": [31.0, 41.0, 51.0], "sex": ["male", "female", "male"]}
    )

    plotting.create_correlation_plots(real, virtual, str(tmp_path))

    assert len(capture_heatmap) == 2
    columns = list(capture_heatmap[0]["data"].columns)
    assert "sex_female" in columns
    assert "sex_male" in columns
    assert columns == list(capture_heatmap[1]["data"].columns)
    assert (tmp_path / "dec_rp.png").exists()
    assert (tmp_path / "dec_vp.png").exists()


def test_correlation_plots_handle_pairs_without_categorical_columns(
    capture_heatmap, tmp_path
):
    real = pd.DataFrame({"a": np.arange(5.0), "b": np.arange(5.0)})
    virtual = pd.DataFrame({"a": np.arange(5.0) + 1, "b": np.arange(5.0) + 1})

    plotting.create_correlation_plots(real, virtual, str(tmp_path))

    assert len(capture_heatmap) == 2
    assert list(capture_heatmap[0]["data"].columns) == ["a", "b"]
