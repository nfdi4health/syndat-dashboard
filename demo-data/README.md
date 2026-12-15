# Demo data

One real dataset and one synthetic twin with the same columns, for a first run
of the dashboard.

| File | Rows | What it is |
| --- | --- | --- |
| [`heart-disease-real.csv`](heart-disease-real.csv) | 303 | Real patient records from the UCI Heart Disease dataset |
| [`heart-disease-synthetic.csv`](heart-disease-synthetic.csv) | 500 | Synthetic records generated from the real ones |

Upload the first file as **Real Data** and the second as **Synthetic Data** on
the Input page. All fourteen columns match, so no further preparation is
needed.

The synthetic file comes from a Gaussian copula fitted on the real data. It
reproduces the marginal distributions closely and the rank correlations
approximately, so expect a high distribution score and a moderate correlation
score; the gap is the quality of the model, not a problem with the dashboard.
Six real values are missing (four in `ca`, two in `thal`), which is deliberate:
the dashboard drops incomplete rows, so it scores 297 of the 303 real rows.

The same pair ships with the [`syndat`](https://github.com/SCAI-BIO/syndat)
Python package under `examples/data/`. There the real file keeps the integer
codes of the UCI attribute description; the copy here maps them to labels
(`male` instead of `1`, `asymptomatic` instead of `4`) so the plots are readable.
To rebuild both files from a checkout of that repository:

```python
from examples.demo_data import load_real, load_synthetic

load_real().to_csv("heart-disease-real.csv", index=False)
load_synthetic().to_csv("heart-disease-synthetic.csv", index=False)
```

## Citation and licence

Janosi, A., Steinbrunn, W., Pfisterer, M., & Detrano, R. (1989).
*Heart Disease* [Dataset]. UCI Machine Learning Repository.
<https://doi.org/10.24432/C52P4X>

Both files are licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/),
separately from the MIT licence that covers the code. The synthetic file is
derived from the real one and carries the same licence. It is evaluation
material, not a de-identified release: a copula model offers no privacy
guarantee.
