"""Build index.html: the live keemtijewels.com press page with its press section
swapped for the redesigned one. Header, footer, fonts and theme CSS stay as on the live site."""
import json, re, html
from urllib.parse import urlparse, unquote
from pathlib import Path

ROOT = Path(__file__).parent
src = (ROOT / 'data/press.html').read_text(encoding='utf-8')
cov = json.loads((ROOT / 'data/coverage.json').read_text(encoding='utf-8'))
national = json.loads((ROOT / 'data/existing_cards.json').read_text(encoding='utf-8'))

CITIES = [  # key, label, store note
    ('nashik', 'Nashik', 'Maharashtra'),
    ('bhavnagar', 'Bhavnagar', 'Gujarat · 2nd Gujarat store'),
    ('jaipur', 'Jaipur', 'Rajasthan · 17th store, Pacific Mall'),
    ('ahmedabad', 'Ahmedabad', 'Gujarat · 13th store, CG Road'),
    ('bhilai', 'Bhilai', 'Chhattisgarh'),
    ('jabalpur', 'Jabalpur', 'Madhya Pradesh · 12th store'),
    ('mumbai', 'Mumbai · Borivali', 'Maharashtra · 2nd Mumbai flagship'),
    ('bilaspur', 'Bilaspur', 'Chhattisgarh'),
    ('pune', 'Pune · Baner', 'Maharashtra'),
]

# file, publication, city, date, language, English gist of the headline, featured (wide card)
CLIPS = [
    ('sakal-nashik.jpg', 'Sakal', 'nashik', '27 Nov 2026', 'Marathi', "Keemti Jewels' new showroom opens", 0),
    ('gaokari-nashik.jpg', 'Gaokari', 'nashik', '26 Nov 2026', 'Marathi', 'Keemti Jewels opens a new store in Nashik', 0),
    ('kesari-nashik.jpg', 'Kesari', 'nashik', '26 Nov 2026', 'Marathi', 'A special range of diamond jewellery, now in Nashik', 0),
    ('kesari-bhavnagar.jpg', 'Kesari', 'bhavnagar', '26 Nov 2026', 'Gujarati', 'Keemti Jewels launches its second store, in Bhavnagar', 1),
    ('jai-hind-bhavnagar.jpg', 'Jai Hind', 'bhavnagar', '26 Nov 2026', 'Gujarati', 'Second store in Bhavnagar strengthens Keemti’s presence in Gujarat', 0),
    ('akila-bhavnagar.jpg', 'Akila', 'bhavnagar', '26 Nov 2026', 'Gujarati', 'Keemti Jewels begins its second store in Bhavnagar', 0),
    ('just-today-jaipur.jpg', 'Just Today', 'jaipur', '13 Nov 2026', 'Hindi', 'Keemti’s 17th store opens at Pacific Mall, Jaipur, ahead of the festive season', 1),
    ('dainik-bhaskar-jaipur.jpg', 'Dainik Bhaskar', 'jaipur', 'Nov 2026', 'Hindi', 'Network expansion: Keemti Jewels’ 17th store opens in Jaipur', 0),
    ('divya-bhaskar-ahmedabad.jpg', 'Divya Bhaskar', 'ahmedabad', '05 Nov 2026', 'Gujarati', 'Keemti expands with India’s lowest per-carat diamond prices', 0),
    ('free-press-gujarat-ahmedabad.jpg', 'Free Press Gujarat', 'ahmedabad', '03 Nov 2026', 'English', 'Keemti Jewels brings India’s lowest per-carat diamond prices to Ahmedabad', 0),
    ('western-times-ahmedabad.jpg', 'Western Times', 'ahmedabad', '03 Nov 2026', 'English', 'Keemti Jewels brings India’s lowest per-carat diamond prices to Ahmedabad', 0),
    ('dainik-jagran-jabalpur.jpg', 'Dainik Jagran', 'jabalpur', '04 Nov 2026', 'Hindi', 'Keemti Jewels opens in Jabalpur, grows its business in central India', 1),
    ('tarun-chhattisgarh-bhilai.jpg', 'Tarun Chhattisgarh', 'bhilai', '02 Nov 2026', 'Hindi', 'Keemti Jewels opens a new store in Bhilai', 0),
    ('hari-bhoomi-bhilai.jpg', 'Hari Bhoomi', 'bhilai', '30 Oct 2026', 'Hindi', 'Keemti Jewels opens its second Chhattisgarh store, in Bhilai', 1),
    ('people-samachar-jabalpur.jpg', 'People’s Samachar', 'jabalpur', '31 Oct 2026', 'Hindi', 'Grand opening of a new lab-grown diamond jewellery showroom', 0),
    ('navabharat-jabalpur.jpg', 'Navabharat', 'jabalpur', '29 Oct 2026', 'Hindi', 'Keemti Jewels launches in Jabalpur, expands across central India', 0),
    ('haribhoomi-jabalpur.jpg', 'Haribhoomi', 'jabalpur', '29 Oct 2026', 'Hindi', 'New Jabalpur store extends Keemti into central India', 0),
    ('divya-bhaskar-borivali.jpg', 'Divya Bhaskar', 'mumbai', '01 Oct 2026', 'Gujarati', '‘Keemti Jewels’ now in Borivali', 1),
    ('punyanagari-mumbai.jpg', 'Punyanagari', 'mumbai', '01 Oct 2026', 'Marathi', 'Keemti Jewellers’ new showroom', 0),
    ('kesari-mumbai.jpg', 'Kesari', 'mumbai', '30 Sep 2026', 'Marathi', 'Keemti Jewellers now in Borivali with a special showroom', 0),
    ('navabharat-mumbai.jpg', 'Navabharat', 'mumbai', '30 Sep 2026', 'Hindi', 'Borivali flagship inaugurated by MLA Sanjay Upadhyay', 0),
    ('peoples-samachar-bilaspur.jpg', 'People’s Samachar', 'bilaspur', 'Oct 2026', 'Hindi', 'Keemti Jewels enters Chhattisgarh with a new store in Bilaspur', 0),
    ('gaokari-pune.jpg', 'Gaokari', 'pune', 'Aug 2026', 'Marathi', 'Keemti’s second store in Baner, Pune, gives new momentum to its Maharashtra expansion', 0),
]

