#!/usr/bin/env python3
"""GetMarried.pl — generator strony statycznej.

Treści leżą w content/ (fragmenty HTML z metadanymi w pierwszej linii),
zasoby w static/. Wynik trafia do public/ (katalog publikowany przez Cloudflare Pages).
Przekierowania z static/_redirects trafiają też do lib/redirects.js (używa ich functions/_middleware.js).
Uruchomienie:  python3 build/build.py
"""
import html, json, os, re, shutil, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT, STATIC, OUT = ROOT / 'content', ROOT / 'static', ROOT / 'public'

import hashlib
ASSET_V = {k: hashlib.md5((STATIC / f).read_bytes()).hexdigest()[:8] for k, f in (('css', 'css/style.css'), ('js', 'js/site.js'))}
SITE = 'https://www.getmarried.pl'
TODAY = datetime.date.today().isoformat()

GBP = 'https://www.google.com/maps?cid=10672871878624821862'  # wizytówka Google (Profil Firmy)
# Klucz publiczny widżetu Cloudflare Turnstile. Domyślnie testowy (zawsze przechodzi) — podmień na klucz z panelu Cloudflare.
TURNSTILE_SITEKEY = os.environ.get('TURNSTILE_SITEKEY', '0x4AAAAAAGYjb-dZsU_E-zyC')
PHONE, PHONE_HREF, EMAIL = '794 789 949', '+48794789949', 'getmarriedpl@gmail.com'
SOCIAL = [
    ('Facebook', 'https://www.facebook.com/getmarriedvideo',
     '<path d="M15 3h-2.5A3.5 3.5 0 0 0 9 6.5V9H7v3h2v9h3v-9h2.5l.5-3h-3V7a1 1 0 0 1 1-1h2z"/>'),
    ('YouTube', 'https://www.youtube.com/user/getmarriedvideo',
     '<rect x="2.5" y="5.5" width="19" height="13" rx="3"/><path d="M10 9.5v5l4.5-2.5z"/>'),
    ('Instagram', 'https://instagram.com/getmarried_video/',
     '<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r=".6"/>'),
    ('Vimeo', 'https://vimeo.com/user10551096',
     '<path d="M3 8.5l1 1.2s1.8-1.4 2.4-.7c.6.7 2.6 8.6 3.3 10 .6 1.3 2.3 1.1 3.9-.4 2.4-2.3 6.8-7.6 7.3-11.3.4-3-2-3.6-4.2-2.1-1 .7-1.6 1.7-1.9 2.7 1.4-.9 2.9-.6 2.4 1.2-.5 1.9-2.3 4.4-3.1 4.4-.9 0-1.4-5.2-2.3-7.4C9.3 4.3 7.3 5.8 3 8.5z"/>'),
    ('Pinterest', 'https://www.pinterest.com/getmarriedvideo/',
     '<circle cx="12" cy="12" r="9"/><path d="M10.5 20l1.8-7.5M10.8 12.5c-.5-1.6.2-4 2.4-4 2.6 0 2.9 3 1.9 4.8-.9 1.6-2.5 1.6-3.2.9"/>'),
]
PLAY = '<svg aria-hidden="true" viewBox="0 0 14 16"><path d="M1 1l12 7-12 7z" fill="none" stroke="#fff" stroke-width="1.2"/></svg>'

T = {
    'pl': dict(nav=[('Oferta', '/oferta.html'), ('Portfolio', '/portfolio.html'), ('Blog', '/blog.html'), ('Kontakt', '/contact.html')],
               cta='Sprawdź termin', cta_href='/contact.html#formularz', home='Strona główna', menu='Menu',
               skip='Przejdź do treści', lang_sw=('EN', '/en/home.html'), blog='Blog', portfolio='Portfolio',
               rights='Kamerzysta na wesele · film ślubny · reportaż ślubny · Warszawa i Łódź'),
    'en': dict(nav=[('Offer', '/en/pricing.html'), ('Portfolio', '/en/portfolio.html'), ('Blog', '/en/blog.html'), ('Contact', '/en/contact.html')],
               cta='Check availability', cta_href='/en/contact.html', home='Home', menu='Menu',
               skip='Skip to content', lang_sw=('PL', '/'), blog='Blog', portfolio='Portfolio',
               rights='Wedding videographer in Poland · Warsaw and Łódź'),
}

