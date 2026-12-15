# Deploy FitPredict AI to athulvarghese.online

The included `render.yaml` defines a Render Python web service and a persistent `/var/data` disk for SQLite and local preferences. It expects the repository to be connected to Render.

## Render setup

1. Create a GitHub repository for this project and push the project files. The database and local preference file are excluded by `.gitignore`; do not commit personal data.
2. In Render, create a Blueprint from the repository and apply `render.yaml`. The service command listens on Render's `$PORT`.
3. Wait for the Render service to finish deploying, then add `athulvarghese.online` in the service's **Settings → Custom Domains**.
4. At your domain registrar/DNS provider, enter the DNS records Render displays and wait for verification/HTTPS.

## Important before public use

This is a single-owner app, protected by `FITPREDICT_ACCESS_PASSWORD` when hosted on Render. Set a strong password as a Render secret before exposing the service. Every visitor who knows that password enters the same workspace and database, so do not share it with other users.

The food and workout catalogs are bundled under `assets/data/` and are loaded from those project-relative paths.
