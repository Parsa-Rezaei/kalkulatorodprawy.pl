#!/usr/bin/env python3
"""Generuje statyczne podstrony (poradniki, o serwisie, polityka prywatności, 404)
z jednego szablonu, aby nagłówek, stopka i meta były wszędzie spójne.
Uruchom: python3 scripts/pages.py   (zapisuje pliki do public/)"""
import json, html, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent / 'public'
SITE = 'https://kalkulatorodprawy.pl'
NAME = 'KalkulatorOdprawy.pl'
UPDATED = '2026-12-14'
UPDATED_PL = '14 grudnia 2026 r.'

CSP = "default-src 'none'; script-src 'self' https://aiweblifting.com; style-src 'self'; img-src 'self' data: https://aiweblifting.com; font-src 'self'; connect-src 'self' https://aiweblifting.com wss://aiweblifting.com; manifest-src 'self'; base-uri 'none'; form-action 'none'; object-src 'none'; frame-src https://aiweblifting.com; worker-src 'none'; upgrade-insecure-requests; media-src https://aiweblifting.com https://storage.googleapis.com"

# Oficjalne źródła (ELI – Dziennik Ustaw)
SRC = {
    'kp': ('Ustawa z dnia 26 czerwca 1974 r. – Kodeks pracy', 'https://eli.gov.pl/eli/DU/1974/141/ogl'),
    'zg': ('Ustawa z dnia 13 marca 2003 r. o szczególnych zasadach rozwiązywania z pracownikami stosunków pracy z przyczyn niedotyczących pracowników', 'https://eli.gov.pl/eli/DU/2003/844/ogl'),
    'urlop': ('Rozporządzenie Ministra Pracy i Polityki Socjalnej z dnia 8 stycznia 1997 r. w sprawie szczegółowych zasad udzielania urlopu wypoczynkowego, ustalania i wypłacania wynagrodzenia za czas urlopu oraz ekwiwalentu pieniężnego za urlop', 'https://eli.gov.pl/eli/DU/1997/14/ogl'),
    'skladki': ('Rozporządzenie Ministra Pracy i Polityki Socjalnej z dnia 18 grudnia 1998 r. w sprawie szczegółowych zasad ustalania podstawy wymiaru składek na ubezpieczenia emerytalne i rentowe', 'https://eli.gov.pl/eli/DU/1998/1106/ogl'),
    'pit': ('Ustawa z dnia 26 lipca 1991 r. o podatku dochodowym od osób fizycznych', 'https://eli.gov.pl/eli/DU/1991/350/ogl'),
    'mw2026': ('Rozporządzenie Rady Ministrów z dnia 11 września 2025 r. w sprawie wysokości minimalnego wynagrodzenia za pracę oraz wysokości minimalnej stawki godzinowej w 2026 r. (Dz.U. 2025 poz. 1242)', 'https://eli.gov.pl/eli/DU/2025/1242/ogl'),
    'kc': ('Ustawa z dnia 23 kwietnia 1964 r. – Kodeks cywilny', 'https://eli.gov.pl/eli/DU/1964/93/ogl'),
}

GUIDES = [
    ('/odprawa-ile-pensji.html', 'Odprawa ustawowa: ile pensji za lata pracy'),
    ('/ekwiwalent-za-urlop-2026.html', 'Ekwiwalent za urlop 2026: wzór i współczynnik'),
    ('/podatek-zus-od-odprawy.html', 'Podatek i ZUS od odprawy i ekwiwalentu'),
    ('/ekwiwalent-za-urlop-2027.html', 'Ekwiwalent za urlop 2027'),
    ('/odprawa-emerytalna-rentowa.html', 'Odprawa emerytalna i rentowa'),
    ('/odprawa-art-10-likwidacja-stanowiska.html', 'Odprawa przy likwidacji stanowiska'),
]

def head(title, desc, path, extra_ld, robots='index, follow'):
    url = SITE + path
    canon = '' if 'noindex' in robots else f'<link rel="canonical" href="{url}">'
    ld = '\n'.join(f'<script type="application/ld+json">\n{json.dumps(x, ensure_ascii=False, indent=1)}\n</script>' for x in extra_ld)
    return f'''<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="robots" content="{robots}">
{canon}
<meta name="theme-color" content="#ffffff">
<meta property="og:type" content="{'article' if path in [g[0] for g in GUIDES] else 'website'}">
<meta property="og:locale" content="pl_PL">
<meta property="og:site_name" content="{NAME}">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:image" content="{SITE}/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="KalkulatorOdprawy.pl – kalkulator odprawy i ekwiwalentu za urlop 2026">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(desc)}">
<meta name="twitter:image" content="{SITE}/og.png">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="stylesheet" href="/assets/app.css">
{ld}
</head>'''

HEADER = f'''<body>
<a href="#tresc" class="skip">Przejdź do treści</a>
<header class="border-b border-slate-200">
  <div class="mx-auto max-w-3xl px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
    <a href="/" class="flex items-center gap-2.5 font-semibold text-slate-900 min-h-11"><span class="inline-grid place-items-center w-8 h-8 rounded-lg bg-emerald-700 text-white text-base" aria-hidden="true">§</span>{NAME}</a>
    <a href="/#kalkulator" class="btn btn-primary text-sm">Kalkulator</a>
  </div>
</header>'''

