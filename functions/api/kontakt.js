// GetMarried — formularz kontaktowy (Cloudflare Pages Function, POST /api/kontakt).
// Antyspam: Cloudflare Turnstile + pole honeypot.
// Wysyłka: Cloudflare Email Service (REST API) — darmowa dla zweryfikowanych adresów docelowych
// (Email Routing → Destination addresses). Zapasowo: Resend, jeśli ustawiono RESEND_API_KEY zamiast CF_EMAIL_TOKEN.
//
// Zmienne środowiskowe (Settings → Variables and Secrets):
//   TURNSTILE_SECRET  (sekret)   klucz tajny widżetu Turnstile
//   CF_EMAIL_TOKEN    (sekret)   token API Cloudflare z uprawnieniem do wysyłki e-maili (Email Sending)
//   CF_ACCOUNT_ID     (zmienna)  ID konta Cloudflare
//   RESEND_API_KEY    (sekret)   opcjonalnie, zamiast CF_EMAIL_TOKEN
//   CONTACT_TO        (zmienna)  adres odbiorcy (zweryfikowany w Email Routing), np. getmarriedpl@gmail.com
//   CONTACT_FROM      (zmienna)  nadawca z domeny getmarried.pl, np. formularz@getmarried.pl

const PACKAGES = ['', 'Kameralny', 'Klasyczny', 'Filmowy', 'Kinowy'];
const LIMITS = { imiona: 100, data: 60, email: 160, telefon: 30, miejsce: 200, pakiet: 20, wiadomosc: 3000 };

const EN = {
  "Podajcie imiona.": "Please enter your names.",
  "Podajcie poprawny adres e-mail.": "Please enter a valid e-mail address.",
  "Podajcie datę ślubu.": "Please enter your wedding date.",
  "Podajcie numer telefonu.": "Please enter your phone number.",
  "Numer telefonu jest niepoprawny.": "The phone number is not valid.",
  "Nieznany pakiet.": "Unknown package.",
  "Nieprawidłowe dane formularza.": "Invalid form data.",
  "Formularz jest chwilowo niedostępny.": "The form is temporarily unavailable.",
  "Weryfikacja antyspamowa nie powiodła się. Odświeżcie stronę i spróbujcie ponownie.": "Spam check failed. Please refresh the page and try again.",
  "Nie udało się wysłać wiadomości. Spróbujcie za chwilę albo napiszcie na getmarriedpl@gmail.com.": "Your message could not be sent. Please try again in a moment or e-mail getmarriedpl@gmail.com.",
  "Dziękujemy! Wiadomość dotarła — odpowiemy najszybciej, jak to możliwe.": "Thank you! Your message has arrived — we will reply as soon as possible.",
  "Dziękujemy!": "Thank you!"
};
const L = (lang, pl) => (lang === 'en' && EN[pl]) || pl;

function wantsJSON(request) {
  return (request.headers.get('accept') || '').includes('application/json');
}

function reply(request, ok, message, status = ok ? 200 : 400) {
  if (wantsJSON(request)) {
    return new Response(JSON.stringify({ ok, message }), {
      status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' },
    });
  }
  if (ok) return Response.redirect(new URL('/dziekujemy.html', request.url).toString(), 303);
  const html = `<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>Nie udało się wysłać wiadomości | GetMarried</title><link rel="stylesheet" href="/css/style.css"></head><body><main class="wrap narrow sec center"><h1>Nie udało się wysłać</h1><p class="lead">${message}</p><p><a class="btn" href="/contact.html#formularz">Wróć do formularza</a></p><p>Możecie też zadzwonić: <a href="tel:+48794789949">794 789 949</a> lub napisać: <a href="mailto:getmarriedpl@gmail.com">getmarriedpl@gmail.com</a>.</p></main></body></html>`;
  return new Response(html, { status, headers: { 'content-type': 'text/html; charset=utf-8', 'X-Robots-Tag': 'noindex' } });
}

function clean(v) {
  return String(v || '').replace(/\r\n?/g, '\n').trim();
}

function validate(f, lang) {
  const errors = [];
  for (const [k, max] of Object.entries(LIMITS)) if (f[k].length > max) errors.push(lang === 'en' ? `Field „${k}” is too long.` : `Pole „${k}” jest za długie.`);
  if (f.imiona.length < 2) errors.push(L(lang, 'Podajcie imiona.'));
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(f.email)) errors.push(L(lang, 'Podajcie poprawny adres e-mail.'));
  if (f.data.length < 4) errors.push(L(lang, 'Podajcie datę ślubu.'));
  if (!f.telefon) errors.push(L(lang, 'Podajcie numer telefonu.'));
  else if (!/^[+()\d\s-]{9,30}$/.test(f.telefon) || f.telefon.replace(/\D/g, '').length < 9) errors.push(L(lang, 'Numer telefonu jest niepoprawny.'));
  if (!PACKAGES.includes(f.pakiet)) errors.push(L(lang, 'Nieznany pakiet.'));
  return errors;
}

