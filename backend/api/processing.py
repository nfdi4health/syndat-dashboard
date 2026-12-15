import random as rnd
import numpy as np
from fastapi import HTTPException
from pandas.core.dtypes.common import is_numeric_dtype

from api import classification, visualization, data_loader, filtering, plotting, privacy, sanity


def _reset_random_state():
    """Pin the generators the metric helpers draw from.

    syndat's discriminator builds an unseeded random forest, so without this
    the same uploaded files produce different discrimination scores on every
    run. Processing is serialised by the route lock, so resetting the global
    generators is safe.
    """
    np.random.seed(sanity.RANDOM_STATE)
    rnd.seed(sanity.RANDOM_STATE)


def process_auc(dataset_name):
    real, virtual = load_and_clean(dataset_name)
    _reset_random_state()
    auc = classification.get_auc(real, virtual)
    np.save("datasets/" + dataset_name + "/results/auc.npy", auc)
    np.save(
        "datasets/" + dataset_name + "/results/real_row_counts.npy",
        get_real_row_counts(dataset_name),
    )


def get_real_row_counts(dataset_name):
    # Number of real rows total and usable (no missing values) for the AUC score.
    # Persisted so the frontend can warn when the score rests on very few rows,
    # since the raw real data is not kept for stored datasets.
    data_root_dir = "datasets/" + dataset_name + "/patients"
    real, _ = data_loader.load_data_decoded(data_root_dir, row_limit=None)
    total_rows = int(real.shape[0])
    usable_rows = int(real.dropna().shape[0])
    return np.array([total_rows, usable_rows])


def process_jsd(dataset_name):
    real, virtual = load_and_clean(dataset_name)
    jsd = classification.get_jsd(real, virtual)
    np.save("datasets/" + dataset_name + "/results/jsd.npy", jsd)


def process_norm(dataset_name):
    real, virtual = load_and_clean(dataset_name)
    norm = classification.get_norm_score(real, virtual)
    np.save("datasets/" + dataset_name + "/results/norm.npy", norm)


def process_singling_out_risk(dataset_name):
    real_enc, virtual_enc = load_and_encode(dataset_name)
    risk = privacy.get_singling_out_risk(real_enc, virtual_enc)
    np.save("datasets/" + dataset_name + "/results/risk_singling_out.npy", risk)


def process_linkability_risk(dataset_name):
    real_enc, virtual_enc = load_and_encode(dataset_name)
    risk = privacy.get_linkability_risk(real_enc, virtual_enc)
    np.save("datasets/" + dataset_name + "/results/risk_linkability.npy", risk)


def process_inference_risk(dataset_name):
    real_enc, virtual_enc = load_and_encode(dataset_name)
    risk = privacy.get_inference_risk(real_enc, virtual_enc)
    np.save("datasets/" + dataset_name + "/results/risk_inference.npy", risk)


def get_column_types(dataset_name):
    data_root_dir = "datasets/" + dataset_name + "/patients"
    real, virtual = data_loader.load_data_decoded(data_root_dir)
    column_types = filtering.get_column_types(real)
    np.save("datasets/" + dataset_name + "/results/column_types.npy", column_types)


def process_tsne(dataset_name):
    real_enc, virtual_enc = load_and_encode(dataset_name)
    if real_enc.shape[0] > 1000:
        real_subsampled = real_enc.sample(1000, random_state=42)
        virtual_subsampled = virtual_enc.sample(1000, random_state=42)
        x_real, y_real, x_virtual, y_virtual = visualization.get_tsne_plot_data(real_subsampled, virtual_subsampled)
    else:
        x_real, y_real, x_virtual, y_virtual = visualization.get_tsne_plot_data(real_enc, virtual_enc)
    np.save("datasets/" + dataset_name + "/results/x_real.npy", x_real)
    np.save("datasets/" + dataset_name + "/results/y_real.npy", y_real)
    np.save("datasets/" + dataset_name + "/results/x_virtual.npy", x_virtual)
    np.save("datasets/" + dataset_name + "/results/y_virtual.npy", y_virtual)


def get_outlier_scores(dataset_name):
    _, virtual_enc = load_and_encode(dataset_name)
    outlier_scores = classification.get_outliers(virtual_enc, anomaly_score=True)
    np.save("datasets/" + dataset_name + "/results/anomaly_scores.npy", outlier_scores)


def create_violin_plots(dataset_name, store_destination=None):
    data_root_dir = "datasets/" + dataset_name + "/patients"
    real, virtual = data_loader.load_data_decoded(data_root_dir)
    destination = store_destination or "datasets/" + dataset_name + "/plots/violin"
    plotting.create_distribution_plots(real, virtual, destination)


def create_correlation_plots(dataset_name):
    data_root_dir = "datasets/" + dataset_name + "/patients"
    real, virtual = data_loader.load_data_decoded(data_root_dir)
    plotting.create_correlation_plots(real, virtual, "datasets/" + dataset_name + "/plots/correlation")


def load_and_clean(dataset_name):
    """Load the patient pair with incomplete rows removed from each frame.

    Rows are dropped independently, so both frames keep all of their usable
    rows. syndat's metrics handle missing values and unequal sample sizes
    themselves; truncating to the smaller frame here would throw away data and
    make every score depend on a random draw.
    """
    data_root_dir = "datasets/" + dataset_name + "/patients"
    real, virtual = data_loader.load_data_decoded(data_root_dir)
    real_clean = real.dropna()
    virtual_clean = virtual.dropna()
    if real_clean.shape[0] == 0 or virtual_clean.shape[0] == 0:
        # Nothing left to drop: keep the rows and treat missing values as a level.
        return _encode_nan_values(real=real, virtual=virtual)
    return real_clean, virtual_clean


def load_and_encode(dataset_name):
    """Load cleaned frames with categorical columns encoded for numeric models.

    anonymeter, t-SNE and the isolation forest work on numbers, so the
    categorical levels are encoded over both frames at once.
    """
    real, virtual = load_and_clean(dataset_name)
    return data_loader.encode_categorical_columns(real, virtual)


def _encode_nan_values(real, virtual):
    # Fill missing values without dropping rows.
    real_filled = real.copy()
    virtual_filled = virtual.copy()
    for col in real_filled.columns:
        if is_numeric_dtype(real_filled[col]):
            # Use real median as a stable default; fall back to 0 if the column is entirely NaN.
            median = real_filled[col].median()
            fill_value = 0 if np.isnan(median) else median
            real_filled[col] = real_filled[col].fillna(fill_value)
            virtual_filled[col] = virtual_filled[col].fillna(fill_value)
        else:
            real_filled[col] = real_filled[col].fillna("__MISSING__")
            virtual_filled[col] = virtual_filled[col].fillna("__MISSING__")
    return real_filled, virtual_filled