def footer():
    guides = ''.join(f'<li><a class="flink" href="{p}">{t}</a></li>' for p, t in GUIDES)
    return f'''<footer class="border-t border-slate-200">
  <div class="mx-auto max-w-6xl px-4 sm:px-6 py-10 grid gap-8 sm:grid-cols-3 text-sm text-slate-600">
    <nav aria-label="Poradniki"><p class="font-semibold text-slate-900">Poradniki</p><ul class="mt-2">{guides}</ul></nav>
    <nav aria-label="Serwis"><p class="font-semibold text-slate-900">Serwis</p><ul class="mt-2">
      <li><a class="flink" href="/#kalkulator">Kalkulator odprawy i ekwiwalentu</a></li>
      <li><a class="flink" href="/#faq">Najczęstsze pytania</a></li>
      <li><a class="flink" href="/kontakt.html">O serwisie / Kontakt / Reklama</a></li>
      <li><a class="flink" href="/polityka-prywatnosci.html">Polityka prywatności i cookies</a></li>
      <li><a class="flink" href="/regulamin.html">Regulamin</a></li></ul></nav>
    <nav aria-label="Serwisy siostrzane"><p class="font-semibold text-slate-900">Inne nasze kalkulatory</p><ul class="mt-2">
      <li><a class="flink" href="https://ewidencjasprzedazy.pl/" rel="noopener">ewidencjasprzedazy.pl</a></li>
      <li><a class="flink" href="https://punktywzon.pl/" rel="noopener">punktywzon.pl</a></li></ul></nav>
  </div>
  <p class="mx-auto max-w-6xl px-4 sm:px-6 pb-10 text-xs text-slate-600">© 2026 {NAME} · Serwis informacyjny – to nie jest porada prawna ani podatkowa · Ostatnia aktualizacja: {UPDATED_PL}</p>
</footer>
<script src="https://aiweblifting.com/widget.js" data-client="kalkulatorodprawy-pl" data-token="f8272d05-9d44-4569-98a1-6a5456b9c30a" async></script>
</body>
</html>
'''

def crumbs_ld(path, title):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Kalkulator odprawy", "item": SITE + '/'},
        {"@type": "ListItem", "position": 2, "name": title, "item": SITE + path}]}

def crumbs_html(title):
    return f'<nav aria-label="Ścieżka" class="text-sm text-slate-600"><a class="link font-normal" href="/">Kalkulator odprawy</a> <span aria-hidden="true">›</span> <span aria-current="page">{title}</span></nav>'

def sources_html(keys):
    items = ''.join(f'<li><a class="link font-normal" href="{SRC[k][1]}" rel="noopener">{SRC[k][0]}</a></li>' for k in keys)
    return f'<section class="mt-12" aria-labelledby="zrodla"><h2 id="zrodla" class="h2">Źródła</h2><ul class="mt-3 list-disc pl-5 space-y-2 text-sm text-slate-700">{items}</ul><p class="mt-3 text-sm text-slate-600">Stan prawny na: {UPDATED_PL} Teksty aktów: Dziennik Ustaw (eli.gov.pl).</p></section>'

def guide(path, title, h1, desc, body, src_keys, cta):
    art = {"@context": "https://schema.org", "@type": "Article", "headline": h1, "description": desc, "inLanguage": "pl-PL",
           "datePublished": UPDATED, "dateModified": UPDATED, "mainEntityOfPage": SITE + path,
           "image": SITE + '/og.png',
           "author": {"@type": "Organization", "name": NAME, "url": SITE + '/'},
           "publisher": {"@type": "Organization", "name": NAME, "url": SITE + '/', "logo": {"@type": "ImageObject", "url": SITE + '/icon-512.png'}}}
    others = ''.join(f'<li><a class="link font-normal" href="{p}">{t}</a></li>' for p, t in GUIDES if p != path)
    page = head(title, desc, path, [art, crumbs_ld(path, h1)]) + HEADER + f'''
<main id="tresc" class="mx-auto max-w-3xl px-4 sm:px-6 py-10 md:py-14 article">
  {crumbs_html(h1)}
  <h1 class="mt-4 text-3xl md:text-4xl font-semibold tracking-tight text-slate-900">{h1}</h1>
  <p class="mt-3 text-sm text-slate-600">Ostatnia aktualizacja: <time datetime="{UPDATED}">{UPDATED_PL}</time> · Stan prawny na: {UPDATED_PL}</p>
  {body}
  <aside class="card mt-12"><p class="h2">{cta[0]}</p><p class="mt-2 text-slate-600">{cta[1]}</p><a class="btn btn-primary mt-4" href="/#kalkulator">Otwórz kalkulator</a></aside>
  <section class="mt-12" aria-labelledby="wiecej"><h2 id="wiecej" class="h2">Czytaj także</h2><ul class="mt-3 list-disc pl-5 space-y-2">{others}<li><a class="link font-normal" href="/#faq">Najczęstsze pytania o odprawę i ekwiwalent</a></li></ul></section>
  {sources_html(src_keys)}
  <p class="mt-8 text-xs text-slate-600">Tekst ma charakter informacyjny i nie stanowi porady prawnej ani podatkowej. Regulamin wynagradzania, układ zbiorowy lub umowa mogą przewidywać świadczenia korzystniejsze niż ustawowe.</p>
</main>
''' + footer()
    (ROOT / path.lstrip('/')).write_text(page, encoding='utf-8')

