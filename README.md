# getmarried.pl

Strona GetMarried — film ślubny, kamerzysta na wesele (Warszawa, Grodzisk Mazowiecki, Łódź). Statyczny HTML + CSS na **Cloudflare Pages** z dwiema Pages Functions (middleware i formularz).

## Struktura

- `content/` — treść każdej podstrony (fragment HTML; pierwsza linia to metadane JSON: tytuł, opis, typ, data…). Ścieżka pliku = adres URL.
- `static/` — CSS, JS, obrazy, `robots.txt`, `_headers`, `_redirects` (przekierowania 301 starych adresów).
- `build/build.py` — generator: składa `content/` + nagłówek/stopkę/schema.org w gotowe strony, tworzy `sitemap.xml`, `_routes.json` i `lib/redirects.js`.
- `build/lastmod.json` — skrót treści i data ostatniej zmiany każdej strony (źródło `lastmod` w sitemapie). Aktualizuje go build; commituj go razem z `public/`.
- `tools/generator/` — generator stron „ręcznych” (pages.py) i wersji EN portfolio; uruchom `python3 tools/generator/pages.py` przed buildem.
- `CLAUDE.md` — pełny kontekst projektu dla Claude (konta, zasady, stan, otwarte sprawy).
- `public/` — wynik publikowany przez Cloudflare Pages (katalog wynikowy, build command pusty).
- `functions/_middleware.js` — domena kanoniczna, przekierowania, adresy `.html`.
- `functions/api/kontakt.js` — formularz kontaktowy.
- `lib/redirects.js` — mapa przekierowań dla middleware (generowana z `static/_redirects`).

## Zmiana treści

1. Edytuj plik w `content/` (np. `content/blog/nowy-wpis.html`).
2. `python3 build/build.py`
3. Commit + push na `main` → Cloudflare Pages wdraża automatycznie (https://getmarried-pl.pages.dev → www.getmarried.pl).

Nowy wpis na blogu: skopiuj istniejący plik z `content/blog/`, zmień metadane (`h1`, `title`, `description`, `date`, `date_label`, `image`, `cats`) i treść. Lista bloga, kategorie, „najnowszy wpis” na stronie głównej i `sitemap.xml` aktualizują się same.

## Middleware (`functions/_middleware.js`)

- `getmarried.pl` i `getmarried-pl.pages.dev` → 301 na `https://www.getmarried.pl` + ta sama ścieżka i query.
- Podglądy (`*.getmarried-pl.pages.dev`, np. gałęzie) → bez przekierowania, z `X-Robots-Tag: noindex`.
- Przekierowania 301 starych adresów: Pages nie stosuje `_redirects` do żądań obsługiwanych przez Functions, więc middleware używa `lib/redirects.js` (ta sama lista co `static/_redirects`). Nowe przekierowanie: dopisz do `static/_redirects` i uruchom build.
- Adresy `.html` zostają adresami `.html`: Pages domyślnie przekierowuje `/oferta.html` → `/oferta` (308); middleware serwuje treść pod `/oferta.html` (200), a `/oferta` przekierowuje 301 na `/oferta.html`.
- Obrazy, CSS, JS, `robots.txt` i `sitemap.xml` są wyłączone z Functions (`_routes.json`) — serwuje je Pages bezpośrednio z nagłówkami z `_headers`.

## Formularz (`functions/api/kontakt.js`)

Formularz wysyła POST na `/api/kontakt` (z JS — fetch bez przeładowania i komunikat pod formularzem; bez JS — zwykły POST i przekierowanie na `/dziekujemy.html`). Antyspam: Cloudflare Turnstile + ukryte pole `bot-field`. Pola są walidowane na serwerze. E-mail wysyła **Cloudflare Email Service** przez REST API (Pages Functions nie obsługują bindingu `send_email`). Wysyłka na zweryfikowane adresy docelowe jest darmowa na każdym planie.

Wymagania po stronie Cloudflare (strefa `getmarried.pl` w Cloudflare, DNS już nie w cal.pl; poczty w domenie nie używamy):

1. Email → Email Routing dla `getmarried.pl` włączony (Cloudflare dodaje swoje rekordy MX/SPF).
2. Email Routing → Destination addresses: `getmarriedpl@gmail.com` zweryfikowany (link z maila).
3. Token API (My Profile → API Tokens) z uprawnieniem do wysyłki e-maili (Email Sending) dla tego konta.

Zmienne (Pages → getmarried-pl → Settings → Variables and Secrets, dla Production i Preview):

| Nazwa | Typ | Wartość |
|---|---|---|
| `TURNSTILE_SECRET` | Secret | klucz tajny widżetu Turnstile „getmarried.pl formularz” |
| `CF_EMAIL_TOKEN` | Secret | token API Cloudflare (Email Sending) |
| `CF_ACCOUNT_ID` | Variable | ID konta Cloudflare |
| `CONTACT_TO` | Variable | `getmarriedpl@gmail.com` (kilka adresów: po przecinku, każdy zweryfikowany) |
| `CONTACT_FROM` | Variable | `formularz@getmarried.pl` |

Zapasowo działa Resend: zamiast `CF_EMAIL_TOKEN`/`CF_ACCOUNT_ID` ustaw `RESEND_API_KEY` (domena zweryfikowana w Resend).

Klucz publiczny Turnstile jest w `build/build.py` (`TURNSTILE_SITEKEY`). Widżet „getmarried.pl formularz” (tryb Managed) obejmuje `www.getmarried.pl`, `getmarried-pl.pages.dev` i `podglad.getmarried-pl.pages.dev`.

## Zasady

- Wszystkie dotychczasowe adresy `.html` działają (200) albo przekierowują 301 na odpowiednik (`RAPORT-ADRESOW.md`).
- Na stronie nie podajemy cen. Bez Google Analytics — tylko Google Search Console (meta tag w każdej stronie).
- Pozycjonowanie: głównie Warszawa, także Grodzisk Mazowiecki i Łódź.

## Zdjęcia WebP

`python3 tools/webp.py` tworzy plik `.webp` obok każdego JPG/PNG w `static/` (q88; tylko gdy wychodzi mniejszy). Build (`webpify`) podmienia adresy w `<img>`, `srcset` i preload na `.webp`. og:image, JSON-LD i oryginalne JPG zostają, więc stare adresy zdjęć działają. Po dodaniu nowych zdjęć uruchom skrypt przed buildem.