FOOTER_LINKS_PL = [('Oferta i pakiety', '/oferta.html'), ('Kamerzysta Warszawa', '/kamerzysta-warszawa.html'),
                   ('Kamerzysta Łódź', '/kamerzysta-lodz.html'), ('Portfolio', '/portfolio.html'),
                   ('Fotograf na wesele', '/fotograf.html'), ('Najczęstsze pytania', '/blog/najczesciej-zadawane-pytania.html'),
                   ('Blog', '/blog.html'), ('O nas', '/o-nas.html'), ('Kontakt', '/contact.html')]
FOOTER_LINKS_EN = [('Wedding film packages', '/en/pricing.html'), ('Wedding videographer Warsaw', '/en/wedding-videographer-warsaw.html'),
                   ('Wedding videographer Grodzisk', '/en/wedding-videographer-grodzisk-mazowiecki.html'),
                   ('Wedding videographer Łódź', '/en/wedding-videographer-lodz.html'), ('Portfolio', '/en/portfolio.html'),
                   ('FAQ', '/en/blog/frequently-asked-questions.html'), ('Blog', '/en/blog.html'), ('About us', '/en/about.html'),
                   ('Contact', '/en/contact.html')]

# Pary stron PL ↔ EN: hreflang i przełącznik języka prowadzą do odpowiednika
PAIRS = {'/index.html': '/en/home.html', '/oferta.html': '/en/pricing.html', '/contact.html': '/en/contact.html',
         '/portfolio.html': '/en/portfolio.html', '/blog.html': '/en/blog.html', '/o-nas.html': '/en/about.html',
         '/kamerzysta-warszawa.html': '/en/wedding-videographer-warsaw.html',
         '/kamerzysta-grodzisk-mazowiecki.html': '/en/wedding-videographer-grodzisk-mazowiecki.html',
         '/kamerzysta-lodz.html': '/en/wedding-videographer-lodz.html',
         '/blog/najczesciej-zadawane-pytania.html': '/en/blog/frequently-asked-questions.html',
         '/blog/film-slubny-getmarried.html': '/en/blog/wedding-movie-getmarried.html'}
PAIRS_EN = {v: k for k, v in PAIRS.items()}
pub = lambda u: '/' if u == '/index.html' else u


TS_SCRIPT = '<script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>'
e = lambda s: html.escape(s or '', quote=True)
absimg = lambda u: u if (u or '').startswith('http') else (SITE + u if u else None)


# ---------- content ----------
def load():
    pages = {}
    for p in sorted(CONTENT.rglob('*.html')):
        raw = p.read_text(encoding='utf-8')
        m = re.match(r'<!--(\{.*?\})-->\n?', raw, re.S)
        meta = json.loads(m.group(1)) if m else {}
        body = raw[m.end():] if m else raw
        url = '/' + p.relative_to(CONTENT).as_posix()
        meta.setdefault('lang', 'en' if url.startswith('/en/') else 'pl')
        pages[url] = dict(meta=meta, body=body, url=url)
    return pages


def canonical(url):
    return SITE + ('/' if url == '/index.html' else url)


def film_card(pg, lang='pl', level='h3'):
    m = pg['meta']
    names = e(m.get('names') or m.get('h1') or m['title'])
    sub = e(m.get('place') or m.get('kind') or '')
    return (f'<a class="film" href="{pg["url"]}"><div class="ph"><img src="{e(m.get("image",""))}" alt="{e(m.get("alt") or m.get("h1"))}" '
            f'loading="lazy" decoding="async" width="640" height="360"><span class="play">{PLAY}</span></div>'
            f'<{level} class="names">{names}</{level}><p class="meta">{sub}</p></a>')


def post_item(pg):
    m = pg['meta']
    return (f'<li><a href="{pg["url"]}"><span class="meta">{e(m.get("date_label",""))}</span>'
            f'<span class="t">{e(m.get("h1") or m["title"])}</span></a></li>')


