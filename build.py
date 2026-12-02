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
online = {c: online_for(c) for c, *_ in CITIES}
online_total = sum(len(v) for v in online.values()) + len(national)
city_label = {c: l for c, l, _ in CITIES}

# ---------- markup ----------
chips = ['<button class="kp-chip is-active" data-city="all" aria-pressed="true">All cities</button>'] + [
    f'<button class="kp-chip" data-city="{c}" aria-pressed="false">{e(l.split(" · ")[0])}</button>' for c, l, _ in CITIES]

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
    <span class="kp-clip__meta"><span class="kp-clip__pub">{e(pub)}</span><span class="kp-clip__tag">{e(lang)}</span></span>
    <span class="kp-clip__gist">{e(gist)}</span>
    <span class="kp-clip__date">{e(city_label[city].split(' · ')[0])} · {e(date)}</span>
  </button>
</li>''')

nat = []
for c in national:
    nat.append(f'''<li class="kp-nat__card"><a href="{e(c['url'])}" target="_blank" rel="noopener">
  <span class="kp-nat__logo"><img src="{e(c['logo'])}" alt="{e(c['alt'])}" loading="lazy"></span>
  {f'<span class="kp-nat__date">{e(c["date"])}</span>' if c['date'] else ''}
  <span class="kp-nat__title">{e(c['title'])}</span>
  <span class="kp-nat__cta">Read article</span></a></li>''')

web = []
for c, l, note in CITIES:
    links = ''.join(f'<li><a href="{e(u)}" target="_blank" rel="noopener"><span>{e(n)}</span><svg viewBox="0 0 12 12" aria-hidden="true"><path d="M3 9l6-6M4 3h5v5" fill="none" stroke="currentColor" stroke-width="1.2"/></svg></a></li>' for n, u in online[c])
    web.append(f'''<details class="kp-web__city" data-city="{c}"{' open' if c in ('nashik',) else ''}>
  <summary><span class="kp-web__name">{e(l)}</span><span class="kp-web__note">{e(note)}</span><span class="kp-web__count">{len(online[c])} {'story' if len(online[c]) == 1 else 'stories'} · {len(cov['borivali']['atts']) + 1 if c == 'mumbai' else len(cov[c]['atts'])} in print</span></summary>
  <ul>{links}</ul>
