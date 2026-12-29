"""Build the Immune Futures site: copies the pages into public/ with the shared navigation and clean URLs.

Usage: python3 scripts/build_site.py        (uses site.config.json, writes public/)
Env:   SITE_CONFIG=<path>  SITE_OUT=<dir>

Everything is static. Subscriptions and memberships run on beehiiv: site.config.json "beehiivUrl" is the
one address every subscribe, upgrade and membership link uses, so a custom-domain change is a one-line edit.
"opportunityExchange" holds the Opportunity Exchange page metrics.
"""
import os, re, json, shutil, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, os.environ.get('SITE_SOURCE', '')).rstrip('/') + '/'   # the site's own pages live at the repo root
OUT = os.path.join(ROOT, os.environ.get('SITE_OUT', 'public')) + '/'
CONFIG = json.load(open(os.path.join(ROOT, os.environ.get('SITE_CONFIG', 'site.config.json'))))

AUB, RAS, RAS_D, POR, MUTED, TAN = '#54204E', '#D72B68', '#B8215A', '#F9EFE5', '#6E4868', '#FF9635'
SERIF = 'font-family: Newsreader, Georgia, serif'
CONT = 'max-width: 1344px; margin: 0 auto; padding-left: clamp(20px, 4vw, 48px); padding-right: clamp(20px, 4vw, 48px); box-sizing: border-box'
EYE = 'font-size: 13px; font-weight: 700; letter-spacing: 0.16em; text-transform: uppercase; margin: 0; color: ' + RAS_D
H1 = SERIF + '; font-weight: 400; font-size: clamp(42px, 5vw, 72px); line-height: 1.04; letter-spacing: -0.022em; margin: 0; color: ' + AUB
H2 = SERIF + '; font-weight: 400; font-size: clamp(32px, 3.6vw, 48px); line-height: 1.1; letter-spacing: -0.018em; margin: 0'
LEDE = 'font-size: 21px; line-height: 1.55; margin: 0'
BODY = 'font-size: 18px; line-height: 1.65; margin: 0'
BTN = 'display: inline-flex; align-items: center; justify-content: center; gap: 10px; min-height: 52px; padding: 0 28px; border-radius: 999px; font-size: 16px; font-weight: 600; text-decoration: none; box-sizing: border-box; border: 0; font-family: Manrope, sans-serif; cursor: pointer'
BTN_P = BTN + '; background: %s; color: %s' % (AUB, POR)
BTN_S = BTN + '; background: transparent; color: %s; border: 1px solid %s' % (AUB, AUB)
RULE = 'border-top: 1px solid rgba(84, 32, 78, 0.22)'

BEEHIIV = (CONFIG.get('beehiivUrl') or 'https://insights.immunefutures.com').rstrip('/')
UPGRADE_PATH = '/' + (CONFIG.get('beehiivUpgradePath') or '/upgrade').strip('/')
ATLAS = CONFIG.get('capitalAtlasUrl') or BEEHIIV
SITE_URL = (CONFIG.get('siteUrl') or 'https://immunefutures.com').rstrip('/')
OX = CONFIG.get('opportunityExchange') or {}
LOGIN = BEEHIIV + '/' + (CONFIG.get('beehiivLoginPath') or '/login').strip('/')
TRACKER = CONFIG.get('opportunityTrackerUrl') or BEEHIIV + '/opportunity-exchange'
PROGRAMS = '/programs'
SUBSCRIBE = BEEHIIV + '/subscribe?utm_source=immunefutures.com&utm_medium=website&utm_campaign=header'
ROUTES = {'index.html': '/', 'about.html': '/about', 'intelligence.html': '/intelligence', 'convenings.html': '/convenings',
          'opportunity-exchange.html': '/opportunity-exchange', 'programs.html': '/programs', 'partnerships.html': '/partnerships',
          'privacy.html': '/privacy', 'terms.html': '/terms'}
NAV = [('Market Intelligence', '/intelligence'), ('Opportunity Exchange', '/opportunity-exchange'), ('Executive Convenings', '/convenings'),
       ('Programs', PROGRAMS), ('Partnerships', '/partnerships'), ('About', '/about')]
ACTIVE = {'about.html': 'About', 'intelligence.html': 'Market Intelligence', 'convenings.html': 'Executive Convenings', 'opportunity-exchange.html': 'Opportunity Exchange',
          'programs.html': 'Programs', 'partnerships.html': 'Partnerships'}

def esc(s):
    return html.escape(s or '', quote=True)