# ---------------------------------------------------------------- poradnik 1
guide('/odprawa-ile-pensji.html',
      'Odprawa ustawowa 2026 – ile pensji za lata pracy? Tabela',
      'Odprawa ustawowa 2026 – ile pensji za lata pracy?',
      'Odprawa przy zwolnieniu z przyczyn pracodawcy: 1, 2 lub 3 pensje zależnie od stażu, limit 72 090 zł w 2026 r. i 74 250 zł w 2027 r. Zasady i przykłady.',
      '''
  <p class="lead mt-6"><strong>Odprawa ustawowa wynosi jedną, dwie albo trzy miesięczne pensje.</strong> Decyduje staż u danego pracodawcy liczony do ostatniego dnia umowy: krócej niż 2 lata – 1 pensja, od 2 do 8 lat – 2 pensje, ponad 8 lat – 3 pensje. Kwota nie może przekroczyć 15-krotności płacy minimalnej z dnia rozwiązania umowy: 72 090 zł w 2026 r. i 74 250 zł w 2027 r.</p>

  <h2 class="h2 mt-10">Komu przysługuje odprawa?</h2>
  <p>Odprawę reguluje art. 8 ustawy z 13 marca 2003 r. o szczególnych zasadach rozwiązywania z pracownikami stosunków pracy z przyczyn niedotyczących pracowników (potocznie: ustawa o zwolnieniach grupowych). Należy się, gdy spełnione są łącznie trzy warunki:</p>
  <ul>
    <li>pracodawca zatrudnia <strong>co najmniej 20 pracowników</strong>,</li>
    <li>umowę rozwiązano <strong>z przyczyn niedotyczących pracownika</strong> – np. likwidacja stanowiska, redukcja etatów, restrukturyzacja, upadłość,</li>
    <li>rozwiązanie nastąpiło przez <strong>wypowiedzenie pracodawcy albo porozumienie stron</strong>.</li>
  </ul>
  <p>Przy zwolnieniu jednej lub kilku osób (zwolnienie indywidualne, art. 10 ustawy) przyczyny niedotyczące pracownika muszą być <strong>wyłącznym</strong> powodem rozwiązania umowy. Jeśli pracodawca wskazuje także np. niską ocenę pracy, odprawa ustawowa nie przysługuje. Nie należy się też, gdy kończy się umowa na czas określony, gdy pracownik sam składa wypowiedzenie albo przy zwolnieniu dyscyplinarnym.</p>

  <h2 class="h2 mt-10">Ile pensji? Tabela według stażu</h2>
  <div class="overflow-x-auto mt-4"><table class="calc">
    <thead><tr><th>Staż u pracodawcy (do dnia rozwiązania umowy)</th><th>Odprawa</th></tr></thead>
    <tbody><tr><td>krócej niż 2 lata</td><td>1 × miesięczne wynagrodzenie</td></tr>
    <tr><td>od 2 do 8 lat (także dokładnie 8 lat)</td><td>2 × miesięczne wynagrodzenie</td></tr>
    <tr><td>ponad 8 lat (już 8 lat i 1 dzień)</td><td>3 × miesięczne wynagrodzenie</td></tr></tbody>
  </table></div>
  <p>Liczy się staż <strong>u danego pracodawcy</strong>, nie cały staż pracy. Do stażu wlicza się okres wypowiedzenia (umowa trwa do jego ostatniego dnia), wcześniejsze umowy z tym samym pracodawcą, zatrudnienie u poprzednika przy przejściu zakładu pracy (art. 23¹ Kodeksu pracy) oraz okres objęty odszkodowaniem za skrócone wypowiedzenie (art. 36¹ § 1 Kodeksu pracy). Jeden dzień ponad 8 lat zmienia odprawę z dwóch na trzy pensje – to najczęstszy błąd w rozliczeniach.</p>

  <h2 class="h2 mt-10">Od jakiej kwoty liczy się „pensję”?</h2>
  <p>Miesięczne wynagrodzenie do odprawy liczy się tak samo jak ekwiwalent za urlop (art. 8 ustawy w zw. z rozporządzeniem z 8 stycznia 1997 r.):</p>
  <ul>
    <li>składniki stałe (pensja zasadnicza, stałe dodatki) – w wysokości z miesiąca rozwiązania umowy,</li>
    <li>składniki zmienne za okresy do miesiąca (premie regulaminowe, prowizje, nadgodziny) – średnia z 3 miesięcy poprzedzających ten miesiąc,</li>
    <li>premie kwartalne i roczne – średnia z 12 miesięcy.</li>
  </ul>
  <p>Nie wlicza się m.in. nagród jubileuszowych, jednorazowych nagród za określone osiągnięcie, wynagrodzenia chorobowego ani „trzynastki”. Pominięcie regularnych premii i prowizji to drugi częsty powód zaniżonej odprawy.</p>

  <h2 class="h2 mt-10">Limit odprawy w 2026 i 2027 roku</h2>
  <p>Odprawa nie może przekroczyć 15-krotności minimalnego wynagrodzenia obowiązującego <strong>w dniu rozwiązania stosunku pracy</strong> (art. 8 ust. 4 ustawy):</p>
  <ul>
    <li>rozwiązanie umowy w 2026 r.: 15 × 4806 zł = <strong>72 090 zł</strong> (płaca minimalna wg rozporządzenia Rady Ministrów z 11 września 2025 r.),</li>
    <li>rozwiązanie umowy w 2027 r.: 15 × 4950 zł = <strong>74 250 zł</strong> (rozporządzenie Rady Ministrów z 14 września 2026 r.).</li>
  </ul>
  <p>Wypowiedzenie 3-miesięczne doręczone w październiku 2026 r. kończy się 31 stycznia 2027 r. – wtedy obowiązuje wyższy limit 2027.</p>

  <h2 class="h2 mt-10">Przykład</h2>
  <p>Pani Anna pracowała w firmie od 1 lipca 2018 r. do 30 września 2026 r. (8 lat i 3 miesiące). Pensja zasadnicza 6000 zł, prowizje w czerwcu–sierpniu 1000 zł, 1100 zł i 900 zł, premie kwartalne w ostatnich 12 miesiącach 2400 zł.</p>
  <ul>
    <li>podstawa: 6000 + (1000 + 1100 + 900) ÷ 3 + 2400 ÷ 12 = 6000 + 1000 + 200 = <strong>7200 zł</strong>,</li>
    <li>staż ponad 8 lat, więc odprawa: 3 × 7200 zł = <strong>21 600 zł brutto</strong> (poniżej limitu 72 090 zł).</li>
  </ul>
  <p>Gdyby pracodawca policzył odprawę tylko od pensji zasadniczej (3 × 6000 zł = 18 000 zł), zaniżyłby ją o 3600 zł.</p>

  <h2 class="h2 mt-10">Zwolnienie grupowe – kiedy jest grupowe?</h2>
  <p>Zwolnienie jest grupowe (art. 1 ustawy), gdy pracodawca zatrudniający co najmniej 20 osób zwalnia w okresie do 30 dni co najmniej: 10 pracowników przy zatrudnieniu poniżej 100 osób, 10% pracowników przy zatrudnieniu od 100 do 299 osób albo 30 pracowników przy zatrudnieniu 300 i więcej osób. Wysokość odprawy jest taka sama jak przy zwolnieniu indywidualnym.</p>

  <h2 class="h2 mt-10">Odprawa emerytalna – ile wynosi?</h2>
  <p>To osobne świadczenie z art. 92¹ Kodeksu pracy. Pracownik, którego stosunek pracy ustaje w związku z przejściem na emeryturę lub rentę, dostaje <strong>jednomiesięczne wynagrodzenie</strong>, liczone jak ekwiwalent za urlop. Przysługuje tylko raz w życiu. Układ zbiorowy, regulamin wynagradzania lub przepisy szczególne (np. dla nauczycieli czy urzędników) mogą przewidywać wyższą kwotę.</p>

  <h2 class="h2 mt-10">Kiedy pracodawca musi zapłacić?</h2>
  <p>Odprawa jest co do zasady wymagalna w dniu rozwiązania umowy. Od spóźnionej lub zaniżonej kwoty należą się odsetki ustawowe za opóźnienie (art. 481 Kodeksu cywilnego w zw. z art. 300 Kodeksu pracy) – od 5 marca 2026 r. 9,25% rocznie. Roszczenie przedawnia się po 3 latach (art. 291 § 1 Kodeksu pracy).</p>
''', ['zg', 'kp', 'urlop', 'mw2026', 'kc'],
      ('Policz swoją odprawę', 'Kalkulator sam policzy staż do dnia rozwiązania umowy, podstawę z premiami, limit 2026/2027 i ewentualną niedopłatę.'))