def expand(body, pages, me):
    lang = me['meta']['lang']
    films = sorted([p for p in pages.values() if p['meta'].get('type') == 'film' and p['meta']['lang'] == lang and not p['meta'].get('noindex') and p['meta'].get('image')],
                   key=lambda p: (p['meta'].get('order', 999), p['url']))
    posts = sorted([p for p in pages.values() if p['meta'].get('type') == 'post' and p['meta']['lang'] == lang],
                   key=lambda p: p['meta'].get('date', ''), reverse=True)

    def rep(m):
        tag, arg = m.group(1), m.group(2)
        if tag == 'FILMS':
            sel = films
            if arg and arg.startswith('@'):          # zakres pozycji, np. @0-8 lub @9-
                lo, _, hi = arg[1:].partition('-')
                sel = films[int(lo):(int(hi) + 1 if hi else None)]
            elif arg:
                want = arg.split(',')
                sel = [pages[u] for u in want if u in pages]
            return '<div class="films">' + ''.join(film_card(p, lang) for p in sel) + '</div>'
        if tag == 'POSTS':
            sel = [p for p in posts if not arg or arg in p['meta'].get('cats', [])]
            return '<ul class="postlist">' + ''.join(post_item(p) for p in sel) + '</ul>'
        if tag == 'LATEST':
            p = pages.get(arg) if arg else None      # {{LATEST:/blog/x.html}} — wybrany wpis jako okładka
            p = p or posts[0]
            m2 = p['meta']
            return (f'<div class="split"><img src="{e(m2.get("image"))}" alt="{e(m2.get("alt") or m2.get("h1"))}" loading="lazy" width="800" height="500">'
                    f'<div><span class="label">Z bloga</span><h3 style="font-size:clamp(28px,3vw,36px);font-weight:400">{e(m2.get("h1"))}</h3>'
                    f'<p>{e(m2.get("description"))}</p><a class="link" href="{p["url"]}">Czytaj wpis</a></div></div>')
        return m.group(0)
    return re.sub(r'\{\{(FILMS|POSTS|LATEST)(?::([^}]*))?\}\}', rep, body)


# ---------- linkowanie wewnętrzne (wzorzec z drsawicki.pl: frazy kotwic w treści + „Zobacz także”) ----------
# (wzorzec frazy, adres docelowy) — pierwsze wystąpienie w treści wpisu/filmu staje się linkiem; max 3 na stronę.
AUTOLINK_PL = [
    (r'kamerzyst(a|y|ę|ów|ami)\s+(na\s+)?(ślub|wesel)\w*', '/kamerzysta-warszawa.html'),
    (r'film(u|em|ie|y|ów)?\s+ślubn\w*', '/oferta.html#film'),
    (r'teledysk(u|iem|i|ów)?\s+ślubn\w*', '/oferta.html#teledysk'),
    (r'\bWarszaw(a|y|ie|ę)\b', '/kamerzysta-warszawa.html'),
    (r'\bGrodzisk(u|iem)?\s+Mazowieck\w+', '/kamerzysta-grodzisk-mazowiecki.html'),
    (r'\bŁod(zi|zią)\b|\bŁódź\b', '/kamerzysta-lodz.html'),
    (r'\bdron(a|em|ie|y)?\b', '/blog/nagrywanie-wesela-dronem.html'),
    (r'plener(u|ze|em)?\s+ślubn\w*', '/blog/plener-w-warszawie.html'),
    (r'pierwsz\w+\s+ta(ń\w+|niec)', '/blog/jak-nauczyc-sie-pierwszego-tanca-weselnego.html'),
    (r'błogosławieństw(o|a|ie|em)', '/blog/jak-wyglada-blogoslawienstwo-slubne.html'),
    (r'slow[- ]motion', '/blog/slow-motion-film-slubny.html'),
    (r'sal(a|i|ę|ą)\s+weseln\w*', '/blog/jaka-wybrac-sale-weselna.html'),
    (r'muzyk(a|i|ę|ą)\s+do\s+filmu', '/blog/jaka-muzyke-do-filmu.html'),
]


