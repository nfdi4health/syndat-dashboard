import os

import matplotlib
import seaborn as sns
import numpy as np
import matplotlib.pyplot as plt
from pandas.api.types import is_string_dtype

import syndat.visualization

from api.data_loader import one_hot_encode


def _is_categorical(real_column, virtual_column):
    """Whether a column is shown as categories, matching the column types page.

    A column counts as categorical when either frame holds text, which also
    covers pairs whose types were exported differently.
    """
    return is_string_dtype(real_column) or is_string_dtype(virtual_column)


def create_distribution_plots(real_patients, virtual_patients, store_destination):
    """Write one distribution plot per column via syndat's own visualisation.

    syndat renders violins with summary statistics for numerical columns and
    frequency comparisons for categorical ones, drawing each frame separately
    so unequal sample sizes keep all their rows. The plot type follows the
    column dtype rather than syndat's batch helper, which guesses from the
    column sum and renders e.g. a decimal feature as categories.
    """
    if set(real_patients.columns) != set(virtual_patients.columns):
        raise ValueError("Real and virtual patients have different columns. Please check column names and retry.")
    matplotlib.use("Agg")
    for column in real_patients.columns:
        if _is_categorical(real_patients[column], virtual_patients[column]):
            syndat.visualization.plot_categorical_feature(
                column, real_patients, virtual_patients
            )
        else:
            syndat.visualization.plot_numerical_feature(
                column, real_patients, virtual_patients
            )
        figure = plt.gcf()
        figure.savefig(os.path.join(store_destination, f"{column}.png"), bbox_inches="tight")
        plt.close(figure)


def create_correlation_plots(real_patients, virtual_patients, store_destination):
    names = ["dec_rp", "dec_vp"]
    # Categorical features take part via one-hot encoding, and both frames are
    # encoded together so the two heatmaps share their columns and order.
    real_encoded, virtual_encoded = one_hot_encode(real_patients, virtual_patients)
    correlation_matrices = []
    for patient_type in [real_encoded, virtual_encoded]:
        numeric_df = patient_type.select_dtypes(include=[np.number])
        if numeric_df.shape[1] == 0:
            correlation_matrices.append(None)
        else:
            correlation_matrices.append(numeric_df.corr())

    # Use a shared color scale across real and synthetic plots so that equal
    # correlation values map to equal colors and the plots stay comparable.
    finite_values = [
        matrix.to_numpy()
        for matrix in correlation_matrices
        if matrix is not None
    ]
    if finite_values:
        combined = np.concatenate([values.ravel() for values in finite_values])
        combined = combined[np.isfinite(combined)]
    else:
        combined = np.array([])
    if combined.size == 0:
        vmin, vmax = -1.0, 1.0
    else:
        vmin, vmax = float(combined.min()), float(combined.max())

    for idx, correlation_matrix in enumerate(correlation_matrices):
        plt.figure()
        plt.title("Correlation")
        if correlation_matrix is None:
            ax = plt.gca()
            ax.axis('off')
            ax.text(0.5, 0.5, "No numeric columns for correlation", ha='center', va='center')
        else:
            ax = sns.heatmap(correlation_matrix, vmin=vmin, vmax=vmax)
        fig = ax.get_figure()
        fig.savefig(store_destination + "/" + names[idx] + '.png', bbox_inches="tight")
        matplotlib.pyplot.close(fig)
