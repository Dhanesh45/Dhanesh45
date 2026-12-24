# DHANESH.EXE — Cyberpunk Developer Portfolio

Neon-green React dashboard for GitHub profile `Dhanesh45`.

## Run locally

```bash
npm install
npm run dev
```

Open the local URL Vite prints (usually http://localhost:5173).

## Build

```bash
npm run build
npm run preview
```

## Deploy

This repository includes a GitHub Actions workflow at `.github/workflows/deploy.yml`.

1. Push the files to the `main` branch of `Dhanesh45/Dhanesh45`.
2. Open **Settings → Pages** and select **GitHub Actions** as the source.
3. Open **Actions** and wait for the deployment workflow to succeed.
4. The user-site URL should be `https://dhanesh45.github.io/`.

## Data notes

Public profile and repository data comes from the GitHub REST API. The contribution grid and moving ship are currently a visual demo, not verified contribution history. A real contribution calendar requires authenticated GitHub GraphQL data or a generated data artifact. Never put a personal access token in browser code.