def autolink(body, self_url, limit=3):
    from bs4 import BeautifulSoup, NavigableString
    soup = BeautifulSoup(body, 'html.parser')
    linked = {a.get('href', '').split('#')[0] for a in soup.find_all('a')}
    done = 0
    for pat, target in AUTOLINK_PL:
        if done >= limit:
            break
        base = target.split('#')[0]
        if base == self_url or base in linked:
            continue
        rx = re.compile(pat, re.I)
        for node in soup.find_all(string=rx):
            if node.find_parent(['a', 'h1', 'h2', 'h3', 'button', 'figure', 'strong']) or node.find_parent(class_='yt'):
                continue
            m = rx.search(node)
            new = BeautifulSoup(html.escape(node[:m.start()]) + f'<a href="{target}">{html.escape(m.group(0))}</a>' + html.escape(node[m.end():]), 'html.parser')
            node.replace_with(new)
            linked.add(base)
            done += 1
            break
    return str(soup)


def related_box(pg, pages, lang):
    m, url = pg['meta'], pg['url']
    if m.get('type') == 'post':
        posts = [p for p in pages.values() if p['meta'].get('type') == 'post' and p['meta']['lang'] == lang and p['url'] != url]
        cats = set(m.get('cats', []))
        posts.sort(key=lambda p: (-len(cats & set(p['meta'].get('cats', []))), abs(_d(p) - _d(pg))))
        items = [(p['meta'].get('h1') or p['meta']['title'], p['url']) for p in posts[:3]]
        money = [('Oferta — 4 pakiety filmu ślubnego', '/oferta.html'), ('Kamerzysta na wesele Warszawa', '/kamerzysta-warszawa.html')] if lang == 'pl' else [('Wedding film packages', '/en/pricing.html')]
        title = 'Zobacz także' if lang == 'pl' else 'See also'
    elif m.get('type') == 'film':
        films = sorted([p for p in pages.values() if p['meta'].get('type') == 'film' and p['meta']['lang'] == lang and not p['meta'].get('noindex') and p['meta'].get('image')],
                       key=lambda p: (p['meta'].get('order', 999), p['url']))
        idx = next((i for i, p in enumerate(films) if p['url'] == url), 0)
        pick = [films[(idx + k) % len(films)] for k in (1, 2, 3)] if len(films) > 3 else []
        items = [(p['meta'].get('names') or p['meta']['h1'], p['url']) for p in pick if p['url'] != url]
        place = ' '.join(filter(None, [m.get('place'), m.get('h1')]))
        loc = ('/kamerzysta-lodz.html', 'Kamerzysta na wesele Łódź') if re.search(r'Łód|Skierniew|Łowicz', place) else \
              ('/kamerzysta-grodzisk-mazowiecki.html', 'Kamerzysta na wesele Grodzisk Mazowiecki') if 'Grodzisk' in place else \
              ('/kamerzysta-warszawa.html', 'Kamerzysta na wesele Warszawa')
        money = [('Oferta — 4 pakiety filmu ślubnego', '/oferta.html'), (loc[1], loc[0])] if lang == 'pl' else [('Wedding film packages', '/en/pricing.html')]
        title = 'Inne filmy' if lang == 'pl' else 'More films'
    else:
        return ''
    li = ''.join(f'<li><a href="{h}">{e(t)}</a></li>' for t, h in items + money)
    return f'<aside class="related" aria-label="{title}"><h2 class="label">{title}</h2><ul>{li}</ul></aside>'


def _d(p):
    try:
        return datetime.date.fromisoformat(p['meta'].get('date', '2000-01-01')).toordinal()
    except ValueError:
        return 0


def author_box(pg):
    m = pg['meta']
    if m.get('type') != 'post' or m['lang'] != 'pl':
        return ''
    d, dl = (m['updated'], m['updated_label']) if m.get('updated') else (m.get('date'), m.get('date_label'))
    upd = f' · Aktualizacja: <time datetime="{d}">{e(dl)}</time>' if d else ''
    if m.get('author'):
        return (f'<p class="author-box">Tekst: {e(m["author"])} · Redakcja: <a href="/o-nas.html">Kamil Dziarczykowski, GetMarried</a>{upd}</p>')
    return (f'<p class="author-box">Tekst: <a href="/o-nas.html">Kamil Dziarczykowski, GetMarried</a> — kamerzysta ślubny, '
            f'filmujemy wesela w Warszawie, Grodzisku Mazowieckim i Łodzi{upd}</p>')