def nav_html(active):
    a = ''
    for name, href in NAV:
        deco = ('border-bottom: 2px solid %s' % RAS) if name == active else 'border-bottom: 2px solid transparent'
        cur = ' aria-current="page"' if name == active else ''
        a += ('<a href="%s"%s style="display: inline-flex; align-items: center; min-height: 44px; font-size: 15px; font-weight: 500; '
              'text-decoration: none; color: %s; %s">%s</a>') % (esc(href), cur, AUB, deco, name)
    # Log in opens beehiiv's sign-in page; this site has no accounts of its own
    a += ('<a href="%s" style="display: inline-flex; align-items: center; min-height: 44px; font-size: 15px; font-weight: 600; '
          'text-decoration: none; color: %s; border-bottom: 2px solid transparent">Log in</a>') % (esc(LOGIN), RAS_D)
    a += ('<a href="%s" target="_blank" rel="noopener" style="display: inline-flex; align-items: center; min-height: 44px; padding: 0 22px; border-radius: 999px; '
          'font-size: 15px; font-weight: 600; text-decoration: none; background: %s; color: %s">Subscribe</a>') % (esc(SUBSCRIBE), AUB, POR)
    return '<nav aria-label="Primary" style="display: flex; flex-wrap: wrap; align-items: center; gap: 4px 16px">%s</nav>' % a

def absolutize(s):
    for f, r in ROUTES.items():
        s = re.sub(r'href="%s(?=[?#"])' % re.escape(f), 'href="%s' % r, s)
    s = s.replace('src="assets/', 'src="/assets/').replace('href="assets/', 'href="/assets/').replace('url(assets/', 'url(/assets/')
    s = s.replace('<meta property="og:image" content="assets/', '<meta property="og:image" content="%s/assets/' % SITE_URL)
    s = s.replace('content="assets/', 'content="/assets/')
    # one place to change the beehiiv and Capital Atlas addresses
    s = s.replace('https://insights.immunefutures.com/p/the-capital-atlas-dec-2026', ATLAS)
    s = s.replace('https://insights.immunefutures.com/upgrade', BEEHIIV + UPGRADE_PATH)
    s = s.replace('https://insights.immunefutures.com', BEEHIIV)
    s = s.replace('{{tracker.url}}', esc(TRACKER))
    # Opportunity Exchange metrics
    for k in ('tracked', 'categories', 'checked'):
        s = s.replace('{{ox.%s}}' % k, esc(str(OX.get(k, ''))))
    return s

def fix_chrome(s, active):
    s = re.sub(r'<nav aria-label="Primary".*?</nav>', lambda m: nav_html(active), s, count=1, flags=re.S)
    # footer Participate column: Member login after Subscribe
    m = re.search(r'(<a href="[^"]*utm_campaign=footer" target="_blank" rel="noopener" style="([^"]*)">Subscribe</a>)', s)
    if m and '>Member login<' not in s:
        s = s.replace(m.group(1), m.group(1) + '<a href="%s" target="_blank" rel="noopener" style="%s">Member login</a>' % (esc(LOGIN), m.group(2)), 1)
    # footer Explore column: add Capital Atlas and Programs
    m = re.search(r'(<a href="/opportunity-exchange" style="font-size: 15px;[^"]*">Opportunity Exchange</a>)', s)
    if m:
        st = re.search(r'style="([^"]*)"', m.group(1)).group(1)
        s = s.replace(m.group(1), '<a href="%s" style="%s">Capital Atlas</a>' % (esc(ATLAS), st) + m.group(1) + '<a href="%s" style="%s">Programs</a>' % (esc(PROGRAMS), st), 1)
    return s

def set_head(s, title, description, noindex=False, extra=''):
    s = re.sub(r'<title>.*?</title>', '<title>%s</title>' % esc(title), s, count=1)
    s = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % esc(description), s, count=1)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % esc(title), s, count=1)
    s = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % esc(description), s, count=1)
    # Inline display styles would otherwise override the hidden attribute on state panels
    add = '<style>[hidden]{display:none !important}</style>\n' + extra + ('<meta name="robots" content="noindex, nofollow">\n' if noindex else '')
    return s.replace('</head>', add + '</head>', 1)

# ---------------------------------------------------------------- analytics
GTM = (CONFIG.get('googleTagManagerId') or '').strip()

CONSENT_KEY = 'if_analytics_consent'

