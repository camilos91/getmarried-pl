#!/usr/bin/env python3
"""Strony pisane ręcznie (nowy układ F1). Zapisuje do content/."""
import json
from pathlib import Path

C = Path(__file__).resolve().parents[2] / 'content'


def w(url, meta, body):
    p = C / url.lstrip('/')
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text('<!--' + json.dumps(meta, ensure_ascii=False, indent=1) + '-->\n' + body.strip() + '\n', encoding='utf-8')


HOME_FILMS = ','.join([
    '/portfolio/2019/teledysk-slubny-gizycko.html', '/portfolio/2019/film-slubny-zagroda-lesna.html',
    '/portfolio/2019/slub-szklarnia-grodzisk.html', '/portfolio/2019/film-patrycja-michal.html',
    '/portfolio/2019/teledysk-pod-aniolami.html', '/portfolio/2018/teledysk-slubny-mazurkas.html'])

FORM = '''<form class="form" name="kontakt" method="POST" action="/api/kontakt">
<p class="hp" aria-hidden="true"><label>Nie wypełniaj: <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
<label>Imiona<input type="text" name="imiona" autocomplete="name" required maxlength="100"></label>
<label>Data ślubu<input type="text" name="data" placeholder="np. 12.06.2027" required maxlength="60"></label>
<label>E-mail<input type="email" name="email" autocomplete="email" required maxlength="160"></label>
<label>Telefon<input type="tel" name="telefon" autocomplete="tel" maxlength="30" required pattern="[0-9 +\\(\\)\\-]{9,30}" title="Podajcie numer telefonu, np. 600 123 456"></label>
<label class="wide">Miejsce ślubu i wesela<input type="text" name="miejsce" placeholder="kościół / USC, sala weselna, miejscowość" maxlength="200"></label>
<label class="wide">Pakiet<select name="pakiet"><option value="">Jeszcze nie wiemy</option><option value="Kameralny">Kameralny (ok. 20 min)</option><option value="Klasyczny">Klasyczny (ok. 30 min)</option><option value="Filmowy">Filmowy (ok. 40 min)</option><option value="Kinowy">Kinowy (ok. 50 min)</option></select></label>
<label class="wide">Wiadomość<textarea name="wiadomosc" rows="4" maxlength="3000"></textarea></label>
<div class="wide cf-turnstile" data-sitekey="{{TURNSTILE}}" data-language="pl" data-appearance="interaction-only"></div>
<button class="btn" type="submit">Sprawdź termin</button>
<p class="wide form-msg" role="status" aria-live="polite"></p>
</form>'''

PKGS = [
    ('kameralny', 'Kameralny', ['Film ok. 20 minut', '1 operator', 'Plener', 'Teledysk (trailer)', 'Film na USB'], 'Dla mniejszych, kameralnych uroczystości. Bez wywiadów z gośćmi.'),
    ('klasyczny', 'Klasyczny', ['Film ok. 30 minut', '2 operatorów', 'Plener', 'Wywiady z gośćmi', 'Teledysk (trailer)', 'Film na USB'], 'Pełny reportaż z całego dnia, filmowany na dwie kamery.'),
    ('filmowy', 'Filmowy', ['Film ok. 40 minut', '2 operatorów', 'Dron', 'Plener', 'Wywiady z gośćmi', 'Teledysk (trailer)', 'Film na USB'], 'Najczęściej wybierany — dłuższy film i ujęcia z powietrza.'),
    ('kinowy', 'Kinowy', ['Film ok. 50 minut', '2 operatorów', 'Dron', 'Plener', 'Wywiady z gośćmi', 'Teledysk (trailer)', 'Film na USB'], 'Najpełniejsza opowieść o Waszym dniu, bez pośpiechu w montażu.'),
]


def pkg_cards(cta_href='/contact.html#formularz', cta='Zapytaj o termin', lang='pl', names=None, prices=None):
    out = []
    for i, (slug, name, items, note) in enumerate(PKGS):
        if names:
            name, items, note = names[i]
        lis = ''.join(f'<li>{x}</li>' for x in items)
        feat = ' featured' if i == 2 else ''
        out.append(f'<article class="pkg{feat}" id="pakiet-{slug}"><span class="num">0{i+1}</span><h3>{name}</h3><p>{note}</p><ul>{lis}</ul>'
                   + (f'<p class="price">{prices[i]}&nbsp;zł</p></article>' if prices else f'<a class="btn" href="{cta_href}">{cta}</a></article>'))
    return '<div class="cols4">' + ''.join(out) + '</div>'



# Tabela porównania pakietów (bez cen). Wartości wynikają z list w PKGS / EN_NAMES — zmiana pakietu zmienia też tabelę.
CMP_PL = {'id': 'porownanie', 'h': 'Porównanie pakietów', 'cap': 'Cztery pakiety filmu ślubnego GetMarried — co zawiera każdy z nich', 'col': 'Co zawiera pakiet',
          'yes': 'Tak', 'no': 'Nie', 'opt': 'Do dodania', 'len': 'Długość filmu', 'ops': 'Operatorzy',
          'rows': [('Teledysk ślubny', 'Teledysk (trailer)'), ('Plener', 'Plener'), ('Wywiady z gośćmi', 'Wywiady z gośćmi'), ('Ujęcia z drona', 'Dron'), ('Film na pendrive', 'Film na USB')],
          'drone': 'Dron', 'k4': 'Nagranie w 4K'}
CMP_EN = {'id': 'compare', 'h': 'Compare the packages', 'cap': 'The four GetMarried wedding film packages — what each one includes', 'col': 'What is included',
          'yes': 'Yes', 'no': 'No', 'opt': 'Can be added', 'len': 'Film length', 'ops': 'Videographers',
          'rows': [('Highlight film', 'Highlight film'), ('Outdoor session', 'Outdoor session'), ('Guest interviews', 'Guest interviews'), ('Drone shots', 'Drone'), ('Film on a USB drive', 'Film on USB')],
          'drone': 'Drone', 'k4': 'Filmed in 4K'}


def pkg_table(t, pkgs):
    """pkgs: [(nazwa, pozycje, opis)] — pozycja 0 to długość filmu, pozycja 1 to liczba operatorów."""
    length = lambda x: x.replace('-minute film', ' min').replace('Film ', '').replace('minut', 'min')
    rows = [(t['len'], [length(p[1][0]) for p in pkgs]), (t['ops'], [p[1][1].split()[0] for p in pkgs])]
    for label, key in t['rows']:
        rows.append((label, [t['yes'] if key in p[1] else t['opt'] if key == t['drone'] else t['no'] for p in pkgs]))
    rows.append((t['k4'], [t['yes']] * len(pkgs)))
    cls = {t['no']: ' class="no"', t['opt']: ' class="opt"'}
    head = ''.join(f'<th scope="col">{p[0]}</th>' for p in pkgs)
    body = ''.join(f'<tr><th scope="row">{l}</th>' + ''.join(f'<td{cls.get(v, "")}>{v}</td>' for v in vs) + '</tr>' for l, vs in rows)
    return (f'<h2 class="center" id="{t["id"]}">{t["h"]}</h2><div class="cmp" role="region" aria-labelledby="{t["id"]}" tabindex="0"><table><caption>{t["cap"]}</caption>'
            f'<thead><tr><th scope="col">{t["col"]}</th>{head}</tr></thead><tbody>{body}</tbody></table></div>')


REVIEWS = [
    ('Anna J.', 'Efekty zarówno z sesji narzeczeńskiej jak i najważniejszego dnia naszego życia przerosły nasze najśmielsze oczekiwania!'),
    ('Grzegorz M.', 'Filmem oraz teledyskiem, które otrzymaliśmy, również jesteśmy zachwyceni - są dynamiczne, sugestie muzyki sprawdziły się świetnie, a pomimo ponad 200 gości, udało się uchwycić wszystkich.'),
    ('Liwia M.', 'Przy Was zupełnie zapominaliśmy, że jesteśmy nagrywani, dzięki czemu mogliśmy po prostu przeżywać ten dzień, śmiać się, wzruszać i cieszyć każdą chwilą.'),
    ('Maria F.-B.', 'Duet filmowców dawał nam rewelacyjne wskazówki, by uzyskać ujęcia pełne emocji i naturalności.'),
    ('Ewelina S.', 'Nasz film z wesela to po prostu petarda, niewspominając o teledysku, nagraniu pierwszego tańca i krótkiej zajawki z wejścia na salę.'),
    ('Marlena S.', 'Bardzo dziękujemy za tak piękną pamiątkę na całe życie! Najlepszy wyszedł teledysk :)'),
]
GBP_URL = 'https://www.google.com/maps?cid=10672871878624821862'


