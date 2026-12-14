// Generuje og.png (1200x630) oraz ikony PNG z HTML (Playwright + Chromium). Uruchom: node scripts/images.js
const { chromium } = require('playwright');
const path = require('path');
const OUT = path.join(__dirname, '..', 'public');
const icon = (s) => `<html><body style="margin:0"><div style="width:${s}px;height:${s}px;background:#047857;border-radius:${Math.round(s*0.22)}px;display:grid;place-items:center;color:#fff;font:700 ${Math.round(s*0.56)}px Arial,Helvetica,sans-serif">§</div></body></html>`;
const og = `<html><body style="margin:0"><div style="width:1200px;height:630px;box-sizing:border-box;padding:72px 80px;background:#fff;font-family:Arial,Helvetica,sans-serif;color:#0f172a;display:flex;flex-direction:column;justify-content:space-between;border-top:14px solid #047857">
<div style="display:flex;align-items:center;gap:18px;font-size:34px;font-weight:700"><span style="width:60px;height:60px;border-radius:14px;background:#047857;color:#fff;display:grid;place-items:center;font-size:36px">§</span>KalkulatorOdprawy.pl</div>
<div><div style="font-size:66px;font-weight:700;line-height:1.1;letter-spacing:-1px">Kalkulator odprawy<br>i ekwiwalentu za urlop 2026</div>
<div style="margin-top:26px;font-size:32px;color:#334155">Sprawdź pracodawcę · odsetki 9,25% · wezwanie do zapłaty PDF</div></div>
<div style="display:flex;gap:16px;font-size:28px">${['Współczynnik 20,92','Limit 72 090 zł','2027: 74 250 zł'].map(t=>`<span style="border:2px solid #a7f3d0;background:#ecfdf5;color:#065f46;border-radius:999px;padding:10px 22px;font-weight:700">${t}</span>`).join('')}</div></div></body></html>`;
(async () => {
  const b = await chromium.launch();
  const shot = async (htmlStr, w, h, file) => { const p = await b.newPage({ viewport: { width: w, height: h } }); await p.setContent(htmlStr); await p.screenshot({ path: path.join(OUT, file), omitBackground: file !== 'og.png' }); await p.close(); };
  await shot(og, 1200, 630, 'og.png');
  for (const [s, f] of [[32, 'favicon-32.png'], [180, 'apple-touch-icon.png'], [192, 'icon-192.png'], [512, 'icon-512.png']]) await shot(icon(s), s, s, f);
  await b.close();
})();
