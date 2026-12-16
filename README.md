# Winston Liang — archived personal website

The live personal site at [winstonliang.com](https://winstonliang.com) now redirects to [Winston Liang's GitHub profile](https://github.com/wtbrissy). The domain, repository, original pages, articles, and source code are retained.

## Current deployment

GitHub Pages publishes only `redirect/index.html` as both the homepage and the fallback `404.html`, plus the existing `CNAME` and `.nojekyll`. The scheduled Medium ingestion and previous public site build are no longer active. All website and publishing code remains in this repository for future restoration.

A snapshot before retirement is available on branch `archive/personal-website-2026-12-16`. To restore the previous website, review that branch's workflow and restore it on the default branch; retain the existing domain configuration.

## Historical documentation (inactive)

Public content: index.html, notes.js, knowledge.js, style.css, assets and articles. Six author-owned essays imported from Medium, academic work and project archive. Homepage uses original SVG illustrations in place of unverified reference images.

## Publishing
Settings → Pages → Source: GitHub Actions. Set custom domain winstonliang.com, configure DNS and HTTPS separately. Actions → Publish website and sync Medium → Run workflow. Pushes to main build and publish the current site. The workflow checks Medium RSS every six hours and adds only new verified author entries. Existing articles are never overwritten. RSS may contain only a preview, explicitly labelled. No credentials or private projects are published.

## Manual editing
Use the separately supplied offline Content Editor. Fetch the latest notes.js from main before editing; commit the exported notes.js. Keep private notes and drafts outside this public repository. Generated article HTML is rebuilt by Actions. To build locally, run python3 build_articles.py and python3 -m http.server. To test the sync offline, install bleach==6.2.0 and defusedxml==0.7.1, then run python3 sync_medium.py --feed-file feed.xml with a local RSS fixture.

## DNS
Set the custom domain in Pages first. For @, four A records: 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153. For www, CNAME wtbrissy.github.io. Preserve unrelated DNS records. Enable HTTPS after verification.

GitHub Actions scheduled workflows may be disabled after 60 days without repository activity. Check Actions occasionally.

## Online editor
Visit https://winstonliang.com/admin/. Use a fine-grained GitHub token for this repository only, Contents read/write, limited expiry. Enter it only in your own editor, never in chat or code. Token stays in the tab's memory. Drafts are local JSON downloads, and explicit image uploads are public immediately. Publishing checks the latest notes and refuses stale updates. GitHub Actions rebuilds the site. This uses token authorization rather than OAuth SSO.

## GitHub App OAuth login
The optional browser OAuth login uses state and PKCE, and the Cloudflare Worker exchanges the code using a server-side secret. Copy `oauth-worker/worker.js` to the Worker at https://winston-website-auth.winstonliang.workers.dev. Set `GITHUB_CLIENT_ID` (Text) and `GITHUB_CLIENT_SECRET` (Secret) in its runtime settings. GitHub App callback must be exactly https://winstonliang.com/admin/. Install only on this repository. No private key is required for OAuth exchange. The Worker validates the GitHub account and App installation before returning an expiring user token; no refresh token is retained. The editor holds the access token in memory and retains only transient state and verifier in sessionStorage during login. Fine-grained PAT remains a fallback. Do not publish secrets. Worker code is not part of the GitHub Pages artifact.