def reviews_block():
    items = ''.join(f'<figure class="review"><div class="stars" aria-label="5 na 5 gwiazdek">★★★★★</div><blockquote>„{t}”</blockquote><figcaption>{n} · opinia w Google</figcaption></figure>' for n, t in REVIEWS)
    return ('<section class="sec reviews" id="opinie"><div class="wrap">'
            '<div class="center"><span class="label">Opinie par młodych</span><h2>5,0 w Google</h2></div>'
            f'<div class="review-grid">{items}</div>'
            f'<p class="center" style="margin-top:48px"><a class="link" href="{GBP_URL}" target="_blank" rel="noopener">Wszystkie opinie w Google</a></p>'
            '</div></section>')


def home():
    body = f'''
<section class="hero center"><div class="wrap">
<span class="label">Film ślubny · Warszawa · Łódź</span>
<h1>Wasz dzień, <em>opowiedziany</em><br>jak film</h1>
<p class="lead">Kamerzysta na wesele w Warszawie, Łodzi i całej Polsce. Reportaż ślubny w 4K, dwóch operatorów i dron — od przygotowań do oczepin.</p>
<div class="actions"><a class="btn" href="/portfolio.html">Zobacz filmy</a></div>
</div></section>
<img class="full" src="/images/hero-pastelove-1600.jpg" srcset="/images/hero-pastelove-900.jpg 900w, /images/hero-pastelove-1600.jpg 1600w, /images/hero-pastelove-2400.jpg 2400w" sizes="100vw" width="2400" height="1350" alt="Para młoda całuje się przy altanie, nad nimi pokaz iskier — kadr z filmu ślubnego GetMarried" fetchpriority="high">

<section class="sec"><div class="wrap">
<div class="center"><span class="label">Oferta</span><h2>Co dla Was nagramy</h2></div>
<div class="cols3" style="margin-top:56px">
<div><span class="num">01</span><h3><a href="/oferta.html#teledysk">Teledysk ślubny</a></h3><p>Kilkuminutowa, muzyczna esencja dnia. Ten film pokażecie znajomym i będziecie oglądać najczęściej.</p></div>
<div><span class="num">02</span><h3><a href="/oferta.html#film">Film pełny</a></h3><p>Reportaż ślubny z całego dnia: przygotowania, błogosławieństwo, ceremonia, wesele, wywiady z gośćmi i oczepiny.</p></div>
<div><span class="num">03</span><h3><a href="/oferta.html#dron">Dron / 4K</a></h3><p>Rozdzielczość 4K i aparaty bezlusterkowe. Ujęcia z drona nad kościołem, salą weselną i plenerem.</p></div>
</div>
<p class="center" style="margin-top:56px"><a class="link" href="/oferta.html">Zobaczcie 4 pakiety</a></p>
</div></section>

<section class="sec"><div class="wrap">
<div style="display:flex;flex-wrap:wrap;gap:20px;justify-content:space-between;align-items:baseline;margin-bottom:40px"><h2 style="margin:0">Portfolio</h2><a class="link" href="/portfolio.html">Wszystkie filmy</a></div>
{{{{FILMS:@0-5}}}}
</div></section>

<img class="full band" src="/images/plener-winnica-1200.jpg" srcset="/images/plener-winnica-1200.jpg 1200w, /images/plener-winnica-2048.jpg 2048w" sizes="100vw" width="2048" height="1139" alt="Para młoda w winnicy na tle gór — plener ślubny" loading="lazy">

<section class="sec center"><div class="wrap narrow">
<span class="label">O nas</span>
<h2>Dwóch operatorów, <em>jedna historia</em></h2>
<p>Filmujemy śluby od ponad dziesięciu lat. Pracujemy we dwóch, na aparatach bezlusterkowych w 4K, z gimbalami i dronem — bez halogenów, które oślepiają gości. Najczęściej filmujemy wesela w Warszawie, Grodzisku Mazowieckim i Łodzi, ale chętnie jedziemy w każde miejsce w Polsce i Europie.</p>
<p><a class="link" href="/o-nas.html">Poznajcie nas</a></p>
</div></section>

<section class="sec"><div class="wrap">{{{{LATEST:/blog/dwoch-kamerzystow.html}}}}</div></section>

{reviews_block()}

<section class="sec" id="kontakt"><div class="wrap contact">
<div><span class="label">Kontakt</span><h2>Opowiedzcie nam<br><em>o swoim dniu</em></h2>
<p class="big"><a href="tel:+48794789949">794 789 949</a><br><a href="mailto:getmarriedpl@gmail.com">getmarriedpl@gmail.com</a></p>
<p>Kamil · Warszawa, Grodzisk Mazowiecki, Łódź</p></div>
{FORM}
</div></section>
'''
    w('/index.html', {'raw': True, 'title': 'Kamerzysta na wesele Warszawa i Łódź | GetMarried',
                      'description': 'Kamerzysta na wesele w Warszawie i Łodzi. Film ślubny, teledysk i reportaż ślubny w 4K — dwóch operatorów, dron, 4 pakiety. Sprawdźcie wolny termin.',
                      'image': '/images/hero-pastelove.jpg', 'preload': '/images/hero-pastelove-1600.jpg', 'priority': '1.0'}, body)


