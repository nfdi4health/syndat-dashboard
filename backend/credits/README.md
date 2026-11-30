# Third-party credits

Licence texts for third-party components that SYNDAT redistributes in a form
that does not already carry them.

| Component | Licence | Text |
| --- | --- | --- |
| `anonymeter` | Clear BSD | [`anonymeter/LICENSE.md`](anonymeter/LICENSE.md) |

`anonymeter` provides the privacy risk estimates in `backend/api/privacy.py`.
The Clear BSD licence grants no patent rights and the upstream code is
patent-pending (US-20230401336-A1); see the licence text for the exact wording.

`backend/Dockerfile` copies this directory into the backend image as
`/credits`, so the notices travel with every published artifact.

Other dependencies keep their own licence files: Python packages install them
into `*.dist-info/licenses` inside the image, and the frontend ships only
permissively licensed code (MIT, ISC, BSD, Apache-2.0).
