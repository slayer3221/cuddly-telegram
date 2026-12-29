# Immune Futures website

The institutional site for Immune Futures. Subscriptions, memberships and the members-only Opportunity Tracker live on beehiiv. This site is the public marketing site and sends people there.

The site is fully static: no database, no sign-in, no form backend.

## Pages

| File | Address |
|---|---|
| index.html | / |
| about.html | /about |
| intelligence.html | /intelligence: research maps, the Capital Atlas (links to the newsletter post), the Payer Map, formats |
| convenings.html | /convenings |
| opportunity-exchange.html | /opportunity-exchange (formerly /executive-exchange, which redirects), including opportunities at #opportunities and participation tiers at #participation (old /community, /membership and /join links redirect here) |
| llms.txt | /llms.txt: plain-text guide for language models; complements insights.immunefutures.com/llms.txt |
| privacy.html | /privacy: Privacy Policy |
| terms.html | /terms: Terms of Service |
| programs.html | /programs: the Healthcare Market Fit Lab; Apply buttons go to the beehiiv application form |
| partnerships.html | /partnerships, including sponsorship and underwriting at #sponsorship |

Short links and old addresses are listed in `redirects.json`. GitHub Pages can't redirect on the server, so the build turns each one into a small page that forwards visitors at once (/subscribe, /upgrade, /login, /archive, /capital-atlas, /executive-exchange and the rest). Old /library, /research and /capital-atlas/... links are caught by the not-found page (`404.html`, built automatically) and sent to the Capital Atlas.

## Where every button goes

| Button | Destination |
|---|---|
| Intelligence (nav, footer) | /intelligence |
| Log in (nav) | beehiiv sign-in page (`beehiivLoginPath`) |
| Subscribe (header) and subscribe forms | beehiiv subscribe page (`beehiivUrl` + /subscribe), tagged with `utm_campaign` for where on the site it came from |
| Capital Atlas links | The Capital Atlas landing page on beehiiv (`capitalAtlasUrl`, insights.immunefutures.com/capital-atlas) |
| Member login (footer) | beehiiv login (`beehiivUrl` + `beehiivLoginPath`) |
| Open the Opportunity Tracker (Opportunity Exchange) | beehiiv Opportunity Exchange page (`opportunityTrackerUrl`) |
| Explore membership, Choose a plan, Explore Professional Plus (Opportunity Exchange) | beehiiv upgrade page (`beehiivUrl` + `beehiivUpgradePath`) |
| Submit an opportunity | Prefilled email to arvita@immunefutures.com. Swap for a short form link if volume grows |
| Ask about institutional access | Email to arvita@immunefutures.com |
| Explore a partnership, Propose a call | Email to arvita@immunefutures.com |
| Request an invitation (Convenings) | Email to arvita@immunefutures.com |

`site.config.json` holds the beehiiv address (`beehiivUrl`; change it once when the custom domain moves and every subscribe and upgrade link follows), the upgrade path, the Opportunity Exchange metrics (`opportunityExchange`: tracked, categories, checked), the Capital Atlas post and the Google Tag Manager container (`googleTagManagerId`, added to every page at build; leave it blank to switch tracking off). Tracking sits behind a consent banner using Google Consent Mode v2: analytics cookies stay off until a visitor accepts, the choice is kept in their browser, and Cookie settings in the footer reopens the banner. When a new Atlas edition is published, change `capitalAtlasUrl` and merge; every Atlas link follows.

## Day to day

- Publishing happens on beehiiv. The site doesn't need to change.
- To update the Opportunity Exchange numbers, edit `opportunityExchange` in `site.config.json` and merge.
- Preview locally: `npm run build && npm run dev`, then open http://localhost:8787.
- Before merging: `npm run build && npm run check-release`.
- Hosting: GitHub Pages. Every merge to main runs `.github/workflows/pages.yml`, which builds, runs the release check and publishes `public/`. See `docs/GITHUB-PAGES.md` for the one-time switch.

`library.json` and `scripts/assemble_edition.py` are kept for producing Atlas PDFs. The site doesn't use them.