def oferta(url='/oferta.html', label='Oferta 2027', prices=None):
    TL = ['Film ślubny w 4 pakietach: Kameralny (ok. 20 min), Klasyczny (ok. 30 min), Filmowy (ok. 40 min, dron) i Kinowy (ok. 50 min, dron).',
          'W każdym pakiecie: teledysk ślubny, plener i film na pendrive; wywiady z gośćmi od pakietu Klasyczny.',
          'Filmujemy głównie w Warszawie, Grodzisku Mazowieckim i Łodzi — oraz w całej Polsce.']
    FO = [('Ile trwa film ślubny?', 'Zależnie od pakietu: ok. 20 minut (Kameralny), ok. 30 minut (Klasyczny), ok. 40 minut (Filmowy) lub ok. 50 minut (Kinowy). W każdym pakiecie jest dodatkowo kilkuminutowy teledysk ślubny.'),
          FAQ_TELEDYSK, FAQ_DRON, FAQ_OPERATORZY, FAQ_CZAS]
    body = f'''
<section class="page-head center"><div class="wrap narrow">
<nav class="crumbs" aria-label="Ścieżka"><ol style="justify-content:center"><li><a href="/">Strona główna</a></li><li aria-current="page">Oferta</li></ol></nav>
<span class="label">{label}</span>
<h1>Film ślubny — <em>4 pakiety</em></h1>
<p class="lead">Każdy pakiet to cały dzień pracy. Filmujemy w 4K, na aparatach bezlusterkowych, z gimbalami i statywami. {'' if prices else 'Ceny podajemy indywidualnie — napiszcie datę i miejsce ślubu, a przygotujemy ofertę.'}</p>
</div></section>
<section class="sec" style="padding-top:24px"><div class="wrap"><div class="narrow" style="margin:0 auto">{tldr(TL) if prices else tldr(TL, ('2026-12-22', 'grudzień 2026'))}</div>{pkg_cards(prices=prices)}</div></section>{'' if prices else '<section class="sec"><div class="wrap">' + pkg_table(CMP_PL, [p[1:] for p in PKGS]) + '</div></section>'}

<section class="sec" id="teledysk"><div class="wrap split">
<img src="/portfolio/images/2019/teledysk-zagroda-lesna.jpg" alt="Para młoda w objęciach — kadr z teledysku ślubnego" loading="lazy" width="1600" height="900">
<div><span class="num">01</span><h2>Teledysk ślubny</h2>
<p>Teledysk (trailer) to kilkuminutowa, muzyczna esencja dnia — najczęściej oglądany i udostępniany fragment. Jest w każdym pakiecie. Więcej o tym, czym jest teledysk ślubny, piszemy <a class="link" href="/blog/co-to-teledysk-slubny.html" style="letter-spacing:.1em">na blogu</a>.</p></div>
</div></section>

<section class="sec" id="film"><div class="wrap split">
<div><span class="num">02</span><h2>Film ślubny — reportaż z całego dnia</h2>
<p>Zwykle jesteśmy z Wami od przygotowań aż do zakończenia oczepin. W filmie znajdą się:</p>
<ul><li>przygotowania — makijaż, fryzjer, ujęcia u Panny Młodej i Pana Młodego,</li><li>krótki plener ślubny,</li><li>błogosławieństwo rodziców,</li><li>ceremonia w kościele lub USC,</li><li>zabawa weselna, wywiady z gośćmi i oczepiny.</li></ul>
<p>Film dostajecie na eleganckim pendrive, który możecie kopiować dla gości.</p></div>
<img src="/portfolio/images/2018/monika-maciej-mazurkas.jpg" alt="Para młoda wychodzi z kościoła — kadr z filmu ślubnego" loading="lazy" width="1600" height="900">
</div></section>

<section class="sec" id="dron"><div class="wrap split">
<img src="/portfolio/images/2018/film-slubny-mietowe-wzgorza.jpg" alt="Wyjście pary młodej z kościoła w deszczu płatków — kadr z filmu" loading="lazy" width="1600" height="900">
<div><span class="num">03</span><h2>Dron i 4K</h2>
<p>Ujęcia z drona są w pakietach Filmowy i Kinowy; do pozostałych można je dodać. Wszystkie filmy nagrywamy w rozdzielczości 4K, dwiema lub trzema kamerami, bez halogenów wysokiej mocy.</p>
<p>Szczegóły nagrań dronem (miejsce, przestrzeń powietrzna) ustalamy indywidualnie.</p></div>
</div></section>

<section class="sec"><div class="wrap narrow">
<h2>Dodatki</h2>
<ul class="postlist" style="margin-top:24px">
<li><a href="/contact.html#formularz"><span class="meta">Dodatek</span><span class="t">Dron do pakietu Kameralny lub Klasyczny</span></a></li>
<li><a href="/contact.html#formularz"><span class="meta">Dodatek</span><span class="t">Rolka — krótki film pionowy do social mediów</span></a></li>
<li><a href="/contact.html#formularz"><span class="meta">Dodatek</span><span class="t">Plener ślubny lub narzeczeński w osobny dzień</span></a></li>
<li><a href="/contact.html#formularz"><span class="meta">Dodatek</span><span class="t">Podziękowania dla rodziców</span></a></li>
</ul>
</div></section>
<section class="sec"><div class="wrap narrow prose">{faq_html(FO)}<p>Więcej odpowiedzi: <a href="/blog/najczesciej-zadawane-pytania.html">najczęstsze pytania o film ślubny</a>. Filmujemy głównie jako <a href="/kamerzysta-warszawa.html">kamerzysta na wesele w Warszawie</a>, w <a href="/kamerzysta-grodzisk-mazowiecki.html">Grodzisku Mazowieckim</a> i w <a href="/kamerzysta-lodz.html">Łodzi</a>.</p></div></section>
'''
    if prices:   # prywatna oferta z cenami — wysyłana parom, niewidoczna dla wyszukiwarek i AI
        w(url, {'raw': True, 'noindex': True, 'robots': 'noindex,nofollow,noarchive,nosnippet,noimageindex',
                'title': f'{label} — film ślubny | GetMarried', 'description': 'Oferta GetMarried z cenami pakietów filmu ślubnego.'}, body)
        return
    w('/oferta.html', {'raw': True, 'title': 'Oferta — film ślubny w 4 pakietach | GetMarried',
                       'description': 'Film ślubny w 4 pakietach: Kameralny, Klasyczny, Filmowy i Kinowy. Teledysk ślubny, reportaż z całego dnia, dron i 4K. Warszawa, Łódź, cała Polska.',
                       'image': '/portfolio/images/2018/monika-maciej-mazurkas.jpg', 'service': 'Filmowanie ślubów i wesel', 'area': 'Warszawa, Łódź, Polska', 'priority': '0.9', 'faq': faqmeta(FO)}, body)


def portfolio():
    body = f'''<p class="lead" style="max-width:640px">Teledyski i filmy ślubne z wesel w Warszawie, Łodzi, na Mazowszu i w całej Polsce. Kliknijcie kadr, aby obejrzeć film.</p>
<p style="margin-bottom:48px"><a class="link" href="https://www.youtube.com/@GetMarriedVideo" target="_blank" rel="noopener">Kanał YouTube</a></p>
<h2 class="sec-title">Najnowsze filmy</h2>
{{{{FILMS:@0-8}}}}
<h2 class="sec-title" style="margin-top:96px">Wybrane realizacje</h2>
{{{{FILMS:@9-17}}}}
<details class="earlier"><summary>Wcześniejsze produkcje</summary>
{{{{FILMS:@18-}}}}
</details>'''
    w('/portfolio.html', {'title': 'Portfolio — filmy i teledyski ślubne | GetMarried', 'h1': 'Portfolio', 'label': 'Filmy ślubne',
                          'description': 'Filmy ślubne i teledyski ślubne GetMarried: wesela w Warszawie, Łodzi i na Mazowszu. Zobaczcie nasze realizacje.',
                          'image': '/portfolio/images/2019/aleksandra-mateusz.jpg', 'cls': 'wide', 'priority': '0.9'}, body)


CATS = [('slub', 'Ślub'), ('wesele', 'Wesele'), ('kamerzysta', 'Kamerzysta'), ('fotograf', 'Fotograf'), ('historia', 'Historie'), ('inne', 'Inne')]


def chips(cur=None):
    li = ''.join(f'<li><a href="/blog/kategorie/{s}.html"{" aria-current=\"page\"" if s == cur else ""}>{n}</a></li>' for s, n in CATS)
    allc = f'<li><a href="/blog.html"{" aria-current=\"page\"" if cur == "all" else ""}>Wszystkie</a></li>'
    return f'<ul class="chips">{allc}{li}</ul>'


def blog():
    w('/blog.html', {'title': 'Blog ślubny — porady o filmie i weselu | GetMarried', 'h1': 'Blog', 'label': 'Porady i historie',
                     'description': 'Blog GetMarried: jak przygotować się do filmu ślubnego, jak wybrać kamerzystę, salę i muzykę, historie z wesel w Warszawie i Łodzi.',
                     'cls': 'wide', 'priority': '0.8'}, chips('all') + '<p style="margin:-8px 0 40px"><a class="link" href="/blog-kategorie.html">Wszystkie kategorie bloga</a></p>' + '{{POSTS}}')
    w('/blog-kategorie.html', {'title': 'Blog — kategorie | GetMarried', 'h1': 'Kategorie bloga', 'label': 'Blog',
                               'description': 'Kategorie bloga GetMarried: ślub, wesele, kamerzysta, fotograf, historie i inne.', 'cls': 'wide'}, chips())
    for s, n in CATS:
        w(f'/blog/kategorie/{s}.html', {'title': f'Blog — {n} | GetMarried', 'h1': n, 'label': 'Kategoria', 'crumb': n,
                                         'description': f'Wpisy z kategorii „{n}” na blogu GetMarried — porady o filmie ślubnym, ślubie i weselu.', 'cls': 'wide'},
          chips(s) + '{{POSTS:' + s + '}}')


def contact():
    body = f'''
<section class="page-head"><div class="wrap">
<nav class="crumbs" aria-label="Ścieżka"><ol><li><a href="/">Strona główna</a></li><li aria-current="page">Kontakt</li></ol></nav>
</div></section>
<section class="sec" style="padding-top:0" id="formularz"><div class="wrap contact">
<div><span class="label">Kontakt</span><h1 style="font-size:clamp(36px,4.4vw,56px)">Opowiedzcie nam<br><em>o swoim dniu</em></h1>
<p>Napiszcie datę i miejsce ślubu — sprawdzimy, czy termin jest wolny, i przygotujemy ofertę. Jeśli nie odpowiemy w ciągu 12 godzin, napiszcie do nas na Facebooku lub Instagramie.</p>
<p class="big"><a href="tel:+48794789949">794 789 949</a><br><a href="mailto:getmarriedpl@gmail.com">getmarriedpl@gmail.com</a></p>
<p>Kamil<br>Warszawa · Grodzisk Mazowiecki · Łódź</p>
<p>Spotykamy się w Warszawie i jej zachodnich powiatach — pokażemy Wam nasze filmy. Z parami spoza Warszawy podpisujemy umowę korespondencyjnie.</p></div>
{FORM}
</div></section>
'''
    w('/contact.html', {'raw': True, 'title': 'Kontakt — sprawdź wolny termin ślubu | GetMarried',
                        'description': 'Kontakt z GetMarried: 794 789 949, getmarriedpl@gmail.com. Sprawdźcie, czy Wasz termin ślubu jest wolny — Warszawa, Łódź, cała Polska.', 'priority': '0.8'}, body)
    w('/dziekujemy.html', {'title': 'Dziękujemy za wiadomość | GetMarried', 'h1': 'Dziękujemy!', 'noindex': True, 'cta': False,
                           'description': 'Wiadomość wysłana.'},
      '<p class="lead">Wiadomość dotarła. Odpowiemy najszybciej, jak to możliwe — zwykle w ciągu kilku godzin.</p><p><a class="link" href="/portfolio.html">W międzyczasie obejrzyjcie nasze filmy</a></p>')
    w('/404.html', {'title': 'Nie znaleziono strony | GetMarried', 'h1': 'Nie znaleźliśmy tej strony', 'noindex': True, 'description': 'Błąd 404.'},
      '<p class="lead">Strona mogła zmienić adres. Zacznijcie od <a class="link" href="/">strony głównej</a>, <a class="link" href="/portfolio.html">portfolio</a> lub <a class="link" href="/blog.html">bloga</a>.</p>')


