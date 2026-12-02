// GetMarried — middleware Cloudflare Pages (działa dla wszystkich adresów oprócz plików wykluczonych w _routes.json).
//
// 1. Domena kanoniczna: getmarried.pl i getmarried-pl.pages.dev -> 301 na https://www.getmarried.pl (ta sama ścieżka + query).
// 2. Podglądy (*.getmarried-pl.pages.dev) -> bez przekierowania, z nagłówkiem X-Robots-Tag: noindex.
// 3. Przekierowania 301 starych adresów (lib/redirects.js, generowane z static/_redirects — Pages nie stosuje
//    pliku _redirects do żądań obsługiwanych przez Functions).
// 4. Adresy .html zostają adresami .html: Pages domyślnie robi 308 /oferta.html -> /oferta; tutaj serwujemy
//    treść bez przekierowania (200), a adresy bez .html przekierowujemy 301 na wersję z .html.
import { REDIRECTS } from '../lib/redirects.js';

const CANONICAL_HOST = 'www.getmarried.pl';
const REDIRECT_HOSTS = new Set(['getmarried.pl', 'getmarried-pl.pages.dev']);
const PREVIEW_SUFFIX = '.getmarried-pl.pages.dev';
// Prywatne oferty z cenami (linki wysyłane parom): poza indeksem wyszukiwarek, niedostępne dla botów AI.
const PRIVATE_PAGES = new Set(['/oferta_2027.html', '/oferta_2028.html', '/oferta_film.html']);
const AI_BOTS = /GPTBot|OAI-SearchBot|ChatGPT-User|ClaudeBot|Claude-User|Claude-SearchBot|anthropic-ai|PerplexityBot|Perplexity-User|CCBot|Google-Extended|Applebot-Extended|Bytespider|Amazonbot|meta-externalagent|cohere-ai|YouBot|Diffbot|DuckAssistBot|MistralAI-User/i;
const SECURITY_HEADERS = {
  'X-Content-Type-Options': 'nosniff',
  'Referrer-Policy': 'strict-origin-when-cross-origin',
};

function redirect(url, path, status = 301) {
  return new Response(null, { status, headers: { Location: new URL(path + url.search, url).toString() } });
}

async function asset(context, url, path) {
  return context.env.ASSETS.fetch(new Request(new URL(path, url).toString(), context.request));
}

async function notFound(context, url) {
  const page = await asset(context, url, '/404');
  return new Response(page.body, { status: 404, headers: page.headers });
}

async function route(context, url) {
  const path = url.pathname;
  if (path.startsWith('/api/')) return context.next();

  const target = REDIRECTS[path] || REDIRECTS[decodeURI(path)];
  if (target) return redirect(url, target);

  if (path === '/index.html') return redirect(url, '/');

  if (path.endsWith('.html')) {
    const res = await asset(context, url, path.slice(0, -5));
    if (res.status === 200) return res;
    return notFound(context, url);
  }

  const res = await context.next();
  // adres bez rozszerzenia, który Pages obsłużył plikiem .html -> kanoniczny adres z .html
  if (res.status === 200 && path !== '/' && !path.endsWith('/') && !/\.[a-z0-9]+$/i.test(path)
      && (res.headers.get('content-type') || '').includes('text/html')) {
    return redirect(url, path + '.html');
  }
  return res;
}

export async function onRequest(context) {
  const url = new URL(context.request.url);
  const host = url.hostname;

  if (REDIRECT_HOSTS.has(host)) {
    return Response.redirect(`https://${CANONICAL_HOST}${url.pathname}${url.search}`, 301);
  }

  const isPrivate = PRIVATE_PAGES.has(url.pathname);
  if (isPrivate && AI_BOTS.test(context.request.headers.get('user-agent') || '')) {
    return notFound(context, url);
  }

  const res = await route(context, url);
  const out = new Response(res.body, res);
  for (const [k, v] of Object.entries(SECURITY_HEADERS)) out.headers.set(k, v);
  if (host.endsWith(PREVIEW_SUFFIX)) out.headers.set('X-Robots-Tag', 'noindex');
  if (isPrivate) {
    out.headers.set('X-Robots-Tag', 'noindex, nofollow, noarchive, nosnippet, noimageindex, noai, noimageai');
    out.headers.set('Cache-Control', 'private, no-cache');
  }
  return out;
}