# ---------- schema ----------
def business():
    return {
        '@type': 'LocalBusiness', '@id': SITE + '/#business', 'name': 'GetMarried — film ślubny',
        'alternateName': 'GetMarried Video', 'url': SITE + '/', 'logo': SITE + '/images/logo.png',
        'image': SITE + '/images/hero-pastelove.jpg', 'telephone': PHONE_HREF, 'email': EMAIL,
        'description': 'Kamerzysta na wesele w Warszawie: film ślubny, teledysk ślubny i reportaż ślubny w 4K. Warszawa, Grodzisk Mazowiecki, Łódź i cała Polska.',
        'address': {'@type': 'PostalAddress', 'addressCountry': 'PL'},
        'areaServed': [{'@type': 'City', 'name': 'Warszawa'}, {'@type': 'City', 'name': 'Grodzisk Mazowiecki'}, {'@type': 'City', 'name': 'Łódź'},
                       {'@type': 'AdministrativeArea', 'name': 'województwo mazowieckie'}, {'@type': 'Country', 'name': 'Polska'}],
        'knowsAbout': ['film ślubny', 'teledysk ślubny', 'reportaż ślubny', 'filmowanie wesel', 'nagrania dronem'],
        'sameAs': [s[1] for s in SOCIAL] + [GBP],
        'hasMap': GBP,
    }


VIDEO_DATES = json.loads((ROOT / 'build' / 'video_dates.json').read_text()) if (ROOT / 'build' / 'video_dates.json').exists() else {}


def upload_date(m):
    """uploadDate dla VideoObject: pełna data z godziną i strefą (wymóg Google).
    Źródło: data publikacji na YouTube/Vimeo (build/video_dates.json), awaryjnie data z meta."""
    v = VIDEO_DATES.get(str(m.get('video') or ''))
    if v:
        return v
    d = m.get('date')
    return f'{d}T12:00:00+01:00' if d else None