UPD = '<p class="upd">Aktualizacja: <time datetime="{upd[0]}">{upd[1]}</time> · Treść: <a href="/o-nas.html">Kamil, GetMarried</a></p>'


def tldr(points, upd=('2026-11-29', 'listopad 2026')):
    return '<div class="tldr"><span class="label">W skrócie</span><ul>' + ''.join(f'<li>{p}</li>' for p in points) + '</ul>' + UPD.format(upd=upd) + '</div>\n'


def faq_html(items, h='Najczęstsze pytania'):
    return f'<h2>{h}</h2>\n' + ''.join(f'<h3>{q}</h3>\n<p>{a}</p>\n' for q, a in items)


FAQ_CZAS = ('Kiedy otrzymamy film ślubny?', 'Czas oczekiwania na film to maksymalnie 120–160 dni roboczych. Filmy z początku sezonu oddajemy zwykle szybciej, na filmy z września i października trzeba poczekać dłużej.')
FAQ_KOSCIOL = ('Czy możecie filmować ślub w kościele?', 'Tak. Mamy uprawnienia do filmowania w kościele, a przed każdym ślubem rozmawiamy z księdzem o jego wskazówkach. Podczas mszy pracujemy dyskretnie, bez halogenów.')
FAQ_GODZINY = ('Od której godziny filmujecie w dniu ślubu?', 'Zwykle zaczynamy około 11:00 od przygotowań u fryzjerki i makijażystki, a kończymy po oczepinach. Dokładny plan ustalamy z Wami przed ślubem.')
FAQ_OPERATORZY = ('Ilu operatorów przyjeżdża na wesele?', 'W pakietach Klasyczny, Filmowy i Kinowy pracuje dwóch operatorów — jeden u Panny Młodej, drugi u Pana Młodego. W pakiecie Kameralnym jest jeden operator.')
FAQ_DRON = ('Czy nagrywacie wesele dronem?', 'Tak. Ujęcia z drona są w pakietach Filmowy i Kinowy, a do pakietów Kameralny i Klasyczny można je dodać. Szczegóły lotu (miejsce, przestrzeń powietrzna) ustalamy indywidualnie.')
FAQ_TELEDYSK = ('Czy teledysk ślubny jest w każdym pakiecie?', 'Tak. Kilkuminutowy teledysk ślubny — muzyczna esencja dnia — jest w każdym z 4 pakietów, razem z filmem na pendrive.')


def faqmeta(items):
    return [list(x) for x in items]


