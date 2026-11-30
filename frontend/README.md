# Frontend (Vite + React)

This frontend uses Vite for development/build.

## Scripts

- `npm run dev`: Start the dev server on http://localhost:3000
- `npm run build`: Build production assets into `dist/`
- `npm run preview`: Preview the production build locally
- `npm test`: Run tests via Vitest

## Environment

Configure the API base URL via `.env`:

```
REACT_APP_API_BASE_URL=http://localhost:8000
```

Vite injects this value and it is used throughout the app (see Axios calls).

### Analytics

Google Analytics is opt-in and disabled by default, so local builds,
`docker compose` and self-hosted deployments ship without it. Set the
measurement id to enable it:

```
VITE_GA_MEASUREMENT_ID=G-1J364P2R8H
```

Only the public instance and the published release artifacts in the GitHub
container registry set this value (see `.github/workflows/docker-publish.yaml`).

## Deployment

The Dockerfile serves the built `dist/` directory using Nginx. In CI, run `npm ci && npm run build` before building the image.
