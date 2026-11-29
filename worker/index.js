// GetMarried — mały Worker obsługujący to, czego nie znalazły pliki statyczne.
// Pliki z public/ są serwowane bezpośrednio (html_handling: "none" → /oferta.html = 200, bez przekierowań).
// Tu trafiają tylko żądania bez pasującego pliku: "/" i katalogi → index.html, reszta → 404.html.
export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    // getmarried.pl → www.getmarried.pl (301), jeśli Worker obsługuje też domenę bez www
    if (url.hostname === 'getmarried.pl') {
      url.hostname = 'www.getmarried.pl';
      return Response.redirect(url.toString(), 301);
    }

    if (url.pathname.endsWith('/')) {
      const idx = new URL(url.pathname + 'index.html', url.origin);
      const res = await env.ASSETS.fetch(new Request(idx, request));
      if (res.status === 200) return res;
    }

    const nf = await env.ASSETS.fetch(new Request(new URL('/404.html', url.origin), request));
    return new Response(nf.body, { status: 404, headers: nf.headers });
  },
};