PRETTY = {  # domain -> outlet name
    'gujarati.abplive.com': 'ABP Asmita', 'gujaratimidday.com': 'Gujarati Mid-day', 'ahmedabadmirror.com': 'Ahmedabad Mirror',
    'vtvgujarati.com': 'VTV Gujarati', 'gujaratpost.in': 'Gujarat Post', 'khabarchhe.com': 'Khabarchhe', 'loktej.com': 'Loktej',
    'satyaday.com': 'Satya Day', 'divyagujarati.com': 'Divya Gujarati', 'navgujaratsamay.com': 'Navgujarat Samay',
    'jewelbuzz.in': 'JewelBuzz', 'pratahkal.com': 'Pratahkal', 'dailyhunt.in': 'Dailyhunt', 'jaihindnewspaper.com': 'Jai Hind',
    'matribhumisamachar.com': 'Matribhumi Samachar', 'jantaserishta.com': 'Janta Se Rishta', 'royalharbinger.com': 'Royal Harbinger',
    'pressnote.in': 'Press Note', 'cgsandesh.com': 'CG Sandesh', 'amritsandesh.com': 'Amrit Sandesh', 'asr24.news': 'ASR24 News',
    'chhattisgarh-24-news.com': 'Chhattisgarh 24 News', 'chhattisgarh-times.com': 'Chhattisgarh Times', 'mbnews7.in': 'MB News 7',
    'swarajvani.com': 'Swaraj Vani', 'liveaaryaavart.com': 'Live Aaryaavart', 'pradeshprakash.com': 'Pradesh Prakash',
    'sandhyadesh.com': 'Sandhya Desh', 'republicnewstoday.com': 'Republic News Today', 'higujarat.com': 'Hi Gujarat',
    'samacharsansaar.com': 'Samachar Sansaar', 'newswiregujarat.com': 'Newswire Gujarat', 'abhaytimes.com': 'Abhay Times',
    'bharatmirror.com': 'Bharat Mirror', 'businesspatra.com': 'Business Patra', 'gujarathulchul.com': 'Gujarat Hulchul',
    'gujaratupdatenews.in': 'Gujarat Update News', 'gujjureporter.com': 'Gujju Reporter', 'jodost.com': 'Jo Dost',
    'khabaramdavad.com': 'Khabar Amdavad', 'suratchannel.in': 'Surat Channel', 'suratsocial.com': 'Surat Social',
    'thankyougujarat.com': 'Thank You Gujarat', 'vadodara12.com': 'Vadodara 12', 'vapiexpress.com': 'Vapi Express',
    'voiceofsurat.com': 'Voice of Surat',
}


def outlet(u):
    host = urlparse(u).hostname.removeprefix('www.').removeprefix('m.')
    for k, v in PRETTY.items():
        if host == k or host.endswith('.' + k) or host == k.split('.', 1)[-1] and k.startswith('gujarati.'):
            return v
    return PRETTY.get(host, host.split('.')[0].replace('-', ' ').title())


def online_for(city):
    keys = ['borivali', 'gujarati'] if city == 'mumbai' else [city]
    seen, out = set(), []
    for k in keys:
        for u in cov[k]['urls']:
            if 'google.com/search' in u:
                continue
            name = outlet(u)
            if name == 'Dailyhunt':
                name = 'Dailyhunt · ' + ('Satya Day' if 'satya' in u else 'Pratahkal')
            if u in seen:
                continue
            seen.add(u)
            out.append((name, u))
    return sorted(out, key=lambda x: x[0].lower())