def local():
    fw = [('Czy filmujecie wesela pod Warszawą?', 'Tak. Poza Warszawą najczęściej filmujemy w Grodzisku Mazowieckim, a także w Pruszkowie, Żyrardowie, Łomiankach, Legionowie i Mszczonowie.'),
          FAQ_KOSCIOL, FAQ_GODZINY, FAQ_OPERATORZY, FAQ_CZAS]
    warszawa = tldr([
        'Kamerzysta na wesele w Warszawie: film ślubny, teledysk ślubny i reportaż z całego dnia w 4K.',
        'Dwóch operatorów (pakiety Klasyczny, Filmowy, Kinowy), dron, plener i wywiady z gośćmi.',
        'Filmujemy w całej Warszawie oraz w Grodzisku Mazowieckim, Pruszkowie, Żyrardowie i Legionowie.',
        'Do wyboru <a href="/oferta.html">4 pakiety</a> — od filmu ok. 20 minut do ok. 50 minut.',
    ]) + '''<img src="/portfolio/images/2019/patrycja-michal.jpg" alt="Para młoda w Warszawie — kadr z filmu ślubnego GetMarried" width="1600" height="900">
<h2>Kamerzysta na ślub i wesele w Warszawie</h2>
<p>Warszawa to miasto, w którym filmujemy najwięcej wesel. Jako kamerzysta na wesele w Warszawie pracujemy w każdej dzielnicy stolicy — od ceremonii w kościele lub USC, przez plener, po zabawę weselną i oczepiny. Filmujemy w 4K, na aparatach bezlusterkowych, z gimbalami i dronem, bez halogenów, które oślepiają gości.</p>
<h2>Film ślubny w Warszawie — jak pracujemy</h2>
<p>Na wesele przyjeżdżamy we dwóch. Jeden operator jest z Panną Młodą, drugi z Panem Młodym, dzięki czemu przygotowania filmujemy w tym samym czasie w dwóch miejscach. W centrum Warszawy to szczególnie ważne: gdy jeden z nas parkuje, drugi przygotowuje sprzęt i rozmawia z księdzem przed mszą. Szerzej piszemy o tym we wpisie <a href="/blog/dwoch-kamerzystow.html">dlaczego film ślubny nagrywa dwóch kamerzystów</a>.</p>
<h2>Teledysk ślubny z wesela w Warszawie</h2>
<p>W każdym pakiecie dostajecie teledysk ślubny — kilkuminutową, muzyczną esencję dnia, którą najczęściej pokazuje się rodzinie i znajomym. Czym dokładnie jest, wyjaśniamy we wpisie <a href="/blog/co-to-teledysk-slubny.html">co to jest teledysk ślubny</a>.</p>
<h2>Nasze filmy ślubne z Warszawy i okolic</h2>
{{FILMS:/portfolio/2019/film-patrycja-michal.html,/portfolio/film-warszawianka.html,/portfolio/slub-wesele-warszawa.html,/portfolio/wesele-hotel-boss.html,/portfolio/warszawa-marina-diana.html,/portfolio/wesele-zlotopolska-dolina.html}}
<h2>Wesela pod Warszawą — Grodzisk Mazowiecki, Pruszków, Żyrardów</h2>
<p>Często filmujemy wesela na zachód od Warszawy. Osobno opisaliśmy pracę jako <a href="/kamerzysta-grodzisk-mazowiecki.html">kamerzysta na wesele w Grodzisku Mazowieckim</a> — z filmami z Grodziska, Pruszkowa i Żyrardowa.</p>
<h2>Plener i zaręczyny w Warszawie</h2>
<p>Szukacie miejsca na plener? Zajrzyjcie do wpisów <a href="/blog/plener-w-warszawie.html">plener ślubny w Warszawie</a>, <a href="/blog/zareczyny-w-warszawie.html">zaręczyny w Warszawie</a> i <a href="/blog/slub-w-warszawie.html">ślub w Warszawie</a>.</p>
''' + faq_html(fw) + '<p>Więcej odpowiedzi: <a href="/blog/najczesciej-zadawane-pytania.html">najczęstsze pytania o film ślubny</a>.</p>\n'
    w('/kamerzysta-warszawa.html', {'title': 'Kamerzysta na wesele Warszawa — film 4K | GetMarried', 'h1': 'Kamerzysta na wesele Warszawa',
                                    'label': 'Film ślubny · Warszawa', 'crumb': 'Kamerzysta Warszawa',
                                    'description': 'Kamerzysta na wesele w Warszawie: film ślubny i teledysk w 4K, dwóch operatorów, dron. Filmujemy też w Grodzisku Mazowieckim i Pruszkowie.',
                                    'image': '/portfolio/images/2019/patrycja-michal.jpg', 'service': 'Kamerzysta na wesele Warszawa', 'area': 'Warszawa', 'priority': '0.9',
                                    'faq': faqmeta(fw)}, warszawa)

    fl = [('Czy filmujecie wesela w Łodzi?', 'Tak. Łódź to obok Warszawy i Grodziska Mazowieckiego miejsce, gdzie filmujemy najczęściej. Pracujemy też w całym województwie łódzkim, m.in. w Skierniewicach i Łowiczu.'),
          FAQ_OPERATORZY, FAQ_DRON, FAQ_TELEDYSK, FAQ_CZAS]
    lodz = tldr([
        'Kamerzysta na wesele w Łodzi i województwie łódzkim — film ślubny, teledysk i reportaż w 4K.',
        'Pracujemy we dwóch, z dronem; przyjeżdżamy bez pośpiechu, na długo przed przygotowaniami.',
        'Filmy z regionu: m.in. Skierniewice i Łowicz. Pakiety opisujemy na stronie <a href="/oferta.html">oferty</a>.',
    ]) + '''<img src="/portfolio/images/2019/szklarnia-grodzisk.jpg" alt="Para młoda podczas wesela — kadr z filmu ślubnego GetMarried" width="1600" height="900">
<h2>Kamerzysta na ślub i wesele w Łodzi</h2>
<p>Filmujemy śluby i wesela w Łodzi i w całym województwie łódzkim — m.in. w Skierniewicach i Łowiczu. Łódź to obok Warszawy i Grodziska Mazowieckiego miejsce, gdzie filmujemy najczęściej — na wesele przyjeżdżamy bez pośpiechu, na długo przed przygotowaniami.</p>
<h2>Film ślubny w Łodzi — co dostajecie</h2>
<p>W zależności od pakietu: film z całego dnia (od ok. 20 do ok. 50 minut), teledysk ślubny, plener, wywiady z gośćmi i ujęcia z drona. Pracujemy we dwóch, w 4K, na aparatach bezlusterkowych. Szczegóły pakietów są na stronie <a href="/oferta.html">oferty</a>.</p>
<h2>Nasze filmy ślubne z województwa łódzkiego</h2>
{{FILMS:/portfolio/slub-skierniewice.html}}
<h2>Zaręczyny i plener w Łodzi</h2>
<p>Łódź to świetne miasto na plener i zaręczyny — pomysły zebraliśmy we wpisie <a href="/blog/zareczyny-w-lodzi.html">zaręczyny w Łodzi</a>. Wesele w stolicy? Zobaczcie stronę <a href="/kamerzysta-warszawa.html">kamerzysta na wesele Warszawa</a>.</p>
''' + faq_html(fl)
    w('/kamerzysta-lodz.html', {'title': 'Kamerzysta na wesele Łódź — film ślubny 4K | GetMarried', 'h1': 'Kamerzysta na wesele Łódź',
                                'label': 'Film ślubny · Łódź', 'crumb': 'Kamerzysta Łódź',
                                'description': 'Kamerzysta na wesele w Łodzi i województwie łódzkim. Film ślubny, teledysk i reportaż ślubny w 4K — dwóch operatorów, dron, 4 pakiety.',
                                'image': '/portfolio/images/2019/szklarnia-grodzisk.jpg', 'service': 'Kamerzysta na wesele Łódź', 'area': 'Łódź', 'priority': '0.9',
                                'faq': faqmeta(fl)}, lodz)

    fg = [('Czy filmujecie wesela w Grodzisku Mazowieckim i okolicy?', 'Tak. Grodzisk Mazowiecki to — obok Warszawy i Łodzi — jedno z miejsc, gdzie filmujemy najczęściej. Pracujemy też w pobliskim Pruszkowie, Żyrardowie i Mszczonowie.'),
          FAQ_KOSCIOL, FAQ_OPERATORZY, FAQ_TELEDYSK, FAQ_CZAS]
    grodzisk = tldr([
        'Kamerzysta na wesele w Grodzisku Mazowieckim — film ślubny, teledysk i reportaż w 4K.',
        'Filmujemy w Grodzisku i okolicy: Pruszków, Żyrardów, Mszczonów i cała zachodnia część Mazowsza.',
        'Przykład: teledysk ślubny z sali Szklarnia w Grodzisku Mazowieckim.',
    ]) + '''<img src="/portfolio/images/2019/szklarnia-grodzisk.jpg" alt="Wesele w Szklarni w Grodzisku Mazowieckim — kadr z filmu ślubnego GetMarried" width="1600" height="900">
<h2>Kamerzysta na ślub i wesele w Grodzisku Mazowieckim</h2>
<p>Grodzisk Mazowiecki to — obok Warszawy i Łodzi — jedno z miejsc, gdzie filmujemy wesela najczęściej. Nagrywamy przygotowania, błogosławieństwo, ceremonię, plener i całą zabawę weselną. Pracujemy w 4K, na aparatach bezlusterkowych, z gimbalami i dronem.</p>
<h2>Teledysk ślubny ze Szklarni w Grodzisku</h2>
<p>Jedną z naszych realizacji z Grodziska jest teledysk ślubny z sali Szklarnia. Poniżej także filmy z sąsiednich miast.</p>
{{FILMS:/portfolio/iza-szymon-szklarnia-grodzisk.html,/portfolio/2019/slub-szklarnia-grodzisk.html,/portfolio/slub-pruszkow.html,/portfolio/wesele-pruszkow.html,/portfolio/slub-zyrardow.html,/portfolio/wesele-zyrardow.html}}
<h2>Wesela w okolicy — Pruszków i Żyrardów</h2>
<p>Filmujemy też w Pruszkowie i Żyrardowie. Jeśli Wasze wesele odbywa się w stolicy, zajrzyjcie na stronę <a href="/kamerzysta-warszawa.html">kamerzysta na wesele Warszawa</a>. Wszystkie pakiety opisujemy na stronie <a href="/oferta.html">oferty</a>.</p>
''' + faq_html(fg)
    w('/kamerzysta-grodzisk-mazowiecki.html', {'title': 'Kamerzysta na wesele Grodzisk Mazowiecki | GetMarried', 'h1': 'Kamerzysta na wesele Grodzisk Mazowiecki',
                                               'label': 'Film ślubny · Grodzisk Mazowiecki', 'crumb': 'Kamerzysta Grodzisk Mazowiecki',
                                               'description': 'Kamerzysta na wesele w Grodzisku Mazowieckim, Pruszkowie i Żyrardowie. Film ślubny i teledysk w 4K, dwóch operatorów, dron.',
                                               'image': '/portfolio/images/2019/szklarnia-grodzisk.jpg', 'service': 'Kamerzysta na wesele Grodzisk Mazowiecki',
                                               'area': 'Grodzisk Mazowiecki', 'priority': '0.8', 'faq': faqmeta(fg)}, grodzisk)


def about():
    fa = [FAQ_OPERATORZY, FAQ_KOSCIOL, FAQ_GODZINY]
    body = tldr(['GetMarried — studio filmowe: od ponad 10 lat filmujemy śluby i wesela.',
                 'Działamy głównie w Warszawie, Grodzisku Mazowieckim i Łodzi, a także w całej Polsce.',
                 'Kamil i ekipa: dwóch operatorów, 4K, dron, uprawnienia do filmowania w kościele.']) + '''
<img src="/blog/images/dwoch_kamerzystow.jpg" alt="Para młoda przed kościołem — kadr z filmu ślubnego" width="1600" height="900">
<p>GetMarried to studio filmowe filmujące śluby głównie w Warszawie, Grodzisku Mazowieckim i Łodzi. Zaczynaliśmy od fotografii — portretów, natury i zdjęć z codzienności — a od ponad dziesięciu lat filmujemy śluby i wesela. Historię naszych początków opisaliśmy we wpisie <a href="/blog/jak-zaczynalismy-wideofilmowanie.html">Jak zaczynaliśmy wideofilmowanie</a>.</p>
<h2>Jak pracujemy</h2>
<ul><li>Na wesele przyjeżdżamy we dwóch — każdy ważny moment filmujemy z dwóch stron.</li><li>Nagrywamy w 4K, na aparatach bezlusterkowych, z gimbalami, monopodami i statywami.</li><li>Nie używamy halogenów wysokiej mocy, więc nie przeszkadzamy gościom.</li><li>Mamy uprawnienia do filmowania w kościele i przed ślubem rozmawiamy z księdzem.</li><li>Ujęcia z drona dodają filmowi rozmachu.</li></ul>
<h2>Gdzie filmujemy</h2>
<p>Najczęściej w <a href="/kamerzysta-warszawa.html">Warszawie</a>, w <a href="/kamerzysta-grodzisk-mazowiecki.html">Grodzisku Mazowieckim</a> i na Mazowszu oraz w <a href="/kamerzysta-lodz.html">Łodzi</a>, ale chętnie przyjeżdżamy w każde miejsce w Polsce i Europie.</p>
<blockquote>„Rewelacyjna ekipa, wszyscy goście bardzo chłopaków polubili. Stworzyli nam piękny, wzruszający teledysk i fantastycznie zmontowali film, który bardzo przyjemnie się ogląda!”<br><span class="meta" style="font-style:normal">Ania i Rafał, Wyszków</span></blockquote>
'''
    w('/o-nas.html', {'title': 'O nas — studio filmowe GetMarried, Warszawa', 'h1': 'O nas', 'label': 'GetMarried',
                      'description': 'GetMarried — studio filmowe z Warszawy i okolic. Od ponad 10 lat filmujemy śluby i wesela w Warszawie, Łodzi i całej Polsce. Dwóch operatorów, 4K, dron.',
                      'image': '/blog/images/dwoch_kamerzystow.jpg', 'faq': faqmeta(fa)}, body + faq_html(fa) + '<p>Zobaczcie <a href="/portfolio.html">nasze filmy ślubne</a> i <a href="/oferta.html">pakiety filmowe</a>. Sami nie robimy zdjęć, ale współpracujemy z wieloma fotografami — <a href="/fotograf.html">polecani fotografowie na wesele</a>.</p>')


