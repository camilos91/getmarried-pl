"""Generuje angielskie portfolio: /en/portfolio.html + odpowiednik EN dla każdego filmu PL."""
import json, re, pathlib, html
from en_films import F, yt

C = pathlib.Path(__file__).resolve().parents[2] / 'content'


def load(p):
    raw = p.read_text(encoding='utf-8')
    m = re.match(r'<!--(\{.*?\})-->\n?', raw, re.S)
    return json.loads(m.group(1)), raw[m.end():]


def w(url, meta, body):
    p = C / url.lstrip('/')
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text('<!--' + json.dumps(meta, ensure_ascii=False, indent=1) + '-->\n' + body.strip() + '\n', encoding='utf-8')


def player(body, label):
    m = re.match(r'\s*(<div class="yt".*?</button></div>)', body, re.S)
    if not m:
        return ''
    d = m.group(1)
    d = re.sub(r'data-title="[^"]*"', f'data-title="{html.escape(label, quote=True)}"', d)
    d = re.sub(r'aria-label="Odtwórz film: [^"]*"', f'aria-label="Play film: {html.escape(label, quote=True)}"', d)
    d = re.sub(r'(<img alt=")[^"]*"', lambda x: x.group(1) + html.escape(label, quote=True) + '"', d)
    return d


done = set()
for pl_rel, (slug, names, kind, place, desc, text) in F.items():
    pm, pb = load(C / pl_rel)
    url = f'/en/portfolio/{slug}.html'
    label = ' — '.join(x for x in (names, kind, place) if x)
    meta = {'type': 'film', 'h1': label, 'names': names, 'kind': kind, 'place': place or kind,
            'title': f'{label} | GetMarried', 'description': desc, 'order': pm.get('order', 999), 'label': 'Portfolio',
            'pl': '/' + pl_rel}
    for k in ('image', 'video_src', 'video', 'date'):
        if pm.get(k):
            meta[k] = pm[k]
    meta['alt'] = f'Still from the film: {label}'
    body = player(pb, label) + '\n' + text
    if pm.get('video_src') == 'youtube' and 'youtube.com/watch' in pb:
        body += '\n' + yt(pm['video'])
    w(url, meta, body)
    done.add(url)

# usuń stare strony EN spoza mapy (żadnej nie powinno być)
for p in (C / 'en/portfolio').glob('*.html'):
    u = '/en/portfolio/' + p.name
    assert u in done, u

body = '''<p class="lead" style="max-width:640px">Wedding films and highlight films from weddings in Warsaw, Łódź, the Mazovia region and across Poland. Click a still to watch the film.</p>
<p style="margin-bottom:48px"><a class="link" href="https://www.youtube.com/@GetMarriedVideo" target="_blank" rel="noopener">YouTube channel</a></p>
<h2 class="sec-title">Latest films</h2>
{{FILMS:@0-8}}
<h2 class="sec-title" style="margin-top:96px">Selected work</h2>
{{FILMS:@9-17}}
<details class="earlier"><summary>Earlier productions</summary>
{{FILMS:@18-}}
</details>'''
w('/en/portfolio.html', {'title': 'Portfolio — wedding films | GetMarried', 'h1': 'Portfolio', 'label': 'Wedding films',
                         'description': 'Wedding films and highlight films by GetMarried — weddings in Warsaw, Łódź, the Mazovia region and across Poland.',
                         'image': '/portfolio/images/2019/aleksandra-mateusz.jpg', 'cls': 'wide'}, body)
print(len(done), 'EN film pages')