# ---------------------------------------------------------------- poradnik 2
guide('/ekwiwalent-za-urlop-2026.html',
      'Ekwiwalent za urlop 2026 – wzór i współczynnik 20,92',
      'Ekwiwalent za urlop 2026 – wzór i współczynnik 20,92',
      'Jak obliczyć ekwiwalent za niewykorzystany urlop w 2026 r.: współczynnik 20,92, wzór krok po kroku, część etatu, termin wypłaty od 27.01.2026 i przykład.',
      '''
  <p class="lead mt-6"><strong>Ekwiwalent za urlop w 2026 r. liczysz tak: miesięczna podstawa ÷ 20,92 = stawka dzienna; stawka dzienna ÷ 8 = stawka godzinowa; stawka godzinowa × godziny niewykorzystanego urlopu = ekwiwalent brutto.</strong> Każdy krok zaokrągla się do pełnych groszy. Przy części etatu współczynnik jest proporcjonalnie niższy.</p>

  <h2 class="h2 mt-10">Kiedy należy się ekwiwalent?</h2>
  <p>Zgodnie z art. 171 § 1 Kodeksu pracy pracownik dostaje ekwiwalent pieniężny, jeśli z powodu rozwiązania lub wygaśnięcia umowy nie wykorzystał urlopu w całości lub w części. Przyczyna rozwiązania umowy nie ma znaczenia – ekwiwalent należy się także przy wypowiedzeniu złożonym przez pracownika i przy końcu umowy na czas określony. Wyjątek (art. 171 § 3): strony mogą uzgodnić, że urlop zostanie wykorzystany w ramach kolejnej umowy z tym samym pracodawcą zawartej zaraz po poprzedniej.</p>

  <h2 class="h2 mt-10">Współczynnik ekwiwalentowy 2026</h2>
  <p>Współczynnik ustala się co roku (§ 19 rozporządzenia z 8 stycznia 1997 r.): od liczby dni w roku odejmuje się niedziele, święta i dni wolne wynikające z pięciodniowego tygodnia pracy, a wynik dzieli przez 12. W 2026 r.: 365 − 52 niedziele − 52 soboty − 10 świąt przypadających w inne dni niż niedziela (w tym Wigilia) = 251 dni pracy; 251 ÷ 12 = <strong>20,92</strong>.</p>
  <div class="overflow-x-auto mt-4"><table class="calc">
    <thead><tr><th>Wymiar etatu</th><th>Współczynnik 2026</th></tr></thead>
    <tbody><tr><td>pełny etat</td><td>20,92</td></tr><tr><td>3/4 etatu</td><td>15,69</td></tr><tr><td>1/2 etatu</td><td>10,46</td></tr><tr><td>1/4 etatu</td><td>5,23</td></tr></tbody>
  </table></div>
  <p>Stosuje się współczynnik z roku, w którym ustał stosunek pracy – także do zaległego urlopu z lat poprzednich. Dla porównania: 2025 r. – 20,83 w styczniu i 20,75 od lutego (po ustanowieniu Wigilii dniem wolnym), 2027 r. – 20,92.</p>

  <h2 class="h2 mt-10">Wzór krok po kroku</h2>
  <ol>
    <li><strong>Podstawa</strong> – składniki stałe z miesiąca rozwiązania umowy + średnia składników zmiennych z 3 poprzednich miesięcy + średnia premii kwartalnych i rocznych z 12 miesięcy.</li>
    <li><strong>Stawka dzienna</strong> = podstawa ÷ (20,92 × wymiar etatu), zaokrąglona do groszy.</li>
    <li><strong>Stawka godzinowa</strong> = stawka dzienna ÷ dobowa norma czasu pracy (8 godzin; 7 godzin przy umiarkowanym lub znacznym stopniu niepełnosprawności), zaokrąglona do groszy.</li>
    <li><strong>Ekwiwalent</strong> = stawka godzinowa × liczba godzin niewykorzystanego urlopu (1 dzień urlopu = 8 godzin).</li>
  </ol>

  <h2 class="h2 mt-10">Przykład – pełny etat</h2>
  <p>Podstawa 7200 zł, 10 dni niewykorzystanego urlopu (80 godzin), umowa rozwiązana w 2026 r.:</p>
  <ul><li>stawka dzienna: 7200 ÷ 20,92 = 344,17 zł,</li><li>stawka godzinowa: 344,17 ÷ 8 = 43,02 zł,</li><li>ekwiwalent: 43,02 × 80 = <strong>3441,60 zł brutto</strong>.</li></ul>
  <h2 class="h2 mt-10">Przykład – pół etatu</h2>
  <p>Podstawa 4000 zł, 1/2 etatu, 10 dni urlopu (80 godzin): 4000 ÷ 10,46 = 382,41 zł; 382,41 ÷ 8 = 47,80 zł; 47,80 × 80 = <strong>3824,00 zł brutto</strong>.</p>

  <h2 class="h2 mt-10">Termin wypłaty od 27 stycznia 2026 r.</h2>
  <p>Od 27 stycznia 2026 r. ekwiwalent wypłaca się w terminie wypłaty wynagrodzenia obowiązującym u pracodawcy (art. 171 § 4 Kodeksu pracy). Jeśli ten termin przypada przed dniem rozwiązania umowy, pracodawca ma 10 dni od rozwiązania lub wygaśnięcia stosunku pracy (art. 171 § 5). Po terminie należą się odsetki ustawowe za opóźnienie (9,25% rocznie od 5 marca 2026 r.).</p>

  <h2 class="h2 mt-10">Ekwiwalent a wynagrodzenie urlopowe</h2>
  <p>Wynagrodzenie za czas urlopu (art. 172 Kodeksu pracy) to pensja, jaką pracownik dostałby, gdyby w tym czasie pracował. Ekwiwalent zastępuje urlop, którego nie dało się wykorzystać, i liczy się według odrębnych zasad (współczynnik). Ekwiwalent podlega składkom ZUS, składce zdrowotnej i podatkowi – więcej w poradniku o podatku i ZUS.</p>
''', ['kp', 'urlop'],
      ('Policz swój ekwiwalent', 'Kalkulator zastosuje współczynnik z roku rozwiązania umowy, część etatu, normę 7 lub 8 godzin i termin wypłaty.'))

