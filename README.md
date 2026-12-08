# Winston Liang — V16

## First deployment
1. Create public `wtbrissy.github.io` repository, default branch `main`; upload ZIP contents including `.github/workflows/publish.yml`, `.nojekyll` and `CNAME`. If using a terminal, extract into a folder, then commit and push with Git (ensure hidden files are included).
2. Settings → Pages → Source: **GitHub Actions**. Set custom domain `winstonliang.com`, configure GoDaddy DNS and enable HTTPS separately.
3. Ensure Actions are enabled and the workflow is allowed to write repository contents for its sync job. The sync job uses the built-in GITHUB_TOKEN, no personal token needed. If branch protection blocks bot pushes, review the policy rather than weakening protections without consideration.
4. Actions → Publish website and sync Medium → Run workflow, branch main. Check sync and publish logs. The initial push builds the existing site; manual run tests RSS too.

## Medium auto-sync
- Checks `https://medium.com/feed/@winston.liang` every six hours (00:17, 06:17, 12:17, 18:17 UTC; scheduling may be delayed). Run manually at any time.
- Appends new author-matched entries with a valid Medium post ID. Deduplicates by URL and post ID; existing content is never changed, removed or overwritten by RSS. Does not automatically sync later edits or deletions. Only recent stories in the feed are discoverable; authors with unexpected bylines and non-Medium custom domains are skipped for safety.
- Uses RSS text when supplied, with an explicit completeness notice; description-only stories have a preview label. Paywalled full text is not retrieved. Full author-owned text can be imported or entered manually. RSS HTML is sanitized, no scripts or iframes are imported. Remote images can fail and are not locally archived.
- Automatically assigns a topic from feed tags using simple keyword rules; correct topics in the editor as desired. New entries do not gain invented related-note links.
- The same workflow saves additions and builds/deploys; it does not rely on bot commits triggering another workflow. When no stories are added, scheduled deployment is skipped. Failed feed requests or Git push conflicts fail safely without replacing old articles. Re-run manually after resolving the error.
- Public repositories can have scheduled workflows disabled after 60 days without repository activity. Check Actions occasionally.

## Manual content management
Open `local-editor.html` privately, load **the latest** repository `notes.js` before each edit, and export it after saving changes. Commit the updated file to main. Avoid replacing the file with an older export: that could remove RSS additions. Keep private drafts outside the repository. The local editor is excluded from the deployed artifact.

To test locally, run `python3 build_articles.py`, then `python3 -m http.server`. To test RSS without network, install the dependencies above and run `python3 -m unittest test_sync_medium.py`.

Six original Medium essays preserved; remote article images not archived; homepage illustrations are original SVG replacements for unverified reference images. Thesis linked, not copied. Live feed, GitHub Pages and DNS not yet verified.

## Project links
Experiments includes Parallel World, SimWorld Gossip Engine and Strava-to-Notion Training OS. ArriveMate and Parallel World links are explicitly marked private; permissions remain unchanged. The content editor supports GitHub links.

## GoDaddy DNS
Configure the custom domain in Pages first (the CNAME file is not sufficient with Actions). Use A records for @: 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153. For www, set CNAME to wtbrissy.github.io. Keep unrelated DNS records unchanged. Enable HTTPS when available.