def fotobudka():
    body = '''
<p>Fotobudka to jedna z najpopularniejszych atrakcji weselnych. W przerwach muzycznych goście robią sobie zdjęcia, które świetnie wyglądają w ramce. Zdjęcia drukujemy w formie pasków lub w klasycznym formacie 10×15 cm. Do wyboru jest ponad 10 kolorów i wzorów tła oraz mnóstwo tematycznych gadżetów, które możemy dopasować do Waszego wesela.</p>
<div class="gallery"><img src="/images/fotobudka.jpg" alt="Fotobudka na wesele" loading="lazy"><img src="/images/fotobudka2.jpg" alt="Goście weselni w fotobudce" loading="lazy"></div>
<h2>Warianty</h2>
<div class="cols4" style="margin:24px 0 40px">
<article class="pkg"><h3>Mini</h3><ul><li>1 godzina</li><li>Zdjęcia bez limitu</li><li>Galeria online</li><li>Gadżety</li><li>Pendrive</li><li>Dojazd do 50 km</li></ul></article>
<article class="pkg featured"><h3>Classic</h3><ul><li>2 godziny</li><li>Zdjęcia bez limitu</li><li>Galeria online</li><li>Gadżety</li><li>Pendrive</li><li>Dojazd do 50 km</li></ul></article>
<article class="pkg"><h3>Max</h3><ul><li>3 godziny</li><li>Zdjęcia bez limitu</li><li>Galeria online</li><li>Gadżety</li><li>Pendrive</li><li>Dojazd do 70 km</li></ul></article>
</div>
<p>Dodatkowo: księga gości ze zdjęciami. Fotobudkę możecie zamówić razem z filmem ślubnym. Więcej porad we wpisie <a href="/blog/fotobudka-na-wesele.html">Fotobudka na wesele — porady</a>.</p>
'''
    w('/fotobudka.html', {'title': 'Fotobudka na wesele — Warszawa, Łódź | GetMarried', 'h1': 'Fotobudka na wesele', 'label': 'Atrakcje weselne',
                          'description': 'Fotobudka na wesele: zdjęcia bez limitu, wydruki, galeria online i gadżety. Trzy warianty: Mini, Classic, Max. Warszawa, Łódź i okolice.',
                          'image': '/images/fotobudka.jpg', 'service': 'Fotobudka na wesele'}, body)


FORM_EN = '''<form class="form" name="kontakt" method="POST" action="/api/kontakt">
<input type="hidden" name="lang" value="en">
<p class="hp" aria-hidden="true"><label>Do not fill in: <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
<label>Your names<input type="text" name="imiona" autocomplete="name" required maxlength="100"></label>
<label>Wedding date<input type="text" name="data" placeholder="e.g. 12.06.2027" required maxlength="60"></label>
<label>E-mail<input type="email" name="email" autocomplete="email" required maxlength="160"></label>
<label>Phone<input type="tel" name="telefon" autocomplete="tel" maxlength="30" required pattern="[0-9 +\\(\\)\\-]{9,30}" title="Please enter your phone number, e.g. +48 600 123 456"></label>
<label class="wide">Ceremony and reception venue<input type="text" name="miejsce" placeholder="church / registry office, venue, town" maxlength="200"></label>
<label class="wide">Package<select name="pakiet"><option value="">Not sure yet</option><option value="Kameralny">Intimate (approx. 20 min)</option><option value="Klasyczny">Classic (approx. 30 min)</option><option value="Filmowy">Feature (approx. 40 min)</option><option value="Kinowy">Cinema (approx. 50 min)</option></select></label>
<label class="wide">Message<textarea name="wiadomosc" rows="4" maxlength="3000"></textarea></label>
<div class="wide cf-turnstile" data-sitekey="{{TURNSTILE}}" data-language="en" data-appearance="interaction-only"></div>
<button class="btn" type="submit">Check availability</button>
<p class="wide form-msg" role="status" aria-live="polite"></p>
</form>'''

UPD_EN = '<p class="upd">Updated: <time datetime="{upd[0]}">{upd[1]}</time> · Text: <a href="/en/about.html">Kamil Dziarczykowski, GetMarried</a></p>'


def tldr_en(points, upd=('2026-11-29', 'November 2026')):
    return '<div class="tldr"><span class="label">In short</span><ul>' + ''.join(f'<li>{p}</li>' for p in points) + '</ul>' + UPD_EN.format(upd=upd) + '</div>\n'


def faq_html_en(items, h='Frequently asked questions'):
    return f'<h2>{h}</h2>\n' + ''.join(f'<h3>{q}</h3>\n<p>{a}</p>\n' for q, a in items)


EN_TIME = ('When will we receive our wedding film?', 'The waiting time is up to 120–160 working days. Films from the start of the season are usually delivered sooner; autumn weddings take a little longer.')
EN_CHURCH = ('Can you film a church ceremony?', 'Yes. We are allowed to film in Catholic churches and always talk to the priest before the ceremony. During Mass we work discreetly, without bright video lights.')
EN_HOURS = ('What time do you start filming on the wedding day?', 'Usually around 11:00 with hair and make-up, and we stay until after the oczepiny — the traditional Polish games late in the evening. We agree the exact plan with you before the wedding.')
EN_OPERATORS = ('How many videographers come to the wedding?', 'Two in the Classic, Feature and Cinema packages — one with the bride, one with the groom. One in the Intimate package.')
EN_DRONE = ('Do you film weddings with a drone?', 'Yes. Drone shots are included in the Feature and Cinema packages and can be added to Intimate and Classic. We arrange flight details (location, airspace) individually.')
EN_HIGHLIGHT = ('Is a highlight film included in every package?', 'Yes. A highlight film of a few minutes — the musical essence of your day — is included in all four packages, together with the full film on a USB drive.')
EN_LANG = ('Do you work with international and bilingual couples?', 'Yes. We regularly film weddings of international and mixed couples and are happy to communicate in English before and on the wedding day.')

EN_NAMES = [('Intimate', ['approx. 20-minute film', '1 videographer', 'Outdoor session', 'Highlight film', 'Film on USB'], 'For smaller, intimate celebrations. No guest interviews.'),
            ('Classic', ['approx. 30-minute film', '2 videographers', 'Outdoor session', 'Guest interviews', 'Highlight film', 'Film on USB'], 'A full report of the whole day, shot on two cameras.'),
            ('Feature', ['approx. 40-minute film', '2 videographers', 'Drone', 'Outdoor session', 'Guest interviews', 'Highlight film', 'Film on USB'], 'Our most popular choice — a longer film and aerial shots.'),
            ('Cinema', ['approx. 50-minute film', '2 videographers', 'Drone', 'Outdoor session', 'Guest interviews', 'Highlight film', 'Film on USB'], 'The fullest story of your day, edited without rushing.')]


def faqmeta_en(items):
    return [list(x) for x in items]