# ---------------------------------------------------------------- poradnik 3
guide('/podatek-zus-od-odprawy.html',
      'Podatek i ZUS od odprawy oraz ekwiwalentu za urlop 2026',
      'Podatek i ZUS od odprawy oraz ekwiwalentu za urlop w 2026 roku',
      'Czy od odprawy płaci się ZUS i podatek? Odprawa jest bez ZUS i składki zdrowotnej, ale z PIT. Ekwiwalent ma ZUS, zdrowotną i PIT. Przykład netto 2026.',
      '''
  <p class="lead mt-6"><strong>Od odprawy z powodu zwolnienia nie płaci się składek ZUS ani składki zdrowotnej – potrąca się tylko zaliczkę na podatek (12% lub 32%).</strong> Ekwiwalent za urlop jest oskładkowany jak zwykła pensja: składki ZUS pracownika 13,71%, składka zdrowotna 9% i podatek. Osoby do 26. roku życia mogą nie płacić podatku dzięki uldze dla młodych.</p>

  <h2 class="h2 mt-10">Zestawienie</h2>
  <div class="overflow-x-auto mt-4"><table class="calc">
    <thead><tr><th>Świadczenie</th><th>ZUS pracownika</th><th>Zdrowotna</th><th>PIT</th></tr></thead>
    <tbody>
      <tr><td>Odprawa z tytułu zwolnienia (art. 8 ustawy)</td><td>nie</td><td>nie</td><td>tak</td></tr>
      <tr><td>Odprawa emerytalna lub rentowa (art. 92¹ K.p.)</td><td>nie</td><td>nie</td><td>tak</td></tr>
      <tr><td>Ekwiwalent za niewykorzystany urlop</td><td>13,71%</td><td>9%</td><td>tak</td></tr>
    </tbody></table></div>

  <h2 class="h2 mt-10">Dlaczego odprawa jest bez ZUS?</h2>
  <p>Rozporządzenie z 18 grudnia 1998 r. w sprawie szczegółowych zasad ustalania podstawy wymiaru składek wyłącza z podstawy składek odprawy pieniężne wypłacane w związku z rozwiązaniem stosunku pracy (§ 2 ust. 1 pkt 3) oraz odprawy w związku z przejściem na emeryturę lub rentę (§ 2 ust. 1 pkt 2). Skoro nie ma podstawy składek społecznych, nie ma też podstawy składki zdrowotnej.</p>

  <h2 class="h2 mt-10">Podatek od odprawy</h2>
  <p>Odprawa jest przychodem ze stosunku pracy (art. 12 ustawy o PIT), więc pracodawca pobiera zaliczkę według skali: 12% do 120 000 zł dochodu w roku i 32% od nadwyżki. Odprawa nie korzysta z żadnego ogólnego zwolnienia. Wyjątek to <strong>ulga dla młodych</strong> (art. 21 ust. 1 pkt 148 ustawy o PIT): przychody ze stosunku pracy osoby do 26. roku życia są zwolnione do 85 528 zł w roku – dotyczy to także odprawy i ekwiwalentu.</p>
  <p>Koszty uzyskania przychodu (250 zł lub 300 zł) i kwotę zmniejszającą podatek (300 zł przy PIT-2) pracodawca stosuje raz w miesiącu do całego przychodu. Jeśli odprawa jest wypłacana razem z ostatnią pensją, zostały już uwzględnione.</p>

  <h2 class="h2 mt-10">Składki od ekwiwalentu za urlop</h2>
  <p>Ekwiwalent wchodzi do podstawy składek jak zwykłe wynagrodzenie. Pracownik płaci: emerytalną 9,76%, rentową 1,50% i chorobową 2,45% (razem 13,71%), a od kwoty pomniejszonej o te składki – zdrowotną 9%. Od podstawy (ekwiwalent minus składki ZUS) liczy się zaliczkę na podatek.</p>

  <h2 class="h2 mt-10">Przykład netto 2026</h2>
  <p>Odprawa 21 600 zł brutto i ekwiwalent 3441,60 zł brutto, stawka PIT 12%, bez KUP i PIT-2 w tej wypłacie:</p>
  <ul>
    <li><strong>odprawa:</strong> podatek 12% × 21 600 zł = 2592 zł; do wypłaty <strong>19 008,00 zł</strong>,</li>
    <li><strong>ekwiwalent:</strong> ZUS 471,84 zł (335,90 + 51,62 + 84,32), zdrowotna 9% × 2969,76 zł = 267,28 zł, podatek 12% × 2970 zł = 356 zł; do wypłaty <strong>2346,48 zł</strong>.</li>
  </ul>
  <p>Razem netto: 21 354,48 zł. Kalkulator pokazuje to samo wyliczenie dla Twoich danych, także dla stawki 32% i ulgi dla młodych.</p>

  <h2 class="h2 mt-10">Na co uważać</h2>
  <ul>
    <li>Pracodawca nie może pobrać składek ZUS od odprawy – jeśli na pasku są składki od odprawy, to błąd.</li>
    <li>Wyliczenie nie uwzględnia rocznego limitu podstawy składek emerytalnej i rentowej (30-krotność przeciętnego wynagrodzenia) – dotyczy tylko bardzo wysokich zarobków.</li>
    <li>Zaległą kwotę możesz dochodzić z odsetkami ustawowymi za opóźnienie przez 3 lata od dnia wymagalności (art. 291 § 1 Kodeksu pracy).</li>
  </ul>
''', ['skladki', 'pit', 'zg', 'kp'],
      ('Policz kwotę netto', 'Kalkulator rozdzieli składki i podatek osobno dla odprawy i ekwiwalentu oraz uwzględni ulgę dla młodych.'))