async function verifyTurnstile(token, secret, ip) {
  if (!token) return false;
  const body = new FormData();
  body.append('secret', secret);
  body.append('response', token);
  if (ip) body.append('remoteip', ip);
  const r = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', { method: 'POST', body });
  const data = await r.json();
  return data.success === true;
}

export async function onRequestPost({ request, env }) {
  let form;
  let lang = 'pl';
  try {
    form = await request.formData();
    lang = clean(form.get('lang')) === 'en' ? 'en' : 'pl';
  } catch {
    return reply(request, false, L(lang, 'Nieprawidłowe dane formularza.'));
  }

  // honeypot: boty wypełniają ukryte pole — udajemy sukces i nic nie wysyłamy
  if (clean(form.get('bot-field'))) return reply(request, true, L(lang, 'Dziękujemy!'));

  const f = {};
  for (const k of Object.keys(LIMITS)) f[k] = clean(form.get(k));
  const errors = validate(f, lang);
  if (errors.length) return reply(request, false, errors.join(' '), 422);

  const useCloudflare = Boolean(env.CF_EMAIL_TOKEN && env.CF_ACCOUNT_ID);
  if (!env.TURNSTILE_SECRET || !(useCloudflare || env.RESEND_API_KEY) || !env.CONTACT_TO || !env.CONTACT_FROM) {
    console.error('Brak konfiguracji formularza: TURNSTILE_SECRET / CF_EMAIL_TOKEN+CF_ACCOUNT_ID (lub RESEND_API_KEY) / CONTACT_TO / CONTACT_FROM');
    return reply(request, false, L(lang, 'Formularz jest chwilowo niedostępny.'), 500);
  }

  const ok = await verifyTurnstile(clean(form.get('cf-turnstile-response')), env.TURNSTILE_SECRET, request.headers.get('CF-Connecting-IP'));
  if (!ok) return reply(request, false, L(lang, 'Weryfikacja antyspamowa nie powiodła się. Odświeżcie stronę i spróbujcie ponownie.'), 403);

  const text = [
    `Imiona: ${f.imiona}`,
    `Data ślubu: ${f.data}`,
    `E-mail: ${f.email}`,
    `Telefon: ${f.telefon || '—'}`,
    `Miejsce: ${f.miejsce || '—'}`,
    `Pakiet: ${f.pakiet || 'jeszcze nie wiedzą'}`,
    '',
    f.wiadomosc || '(bez wiadomości)',
    '',
    `— wysłano z ${new URL(request.url).host}${new URL(request.headers.get('referer') || request.url).pathname}`,
  ].join('\n');

  const to = env.CONTACT_TO.split(',').map((s) => s.trim()).filter(Boolean);
  const subject = `${lang === 'en' ? '[EN] ' : ''}Zapytanie o termin: ${f.data} — ${f.imiona}`;
  let r;
  if (useCloudflare) {
    r = await fetch(`https://api.cloudflare.com/client/v4/accounts/${env.CF_ACCOUNT_ID}/email/sending/send`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${env.CF_EMAIL_TOKEN}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({
        from: env.CONTACT_FROM,
        to: to.length === 1 ? to[0] : to,
        subject,
        text,
        reply_to: f.email, // Reply-To nie może iść w headers (E_HEADER_USE_API_FIELD)
      }),
    });
  } else {
    r = await fetch('https://api.resend.com/emails', {
      method: 'POST',
      headers: { Authorization: `Bearer ${env.RESEND_API_KEY}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ from: env.CONTACT_FROM, to, reply_to: f.email, subject, text }),
    });
  }
  if (!r.ok) {
    console.error(useCloudflare ? 'Cloudflare Email error' : 'Resend error', r.status, await r.text());
    return reply(request, false, L(lang, 'Nie udało się wysłać wiadomości. Spróbujcie za chwilę albo napiszcie na getmarriedpl@gmail.com.'), 500); // nie 502 — Cloudflare podmienia treść odpowiedzi 502
  }
  return reply(request, true, L(lang, 'Dziękujemy! Wiadomość dotarła — odpowiemy najszybciej, jak to możliwe.'));
}

export async function onRequest({ request }) {
  return new Response('Method Not Allowed', { status: 405, headers: { Allow: 'POST' } });
}
