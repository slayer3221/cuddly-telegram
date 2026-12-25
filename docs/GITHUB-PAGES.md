# Hosting on GitHub Pages

The site is static HTML, so it needs no server or database. GitHub Pages publishes it from this repository. This repository started fresh in December 2026 with only the site's current files; the earlier history stays in the private repository slayer3221/potential-sniffle.

## What's in the repo

- `.github/workflows/pages.yml` builds the site, runs the release check and publishes `public/` on every merge to main.
- `redirects.json` lists the short links. The build makes a forwarding page for each, plus a not-found page.
- `CNAME` holds immunefutures.com and is copied into the published site.

## One-time switch

1. **Repository access.** This repository is public, so GitHub Pages is free. Keep members-only material (full Capital Atlas editions, paid research, member data) out of it.
2. **Turn on Pages.** Repository Settings > Pages > Build and deployment > Source: **GitHub Actions**.
3. **First publish.** Actions > Publish site > Run workflow. When it finishes, the site is live at the github.io address shown on the Pages settings screen. Check it there.
4. **Custom domain.** Settings > Pages > Custom domain: `immunefutures.com`. Save.
5. **DNS** (at your domain registrar):
   - Remove the Vercel records for `immunefutures.com` and `www`.
   - Add four A records for `immunefutures.com`: 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153
   - Add a CNAME record for `www` pointing to `slayer3221.github.io`
   - Leave the `insights` record (beehiiv) alone.
6. **HTTPS.** Once GitHub shows the domain as verified (minutes to a few hours), tick **Enforce HTTPS**.
7. **Retire Vercel.** After the site loads on immunefutures.com from GitHub, delete the Vercel project and archive slayer3221/potential-sniffle (keep it private).

## Differences from Vercel

- Short links forward in the browser instead of on the server. Visitors won't notice; search engines treat them as forwarding pages, which is fine for these links.
- The two security headers Vercel added (`X-Content-Type-Options`, `Referrer-Policy`) aren't set. Low impact for a site with no sign-in or forms.
- `/llms.txt` is served as plain text by default.