# ---------------------------------------------------------------- polityka prywatności
PRIV_DESC = 'Polityka prywatności i informacja o plikach cookie serwisu KalkulatorOdprawy.pl: obliczenia w przeglądarce, brak cookies, płatności przez Stripe.'
priv = head('Polityka prywatności i cookies – KalkulatorOdprawy.pl', PRIV_DESC, '/polityka-prywatnosci.html',
            [crumbs_ld('/polityka-prywatnosci.html', 'Polityka prywatności i cookies'),
             {"@context": "https://schema.org", "@type": "WebPage", "name": "Polityka prywatności i cookies", "url": SITE + '/polityka-prywatnosci.html', "inLanguage": "pl-PL", "dateModified": UPDATED}]) + HEADER + f'''
<main id="tresc" class="mx-auto max-w-3xl px-4 sm:px-6 py-10 md:py-14 article">
  {crumbs_html('Polityka prywatności i cookies')}
  <h1 class="mt-4 text-3xl md:text-4xl font-semibold tracking-tight text-slate-900">Polityka prywatności i cookies</h1>
  <p class="mt-3 text-sm text-slate-600">Ostatnia aktualizacja: <time datetime="{UPDATED}">{UPDATED_PL}</time></p>
  <h2 class="h2 mt-10">Administrator</h2>
  <p>Administratorem danych jest Mohammad Parsa Rezaei, ul. Politechniki 3B, pok. 717, 93-590 Łódź, e-mail: <a class="link font-normal" href="mailto:parsa.rezaei.2014@gmail.com">parsa.rezaei.2014@gmail.com</a>.</p>
<p><strong>Czat i asystent głosowy AI.</strong> Na stronie działa czat tekstowy i głosowy AiWebLifting (aiweblifting.com). Odpowiada sztuczna inteligencja, nie człowiek, i może się mylić. Skrypt czatu ładuje się z serwera aiweblifting.com, który otrzymuje techniczne dane połączenia (np. adres IP). Czat może otrzymać adres i tytuł strony, tekst widoczny na stronie (do ok. 5000 znaków) oraz to, co napiszesz lub powiesz w czacie. Formularze i kalkulatory same nie wysyłają wpisanych danych, ale dane wyświetlone na ekranie (np. w wyniku lub podglądzie dokumentu) mogą trafić do czatu – to wyjątek od zapewnień, że dane zostają tylko w przeglądarce. Mikrofon działa tylko po Twojej zgodzie w przeglądarce. Czat zapisuje ustawienia i ostatnie wiadomości w pamięci przeglądarki (localStorage), od 30 minut do ok. 14 dni. Nie podawaj w czacie numeru PESEL, danych o zdrowiu, numerów kont ani haseł. Podstawa: art. 6 ust. 1 lit. f RODO (odpowiadanie na pytania użytkowników).</p>
  <h2 class="h2 mt-10">Dane w kalkulatorze</h2>
  <p>Dane wpisywane do kalkulatora i generatora wezwania (wynagrodzenie, dane pracodawcy, numer rachunku) są przetwarzane w Twojej przeglądarce i nie są wysyłane do administratora. Jedyne dane wysyłane na serwer serwisu przy płatności to losowy identyfikator zamówienia i identyfikator płatności Stripe (weryfikacja, czy zapłacono). Plik PDF powstaje na Twoim urządzeniu.</p>
  <h2 class="h2 mt-10">Pliki cookie i pamięć przeglądarki</h2>
  <p>Serwis <strong>nie ustawia plików cookie</strong> i nie używa analityki ani zewnętrznych skryptów (poza czatem AI). Po przekierowaniu na stronę płatności Stripe (stripe.com) obowiązują zasady i pliki cookie Stripe – to odrębna strona innego administratora. Korzysta z pamięci przeglądarki: localStorage – tylko gdy zaznaczysz „Zapamiętaj wpisane dane” (bez numeru rachunku) oraz losowy identyfikator zamówienia po płatności; sessionStorage – na czas płatności pełny formularz, usuwany po zamknięciu karty. Dane te usuniesz przyciskiem „Wyczyść dane” lub w ustawieniach przeglądarki.</p>
  <h2 class="h2 mt-10">Płatności</h2>
  <p>Płatność BLIK za plik PDF obsługuje Stripe jako odrębny administrator danych płatniczych. Administrator otrzymuje od Stripe dane transakcji (np. adres e-mail, kwotę, identyfikator płatności) w celu wykonania umowy (art. 6 ust. 1 lit. b RODO) oraz obowiązków podatkowych (art. 6 ust. 1 lit. c RODO). Do serwera serwisu trafia tylko losowy identyfikator zamówienia i identyfikator płatności.</p>
  <h2 class="h2 mt-10">Hosting</h2>
  <p>Dostawca hostingu (Cloudflare) może rejestrować techniczne dane połączeń, np. adres IP i czas żądania, w celu zapewnienia bezpieczeństwa (art. 6 ust. 1 lit. f RODO).</p>
  <h2 class="h2 mt-10">Twoje prawa</h2>
  <p>Masz prawo dostępu do danych, ich sprostowania, usunięcia, ograniczenia przetwarzania, przenoszenia, sprzeciwu oraz skargi do Prezesa Urzędu Ochrony Danych Osobowych.</p>
</main>
''' + footer()
(ROOT / 'polityka-prywatnosci.html').write_text(priv, encoding='utf-8')