def schema(pg, crumbs):
    m, url = pg['meta'], pg['url']
    g = []
    if url in ('/index.html', '/en/home.html'):
        g.append(business())
        g.append({'@type': 'WebSite', '@id': SITE + '/#website', 'url': SITE + '/', 'name': 'GetMarried', 'inLanguage': 'pl-PL'})
    if m.get('type') == 'post':
        g.append({'@type': 'BlogPosting', 'headline': m.get('h1'), 'description': m.get('description'),
                  'datePublished': m.get('date'), 'dateModified': m.get('updated') or m.get('date'), 'inLanguage': 'pl-PL' if m['lang'] == 'pl' else 'en',
                  'image': absimg(m.get('image')),
                  'author': {'@type': 'Person', 'name': m['author']} if m.get('author') else {'@type': 'Person', 'name': 'Kamil Dziarczykowski', 'url': SITE + '/o-nas.html'}, 'publisher': {'@id': SITE + '/#business'},
                  'mainEntityOfPage': canonical(url)})
    if m.get('type') == 'film' and m.get('video'):
        vid, src = m['video'], m.get('video_src', 'youtube')
        g.append({'@type': 'VideoObject', 'name': m.get('h1'), 'description': m.get('description'),
                  'thumbnailUrl': absimg(m.get('image')), 'uploadDate': upload_date(m),
                  'embedUrl': f'https://www.youtube.com/embed/{vid}' if src == 'youtube' else f'https://player.vimeo.com/video/{vid}',
                  'publisher': {'@id': SITE + '/#business'}})
    if m.get('faq'):
        g.append({'@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in m['faq']]})
    if m.get('service'):
        g.append({'@type': 'Service', 'name': m['service'], 'provider': {'@id': SITE + '/#business'},
                  'areaServed': m.get('area', 'Polska'), 'serviceType': 'Filmowanie ślubów i wesel'})
    if len(crumbs) > 1:
        g.append({'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + (h if h != '/index.html' else '/')}
            for i, (n, h) in enumerate(crumbs)]})
    if not g:
        return ''
    def clean(o):
        if isinstance(o, dict):
            return {k: clean(v) for k, v in o.items() if v is not None}
        if isinstance(o, list):
            return [clean(v) for v in o]
        return o
    return ('<script type="application/ld+json">' +
            json.dumps({'@context': 'https://schema.org', '@graph': clean(g)}, ensure_ascii=False) + '</script>')


# ---------- layout ----------
def header(lang, url):
    t = T[lang]
    items = ''.join(f'<li><a href="{h}"{" aria-current=\"page\"" if url == h else ""}>{n}</a></li>' for n, h in t['nav'])
    cur = 'PL' if lang == 'pl' else 'EN'
    other, other_href = t['lang_sw']
    twin = PAIRS.get(url) if lang == 'pl' else PAIRS_EN.get(url)
    if twin:
        other_href = pub(twin)
    langsw = (f'<li class="lang"><span aria-current="true">{cur}</span> <span aria-hidden="true">/</span> '
              f'<a href="{other_href}" hreflang="{other.lower()}" lang="{other.lower()}">{other}</a></li>')
    home = '/' if lang == 'pl' else '/en/home.html'
    return (f'<a class="skip" href="#tresc">{t["skip"]}</a>'
            f'<header class="hdr"><div class="wrap"><a class="logo" href="{home}" aria-label="GetMarried — {t["home"]}">'
            f'<img src="/images/logo.png" alt="GetMarried" width="183" height="44"></a>'
            f'<div class="hdr-cta"><nav class="nav" aria-label="Menu"><ul>{items}{langsw}</ul></nav>'
            f'<a class="btn" href="{t["cta_href"]}">{t["cta"]}</a>'
            f'<button class="burger" type="button" aria-expanded="false" aria-label="{t["menu"]}"><span></span></button></div></div></header>')


def footer(lang):
    links = FOOTER_LINKS_PL if lang == 'pl' else FOOTER_LINKS_EN
    soc = ''.join(f'<a href="{h}" aria-label="{n}" rel="noopener" target="_blank"><svg aria-hidden="true" viewBox="0 0 24 24">{p}</svg></a>' for n, h, p in SOCIAL)
    li = ''.join(f'<li><a href="{h}">{n}</a></li>' for n, h in links)
    about = ('GetMarried — studio filmowe. Filmy ślubne, teledyski i reportaże ślubne w Warszawie, Grodzisku Mazowieckim, Łodzi i całej Polsce.'
             if lang == 'pl' else 'GetMarried — wedding film studio based near Warsaw, Poland.')
    return (f'<footer class="ftr"><div class="wrap"><div><img src="/images/logo.png" alt="GetMarried" width="150" height="36" loading="lazy" style="height:36px;width:auto;margin-bottom:18px">'
            f'<p>{about}</p><p><a href="tel:{PHONE_HREF}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p></div>'
            f'<nav aria-label="{"Na skróty" if lang == "pl" else "Links"}"><h2>{"Na skróty" if lang == "pl" else "Links"}</h2><ul>{li}</ul></nav>'
            f'<div><h2>Social media</h2><div class="social">{soc}</div></div>'
            f'<p class="copy">© GetMarried · {T[lang]["rights"]}</p></div></footer>')


def crumbs_for(pg):
    m, url, lang = pg['meta'], pg['url'], pg['meta']['lang']
    if url in ('/index.html', '/en/home.html'):
        return [(T[lang]['home'], url)]
    home = (T[lang]['home'], '/index.html' if lang == 'pl' else '/en/home.html')
    c = [home]
    typ = m.get('type')
    if typ == 'post' or url.startswith('/blog/kategorie/'):
        c.append(('Blog', '/blog.html' if lang == 'pl' else '/en/blog.html'))
    if typ == 'film':
        c.append(('Portfolio', '/portfolio.html' if lang == 'pl' else '/en/portfolio.html'))
    c.append((m.get('crumb') or m.get('h1') or m['title'], url))
    return c


_IMG_TAG = re.compile(r'<img\b[^>]*>|<link\b[^>]*rel="preload"[^>]*>')
_IMG_URL = re.compile(r'(/[^\s"\',]+?)\.(jpe?g|png)\b', re.I)


def webpify(html):
    """W tagach <img> i preload podmienia .jpg/.png na .webp, jeśli plik .webp istnieje w static/.
    og:image, JSON-LD i linki zostają przy JPG."""
    def url(m):
        base = m.group(1)
        return base + '.webp' if (STATIC / (base.lstrip('/') + '.webp')).exists() else m.group(0)
    return _IMG_TAG.sub(lambda t: _IMG_URL.sub(url, t.group(0)), html)


def render(pg, pages):
    m, url, lang = pg['meta'], pg['url'], pg['meta']['lang']
    body = expand(pg['body'], pages, pg).replace('{{TURNSTILE}}', TURNSTILE_SITEKEY)
    if m.get('type') in ('post', 'film') and lang == 'pl':
        body = autolink(body, url)
    if m.get('type') in ('post', 'film'):
        body = body + author_box(pg) + related_box(pg, pages, lang)
    crumbs = crumbs_for(pg)
    if not m.get('raw'):
        cr = ''.join(f'<li><a href="{"/" if h == "/index.html" else h}">{e(n)}</a></li>' for n, h in crumbs[:-1])
        cr += f'<li aria-current="page">{e(crumbs[-1][0])}</li>'
        sub = f'<p class="meta">{e(m["date_label"])}</p>' if m.get('date_label') else ''
        lab = f'<span class="label">{e(m["label"])}</span>' if m.get('label') else ''
        body = (f'<section class="page-head"><div class="wrap"><nav class="crumbs" aria-label="{"Ścieżka" if lang == "pl" else "Breadcrumb"}"><ol>{cr}</ol></nav>'
                f'{lab}<h1>{e(m.get("h1") or m["title"])}</h1>{sub}</div></section>'
                f'<div class="wrap"><div class="{m.get("cls", "prose")}">{body}</div></div>'
                + (cta_block(lang) if m.get('cta', True) else ''))
    title = m['title']
    if len(title) > 60 and m.get('type') in ('post', 'film'):
        base = m.get('h1') or title
        title = base if len(base) + 13 > 60 else base + ' | GetMarried'
        if len(title) > 65:
            title = title[:62].rsplit(' ', 1)[0].rstrip(' —|,-') + '…'
    desc = m.get('description', '')
    img = absimg(m.get('image') or '/images/hero-pastelove.jpg')
    alt_links = ''
    pl_u = url if url in PAIRS else PAIRS_EN.get(url)
    if pl_u and PAIRS.get(pl_u) in pages and pl_u in pages:
        alt_links = (f'<link rel="alternate" hreflang="pl" href="{SITE}{pub(pl_u)}"><link rel="alternate" hreflang="en" href="{SITE}{PAIRS[pl_u]}">'
                     f'<link rel="alternate" hreflang="x-default" href="{SITE}{pub(pl_u)}">')
    robots = m.get('robots') or 'noindex,follow' if m.get('noindex') else 'index,follow,max-snippet:-1,max-image-preview:large,max-video-preview:-1'
    preload = f'<link rel="preload" as="image" href="{m["preload"]}" fetchpriority="high">' if m.get('preload') else ''
    head = f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="google-site-verification" content="BA_5hWMjb4tHfZ-_63aeK04J0qGD4gUQxEIYGmy6Fhk">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{canonical(url)}">
{alt_links}
<meta property="og:type" content="{"article" if m.get("type") == "post" else "website"}">
<meta property="og:locale" content="{"pl_PL" if lang == "pl" else "en_GB"}">
<meta property="og:site_name" content="GetMarried">
<meta property="og:title" content="{e(m.get("h1") or title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canonical(url)}">
<meta property="og:image" content="{e(img)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/images/logo.ico">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400&family=Montserrat:wght@300;400;500&display=swap">
<link rel="stylesheet" href="/css/style.css?v={ASSET_V['css']}">
{preload}{schema(pg, crumbs)}{TS_SCRIPT if 'cf-turnstile' in body else ''}
</head>
<body>
{header(lang, url)}
<main id="tresc">
{body}
</main>
{footer(lang)}
<script src="/js/site.js?v={ASSET_V['js']}" defer></script>
</body>
</html>
'''
    return head



def cta_block(lang):
    if lang == 'en':
        return ('<section class="sec center rule" style="margin-top:72px"><div class="wrap narrow"><span class="label">Contact</span>'
                '<h2>Tell us <em>about your day</em></h2><p class="lead">Send us your date and venue — we will reply within a day.</p>'
                '<a class="btn" href="/en/contact.html">Check availability</a></div></section>')
    return ('<section class="sec center rule" style="margin-top:72px"><div class="wrap narrow"><span class="label">Kontakt</span>'
            '<h2>Opowiedzcie nam<br><em>o swoim dniu</em></h2><p class="lead">Napiszcie datę i miejsce ślubu — sprawdzimy, czy termin jest wolny.</p>'
            '<a class="btn" href="/contact.html#formularz">Sprawdź termin</a></div></section>')


LASTMOD = ROOT / 'build' / 'lastmod.json'


def fingerprint(page):
    """Skrót widocznej treści strony: tytuł, opis, tekst, linki i filmy z <main>.
    Bez nagłówka, stopki, wersji CSS/JS i formatu zdjęć — ich zmiana nie jest aktualizacją treści."""
    meta = re.findall(r'<title>.*?</title>|<meta name="description"[^>]*>', page, re.S)
    main = re.search(r'<main.*?</main>', page, re.S)
    main = main.group(0) if main else ''
    attrs = re.findall(r'(?:href|data-id)="([^"]*)"', main)
    text = ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', main)).split())
    return hashlib.md5('\n'.join(meta + attrs + [text]).encode('utf-8')).hexdigest()[:12]


def write_redirects_and_routes():
    rules = {}
    for line in (STATIC / '_redirects').read_text(encoding='utf-8').splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[0].startswith('/') and not line.lstrip().startswith('#'):
            rules[parts[0]] = parts[1]
    js = ('// Wygenerowane przez build/build.py ze static/_redirects — nie edytuj ręcznie.\n'
          'export const REDIRECTS = ' + json.dumps(rules, ensure_ascii=False, indent=1) + ';\n')
    (ROOT / 'lib').mkdir(exist_ok=True)
    (ROOT / 'lib' / 'redirects.js').write_text(js, encoding='utf-8')
    routes = {'version': 1, 'include': ['/*'],
              'exclude': ['/css/*', '/js/*', '/images/*', '/blog/images/*', '/portfolio/images/*', '/en/portfolio/images/*',
                          '/portfolio/2018/plener.jpg', '/robots.txt', '/llms.txt', '/b2554db53f35d84e45e1b914e6a6471a.txt', '/sitemap.xml',
                          '/_headers', '/_redirects']}
    (OUT / '_routes.json').write_text(json.dumps(routes, indent=1), encoding='utf-8')
    return len(rules)


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(STATIC, OUT)
    pages = load()
    for u, pg in pages.items():   # pary filmów PL ↔ EN (meta "pl" na stronie EN) — hreflang i przełącznik języka
        pl = pg['meta'].get('pl')
        if pl and pl in pages:
            PAIRS[pl] = u
            PAIRS_EN[u] = pl
    urls = []
    old = json.loads(LASTMOD.read_text(encoding='utf-8')) if LASTMOD.exists() else {}
    new = {}
    for url, pg in pages.items():
        dest = OUT / url.lstrip('/')
        dest.parent.mkdir(parents=True, exist_ok=True)
        page = webpify(render(pg, pages))
        dest.write_text(page, encoding='utf-8')
        if not pg['meta'].get('noindex'):
            h = fingerprint(page)   # lastmod zmienia się tylko razem z treścią strony
            new[url] = old[url] if old.get(url, {}).get('hash') == h else {'hash': h, 'date': TODAY}
            urls.append((url, new[url]['date'], pg['meta'].get('priority')))
    LASTMOD.write_text(json.dumps(new, ensure_ascii=False, indent=1, sort_keys=True) + '\n', encoding='utf-8')
    # sitemap
    rows = []
    for url, lm, pr in sorted(urls, key=lambda x: (x[0] != '/index.html', x[0])):
        loc = canonical(url)
        rows.append(f'<url><loc>{loc}</loc><lastmod>{lm}</lastmod>' + (f'<priority>{pr}</priority>' if pr else '') + '</url>')
    (OUT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                     + '\n'.join(rows) + '\n</urlset>\n', encoding='utf-8')
    n = write_redirects_and_routes()
    print(f'Zbudowano {len(pages)} stron, sitemap: {len(urls)} adresów, przekierowań: {n}')


if __name__ == '__main__':
    main()