def english():
    home = '''
<section class="hero center"><div class="wrap">
<span class="label">Wedding films · Warsaw · Łódź · Poland</span>
<h1>Your day, <em>told</em><br>like a film</h1>
<p class="lead">Wedding videographer in Warsaw, Łódź and across Poland. Wedding films in 4K, two videographers and a drone — from getting ready to the last dance.</p>
<div class="actions"><a class="btn" href="/en/portfolio.html">See our films</a></div>
</div></section>
<img class="full" src="/images/hero-pastelove-1600.jpg" srcset="/images/hero-pastelove-900.jpg 900w, /images/hero-pastelove-1600.jpg 1600w, /images/hero-pastelove-2400.jpg 2400w" sizes="100vw" width="2400" height="1350" alt="Bride and groom kissing by a gazebo under a shower of sparks — still from a GetMarried wedding film" fetchpriority="high">
<section class="sec"><div class="wrap">
<div class="center"><span class="label">What we do</span><h2>Wedding films <em>with emotion</em></h2></div>
<div class="cols3">
<div><span class="num">01</span><h3>Highlight film</h3><p>A few minutes of your day set to music — the film you will share with family and friends. Included in every package.</p></div>
<div><span class="num">02</span><h3>Full wedding film</h3><p>From getting ready and the ceremony to the first dance and the party — approx. 20 to 50 minutes, depending on the package.</p></div>
<div><span class="num">03</span><h3>Drone and 4K</h3><p>Aerial shots of the church and venue, mirrorless cameras and gimbals — cinematic, without blinding lights.</p></div>
</div>
<p class="center" style="margin-top:40px"><a class="btn" href="/en/pricing.html">See the packages</a></p>
</div></section>
<section class="sec"><div class="wrap"><div class="center"><span class="label">Portfolio</span><h2>Latest <em>films</em></h2></div>{{FILMS:@0-5}}
<p class="center" style="margin-top:40px"><a class="link" href="/en/portfolio.html">All films</a></p></div></section>
<section class="sec"><div class="wrap narrow center">
<span class="label">Where we work</span><h2>Warsaw, Grodzisk Mazowiecki <em>and Łódź</em></h2>
<p>Most of our weddings take place in <a href="/en/wedding-videographer-warsaw.html">Warsaw</a>, <a href="/en/wedding-videographer-grodzisk-mazowiecki.html">Grodzisk Mazowiecki</a> and <a href="/en/wedding-videographer-lodz.html">Łódź</a>, and we happily travel across Poland. Planning a wedding in Poland from abroad? We work with many international and bilingual couples — <a href="/en/about.html">read more about us</a>.</p>
<p>Rated 5.0 by couples on <a href="https://www.google.com/maps?cid=10672871878624821862" target="_blank" rel="noopener">Google</a>.</p>
</div></section>
<section class="sec"><div class="wrap narrow center">
<span class="label">Contact</span><h2>Tell us <em>about your day</em></h2>
<p>Send us your date and venue — we will check availability and prepare an offer.</p>
<p><a class="btn" href="/en/contact.html">Check availability</a></p>
</div></section>
'''
    w('/en/home.html', {'raw': True, 'title': 'Wedding videographer Warsaw & Poland | GetMarried',
                        'description': 'Wedding videographer in Warsaw, Łódź and across Poland. Wedding films and highlight films in 4K, two videographers, drone. Check your date.',
                        'image': '/images/hero-pastelove.jpg', 'preload': '/images/hero-pastelove-1600.jpg'}, home)

    fo = [('How long is a wedding film?', 'Depending on the package: approx. 20 minutes (Intimate), 30 minutes (Classic), 40 minutes (Feature) or 50 minutes (Cinema). Every package also includes a highlight film of a few minutes.'),
          EN_HIGHLIGHT, EN_DRONE, EN_OPERATORS, EN_TIME]
    w('/en/pricing.html', {'title': 'Wedding film packages | GetMarried', 'h1': 'Wedding film packages', 'label': 'Offer', 'crumb': 'Offer',
                           'description': 'Four wedding film packages: Intimate, Classic, Feature and Cinema — approx. 20 to 50 minutes, 4K, two videographers, drone. Ask for a quote.',
                           'cls': 'wide', 'service': 'Wedding videography', 'area': 'Warsaw, Łódź, Poland', 'faq': faqmeta_en(fo)},
      '<div class="narrow" style="margin:0 auto">' + tldr_en([
          'Four wedding film packages: Intimate (approx. 20 min), Classic (approx. 30 min), Feature (approx. 40 min, drone) and Cinema (approx. 50 min, drone).',
          'Every package includes a highlight film, an outdoor session and the film on a USB drive; guest interviews from the Classic package up.',
          'We film mainly in Warsaw, Grodzisk Mazowiecki and Łódź — and across Poland. Prices are quoted individually.'], ('2026-12-22', 'December 2026')) + '</div>'
      + pkg_cards('/en/contact.html', 'Ask for a quote', 'en', EN_NAMES)
      + '<div style="margin-top:88px">' + pkg_table(CMP_EN, EN_NAMES) + '</div>'
      + '<div class="narrow prose" style="margin:64px auto 0">' + faq_html_en(fo) + '</div>')

    contact = f'''
<section class="page-head"><div class="wrap">
<nav class="crumbs" aria-label="Breadcrumbs"><ol><li><a href="/en/home.html">Home</a></li><li aria-current="page">Contact</li></ol></nav>
</div></section>
<section class="sec" style="padding-top:0" id="form"><div class="wrap contact">
<div><span class="label">Contact</span><h1 style="font-size:clamp(36px,4.4vw,56px)">Tell us<br><em>about your day</em></h1>
<p>Send us your wedding date and venue — we will check availability and prepare an offer. We usually reply within a few hours; if you do not hear from us within 12 hours, message us on Facebook or Instagram.</p>
<p class="big"><a href="tel:+48794789949">+48 794 789 949</a><br><a href="mailto:getmarriedpl@gmail.com">getmarriedpl@gmail.com</a></p>
<p>Kamil<br>Warsaw · Grodzisk Mazowiecki · Łódź</p>
<p>We are happy to meet in Warsaw or online. Couples living abroad can sign the contract remotely.</p></div>
{FORM_EN}
</div></section>
'''
    w('/en/contact.html', {'raw': True, 'title': 'Contact — check your wedding date | GetMarried',
                           'description': 'Contact GetMarried wedding films: +48 794 789 949, getmarriedpl@gmail.com. Check if your wedding date in Warsaw, Łódź or Poland is available.'}, contact)

    w('/en/blog.html', {'title': 'Wedding blog | GetMarried', 'h1': 'Wedding blog', 'label': 'Blog', 'cls': 'wide',
                        'description': 'GetMarried wedding blog in English: frequently asked questions and how our wedding films are made.'}, '{{POSTS}}')
    w('/en/portfolio.html', {'title': 'Portfolio — wedding films | GetMarried', 'h1': 'Portfolio', 'label': 'Wedding films', 'cls': 'wide',
                             'description': 'Wedding films by GetMarried — weddings in Warsaw, Łódź and around Poland.'}, '{{FILMS}}')

    # --- city pages ---
    fw = [('Do you film weddings outside Warsaw?', 'Yes. Apart from Warsaw we often film in Grodzisk Mazowiecki, Pruszków, Żyrardów, Łomianki, Legionowo and Mszczonów — and across Poland.'),
          EN_LANG, EN_CHURCH, EN_OPERATORS, EN_TIME]
    warsaw = tldr_en([
        'Wedding videographer in Warsaw: wedding film, highlight film and full-day coverage in 4K.',
        'Two videographers (Classic, Feature and Cinema packages), drone, outdoor session and guest interviews.',
        'We film across Warsaw and in Grodzisk Mazowiecki, Pruszków, Żyrardów and Legionowo.',
        'Choose from <a href="/en/pricing.html">4 packages</a> — from an approx. 20-minute to an approx. 50-minute film.',
    ]) + '''<img src="/portfolio/images/2019/patrycja-michal.jpg" alt="Bride and groom in Warsaw — still from a GetMarried wedding film" width="1600" height="900">
<h2>Wedding videographer in Warsaw</h2>
<p>Warsaw is where we film most of our weddings. We work in every district of the capital — from the ceremony in a church or registry office, through the outdoor session, to the reception and the oczepiny games. We film in 4K on mirrorless cameras, with gimbals and a drone, and without bright lights that dazzle the guests.</p>
<h2>How we film a Warsaw wedding</h2>
<p>We come as a team of two. One videographer stays with the bride, the other with the groom, so both sides of getting ready are filmed at the same time. In central Warsaw this matters even more: while one of us parks, the other sets up and talks to the priest before Mass.</p>
<h2>Highlight film from your Warsaw wedding</h2>
<p>Every package includes a highlight film — a few minutes of your day set to music, the film couples share most often with family and friends abroad.</p>
<h2>Our wedding films from Warsaw and around</h2>
{{FILMS:/portfolio/2019/film-patrycja-michal.html,/portfolio/film-warszawianka.html,/portfolio/slub-wesele-warszawa.html,/portfolio/wesele-hotel-boss.html,/portfolio/warszawa-marina-diana.html,/portfolio/wesele-zlotopolska-dolina.html}}
<h2>Weddings near Warsaw — Grodzisk Mazowiecki, Pruszków, Żyrardów</h2>
<p>We often film west of Warsaw — see <a href="/en/wedding-videographer-grodzisk-mazowiecki.html">wedding videographer in Grodzisk Mazowiecki</a>.</p>
''' + faq_html_en(fw)
    w('/en/wedding-videographer-warsaw.html', {'title': 'Wedding videographer Warsaw — 4K wedding films | GetMarried', 'h1': 'Wedding videographer Warsaw',
                                               'label': 'Wedding films · Warsaw', 'crumb': 'Wedding videographer Warsaw',
                                               'description': 'Wedding videographer in Warsaw: wedding films and highlight films in 4K, two videographers, drone. We also film in Grodzisk Mazowiecki and Pruszków.',
                                               'image': '/portfolio/images/2019/patrycja-michal.jpg', 'service': 'Wedding videographer Warsaw', 'area': 'Warsaw', 'priority': '0.7',
                                               'faq': faqmeta_en(fw)}, warsaw)

    fg = [('Do you film weddings in Grodzisk Mazowiecki and nearby?', 'Yes. Next to Warsaw and Łódź, Grodzisk Mazowiecki is one of the places where we film most often. We also work in nearby Pruszków, Żyrardów and Mszczonów.'),
          EN_CHURCH, EN_OPERATORS, EN_HIGHLIGHT, EN_TIME]
    grodzisk = tldr_en([
        'Wedding videographer in Grodzisk Mazowiecki — wedding film, highlight film and full-day coverage in 4K.',
        'We film in Grodzisk and nearby: Pruszków, Żyrardów, Mszczonów and the whole western part of Mazovia.',
        'Example: highlight films from the Szklarnia venue in Grodzisk Mazowiecki.',
    ]) + '''<img src="/portfolio/images/2019/szklarnia-grodzisk.jpg" alt="Wedding at Szklarnia in Grodzisk Mazowiecki — still from a GetMarried wedding film" width="1600" height="900">
<h2>Wedding videographer in Grodzisk Mazowiecki</h2>
<p>Grodzisk Mazowiecki, just west of Warsaw, is — next to Warsaw and Łódź — one of the places where we film most often. We film getting ready, the parents' blessing, the ceremony, the outdoor session and the whole reception, in 4K, with two videographers and a drone.</p>
<h2>Highlight films from Szklarnia in Grodzisk</h2>
{{FILMS:/portfolio/iza-szymon-szklarnia-grodzisk.html,/portfolio/2019/slub-szklarnia-grodzisk.html,/portfolio/slub-pruszkow.html,/portfolio/wesele-pruszkow.html,/portfolio/slub-zyrardow.html,/portfolio/wesele-zyrardow.html}}
<h2>Weddings nearby — Pruszków and Żyrardów</h2>
<p>We also film in Pruszków and Żyrardów. Getting married in the capital? See <a href="/en/wedding-videographer-warsaw.html">wedding videographer Warsaw</a>. All packages are on the <a href="/en/pricing.html">offer page</a>.</p>
''' + faq_html_en(fg)
    w('/en/wedding-videographer-grodzisk-mazowiecki.html', {'title': 'Wedding videographer Grodzisk Mazowiecki | GetMarried', 'h1': 'Wedding videographer Grodzisk Mazowiecki',
                                                            'label': 'Wedding films · Grodzisk Mazowiecki', 'crumb': 'Wedding videographer Grodzisk Mazowiecki',
                                                            'description': 'Wedding videographer in Grodzisk Mazowiecki, Pruszków and Żyrardów near Warsaw. Wedding films and highlight films in 4K, two videographers, drone.',
                                                            'image': '/portfolio/images/2019/szklarnia-grodzisk.jpg', 'service': 'Wedding videographer Grodzisk Mazowiecki',
                                                            'area': 'Grodzisk Mazowiecki', 'priority': '0.6', 'faq': faqmeta_en(fg)}, grodzisk)

    fl = [('Do you film weddings in Łódź?', 'Yes. Next to Warsaw and Grodzisk Mazowiecki, Łódź is where we film most often. We also work across the Łódź region, including Skierniewice and Łowicz.'),
          EN_OPERATORS, EN_DRONE, EN_HIGHLIGHT, EN_TIME]
    lodz = tldr_en([
        'Wedding videographer in Łódź and the Łódź region — wedding film, highlight film and full-day coverage in 4K.',
        'We work as a team of two, with a drone, and arrive well before getting ready starts.',
        'Films from the region include Skierniewice. Packages are on the <a href="/en/pricing.html">offer page</a>.',
    ]) + '''<img src="/portfolio/images/2019/szklarnia-grodzisk.jpg" alt="Bride and groom at their wedding — still from a GetMarried wedding film" width="1600" height="900">
<h2>Wedding videographer in Łódź</h2>
<p>We film ceremonies and receptions in Łódź and across the Łódź region, including Skierniewice and Łowicz. Łódź is one of the places where we film most often — we arrive without rushing, well before getting ready begins.</p>
<h2>What you get</h2>
<p>Depending on the package: a film of the whole day (approx. 20 to 50 minutes), a highlight film, an outdoor session, guest interviews and drone shots — filmed by two videographers in 4K on mirrorless cameras.</p>
<h2>Our wedding films from the Łódź region</h2>
{{FILMS:/portfolio/slub-skierniewice.html}}
<p>Getting married in the capital? See <a href="/en/wedding-videographer-warsaw.html">wedding videographer Warsaw</a>.</p>
''' + faq_html_en(fl)
    w('/en/wedding-videographer-lodz.html', {'title': 'Wedding videographer Łódź — 4K wedding films | GetMarried', 'h1': 'Wedding videographer Łódź',
                                             'label': 'Wedding films · Łódź', 'crumb': 'Wedding videographer Łódź',
                                             'description': 'Wedding videographer in Łódź and the Łódź region. Wedding films, highlight films and full-day coverage in 4K — two videographers, drone, 4 packages.',
                                             'image': '/portfolio/images/2019/szklarnia-grodzisk.jpg', 'service': 'Wedding videographer Łódź', 'area': 'Łódź', 'priority': '0.6',
                                             'faq': faqmeta_en(fl)}, lodz)

    fa = [EN_OPERATORS, EN_CHURCH, EN_LANG]
    about = tldr_en(['GetMarried is a wedding film studio — we have been filming weddings for over ten years.',
                     'We work mainly in Warsaw, Grodzisk Mazowiecki and Łódź, and across Poland.',
                     'Kamil and the team: two videographers, 4K, drone, permission to film in churches.']) + '''
<h2>Who we are</h2>
<p>GetMarried is a wedding film studio filming mainly in Warsaw, Grodzisk Mazowiecki and Łódź. We started with photography — portraits, nature and everyday life — and for over ten years we have been filming weddings. The studio is run by Kamil Dziarczykowski.</p>
<h2>How we work</h2>
<p>We usually come as a team of two, so getting ready can be filmed with the bride and the groom at the same time. We film in 4K on mirrorless cameras with gimbals and a drone, without bright lights that dazzle the guests. We stay discreet in church and during the party — many couples tell us they did not notice us at all.</p>
<h2>International couples</h2>
<p>We regularly film weddings of international and bilingual couples. We are happy to talk in English before the wedding, meet online and sign the contract remotely.</p>
''' + faq_html_en(fa) + '<p>See <a href="/en/portfolio.html">our wedding films</a> and the <a href="/en/pricing.html">packages</a>.</p>'
    w('/en/about.html', {'title': 'About us — wedding film studio | GetMarried', 'h1': 'About GetMarried', 'label': 'About us', 'crumb': 'About us',
                         'description': 'GetMarried is a wedding film studio from near Warsaw: over ten years of filming weddings in Warsaw, Grodzisk Mazowiecki, Łódź and across Poland.',
                         'image': '/blog/images/dwoch_kamerzystow.jpg', 'faq': faqmeta_en(fa)}, about)


if __name__ == '__main__':
    home(); oferta(); portfolio()
    oferta('/oferta_2027.html', 'Oferta 2027', ['4500', '5500', '6000', '6700'])
    oferta('/oferta_2028.html', 'Oferta 2028', ['4500', '5500', '6000', '6700'])
    oferta('/oferta_film.html', 'Oferta', ['4200', '4900', '5500', '6000'])
    blog(); contact(); local(); about(); english()
    import en_portfolio  # EN portfolio + odpowiedniki filmów (nadpisuje /en/portfolio.html)
    print('ok')