# ---------------------------------------------------------------- o serwisie / kontakt
K_DESC = 'O serwisie KalkulatorOdprawy.pl: kto go prowadzi, kontakt e-mail, reklama i współpraca dla kancelarii prawa pracy.'
kontakt = head('O serwisie i kontakt – KalkulatorOdprawy.pl (reklama)', K_DESC, '/kontakt.html',
               [crumbs_ld('/kontakt.html', 'O serwisie i kontakt'),
                {"@context": "https://schema.org", "@type": "ContactPage", "name": "O serwisie i kontakt", "url": SITE + '/kontakt.html', "inLanguage": "pl-PL", "dateModified": UPDATED,
                 "isPartOf": {"@type": "WebSite", "name": NAME, "url": SITE + '/'}}]) + HEADER + f'''
<main id="tresc" class="mx-auto max-w-3xl px-4 sm:px-6 py-10 md:py-14 article">
  {crumbs_html('O serwisie i kontakt')}
  <h1 class="mt-4 text-3xl md:text-4xl font-semibold tracking-tight text-slate-900">O serwisie i kontakt</h1>
  <p class="mt-3 text-sm text-slate-600">Ostatnia aktualizacja: <time datetime="{UPDATED}">{UPDATED_PL}</time></p>
  <h2 class="h2 mt-10">O serwisie</h2>
  <p>{NAME} to bezpłatny kalkulator odprawy i ekwiwalentu za urlop według przepisów 2026/2027, z audytem wypłaty i generatorem przedsądowego wezwania do zapłaty. Serwis prowadzi Mohammad Parsa Rezaei, ul. Politechniki 3B, pok. 717, 93-590 Łódź. Kontakt e-mail: <a class="link font-normal" href="mailto:parsa.rezaei.2014@gmail.com">parsa.rezaei.2014@gmail.com</a>.</p>
  <p><strong>To nie jest porada prawna.</strong> Wyniki mają charakter informacyjny i zależą od wpisanych danych. W sprawach spornych skonsultuj się z radcą prawnym, adwokatem lub Państwową Inspekcją Pracy.</p>
  <section class="card mt-10" aria-labelledby="reklama">
    <h2 id="reklama" class="h2">Reklama i współpraca</h2>
    <p class="mt-2 text-slate-600">Kancelaria prawa pracy? Dotrzyj do pracowników, którzy właśnie liczą odprawę i ekwiwalent za urlop i szukają pomocy w sporze z pracodawcą.</p>
    <p class="mt-4">E-mail: <!--email_off--><a class="link font-normal" href="mailto:parsa.rezaei.2014@gmail.com?subject=Reklama">parsa.rezaei.2014@gmail.com</a><!--/email_off--></p>
    <p class="mt-6 text-sm text-slate-600">Nie udzielamy indywidualnych porad prawnych. W sprawie własnego rozliczenia skorzystaj z <a class="link" href="/#kalkulator">kalkulatora</a> lub z bezpłatnych porad <a class="link" href="https://www.pip.gov.pl" rel="noopener noreferrer" target="_blank">Państwowej Inspekcji Pracy</a>.</p>
  </section>
</main>
''' + footer()
(ROOT / 'kontakt.html').write_text(kontakt, encoding='utf-8')

# ---------------------------------------------------------------- 404
p404 = head('Nie znaleziono strony – KalkulatorOdprawy.pl', 'Ta strona nie istnieje. Przejdź do kalkulatora odprawy i ekwiwalentu za urlop 2026.', '/404.html', [], robots='noindex') + HEADER + '''
<main id="tresc" class="mx-auto max-w-3xl px-4 sm:px-6 py-16 md:py-24">
  <p class="text-sm font-medium text-emerald-800">Błąd 404</p>
  <h1 class="mt-2 text-3xl md:text-4xl font-semibold tracking-tight">Nie znaleziono strony</h1>
  <p class="mt-3 text-slate-600">Ten adres nie istnieje albo został zmieniony.</p>
  <a href="/" class="btn btn-primary mt-8">Przejdź do kalkulatora odprawy</a>
</main>
''' + footer()
(ROOT / '404.html').write_text(p404, encoding='utf-8')
# ---------------------------------------------------------------- strony z 25.12.2026
UPDATED = '2026-12-25'
UPDATED_PL = '25 grudnia 2026 r.'

def faq(qa):
    return '<h2 class="h2 mt-10">Pytania i odpowiedzi</h2>' + ''.join(f'<h3 class="mt-4 font-semibold">{q}</h3><p>{a}</p>' for q, a in qa)

def table(head_, rows):
    return ('<div class="overflow-x-auto mt-4"><table class="calc"><thead><tr>' + ''.join(f'<th>{h}</th>' for h in head_) + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows) + '</tbody></table></div>')

