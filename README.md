# projium.github.io

The Projium website (GitHub Pages). Static files, no build step.

## Publish
1. On GitHub, open the **Projium** organization and create a **public** repository named exactly `projium.github.io`.
2. Upload everything from this folder to the `main` branch (including the hidden `.nojekyll`).
3. In the repository: **Settings → Pages → Build and deployment → Source: Deploy from a branch → Branch: `main` / `(root)` → Save.**
4. After a minute the site is live at `https://projium.github.io/`.

## Files
- `index.html`: the Projium page (one file, CSS and JS inside; the repository list comes live from the GitHub API).
- `404.html`, `.nojekyll`.

## Channel posts under each repo

Every 30 minutes the workflow `.github/workflows/channel-posts.yml` reads the public channel page `https://t.me/s/Projium` and
writes `posts.json`: for each repository linked in a post (`https://github.com/Projium/<repo>`), the newest post is kept.
The site shows it under that repository ("From the Telegram channel" + "Read on Telegram"). No token or secret is needed.

- Upload the new files together with `index.html`: `posts.json`, `scripts/fetch_posts.py`, `.github/workflows/channel-posts.yml`.
- In the repo: Settings > Actions > General > Workflow permissions > "Read and write permissions".
- First run: Actions tab > "Sync channel posts" > Run workflow.
- A repo with no post in the channel shows only its GitHub details. The bot's posts already contain the repo link, so nothing else is needed.