def add_gtm(s):
    """Google Tag Manager on every page, behind a consent banner (Google Consent Mode v2).
    Analytics cookies stay off until the visitor accepts. Blank googleTagManagerId turns all of it off."""
    if not GTM:
        return s
    consent = ("<script>\nwindow.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}\n"
               "var ifConsent=null;try{ifConsent=localStorage.getItem('%s');}catch(e){}\n"
               "gtag('consent','default',{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',"
               "analytics_storage:ifConsent==='granted'?'granted':'denied',wait_for_update:500});\n</script>\n") % CONSENT_KEY
    head = ("<!-- Google Tag Manager -->\n<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':\n"
            "new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],\n"
            "j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=\n"
            "'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);\n"
            "})(window,document,'script','dataLayer','%s');</script>\n<!-- End Google Tag Manager -->\n") % GTM
    noscript = ('<!-- Google Tag Manager (noscript) -->\n<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=%s" '
                'height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>\n<!-- End Google Tag Manager (noscript) -->\n') % GTM
    btn = ('display: inline-flex; align-items: center; min-height: 44px; padding: 0 22px; border-radius: 999px; font-size: 15px; '
           'font-weight: 600; font-family: Manrope, sans-serif; cursor: pointer; box-sizing: border-box')
    banner = (
        '<div id="consent-banner" role="region" aria-label="Cookie consent" hidden style="position: fixed; left: 16px; right: 16px; bottom: 16px; z-index: 1000; '
        'max-width: 960px; margin: 0 auto; background: %s; color: %s; border-radius: 16px; padding: 20px 24px; box-sizing: border-box; '
        'box-shadow: 0 12px 40px rgba(42, 13, 39, 0.28); display: flex; flex-wrap: wrap; align-items: center; gap: 16px 32px; '
        'font-family: Manrope, system-ui, sans-serif">'
        '<p style="flex: 1 1 360px; margin: 0; font-size: 15px; line-height: 1.55">We use analytics cookies to understand how people use this site. '
        'They stay off unless you accept, and you can change your choice any time from Cookie settings in the footer. '
        '<a href="/privacy" style="color: inherit; text-decoration: underline; text-underline-offset: 3px">Privacy Policy</a></p>'
        '<div style="display: flex; flex-wrap: wrap; gap: 10px">'
        '<button type="button" data-consent="denied" style="%s; background: transparent; color: %s; border: 1px solid rgba(249, 239, 229, 0.6)">Decline</button>'
        '<button type="button" data-consent="granted" style="%s; background: #FF9635; color: %s; border: 0">Accept</button>'
        '</div></div>\n'
        "<script>\n(function(){var k='%s',b=document.getElementById('consent-banner');if(!b)return;\n"
        "function saved(){try{return localStorage.getItem(k);}catch(e){return null;}}\n"
        "function choose(v){try{localStorage.setItem(k,v);}catch(e){}gtag('consent','update',{analytics_storage:v});"
        "dataLayer.push({event:'consent_'+v});b.hidden=true;}\n"
        "b.querySelectorAll('[data-consent]').forEach(function(x){x.addEventListener('click',function(){choose(x.getAttribute('data-consent'));});});\n"
        "document.querySelectorAll('[data-cookie-settings]').forEach(function(x){x.addEventListener('click',function(){b.hidden=false;b.querySelector('[data-consent=granted]').focus();});});\n"
        "var gpc=navigator.globalPrivacyControl===true;\n"
        "if(!saved()&&!gpc)b.hidden=false;})();\n</script>\n"
    ) % (AUB, POR, btn, POR, btn, AUB, CONSENT_KEY)
    settings = ('<span style="display: inline-flex; gap: 24px; align-items: center">'
                '<button type="button" data-cookie-settings style="background: none; border: 0; padding: 0; font: inherit; color: inherit; '
                'cursor: pointer; text-decoration: underline; text-underline-offset: 3px">Cookie settings</button>'
                '<span>\u00a9 Immune Futures</span></span>')
    s = re.sub(r'(<meta charset="utf-8">\n)', lambda m: m.group(1) + consent + head, s, count=1)
    s = re.sub(r'(<body[^>]*>\n?)', lambda m: m.group(1) + noscript, s, count=1)
    s = s.replace('<span>\u00a9 Immune Futures</span>', settings, 1)
    s = s.replace('</body>', banner + '</body>', 1)
    return s

LINK_STYLE = 'color: inherit; text-decoration: underline; text-underline-offset: 3px'