e = html.escape
print_total = sum(len(v['atts']) for v in cov.values())
online = {c: online_for(c) for c, *_ in CITIES if c in cov or c == 'mumbai'}
online_total = sum(len(v) for v in online.values()) + len(national)
city_label = {c: l for c, l, _ in CITIES}

# ---------- markup ----------
chips = ['<button class="kp-chip is-active" data-city="all" aria-pressed="true">All cities</button>'] + [
    f'<button class="kp-chip" data-city="{c}" aria-pressed="false">{e(l.split(" · ")[0])}</button>' for c, l, _ in CITIES]

CLIPS.sort(key=lambda c: c[4] != 'English')
NOTES = json.loads((ROOT / 'data/clip_notes.json').read_text(encoding='utf-8'))
missing = [c[0] for c in CLIPS if c[0] not in NOTES]
assert not missing, f'no description for {missing}'
from PIL import Image
cards = []
for i, (f, pub, city, date, lang, gist, wide) in enumerate(CLIPS):
    w, h = Image.open(ROOT / 'clippings' / f).size
    ar = w / h
    cls = ' kp-clip--wide' if (wide or ar > 1.15) else ''
    if ar > 2: cls += ' kp-clip--strip'
    cards.append(f'''<li class="kp-clip{cls}" data-city="{city}">
  <button class="kp-clip__btn" data-i="{i}" aria-label="Open clipping: {e(pub)}, {e(city_label[city])}">
    <span class="kp-clip__paper"><img src="clippings/{f}" alt="{e(pub)} clipping: {e(gist)}" loading="lazy"></span>
    <span class="kp-clip__meta"><span class="kp-clip__pub">{e(city_label[city].split(' · ')[0])}</span><span class="kp-clip__tag">{e(lang)}</span></span>
    <span class="kp-clip__gist">{e(gist)}</span>
    <span class="kp-clip__date">{e(pub)} · {e(date)}</span>
  </button>
</li>''')

cur = json.loads((ROOT / 'data/curated.json').read_text(encoding='utf-8'))
ARROW = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M3 9l6-6M4 3h5v5" fill="none" stroke="currentColor" stroke-width="1.2"/></svg>'


def card(url, title, date=None, logo=None, alt=None, pub=None, also=(), city=None):
    head = (f'<span class="kp-nat__logo"><img src="{e(logo)}" alt="{e(alt)}" loading="lazy"></span>' if logo
            else f'<span class="kp-nat__pub">{e(pub)}</span>')
    meta = ' · '.join(x for x in (city, date) if x)
    also_html = ''
    if also:
        also_html = '<p class="kp-nat__also">Also in ' + ', '.join(
            f'<a href="{e(u)}" target="_blank" rel="noopener">{e(n)}</a>' for n, u in also) + '</p>'
    return f'''<li class="kp-nat__card"><a class="kp-nat__main" href="{e(url)}" target="_blank" rel="noopener">
  {head}{f'<span class="kp-nat__date">{e(meta)}</span>' if meta else ''}
  <span class="kp-nat__title">{e(title)}</span>
  <span class="kp-nat__cta">Read article</span></a>{also_html}</li>'''


# national & trade: client's existing cards (syndicated ANI release folded into one), plus vetted additions
synd = cur['featured_syndicated']
lead = next(c for c in national if c['alt'] == synd['lead'])
folded = [(c['alt'], c['url']) for c in national if c['alt'] in synd['fold']] + [tuple(x) for x in synd['extra']]
nat = []
edits_existing = [c for c in national if c['alt'] in cur.get('edits_from_existing', [])]
for c in national:
    if c['alt'] in synd['fold'] or c in edits_existing:
        continue
    nat.append(card(c['url'], c['title'], c['date'], c['logo'], c['alt'], also=folded if c is lead else ()))
for c in cur['featured_add']:
    nat.append(card(c['url'], c['title'], c['date'], logo=c.get('logo'), alt=c['pub'], pub=c['pub'], also=[tuple(x) for x in c.get('also', [])]))

# gifting guides, style roundups, brand-partner pieces: shown apart from press
edits = [card(c['url'], c['title'], c['date'], logo=c.get('logo'), alt=c['pub'], pub=c['pub'], also=[tuple(x) for x in c.get('also', [])]) for c in cur['edits']]
edits += [card(c['url'], c['title'], c['date'], c['logo'], c['alt']) for c in edits_existing]

CITY_NAME = {'nashik': 'Nashik', 'bhilai': 'Bhilai', 'jabalpur': 'Jabalpur', 'bilaspur': 'Bilaspur', 'mumbai': 'Mumbai',
             'indore': 'Indore', 'gurgaon': 'Gurgaon', 'pune': 'Pune'}
web = [card(o['url'], o['title'], o['date'], logo=o.get('logo'), alt=o['pub'], pub=o['pub'], also=[tuple(x) for x in o.get('also', [])], city=CITY_NAME[o['city']])
       for o in cur['online']]