</details>''')

clip_data = json.dumps([dict(src=f'clippings/{f}', pub=p, city=city_label[c], date=d, lang=l, gist=g) for f, p, c, d, l, g, _ in CLIPS], ensure_ascii=False)

SECTION = f'''<section id="keemti-press-redesign" class="shopify-section">
<style>
#kp{{--kp-green:#22381f;--kp-green-2:#2f4a2a;--kp-gold:#b39a6b;--kp-taupe:#8a8170;--kp-line:#e7e2d8;--kp-cream:#fcf8f5;--kp-ink:#2b2b2b;color:var(--kp-ink);background:#fff}}
#kp *{{box-sizing:border-box}}
#kp .kp-wrap{{max-width:1200px;margin:0 auto;padding:0 20px}}
#kp .kp-eyebrow{{font-family:var(--sweet-gothic-font);font-size:12px;letter-spacing:4px;text-transform:uppercase;color:var(--kp-taupe);text-align:center;margin:0 0 12px}}
#kp .kp-h{{font-family:var(--sweet-gothic-font)!important;font-weight:var(--font-weight-regular);text-transform:uppercase;letter-spacing:2px;color:var(--kp-green);text-align:center;margin:0 0 14px;font-size:26px;line-height:1.25}}
#kp .kp-h em{{font-family:var(--rl-limo-font);text-transform:lowercase;font-style:normal;letter-spacing:0;font-size:1.25em;color:var(--kp-gold)}}
#kp .kp-lede{{text-align:center;max-width:620px;margin:0 auto;font-size:14px;line-height:1.7;letter-spacing:.5px;color:#6b6b6b}}
/* hero */
#kp .kp-hero{{padding:60px 0 40px;background:var(--kp-cream);border-bottom:1px solid var(--kp-line)}}
#kp .kp-hero .kp-h{{font-size:34px}}
/* stats */
#kp .kp-stats{{background:var(--kp-green);color:#f3ecdf}}
#kp .kp-stats ul{{list-style:none;margin:0 auto;padding:26px 20px;max-width:1200px;display:grid;grid-template-columns:repeat(4,1fr);gap:12px}}
#kp .kp-stats li{{text-align:center;border-left:1px solid rgba(243,236,223,.18)}}
#kp .kp-stats li:first-child{{border-left:0}}
#kp .kp-stats b{{display:block;font-family:var(--sweet-gothic-font);font-weight:400;font-size:30px;letter-spacing:1px;color:#fff}}
#kp .kp-stats span{{font-size:11px;letter-spacing:2.5px;text-transform:uppercase;color:#cfc3a8}}
/* sections */
#kp .kp-sec{{padding:64px 0}}
#kp .kp-sec--alt{{background:var(--kp-cream);border-top:1px solid var(--kp-line);border-bottom:1px solid var(--kp-line)}}
#kp .kp-sec .kp-lede{{margin-bottom:32px}}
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
#kp .kp-clip__btn:focus-visible{{outline:2px solid var(--kp-gold);outline-offset:2px}}
#kp .kp-clip__paper{{display:block;aspect-ratio:4/5;overflow:hidden;background:#f6f2ea;position:relative}}
#kp .kp-clip--wide .kp-clip__paper{{aspect-ratio:16/10}}
#kp .kp-clip--strip .kp-clip__paper{{display:flex;align-items:center;padding:6%}}
#kp .kp-clip--strip .kp-clip__paper img{{height:auto!important;object-fit:contain!important}}
#kp .kp-clip__paper img{{width:100%;height:100%;object-fit:cover;object-position:top center;display:block;filter:sepia(.12) contrast(1.02);transition:transform .5s}}
#kp .kp-clip__btn:hover img{{transform:scale(1.03)}}
#kp .kp-clip__meta{{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-top:14px}}
#kp .kp-clip__pub{{font-family:var(--sweet-gothic-font);font-size:14px;letter-spacing:1px;text-transform:uppercase;color:var(--kp-green)}}
#kp .kp-clip__tag{{font-size:10px;letter-spacing:1.5px;text-transform:uppercase;color:var(--kp-taupe);border:1px solid var(--kp-line);padding:3px 7px;white-space:nowrap}}
#kp .kp-clip__gist{{font-size:13px;line-height:1.5;color:#444;margin-top:8px;flex:1}}
#kp .kp-clip__date{{font-size:11px;letter-spacing:1.5px;text-transform:uppercase;color:var(--kp-taupe);margin-top:10px}}
#kp .kp-note{{text-align:center;font-size:12px;color:var(--kp-taupe);margin:28px 0 0;letter-spacing:.5px}}
/* national */
#kp .kp-nat{{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:20px}}
#kp .kp-nat__card a{{display:flex;flex-direction:column;height:100%;padding:24px 22px;background:#fff;border:1px solid var(--kp-line);text-decoration:none;color:inherit;transition:border-color .2s}}
#kp .kp-nat__card a:hover{{border-color:var(--kp-green)}}
#kp .kp-nat__logo{{height:28px;margin-bottom:16px;display:flex;align-items:center}}
#kp .kp-nat__logo img{{height:100%;width:auto;max-width:150px;object-fit:contain}}
#kp .kp-nat__date{{font-size:11px;letter-spacing:1.5px;text-transform:uppercase;color:var(--kp-taupe);margin-bottom:8px}}
#kp .kp-nat__title{{font-size:15px;line-height:1.45;color:var(--kp-green);flex:1}}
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
#kp .kp-web__name{{font-family:var(--sweet-gothic-font);font-size:17px;letter-spacing:1.5px;text-transform:uppercase;color:var(--kp-green)}}
#kp .kp-web__note{{grid-column:1;font-size:12px;color:var(--kp-taupe);letter-spacing:.5px}}
#kp .kp-web__count{{grid-column:2;grid-row:1/span 2;font-size:11px;letter-spacing:1.5px;text-transform:uppercase;color:var(--kp-taupe)}}
#kp .kp-web__city ul{{list-style:none;margin:0;padding:0 4px 22px;display:grid;grid-template-columns:repeat(3,1fr);gap:8px}}
#kp .kp-web__city a{{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:11px 14px;border:1px solid var(--kp-line);background:#fff;text-decoration:none;color:var(--kp-ink);font-size:13px;transition:.2s}}
#kp .kp-web__city a:hover{{border-color:var(--kp-green);color:var(--kp-green)}}
#kp .kp-web__city svg{{width:12px;height:12px;flex:none;color:var(--kp-gold)}}
/* cta */
#kp .kp-cta{{text-align:center;padding:56px 20px;background:var(--kp-green);color:#f3ecdf}}
#kp .kp-cta .kp-h{{color:#fff}}
#kp .kp-cta p{{max-width:560px;margin:0 auto 24px;font-size:14px;line-height:1.7;color:#d9cfb9}}
#kp .kp-btn{{display:inline-block;padding:14px 30px;border:1px solid #f3ecdf;color:#fff;text-decoration:none;font-size:12px;letter-spacing:2.5px;text-transform:uppercase;transition:.2s}}
#kp .kp-btn:hover{{background:#f3ecdf;color:var(--kp-green)}}
#kp .kp-btn--solid{{background:#f3ecdf;color:var(--kp-green);margin-right:10px}}
#kp .kp-btn--solid:hover{{background:transparent;color:#fff}}
/* lightbox */
.kp-lb{{position:fixed;inset:0;z-index:2147483000;background:rgba(18,28,16,.94);display:none;flex-direction:column;align-items:center;justify-content:center;padding:56px 64px 24px}}
.kp-lb.is-open{{display:flex}}
.kp-lb__img{{max-width:100%;max-height:calc(100vh - 170px);object-fit:contain;background:#fff;box-shadow:0 20px 60px rgba(0,0,0,.5)}}
.kp-lb__cap{{color:#f3ecdf;text-align:center;margin-top:16px;max-width:760px;font-size:14px;line-height:1.5}}
.kp-lb__cap b{{font-family:var(--sweet-gothic-font);font-weight:400;letter-spacing:1.5px;text-transform:uppercase;display:block;color:#fff;font-size:16px}}
.kp-lb__cap small{{display:block;color:#cfc3a8;letter-spacing:1.5px;text-transform:uppercase;font-size:11px;margin-top:6px}}
.kp-lb button{{position:absolute;background:none;border:0;color:#fff;cursor:pointer;font-size:34px;line-height:1;padding:10px;opacity:.85}}
.kp-lb button:hover{{opacity:1}}
.kp-lb__x{{top:10px;right:16px}}
.kp-lb__prev{{left:10px;top:50%;transform:translateY(-50%)}}
.kp-lb__next{{right:10px;top:50%;transform:translateY(-50%)}}
/* responsive */
@media (max-width:1024px){{#kp .kp-wall{{grid-template-columns:repeat(3,1fr)}}#kp .kp-web__city ul{{grid-template-columns:repeat(2,1fr)}}}}
@media (max-width:749px){{
#kp .kp-hero{{padding:40px 0 28px}}#kp .kp-hero .kp-h{{font-size:24px}}#kp .kp-h{{font-size:21px}}
#kp .kp-stats ul{{grid-template-columns:repeat(2,1fr);row-gap:20px;padding:22px 16px}}
#kp .kp-stats li:nth-child(3){{border-left:0}}#kp .kp-stats b{{font-size:24px}}
#kp .kp-sec{{padding:44px 0}}
#kp .kp-chips{{flex-wrap:nowrap;overflow-x:auto;justify-content:flex-start;margin:0 -20px 24px;padding:0 20px 6px;scrollbar-width:none}}
#kp .kp-chips::-webkit-scrollbar{{display:none}}#kp .kp-chip{{flex:none}}
#kp .kp-wall{{grid-template-columns:repeat(2,1fr);gap:12px}}
#kp .kp-clip__btn{{padding:8px}}#kp .kp-clip__pub{{font-size:12px}}#kp .kp-clip__gist{{font-size:12px}}#kp .kp-clip__tag{{display:none}}
#kp .kp-web__city ul{{grid-template-columns:1fr}}
#kp .kp-nat{{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;scroll-padding-left:20px;gap:12px;margin:0 -20px;padding:0 20px 8px;scrollbar-width:none}}#kp .kp-nat::-webkit-scrollbar{{display:none}}#kp .kp-nat__card{{flex:0 0 78%;scroll-snap-align:start}}
#kp .kp-web__city summary{{grid-template-columns:1fr 20px}}#kp .kp-web__count{{grid-column:1;grid-row:auto}}
#kp .kp-btn{{display:block;margin:0 0 10px!important}}
.kp-lb{{padding:52px 8px 16px}}.kp-lb__prev,.kp-lb__next{{top:auto!important;bottom:8px;transform:none!important}}
}}
</style>
<div id="kp">
  <div class="kp-hero"><div class="kp-wrap">
    <p class="kp-eyebrow">Keemti in the news</p>
    <h1 class="kp-h">In the <em>spotlight</em></h1>
    <p class="kp-lede">From our first Mumbai store to new doors in Nashik, Bhavnagar and Jaipur, here is what India's newspapers, trade titles and news sites are saying about Keemti's lab-grown diamond jewellery.</p>
  </div></div>
  <div class="kp-stats"><ul>
    <li><b>{len(CITIES)}</b><span>Store launches covered</span></li>
    <li><b>{print_total}+</b><span>Newspaper clippings</span></li>
    <li><b>{online_total}+</b><span>Online stories</span></li>
    <li><b>4</b><span>Languages</span></li>
  </ul></div>

  <section class="kp-sec" aria-labelledby="kp-print-h"><div class="kp-wrap">
    <p class="kp-eyebrow">From the newsstand</p>
    <h2 class="kp-h" id="kp-print-h">Making <em>headlines</em></h2>
    <p class="kp-lede">Front-page and city-page coverage of every store opening, in English, Hindi, Marathi and Gujarati. Tap a clipping to read it in full.</p>
    <div class="kp-chips" role="group" aria-label="Filter by city">{''.join(chips)}</div>
    <ul class="kp-wall" role="list">{''.join(cards)}</ul>
    <p class="kp-note">A selection of {len(CLIPS)} of the {print_total}+ clippings from our launch coverage.</p>
  </div></section>

  <section class="kp-sec kp-sec--alt" aria-labelledby="kp-nat-h"><div class="kp-wrap">
    <p class="kp-eyebrow">National &amp; trade press</p>
    <h2 class="kp-h" id="kp-nat-h">As <em>featured</em> in</h2>
    <p class="kp-lede">Business, retail and jewellery titles on the Keemti story.</p>
    <ul class="kp-nat" role="list">{''.join(nat)}</ul>
  </div></section>

  <section class="kp-sec" aria-labelledby="kp-web-h"><div class="kp-wrap">
    <p class="kp-eyebrow">Across the web</p>
    <h2 class="kp-h" id="kp-web-h">Online <em>coverage</em> by city</h2>
    <p class="kp-lede">Regional news sites and wire stories from each launch.</p>
    <div class="kp-web">{''.join(web)}</div>
  </div></section>

  <div class="kp-cta">
    <h2 class="kp-h">Visit a <em>Keemti</em> store</h2>
    <p>Certified lab-grown diamond jewellery in 14K gold and 925 silver, with lifetime buyback and exchange.</p>
    <a class="kp-btn kp-btn--solid" href="https://keemtijewels.com/pages/our-stores">Find a store</a><a class="kp-btn" href="https://keemtijewels.com/collections/all">Shop the collection</a>
  </div>
</div>
<div class="kp-lb" role="dialog" aria-modal="true" aria-label="Clipping viewer">
  <button class="kp-lb__x" aria-label="Close">&times;</button>
  <button class="kp-lb__prev" aria-label="Previous clipping">&#8249;</button>
  <img class="kp-lb__img" alt="">
  <div class="kp-lb__cap"></div>
  <button class="kp-lb__next" aria-label="Next clipping">&#8250;</button>
</div>
<script>
(function(){{
  var CLIPS={clip_data};
  var root=document.getElementById('kp'), lb=document.querySelector('.kp-lb'), img=lb.querySelector('img'), cap=lb.querySelector('.kp-lb__cap');
  document.body.appendChild(lb);
  var chips=root.querySelectorAll('.kp-chip'), clips=root.querySelectorAll('.kp-clip'), cities=root.querySelectorAll('.kp-web__city');
  var visible=[], cur=0, lastFocus=null;
  function filter(c){{
    chips.forEach(function(b){{var on=b.dataset.city===c;b.classList.toggle('is-active',on);b.setAttribute('aria-pressed',on)}});
    clips.forEach(function(li){{li.hidden=!(c==='all'||li.dataset.city===c)}});
    cities.forEach(function(d){{d.hidden=!(c==='all'||d.dataset.city===c); if(c!=='all'&&d.dataset.city===c) d.open=true}});
  }}
  chips.forEach(function(b){{b.addEventListener('click',function(){{filter(b.dataset.city)}})}});
  function show(i){{cur=(i+visible.length)%visible.length;var d=CLIPS[visible[cur]];img.src=d.src;img.alt=d.pub+' clipping';
    cap.innerHTML='<b>'+d.pub+'</b>'+d.gist+'<small>'+d.city+' · '+d.date+' · '+d.lang+'</small>'}}
  function open(i){{visible=[].filter.call(clips,function(li){{return !li.hidden}}).map(function(li){{return +li.querySelector('button').dataset.i}});
    lastFocus=document.activeElement;show(visible.indexOf(i));lb.classList.add('is-open');document.documentElement.style.overflow='hidden';lb.querySelector('.kp-lb__x').focus()}}
  function close(){{lb.classList.remove('is-open');document.documentElement.style.overflow='';if(lastFocus)lastFocus.focus()}}
  root.querySelectorAll('.kp-clip__btn').forEach(function(b){{b.addEventListener('click',function(){{open(+b.dataset.i)}})}});
  lb.querySelector('.kp-lb__x').onclick=close;
  lb.querySelector('.kp-lb__prev').onclick=function(){{show(cur-1)}};
  lb.querySelector('.kp-lb__next').onclick=function(){{show(cur+1)}};
  lb.addEventListener('click',function(e){{if(e.target===lb)close()}});
  document.addEventListener('keydown',function(e){{if(!lb.classList.contains('is-open'))return;
    if(e.key==='Escape')close();if(e.key==='ArrowLeft')show(cur-1);if(e.key==='ArrowRight')show(cur+1)}});
  var sx=null;lb.addEventListener('touchstart',function(e){{sx=e.touches[0].clientX}},{{passive:true}});
  lb.addEventListener('touchend',function(e){{if(sx===null)return;var dx=e.changedTouches[0].clientX-sx;if(Math.abs(dx)>50)show(cur+(dx<0?1:-1));sx=null}});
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

# Instafeed only loads on the shop's own domain; hide its empty block on the off-site preview
out = out.replace('</head>', '<style>.shopify-section:has(#insta-feed){display:none!important}</style></head>', 1)
(ROOT / 'index.html').write_text(out, encoding='utf-8')
print('ok', len(out), 'clips', len(CLIPS), 'print', print_total, 'online', online_total)
for c in online: print(c, len(online[c]), [n for n, _ in online[c]][:6])
