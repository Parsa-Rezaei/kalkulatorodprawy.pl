// Jeden adres kanoniczny: https://kalkulatorodprawy.pl (bez www, tylko HTTPS) – przekierowanie 301.
// Zadziała dla domen podpiętych do projektu Cloudflare Pages (np. www.kalkulatorodprawy.pl).
const CANONICAL_HOST = 'kalkulatorodprawy.pl';

export async function onRequest({ request, next }) {
  const url = new URL(request.url);
  const isPreview = url.hostname.endsWith('.pages.dev') || url.hostname === 'localhost' || url.hostname === '127.0.0.1';
  if (!isPreview && (url.hostname !== CANONICAL_HOST || url.protocol !== 'https:')) {
    url.hostname = CANONICAL_HOST;
    url.protocol = 'https:';
    url.port = '';
    return Response.redirect(url.toString(), 301);
  }
  return next();
}