clip_data = json.dumps([dict(src=f'clippings/{f}', pub=p, city=city_label[c].split(' · ')[0], date=d, lang=l, gist=g, desc=NOTES[f]['desc'], url=NOTES[f].get('url', '')) for f, p, c, d, l, g, _ in CLIPS], ensure_ascii=False).replace('</', '<\\/')

SECTION = f'''<section id="keemti-press-redesign" class="shopify-section">
<style>
#kp{{--kp-green:#22381f;--kp-green-2:#2f4a2a;--kp-gold:#b39a6b;--kp-taupe:#8a8170;--kp-line:#e7e2d8;--kp-cream:#fcf8f5;--kp-ink:#2b2b2b;color:var(--kp-ink);background:#fff}}
#kp *{{box-sizing:border-box}}
#kp .kp-wrap{{max-width:1200px;margin:0 auto;padding:0 20px}}
#kp .kp-h{{font-family:var(--sweet-gothic-font)!important;font-weight:var(--font-weight-regular);text-transform:uppercase;letter-spacing:2px;color:var(--kp-green);text-align:center;margin:0 0 32px;font-size:26px;line-height:32px}}
#kp .kp-h em{{font-family:var(--rl-limo-font);font-weight:var(--font-weight-regular);font-style:italic;text-transform:lowercase}}
/* sections */
#kp .kp-sec{{padding:64px 0}}
#kp .kp-sec--first{{padding-top:56px}}
#kp .kp-sec--alt{{background:var(--kp-cream);border-top:1px solid var(--kp-line);border-bottom:1px solid var(--kp-line)}}
/* chips */
#kp .kp-chips{{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin:0 0 36px}}
#kp .kp-chip{{font:inherit;font-size:11px;letter-spacing:2px;text-transform:uppercase;padding:10px 16px;border:1px solid var(--kp-line);background:#fff;color:var(--kp-green);cursor:pointer;transition:.2s;border-radius:0}}
#kp .kp-chip:hover{{border-color:var(--kp-green)}}
#kp .kp-chip.is-active{{background:var(--kp-green);border-color:var(--kp-green);color:#fff}}
/* clippings wall */
#kp .kp-wall{{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(4,1fr);grid-auto-flow:dense;gap:22px}}
#kp .kp-clip{{margin:0;padding:0}}
#kp .kp-clip--wide{{grid-column:span 2}}
#kp .kp-clip[hidden]{{display:none}}
#kp .kp-clip__btn{{all:unset;box-sizing:border-box;cursor:zoom-in;display:flex;flex-direction:column;height:100%;width:100%;background:#fff;border:1px solid var(--kp-line);padding:14px;transition:box-shadow .25s,transform .25s}}
#kp .kp-clip__btn:hover,#kp .kp-clip__btn:focus-visible{{box-shadow:0 14px 34px -18px rgba(34,56,31,.45);transform:translateY(-3px)}}
#kp .kp-clip__btn:focus-visible{{outline:2px solid var(--kp-green);outline-offset:2px}}
#kp .kp-clip__paper{{display:block;aspect-ratio:4/5;overflow:hidden;background:#f6f2ea;position:relative}}
#kp .kp-clip--wide .kp-clip__paper{{aspect-ratio:16/10}}
#kp .kp-clip--strip .kp-clip__paper{{display:flex;align-items:center;padding:6%}}
#kp .kp-clip--strip .kp-clip__paper img{{height:auto!important;object-fit:contain!important}}
#kp .kp-clip__paper img{{width:100%;height:100%;object-fit:cover;object-position:top center;display:block;filter:sepia(.12) contrast(1.02);transition:transform .5s}}
#kp .kp-clip__btn:hover img{{transform:scale(1.03)}}
#kp .kp-clip__meta{{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-top:14px}}
#kp .kp-clip__pub{{font-family:var(--sweet-gothic-font)!important;font-weight:var(--font-weight-regular);font-size:15px;letter-spacing:2px;text-transform:uppercase;color:var(--kp-green)}}
#kp .kp-clip__tag{{font-size:10px;letter-spacing:1.5px;text-transform:uppercase;color:var(--kp-taupe);border:1px solid var(--kp-line);padding:3px 7px;white-space:nowrap}}
#kp .kp-clip__gist{{font-size:13px;line-height:1.5;color:#444;margin-top:8px;flex:1}}
#kp .kp-clip__date{{font-size:11px;letter-spacing:1.5px;text-transform:uppercase;color:var(--kp-taupe);margin-top:10px}}
/* national */
#kp .kp-nat{{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:20px}}
#kp .kp-nat__card{{display:flex;flex-direction:column;background:#fff;border:1px solid var(--kp-line);transition:border-color .2s}}
#kp .kp-nat__card:hover{{border-color:var(--kp-green)}}
#kp .kp-nat__main{{display:flex;flex-direction:column;flex:1;padding:24px 22px;text-decoration:none;color:inherit}}
#kp .kp-nat__pub{{height:28px;margin-bottom:16px;display:flex;align-items:center;font-size:13px;letter-spacing:2px;text-transform:uppercase;color:var(--kp-green);font-weight:600}}
#kp .kp-nat__also{{margin:-8px 22px 20px;padding-top:12px;border-top:1px solid var(--kp-line);font-size:12px;line-height:1.6;color:var(--kp-taupe);letter-spacing:.3px}}
#kp .kp-nat__also a{{color:var(--kp-green);text-decoration:underline;text-underline-offset:3px}}
#kp .kp-nat__logo{{height:28px;margin-bottom:16px;display:flex;align-items:center}}
#kp .kp-nat__logo img{{height:100%;width:auto;max-width:150px;object-fit:contain}}
#kp .kp-nat__date{{font-size:11px;letter-spacing:1.5px;text-transform:uppercase;color:var(--kp-taupe);margin-bottom:8px}}
#kp .kp-nat__title{{font-size:16px;line-height:1.35;letter-spacing:.5px;color:var(--kp-green);flex:1}}
#kp .kp-nat__cta{{margin-top:16px;font-size:11px;letter-spacing:2px;text-transform:uppercase;color:var(--kp-ink);text-decoration:underline;text-underline-offset:4px}}
/* online by city */
#kp .kp-web{{max-width:900px;margin:0 auto}}
#kp .kp-web__city{{border-top:1px solid var(--kp-line)}}
#kp .kp-web__city:last-child{{border-bottom:1px solid var(--kp-line)}}
#kp .kp-web__city[hidden]{{display:none}}
#kp .kp-web__city summary{{list-style:none;cursor:pointer;display:grid;grid-template-columns:1fr auto 20px;align-items:center;gap:6px 16px;padding:20px 4px}}
#kp .kp-web__city summary::-webkit-details-marker{{display:none}}
#kp .kp-web__city summary::after{{content:"+";font-size:20px;color:var(--kp-green);grid-column:3;grid-row:1/span 2;text-align:center}}
#kp .kp-web__city[open] summary::after{{content:"–"}}
#kp .kp-web__name{{font-family:var(--sweet-gothic-font);font-size:16px;letter-spacing:1.5px;text-transform:uppercase;color:var(--kp-green)}}
#kp .kp-web__note{{grid-column:1;font-size:12px;color:var(--kp-taupe);letter-spacing:.5px}}
#kp .kp-web__count{{grid-column:2;grid-row:1/span 2;font-size:11px;letter-spacing:1.5px;text-transform:uppercase;color:var(--kp-taupe)}}
#kp .kp-web__city ul{{list-style:none;margin:0;padding:0 4px 22px;display:grid;grid-template-columns:repeat(3,1fr);gap:8px}}
#kp .kp-web__city a{{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:11px 14px;border:1px solid var(--kp-line);background:#fff;text-decoration:none;color:var(--kp-ink);font-size:13px;transition:.2s}}
#kp .kp-web__city a:hover{{border-color:var(--kp-green);color:var(--kp-green)}}
#kp .kp-web__city svg{{width:12px;height:12px;flex:none;color:var(--kp-taupe)}}
/* clipping viewer */
.kp-lb{{position:fixed;inset:0;z-index:2147483000;background:rgba(18,28,16,.94);display:none;align-items:center;justify-content:center;padding:40px}}
.kp-lb.is-open{{display:flex}}
.kp-lb *{{box-sizing:border-box}}
.kp-lb__x{{position:fixed;top:12px;right:16px;z-index:3;width:44px;height:44px;border:0;border-radius:50%;background:rgba(18,28,16,.55);color:#fff;font-size:30px;line-height:1;cursor:pointer}}
.kp-lb__box{{display:grid;grid-template-columns:minmax(0,1fr) 380px;width:100%;max-width:1280px;height:100%;max-height:860px;background:#fcf8f5;box-shadow:0 30px 80px rgba(0,0,0,.45)}}
.kp-lb__fig{{margin:0;min-height:0;display:flex;align-items:center;justify-content:center;background:#efe9df;padding:24px;overflow:hidden}}
.kp-lb__img{{width:100%;height:100%;object-fit:contain;filter:drop-shadow(0 10px 24px rgba(0,0,0,.18))}}
.kp-lb__panel{{display:flex;flex-direction:column;padding:44px 36px 28px;overflow-y:auto;color:#2b2b2b;font-family:var(--text-font-family)}}
.kp-lb__grip{{display:none}}
.kp-lb__city{{font-family:var(--sweet-gothic-font);font-weight:var(--font-weight-regular);font-size:22px;letter-spacing:2px;text-transform:uppercase;color:#22381f;margin:0 0 8px}}
.kp-lb__meta{{font-size:11px;letter-spacing:1.5px;text-transform:uppercase;color:#8a8170;margin:0 0 22px}}
.kp-lb__title{{font-family:var(--text-font-family);font-size:18px;line-height:1.4;font-weight:400;letter-spacing:.3px;color:#22381f;margin:0 0 14px}}
.kp-lb__desc{{font-size:14px;line-height:1.75;letter-spacing:.3px;color:#4a4a4a;margin:0 0 22px}}
.kp-lb__link{{align-self:flex-start;font-size:12px;letter-spacing:2px;text-transform:uppercase;color:#22381f;text-decoration:underline;text-underline-offset:4px}}
.kp-lb__link[hidden]{{display:none}}
.kp-lb__nav{{margin-top:auto;padding-top:28px;display:flex;align-items:center;justify-content:space-between;border-top:1px solid #e7e2d8}}
.kp-lb__nav button{{background:none;border:0;padding:8px 0;font:inherit;font-size:11px;letter-spacing:2px;text-transform:uppercase;color:#22381f;cursor:pointer}}
.kp-lb__count{{font-size:11px;letter-spacing:1.5px;color:#8a8170}}
@media (max-width:749px){{
.kp-lb{{padding:0;display:none;align-items:stretch}}
.kp-lb.is-open{{display:block}}
.kp-lb__box{{display:block;height:100%;max-height:none;overflow-y:auto;overscroll-behavior:contain;background:transparent;box-shadow:none;-webkit-overflow-scrolling:touch}}
.kp-lb__fig{{position:sticky;top:0;height:100vh;height:100svh;background:transparent;padding:64px 12px 170px}}
.kp-lb__panel{{position:relative;margin-top:-150px;min-height:85vh;min-height:85svh;overflow:visible;padding:56px 22px 28px;
  background:linear-gradient(to bottom,rgba(252,248,245,0) 0,rgba(252,248,245,.94) 40px,#fcf8f5 72px);}}
.kp-lb__grip{{display:block;position:absolute;top:44px;left:50%;width:36px;height:3px;margin-left:-18px;border-radius:2px;background:#cfc6b6}}
.kp-lb__city{{font-size:18px;margin-top:8px}}
.kp-lb__meta{{margin-bottom:16px}}
.kp-lb__title{{font-size:16px}}
}}
/* responsive */
@media (max-width:1024px){{#kp .kp-wall{{grid-template-columns:repeat(3,1fr)}}#kp .kp-web__city ul{{grid-template-columns:repeat(2,1fr)}}}}
@media (max-width:749px){{
#kp .kp-sec{{padding:44px 0}}
#kp .kp-chips{{flex-wrap:nowrap;overflow-x:auto;justify-content:flex-start;margin:0 -20px 24px;padding:0 20px 6px;scrollbar-width:none}}
#kp .kp-chips::-webkit-scrollbar{{display:none}}#kp .kp-chip{{flex:none}}
#kp .kp-wall{{grid-template-columns:repeat(2,1fr);gap:12px}}
#kp .kp-clip__btn{{padding:8px}}#kp .kp-clip__pub{{font-size:13px;letter-spacing:1.5px}}#kp .kp-clip__gist{{font-size:12px}}#kp .kp-clip__tag{{display:none}}
#kp .kp-web__city ul{{grid-template-columns:1fr}}
#kp .kp-nat{{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;scroll-padding-left:20px;gap:12px;margin:0 -20px;padding:0 20px 8px;scrollbar-width:none}}#kp .kp-nat::-webkit-scrollbar{{display:none}}#kp .kp-nat__card{{flex:0 0 78%;scroll-snap-align:start}}
#kp .kp-web__city summary{{grid-template-columns:1fr 20px}}#kp .kp-web__count{{grid-column:1;grid-row:auto}}
}}
</style>
<div id="kp">
  <section class="kp-sec kp-sec--first" aria-labelledby="kp-edit-h"><div class="kp-wrap">
    <h1 class="kp-h" id="kp-edit-h">Style <em>edits</em></h1>
    <ul class="kp-nat" role="list">{''.join(edits)}</ul>
  </div></section>

  <section class="kp-sec kp-sec--alt" aria-labelledby="kp-nat-h"><div class="kp-wrap">
    <h2 class="kp-h" id="kp-nat-h">As <em>featured</em> in</h2>
    <ul class="kp-nat" role="list">{''.join(nat)}</ul>
  </div></section>

  <section class="kp-sec" aria-labelledby="kp-web-h"><div class="kp-wrap">
    <h2 class="kp-h" id="kp-web-h">Online <em>coverage</em></h2>
    <ul class="kp-nat" role="list">{''.join(web)}</ul>
  </div></section>

  <section class="kp-sec kp-sec--alt" aria-labelledby="kp-print-h"><div class="kp-wrap">
    <h2 class="kp-h" id="kp-print-h">In the <em>spotlight</em></h2>
    <div class="kp-chips" role="group" aria-label="Filter by city">{''.join(chips)}</div>
    <ul class="kp-wall" role="list">{''.join(cards)}</ul>
  </div></section>

</div>
<div class="kp-lb" role="dialog" aria-modal="true" aria-labelledby="kp-lb-title">
  <button class="kp-lb__x" aria-label="Close">&times;</button>
  <div class="kp-lb__box">
    <figure class="kp-lb__fig"><img class="kp-lb__img" alt=""></figure>
    <div class="kp-lb__panel">
      <span class="kp-lb__grip" aria-hidden="true"></span>
      <p class="kp-lb__city"></p>
      <p class="kp-lb__meta"></p>
      <h3 class="kp-lb__title" id="kp-lb-title"></h3>
      <p class="kp-lb__desc"></p>
      <a class="kp-lb__link" target="_blank" rel="noopener" hidden>Read online</a>
      <div class="kp-lb__nav"><button class="kp-lb__prev">&#8249; Previous</button><span class="kp-lb__count"></span><button class="kp-lb__next">Next &#8250;</button></div>
    </div>
  </div>
</div>
<script>
(function(){{
  var CLIPS={clip_data};
  var root=document.getElementById('kp'), lb=document.querySelector('.kp-lb'), box=lb.querySelector('.kp-lb__box'), img=lb.querySelector('.kp-lb__img'), fig=lb.querySelector('.kp-lb__fig');
  var q=function(c){{return lb.querySelector(c)}}, F={{city:q('.kp-lb__city'),meta:q('.kp-lb__meta'),title:q('.kp-lb__title'),desc:q('.kp-lb__desc'),link:q('.kp-lb__link'),count:q('.kp-lb__count')}};
  document.body.appendChild(lb);
  var chips=root.querySelectorAll('.kp-chip'), clips=root.querySelectorAll('.kp-clip');
  var visible=[], cur=0, lastFocus=null;
  function filter(c){{
    chips.forEach(function(b){{var on=b.dataset.city===c;b.classList.toggle('is-active',on);b.setAttribute('aria-pressed',on)}});
    clips.forEach(function(li){{li.hidden=!(c==='all'||li.dataset.city===c)}});
  }}
  chips.forEach(function(b){{b.addEventListener('click',function(){{filter(b.dataset.city)}})}});
  function show(i){{cur=(i+visible.length)%visible.length;var d=CLIPS[visible[cur]];
    img.src=d.src;img.alt=d.pub+' clipping: '+d.gist;
    F.city.textContent=d.city;F.meta.textContent=d.pub+' · '+d.date+' · '+d.lang;F.title.textContent=d.gist;F.desc.textContent=d.desc;
    if(d.url){{F.link.href=d.url;F.link.hidden=false}}else{{F.link.hidden=true;F.link.removeAttribute('href')}}
    F.count.textContent=(cur+1)+' / '+visible.length;box.scrollTop=0;q('.kp-lb__panel').scrollTop=0}}
  function open(i){{visible=[].filter.call(clips,function(li){{return !li.hidden}}).map(function(li){{return +li.querySelector('button').dataset.i}});
    lastFocus=document.activeElement;show(visible.indexOf(i));lb.classList.add('is-open');document.documentElement.style.overflow='hidden';q('.kp-lb__x').focus()}}
  function close(){{lb.classList.remove('is-open');document.documentElement.style.overflow='';if(lastFocus)lastFocus.focus()}}
  root.querySelectorAll('.kp-clip__btn').forEach(function(b){{b.addEventListener('click',function(){{open(+b.dataset.i)}})}});
  q('.kp-lb__x').onclick=close;
  q('.kp-lb__prev').onclick=function(){{show(cur-1)}};
  q('.kp-lb__next').onclick=function(){{show(cur+1)}};
  lb.addEventListener('click',function(e){{if(e.target===lb)close()}});
  document.addEventListener('keydown',function(e){{if(!lb.classList.contains('is-open'))return;
    if(e.key==='Escape')close();if(e.key==='ArrowLeft')show(cur-1);if(e.key==='ArrowRight')show(cur+1)}});
  var sx=null,sy=null;fig.addEventListener('touchstart',function(e){{sx=e.touches[0].clientX;sy=e.touches[0].clientY}},{{passive:true}});
  fig.addEventListener('touchend',function(e){{if(sx===null)return;var dx=e.changedTouches[0].clientX-sx,dy=e.changedTouches[0].clientY-sy;
    if(Math.abs(dx)>50&&Math.abs(dx)>Math.abs(dy))show(cur+(dx<0?1:-1));sx=null}});
}})();
</script>
</section>'''

