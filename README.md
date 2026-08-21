# TS Funeral Services Website

Private client-review build for **TS Funeral Services** using supplied TS branding, contact information and selected real operational photography.

## Local preview

Open PowerShell in this folder and run:

```powershell
.\START_REVIEW.ps1
```

The script builds the site and opens `http://127.0.0.1:4173/`.

## GitHub Pages deployment

Run:

```powershell
.\DEPLOY_REVIEW.ps1
```

The script checks Git, Node.js and GitHub CLI, performs a clean build, authenticates to GitHub if required, creates/connects the repository, pushes the project, enables GitHub Pages from `main/docs`, waits for Pages where possible, then prints and opens the review URL.

Default repository name: `ts-funeral-services`

## Update client details

Edit:

`src/content/site-config.json`

This central file contains the business name, tagline, phone, WhatsApp, email, supplied address, operating status, services, gallery data, FAQ, SEO strings, `reviewMode` and `finalDomain`.

After changes, run:

```powershell
npm run build
```

## Images

Source-ready website assets are under:

`src/assets/images/`

The served build is generated into:

`docs/assets/images/`

Sensitive/person-heavy source photographs supplied in the original asset package were intentionally excluded from the served website. See `src/internal_docs/TS_MEDIA_AUDIT.md`.

## Before official public launch

Review `src/internal_docs/TS_OWNER_CONFIRMATION_ITEMS.md` and `src/internal_docs/TS_LAUNCH_CHECKLIST.md`.

The supplied address requires owner reconfirmation because current web research found a same-phone Cape Town listing using a different address. The review build intentionally keeps the supplied source-of-truth address until the owner confirms otherwise.

When the client authorises official launch:

1. Set `reviewMode` to `false` in `src/content/site-config.json`.
2. Set `finalDomain` to the approved production domain.
3. Run `npm run build` and `npm test`.
4. Recheck `robots.txt`, canonical URLs and `sitemap.xml`.
5. Only then enable indexing / Search Console submission.

## Current static contact flow

The site does **not** pretend to have an enquiry backend. Contact is handled through real `tel:`, WhatsApp and `mailto:` links.