def add_legal(s):
    """Privacy and Terms links next to the copyright line."""
    return s.replace('<span>\u00a9 Immune Futures</span>',
                     '<span style="display: inline-flex; flex-wrap: wrap; gap: 12px 24px; align-items: center">'
                     '<a href="/privacy" style="%s">Privacy</a><a href="/terms" style="%s">Terms</a>'
                     '<span>\u00a9 Immune Futures</span></span>' % (LINK_STYLE, LINK_STYLE), 1)

# ---------------------------------------------------------------- pages
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
shutil.copytree(BASE + 'assets', OUT + 'assets')
if os.path.exists(BASE + 'llms.txt'):
    shutil.copy(BASE + 'llms.txt', OUT + 'llms.txt')   # guide for language models, served at /llms.txt
for f, route in ROUTES.items():
    s = absolutize(open(BASE + f).read())
    s = fix_chrome(s, ACTIVE.get(f))
    s = set_head(s, html.unescape(re.search(r'<title>(.*?)</title>', s, re.S).group(1)), html.unescape(re.search(r'<meta name="description" content="([^"]*)"', s).group(1)))
    s = add_legal(s)
    s = add_gtm(s)
    open(OUT + f, 'w').write(s)

site = (CONFIG.get('siteUrl') or 'https://immunefutures.com').rstrip('/')
open(OUT + 'robots.txt', 'w').write('User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n' % site)
open(OUT + 'sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
                                    ''.join('<url><loc>%s%s</loc></url>\n' % (site, r) for r in ROUTES.values()) + '</urlset>\n')

# ---------------------------------------------------------------- short links and not-found page
# GitHub Pages can't redirect on the server, so each short link is a small page that forwards at once.
REDIR = json.load(open(os.path.join(ROOT, 'redirects.json')))

def dest(d):
    return d.replace('{beehiiv}', BEEHIIV).replace('{atlas}', ATLAS)

def forward_page(to):
    full = to if to.startswith('http') else SITE_URL + to
    return ('<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">\n<title>Immune Futures</title>\n'
            '<meta name="robots" content="noindex">\n<link rel="canonical" href="%s">\n'
            '<meta http-equiv="refresh" content="0; url=%s">\n<script>location.replace(%s)</script>\n</head>\n'
            '<body style="font-family: Manrope, system-ui, sans-serif; background: %s; color: %s; padding: 48px">'
            '<p>Taking you to <a href="%s" style="color: inherit">%s</a>.</p></body></html>\n'
            % (html.escape(full), html.escape(to), json.dumps(to), POR, AUB, html.escape(to), html.escape(full)))

for src, to in REDIR['exact'].items():
    open(OUT + src.strip('/') + '.html', 'w').write(forward_page(dest(to)))

NOT_FOUND = '''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page not found | Immune Futures</title>
<meta name="robots" content="noindex">
<script>(function(){var m=__PREFIXES__,p=location.pathname;for(var k in m){if(p.indexOf(k)===0){location.replace(m[k]);return}}
if(p.length>1&&p.charAt(p.length-1)==="/"){location.replace(p.replace(/[/]+$/,"")+location.search+location.hash)}})()</script>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;600;700&amp;family=Newsreader:opsz,wght@6..72,400&amp;display=swap">
</head>
<body style="margin: 0; min-height: 100vh; background: __POR__; color: __AUB__; font-family: Manrope, system-ui, sans-serif">
<main style="__CONT__; padding-top: 120px; padding-bottom: 120px">
<p style="__EYE__">Page not found</p>
<h1 style="__H1__; margin-top: 20px">That page isn't here.</h1>
<p style="__LEDE__; margin-top: 24px; max-width: 620px">It may have moved. Start from the home page or go to Market Intelligence.</p>
<p style="margin: 40px 0 0; display: flex; flex-wrap: wrap; gap: 16px"><a href="/" style="__BTN_P__">Home</a><a href="/intelligence" style="__BTN_S__">Market Intelligence</a></p>
</main></body></html>
'''
prefixes = {k: dest(v) for k, v in REDIR['prefix'].items()}
for k, v in [('__PREFIXES__', json.dumps(prefixes)), ('__POR__', POR), ('__AUB__', AUB), ('__CONT__', CONT), ('__EYE__', EYE),
             ('__H1__', H1), ('__LEDE__', LEDE), ('__BTN_P__', BTN_P), ('__BTN_S__', BTN_S)]:
    NOT_FOUND = NOT_FOUND.replace(k, v)
open(OUT + '404.html', 'w').write(NOT_FOUND)

print('built', OUT)