# ---------- splice into the live page ----------
i = src.find('<section id="shopify-section-template--21058689466434__press_wall"')
j = src.find('<div id="shopify-section-sections--21058681831490__section_header_dnCpDB"')
assert i > 0 and j > i
out = src[:i] + SECTION + src[j:]

# root-relative links and assets -> live site (keeps nav, footer links, CDN assets working off-domain)
out = re.sub(r'((?:href|src|action|data-src)=["\'])/(?!/)', r'\1https://keemtijewels.com/', out)
out = re.sub(r'(["\'\s,(])//keemtijewels\.com/', r'\1https://keemtijewels.com/', out)
out = re.sub(r'url\((["\']?)/(?!/)', r'url(\1https://keemtijewels.com/', out)
# canonical / robots: this is a preview, keep it out of search
out = re.sub(r'<link rel="canonical"[^>]*>', '<link rel="canonical" href="https://keemtijewels.com/pages/in-the-press">', out)
out = out.replace('<head>', '<head>\n<meta name="robots" content="noindex, nofollow">', 1)
# warm up Adobe Fonts so headings don't flash the fallback font on a cold load
PRELOAD = ('<link rel="preconnect" href="https://use.typekit.net" crossorigin>'
           '<link rel="preload" as="font" type="font/woff2" crossorigin href="https://use.typekit.net/af/d55503/00000000000000007735c77f/31/l?primer=7cdcb44be4a7db8877ffa5c0007b8dd865b3bbc383831fe2ea177f62257a9191&amp;fvd=n4&amp;v=3">'
           '<link rel="preload" as="font" type="font/woff2" crossorigin href="https://use.typekit.net/af/09c3e9/0000000000000000775a8e4f/31/l?primer=7cdcb44be4a7db8877ffa5c0007b8dd865b3bbc383831fe2ea177f62257a9191&amp;fvd=i4&amp;v=3">')