guide('/ekwiwalent-za-urlop-2027.html', 'Ekwiwalent za urlop 2027 – współczynnik 20,92 i wzór', 'Ekwiwalent za urlop 2027',
      'Ekwiwalent za urlop w 2027 r.: współczynnik 20,92, wartości dla części etatu, wzór krok po kroku i przykład obliczenia dla pensji 6000 zł.',
      '<p><strong>W 2027 r. współczynnik ekwiwalentu dla pełnego etatu to 20,92</strong> (251 dni ÷ 12). Stawkę dzienną (podstawa ÷ współczynnik) dzielisz przez 8 i mnożysz przez godziny niewykorzystanego urlopu.</p>'
      + table(['Etat', 'Współczynnik 2027'], [['pełny', '20,92'], ['3/4', '15,69'], ['1/2', '10,46'], ['1/3', '6,97'], ['1/4', '5,23']])
      + '<h2 class="h2 mt-10">Przykład</h2><p>Pensja 6000 zł, pełny etat, 10 dni (80 godzin) urlopu: 6000 ÷ 20,92 = 286,81 zł; 286,81 ÷ 8 = 35,85 zł; 35,85 × 80 = <strong>2868,00 zł brutto</strong>.</p>'
      + faq([('Który współczynnik, gdy urlop jest zaległy z 2026 r.?', 'W 2026 i 2027 r. pełnoetatowy współczynnik jest taki sam: 20,92.'),
             ('Skąd liczba 251?', 'Od 365 dni odejmuje się niedziele, święta przypadające w inne dni niż niedziela i wolne wynikające z pięciodniowego tygodnia pracy (§ 19 rozporządzenia urlopowego).'),
             ('Czy liczy się to tak samo przy części etatu?', 'Tak, ale współczynnik obniża się proporcjonalnie do etatu.')]),
      ['urlop', 'kp'], ('Policz ekwiwalent', 'Wpisz pensję i godziny urlopu w kalkulatorze.'))

guide('/odprawa-emerytalna-rentowa.html', 'Odprawa emerytalna i rentowa – ile wynosi i kiedy?', 'Odprawa emerytalna i rentowa',
      'Odprawa emerytalna i rentowa z art. 92¹ Kodeksu pracy: jedna miesięczna pensja, raz w życiu. Warunki, sposób liczenia, podatek i przykład.',
      '<p><strong>Odprawa emerytalna lub rentowa to jednomiesięczne wynagrodzenie</strong> (art. 92¹ Kodeksu pracy). Dostaje ją pracownik, który spełnia warunki do emerytury lub renty i którego stosunek pracy ustaje w związku z przejściem na nią.</p>'
      + table(['Pytanie', 'Odpowiedź'], [['Kwota z Kodeksu pracy', '1 miesięczne wynagrodzenie'], ['Ile razy', 'raz'], ['Jak liczona', 'jak ekwiwalent za urlop'], ['Podatek', 'PIT']])
      + '<h2 class="h2 mt-10">Przykład</h2><p>Pensja stała 6500 zł, bez składników zmiennych, umowa kończy się w związku z przejściem na emeryturę: odprawa wynosi <strong>6500 zł brutto</strong>.</p>'
      + faq([('Czy mogę dostać więcej?', 'Tak, jeśli przewidują to przepisy szczególne, układ zbiorowy, regulamin wynagradzania lub umowa.'),
             ('Czy dostanę ją drugi raz po powrocie do pracy?', 'Nie. Kto otrzymał odprawę, nie może ponownie nabyć do niej prawa.'),
             ('Czy zależy od stażu?', 'Kodeksowa kwota nie zależy od stażu.')]),
      ['kp', 'urlop', 'pit'], ('Sprawdź rozliczenie', 'Policz też ekwiwalent za niewykorzystany urlop.'))

guide('/odprawa-art-10-likwidacja-stanowiska.html', 'Odprawa przy likwidacji stanowiska (art. 10) – ile?', 'Odprawa przy likwidacji stanowiska (art. 10)',
      'Zwolnienie jednej osoby z powodu likwidacji stanowiska: kiedy należy się odprawa z art. 10 ustawy, ile wynosi, limit 2026 i 2027 oraz przykład.',
      '<p><strong>Odprawa może należeć się także przy zwolnieniu jednej osoby</strong> (art. 10 w związku z art. 8 ustawy z 13 marca 2003 r.): pracodawca zatrudnia co najmniej 20 pracowników, a przyczyna niedotycząca pracownika jest wyłącznym powodem rozstania.</p>'
      + table(['Staż u pracodawcy', 'Odprawa'], [['krócej niż 2 lata', '1 pensja'], ['od 2 do 8 lat', '2 pensje'], ['ponad 8 lat', '3 pensje']])
      + '<p>Limit: 15 × minimalne wynagrodzenie z dnia rozwiązania umowy – 72 090 zł (2026), 74 250 zł (2027).</p>'
      + '<h2 class="h2 mt-10">Przykład</h2><p>5 lat pracy, pensja 7000 zł, stanowisko zlikwidowane, firma ma 50 pracowników: 2 × 7000 zł = <strong>14 000 zł brutto</strong>.</p>'
      + faq([('A w firmie poniżej 20 osób?', 'Ustawowa odprawa z tej ustawy co do zasady nie przysługuje.'),
             ('Czy porozumienie stron wyklucza odprawę?', 'Nie zawsze. Liczy się rzeczywisty powód rozwiązania umowy, dlatego warto, aby był wpisany w porozumieniu.'),
             ('Co gdy były też inne powody?', 'Jeśli pracodawca miał też przyczyny dotyczące pracownika, prawo do odprawy może nie powstać.')]),
      ['zg', 'kp', 'mw2026'], ('Policz odprawę', 'Kalkulator uwzględnia staż i limit.'))

reg = head('Regulamin serwisu KalkulatorOdprawy.pl – wezwanie PDF', 'Regulamin serwisu kalkulatorodprawy.pl: bezpłatny kalkulator, płatne wezwanie do zapłaty PDF, zawarcie umowy, odstąpienie od umowy i reklamacje.', '/regulamin.html', [crumbs_ld('/regulamin.html', 'Regulamin')]) + HEADER + '''
<main id="tresc" class="mx-auto max-w-3xl px-4 sm:px-6 py-10 md:py-14 article">
  <h1 class="mt-4 text-3xl md:text-4xl font-semibold tracking-tight text-slate-900">Regulamin serwisu</h1>
  __PARAS__
</main>
''' + footer()
(ROOT / 'regulamin.html').write_text(reg, encoding='utf-8')
print('OK')
