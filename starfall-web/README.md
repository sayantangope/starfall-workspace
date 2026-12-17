# starfall-web

React + TypeScript (Vite) front end for **Starfall**: network view, scenario builder, timeline, cause chains and strategy comparison.

## Quick start
```bash
npm install
npm run dev            # proxies /api to starfall-api on :8000
```

## Typed API client
Download `openapi.json` from the latest `starfall-api` CI run, then `npm run gen:api`. If the API changes, the type check fails at build time instead of at runtime.

## Releases
Tag `vX.Y.Z` → `dist/` zipped and uploaded to `s3://<artifacts>/web/vX.Y.Z.zip`. `starfall-infra` deploys whichever version `versions.json` pins.
