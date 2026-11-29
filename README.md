# arthurtailor.com

Website for **Arthur Tailor** — clothing alterations, 947 Wildwood Rd, White Bear Lake, MN.

## How it deploys

This repo is connected to the `arthurtailor` Cloudflare Worker through **Workers Builds**.
Every push to `main` deploys automatically:

1. Cloudflare runs `npx wrangler deploy`.
2. The files in `public/` become the live site at https://arthurtailor.com.

Check build status on the commit's check mark in GitHub, or in Cloudflare under
**Workers & Pages → arthurtailor → Deployments**.

## Layout

| Path | What it is |
|---|---|
| `public/` | The live website (HTML pages, images, favicon) |
| `public/404.html` | "Page not found" page |
| `wrangler.jsonc` | Cloudflare Worker config (name must stay `arthurtailor`) |
| `design/Main.dc.html` | Single-page design source from the Claude design canvas |
| `design/export_pages.py` | Splits the design into the pages in `public/` |

## Making changes

**Small text edits:** edit the file in `public/` directly (on GitHub or locally), commit, push.

**Regenerating from the design:**

```bash
python3 design/export_pages.py design/Main.dc.html public
git add -A && git commit -m "Update site" && git push
```

Note: the export rebuilds every page in `public/` from the design (except `404.html`),
so direct edits to those pages are overwritten — make them in the design too.

## Preview locally

```bash
npx wrangler dev
```

## Rollback

Cloudflare → **Workers & Pages → arthurtailor → Deployments** → pick an earlier version → **Rollback**,
or `git revert` the bad commit and push.

## Adding before & after photos

1. Put the photos in `public/gallery/` (e.g. `jeans-hem-before.jpg`, `jeans-hem-after.jpg`).
   Resize to about 1200 px wide first so the page stays fast.
2. Add an entry to `design/gallery.json`:

```json
[
  {"title": "Jeans hem", "before": "jeans-hem-before.jpg", "after": "jeans-hem-after.jpg",
   "caption": "Shortened 2 inches, original hem kept."}
]
```

3. Rebuild and push:

```bash
python3 design/export_pages.py design/Main.dc.html public
git add -A && git commit -m "Add before/after photos" && git push
```

With an empty `gallery.json`, the page shows a "photos are on the way" message.
