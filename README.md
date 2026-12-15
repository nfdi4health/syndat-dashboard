<p align="left">
	<picture>
		<source media="(prefers-color-scheme: dark)" srcset="frontend/public/brand/syndat_dashboard_white.svg">
		<img alt="SYNDAT Dashboard" src="frontend/public/brand/syndat_dashboard.svg">
	</picture>
</p>

<p align="left"><a href="https://doi.org/10.5281/zenodo.15399485"><img src="https://img.shields.io/badge/DOI-10.5281%2Fzenodo.15399485-blue.svg" alt="DOI"></a>&nbsp;<a href="https://github.com/nfdi4health/syndat-dashboard/actions/workflows/system-tests.yml"><img src="https://github.com/nfdi4health/syndat-dashboard/actions/workflows/system-tests.yml/badge.svg" alt="Tests"></a>&nbsp;<a href="https://github.com/nfdi4health/syndat-dashboard/releases"><img src="https://img.shields.io/github/v/release/nfdi4health/syndat-dashboard" alt="Latest Release"></a>&nbsp;<a href="https://github.com/nfdi4health/syndat-dashboard/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-GPL--3.0--only-blue.svg?style=flat-square&logo=gnu&logoColor=white" alt="License: GPL-3.0-only"></a></p>

SYNDAT compares synthetic patient-level data with the original tabular data.
The dashboard brings together quality metrics, privacy risk estimates, and plots
for examining where the datasets agree and where they differ.

Developed as part of TA6.4 of the [NFDI4Health Initiative](https://www.nfdi4health.de/).

## The dashboard

The dashboard presents three quality scores and three privacy risk estimates.
Distribution plots, correlation heatmaps, and an interactive embedding help
identify outliers and features that differ between original and synthetic data.

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="docs/images/syndat-dashboard-scores.png">
        <img src="docs/images/syndat-dashboard-scores.png" alt="Results page with dataset selection, three quality scores, and three privacy risk estimates" width="100%">
      </a>
      <br>Quality and privacy scores
    </td>
    <td width="50%" valign="top">
      <a href="docs/images/syndat-dashboard-scatter.png">
        <img src="docs/images/syndat-dashboard-scatter.png" alt="Patient distribution view with original records in blue and synthetic records in orange, including the view controls and legend" width="100%">
      </a>
      <br>Patient distributions
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="docs/images/syndat-dashboard-features.png">
        <img src="docs/images/syndat-dashboard-features.png" alt="Feature selection and violin plots comparing reference and synthetic age distributions, with descriptive statistics" width="100%">
      </a>
      <br>Feature distributions
    </td>
    <td width="50%" valign="top">
      <a href="docs/images/syndat-dashboard-correlations.png">
        <img src="docs/images/syndat-dashboard-correlations.png" alt="Correlation heatmap with controls for switching between reference and synthetic data" width="100%">
      </a>
      <br>Correlations
    </td>
  </tr>
</table>

## Using SYNDAT

1. Upload the original and synthetic datasets as CSV files with matching column names on the **Input** page.
2. Start evaluation to compute the metrics and plots.
3. Open **Results** to inspect the scores, distributions, outliers, and correlations.
4. Save results under a dataset name to revisit them or compare scores from different synthetic data generation runs on the **Datasets Summary** page.

SYNDAT Dashboard does not store real data and will only use it for score calculation during runtime.

The [`demo-data/`](demo-data) folder contains example data that can be used for testing on the input page.

## Running locally

The dashboard can be deployed locally at data-holding institutions.

### Docker

From the repository root:

```bash
docker compose up --build
```

Open the dashboard at [localhost:3000](http://localhost:3000) and the API
documentation at [localhost:8000/docs](http://localhost:8000/docs).

### Local development

CI uses [Node.js 24](https://nodejs.org/) and
[Python 3.12](https://www.python.org/downloads/).

From the repository root, create a Python environment and start the backend:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install --requirement backend/requirements.txt
cd backend
uvicorn api.routes:app --reload
```

In a second terminal, also from the repository root:

```bash
cd frontend
npm ci --legacy-peer-deps
REACT_APP_API_BASE_URL=http://localhost:8000 npm run dev
```

Open [localhost:3000](http://localhost:3000). The API URL can also be set in
[`frontend/.env`](frontend/.env); it is read when Vite starts or builds the frontend.

### System tests

The end-to-end tests live in [`e2e/`](e2e) and use
[Playwright](https://playwright.dev/). They expect a running deployment, which
CI provides through Docker Compose:

```bash
docker compose up --build -d
cd e2e
npm ci
npx playwright install --with-deps chromium
npm test
```

`E2E_BASE_URL` and `E2E_API_URL` default to `http://localhost:3000` and
`http://127.0.0.1:8000`. The HTML report is written to
`e2e/playwright-report/`.

### Python package

For evaluation and visualization directly in Python, use the separate
[`syndat` package](https://github.com/SCAI-BIO/syndat):

```bash
pip install syndat
```

## API authentication

The `/datasets/import` and `/datasets/export` endpoints use HTTP Basic
Authentication. Change the development credentials before exposing the API
outside your local machine.

For local development, set these variables before starting the backend;
otherwise it reads the defaults from [`backend/.env`](backend/.env):

```bash
export SYNDAT_ADMIN_USERNAME=your_username
export SYNDAT_ADMIN_PASSWORD=your_password
```

For Docker, change the backend service's environment settings in
[`docker-compose.yml`](docker-compose.yml). The Compose file sets the container
credentials explicitly; exporting variables in your shell does not override them.

## Citation

If you use **SYNDAT** in your research, please cite:

```bibtex
@article{Adams_On_the_fidelity_2025,
  author  = {Adams, Tim and Birkenbihl, Colin and Otte, Karen and
             Ng, Hwei Geok and Rieling, Jonas Adrian and
             Näher, Anatol-Fiete and Sax, Ulrich and Prasser, Fabian and Fröhlich, Holger},
  title   = {On the fidelity versus privacy and utility trade-off of synthetic patient data},
  journal = {iScience},
  volume  = {28},
  year    = {2025},
  doi     = {10.1016/j.isci.2025.112382}
}
```

## Support and license

For questions or support, contact the NFDI4Health helpdesk at
[helpdesk@nfdi4health.de](mailto:helpdesk@nfdi4health.de).
For bugs and feature requests, use the
[issue tracker](https://github.com/nfdi4health/syndat-dashboard/issues).

Copyright (C) 2025 Fraunhofer SCAI.

The repository is licensed under
[GPL-3.0-only](LICENSE).