out = out.replace('<meta name="robots" content="noindex, nofollow">', '<meta name="robots" content="noindex, nofollow">' + PRELOAD, 1)

# Instafeed only loads on the shop's own domain; hide its empty block on the off-site preview
out = out.replace('</head>', '<style>.shopify-section:has(#insta-feed){display:none!important}</style></head>', 1)
# ---------- preview-only loading screen ----------
# Lives outside the press section (head + top of body), so copying the section markup never brings it along.
# Also guarded by hostname: it does nothing on keemtijewels.com, any *.myshopify.com store or Shopify theme preview.
LOADER_HEAD = '''<script>(function(){var h=location.hostname;
if(/(^|\\.)keemtijewels\\.com$|\\.myshopify\\.com$|\\.shopifypreview\\.com$/.test(h)||window.Shopify&&Shopify.designMode)return;
document.documentElement.className+=' kp-preview-loading';
function done(){var d=document.documentElement;if(d.className.indexOf('kp-preview-loading')<0)return;
d.className=d.className.replace(' kp-preview-loading',' kp-preview-loaded');
setTimeout(function(){d.className=d.className.replace(' kp-preview-loaded','')},600)}
var fonts=document.fonts?document.fonts.ready:Promise.resolve();
var page=new Promise(function(r){if(document.readyState==='complete')r();else window.addEventListener('load',r)});
Promise.all([fonts,page]).then(function(){setTimeout(done,250)});
setTimeout(done,4000);})();</script>
<style>
html.kp-preview-loading,html.kp-preview-loading body{overflow:hidden!important}
html.kp-preview-loading::before,html.kp-preview-loaded::before{content:"";position:fixed;inset:0;z-index:2147483646;background:rgb(55,76,34) url("https://keemtijewels.com/cdn/shop/files/Logo.png?v=1765173392&width=320") center calc(50% - 14px)/160px auto no-repeat;transition:opacity .5s ease}
html.kp-preview-loading::after,html.kp-preview-loaded::after{content:"";position:fixed;z-index:2147483647;left:50%;top:calc(50% + 26px);width:120px;height:1px;margin-left:-60px;background:linear-gradient(90deg,transparent 0,#f3ecdf 35%,#f3ecdf 55%,transparent 90%) rgba(243,236,223,.2);background-size:200% 100%;animation:kpBar 1.2s linear infinite;transition:opacity .5s ease}
html.kp-preview-loaded::before,html.kp-preview-loaded::after{opacity:0;pointer-events:none}
@keyframes kpBar{from{background-position:100% 0}to{background-position:-100% 0}}
@media (prefers-reduced-motion:reduce){html.kp-preview-loading::after{animation:none}}
</style>'''
LOADER_BODY = ('<div id="kp-preview-loader" aria-hidden="true">'
               '<img src="https://keemtijewels.com/cdn/shop/files/Logo.png?v=1765173392&amp;width=320" alt="">'
               '<span></span></div>')
out = out.replace('</head>', LOADER_HEAD + '</head>', 1)

(ROOT / 'index.html').write_text(out, encoding='utf-8')
print('ok', len(out), 'clips', len(CLIPS), 'print', print_total, 'online', online_total)
for c in online: print(c, len(online[c]), [n for n, _ in online[c]][:6])
