# getmarried.pl

Strona GetMarried — film ślubny, kamerzysta na wesele (Warszawa, Łódź). Statyczny HTML + CSS, hosting Cloudflare (Workers, statyczne pliki).

## Struktura

- `content/` — treść każdej podstrony (fragment HTML; pierwsza linia to metadane JSON: tytuł, opis, typ, data…). Ścieżka pliku = adres URL.
- `static/` — CSS, JS, obrazy, `robots.txt`, `_redirects` (przekierowania 301 starych adresów).
- `build/build.py` — generator: składa `content/` + nagłówek/stopkę/schema.org w gotowe strony.
- `public/` — wynik publikowany przez Cloudflare (`wrangler.jsonc`, `html_handling: none` — adresy .html bez przekierowań).

## Zmiana treści

1. Edytuj plik w `content/` (np. `content/blog/nowy-wpis.html`).
2. `python3 build/build.py`
3. Commit + push → Cloudflare wdraża automatycznie.

Nowy wpis na blogu: skopiuj istniejący plik z `content/blog/`, zmień metadane (`h1`, `title`, `description`, `date`, `date_label`, `image`, `cats`) i treść. Lista bloga, kategorie, „najnowszy wpis” na stronie głównej i `sitemap.xml` aktualizują się same.

## Zasady

- Wszystkie dotychczasowe adresy `.html` zostają bez zmian (pozycje w Google).
- Na stronie nie podajemy cen.
- Pozycjonowanie: Warszawa i Łódź.
- Formularz kontaktowy: do podpięcia (Netlify Forms nie działa na Cloudflare).
