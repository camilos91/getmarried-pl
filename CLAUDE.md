# CLAUDE.md — kontekst projektu dla Claude (przekazanie wątku)

Ten plik pozwala kontynuować pracę nad www.getmarried.pl z dowolnego konta Claude. Claude Code wczytuje go automatycznie; w zwykłym czacie Claude podaj link do repo i poproś o przeczytanie tego pliku i README.md.

## Czym jest projekt
Strona GetMarried — studio filmów ślubnych (kamerzysta na wesele). Rynki: **Warszawa** (główny), potem **Grodzisk Mazowiecki** i **Łódź**. Kontakt: Kamil. Modernizacja starej strony (XI–XII 2026) z zachowaniem wszystkich starych adresów `.html` i optymalizacją pod SEO / GEO (wyszukiwarki AI) / AEO (odpowiedzi, FAQ).

## Konta i usługi (bez sekretów — sekrety tylko w panelach)
- **GitHub:** repo `camilos91/getmarried-pl`. Gałęzie: `main` (produkcja), `podglad` (podgląd: https://podglad.getmarried-pl.pages.dev). Po każdej zmianie push na obie.
- **Cloudflare** (konto Google camilos91): Pages, projekt `getmarried-pl`, katalog wynikowy `public/`, build command pusty (budujemy lokalnie i commitujemy `public/`). DNS strefy getmarried.pl w Cloudflare. Email Routing włączony (wysyłka formularza). Zmienne/sekrety formularza: README.md → „Formularz”.
- **Google Search Console:** konto Google camilos91, usługa `https://www.getmarried.pl/`. Ręczne zgłaszanie do indeksowania — limit ok. 10 adresów dziennie.
- **IndexNow (Bing / ChatGPT Search):** `./indexnow.sh URL…` lub `./indexnow.sh --all` (klucz jest publiczny w pliku `static/<klucz>.txt`).
- **Profil Firmy w Google:** konto camilos91; zmiany tylko za zgodą właściciela.

## Jak pracować
1. `python3 tools/generator/pages.py` — generuje strony „ręczne” do `content/` (strona główna, oferta, portfolio, kontakt, strony miast, o nas, cała wersja EN, prywatne oferty z cenami). **Edytuj generator, nie wygenerowane pliki** — inaczej zmiana zniknie przy następnym uruchomieniu.
   - `tools/generator/en_films.py` — angielskie tłumaczenia opisów 50 filmów; `en_portfolio.py` tworzy z nich `/en/portfolio/*.html` (uruchamiany automatycznie przez pages.py).
   - Wpisy bloga (`content/blog/*.html`) i strony filmów PL (`content/portfolio/**`) edytuje się bezpośrednio w `content/`.
2. `python3 build/build.py` — składa `public/`, sitemap, przekierowania.
3. Sprawdź: brak martwych linków wewnętrznych, stare adresy dają 200/301 (`RAPORT-ADRESOW.md`).
4. Commit, `git push origin main` i `git push origin main:podglad`. Cloudflare wdraża w ~1 min.
5. Nowe/zmienione adresy: `./indexnow.sh …` + zgłoszenie w GSC.
6. Folder na komputerze Kamila (Windows, `Documents\getmarried-pl`): po każdej publikacji Claude sam zapisuje tam zmienione pliki, gdy folder jest podłączony do rozmowy (właściciel nie chce robić tego ręcznie). Przed nadpisaniem sprawdzić, czy nie ma tam lokalnych zmian. Źródłem prawdy jest GitHub: pracować na świeżym klonie, nie na tym folderze.
Kopia robocza jest też na Macu: `~/Documents/Claude-rzeczy/getmarried-pl` (po zmianach `git pull`).

## Zasady (ustalone z właścicielem — przestrzegać)
- Stare adresy `.html` nigdy nie mogą dawać 404 (200 albo 301 na odpowiednik). Adresy zostają z końcówką `.html`.
- **Brak cen** na publicznej stronie. Ceny są tylko na prywatnych stronach `/oferta_2027.html`, `/oferta_2028.html`, `/oferta_film.html` (link wysyłany parom po kontakcie): noindex/nofollow (meta + `X-Robots-Tag` w `functions/_middleware.js`), blokada botów AI (404), poza sitemapą, `llms.txt` i jakimkolwiek linkowaniem. Nigdy nie dodawać do nich linków ani nie zgłaszać ich do indeksowania. Ceny zmienia się w `tools/generator/pages.py` (blok `__main__`).
- Bez Google Analytics i bez banera cookies — tylko Search Console.
- Nie pokazywać adresu firmy ani Milanówka w stopce; nie pozycjonować Gdańska.
- Nie wspominać o fotobudce/wideobudce (usługi wycofane). GetMarried nie robi zdjęć — `/fotograf.html` to „polecani fotografowie” (współpraca), linki do fotografów dojdą później.
- W podpisach portfolio bez lat. Film „Maja & Łukasz” i starsze — w zwijanej sekcji „Wcześniejsze produkcje”, nie usuwać.
- Strona główna: 6 najnowszych filmów; okładka bloga: wpis „Dlaczego film ślubny nagrywa dwóch kamerzystów”.
- Typografia: Cormorant Garamond (nagłówki) + Montserrat (tekst), białe tło.
- Formularz: telefon i e-mail obowiązkowe; pakiety z minutami (Kameralny ~20, Klasyczny ~30, Filmowy ~40, Kinowy ~50 min).
- Sekretów (tokeny, klucze) nie zapisywać w repo ani w odpowiedziach.
- Przed nieodwracalnymi działaniami (usuwanie, zmiany DNS/poczty, zmiany w wizytówce) — zapytać właściciela.

## Stan na 22.12.2026 — co zrobione
- Nowa strona na Cloudflare Pages, 183 strony, wszystkie stare adresy sprawdzone (200/301), 0 martwych linków.
- Schema.org: LocalBusiness, Service, FAQPage, BlogPosting, VideoObject (uploadDate z godziną i strefą — `build/video_dates.json`), BreadcrumbList; hreflang PL↔EN; `llms.txt`; boty AI dopuszczone w `robots.txt`.
- Obrazy WebP; blog (49 wpisów) po korekcie SEO i linkowania; strony miast z TL;DR i FAQ.
- Wersja EN: strony usługowe + pełne portfolio (50 filmów, pary hreflang przez pole `"pl"` w metadanych stron EN).
- Formularz wysyła maile przez Cloudflare Email Service (Turnstile + honeypot), komunikaty PL/EN.
- Tabela porównania pakietów na `/oferta.html` i `/en/pricing.html` (bez cen; `pkg_table` w `pages.py`, wartości z list `PKGS` / `EN_NAMES`).
- `/portfolio-vlog.html` → 301 na `/portfolio.html`.
- Sitemap: `lastmod` to data ostatniej zmiany treści strony (`build/lastmod.json`, tworzony przez build — commitować razem z `public/`).
- GSC: zgłoszone filmy z portfolio; błąd „Pliki wideo – uporządkowane dane” poprawiony (warto kliknąć „Sprawdź poprawkę” w raporcie, jeśli jeszcze nie).

## Otwarte decyzje / pomysły (z raportu „co dalej”)
- Linki do polecanych fotografów na `/fotograf.html`.
- Bogatsze opisy starszych filmów w portfolio.
- Poradnik krok po kroku (np. jak wybrać kamerzystę na wesele).
