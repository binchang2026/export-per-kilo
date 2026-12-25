#!/usr/bin/env python3
"""出口一公斤：歐盟統計局的進口金額 ÷ 重量，算出台灣貨在歐洲一公斤賣多少，和中國等國比。輸出 _site/。"""
import csv, html, io, json, os, re, shutil, statistics, sys, time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
SITE = 'https://binchang2026.github.io/export-per-kilo/'; OUT = '_site'; KEY = 'b1f3c07e5d924a6e8a40c2d97e61fb35'
E = lambda s: html.escape(str(s), quote=True)
GROUPS = [('五金工具', '五', '#C8371B'), ('金屬件', '金', '#1D4E9E'), ('機械', '機', '#1F6B45'), ('車與運動', '車', '#7A2648'), ('塑膠布料家居', '塑', '#8A5A00'), ('電機醫材', '電', '#4A5563')]
P = [('7318', '螺絲', '螺絲、螺帽與扣件', 'fasteners', 0), ('8204', '扳手', '扳手與套筒', 'wrenches', 0), ('8205', '工具', '手工具', 'hand-tools', 0), ('8206', '套組', '工具套組', 'tool-sets', 0), ('8207', '刀模', '切削刀具與沖模', 'cutting-tools', 0), ('8301', '鎖具', '鎖與鑰匙', 'locks', 0), ('8302', '五金', '門窗與家具五金', 'hardware-fittings', 0), ('8467', '電動', '電動與氣動工具', 'power-tools', 0),
     ('7307', '管件', '鋼鐵管接頭', 'pipe-fittings', 1), ('7326', '鋼件', '其他鋼鐵製品', 'steel-articles', 1), ('7616', '鋁件', '其他鋁製品', 'aluminium-articles', 1), ('8481', '閥門', '閥門與水龍頭', 'valves-taps', 1), ('8482', '軸承', '軸承', 'bearings', 1), ('8483', '傳動', '傳動軸、齒輪與螺桿', 'transmission-gears', 1),
     ('8457', '加工', '加工中心機', 'machining-centres', 2), ('8458', '車床', '車床', 'lathes', 2), ('8460', '磨床', '磨床', 'grinding-machines', 2), ('8462', '沖床', '沖床與折床', 'presses', 2), ('8466', '機件', '工具機零件與夾治具', 'machine-tool-parts', 2), ('8477', '塑機', '塑膠與橡膠機械', 'plastics-machinery', 2), ('8413', '泵浦', '液體泵浦', 'pumps', 2), ('8414', '風機', '風扇與空氣壓縮機', 'fans-compressors', 2), ('8431', '機具', '起重與營建機械零件', 'construction-machinery-parts', 2),
     ('8712', '單車', '自行車', 'bicycles', 3), ('8714', '車件', '自行車與機車零件', 'bicycle-motorcycle-parts', 3), ('8708', '汽配', '汽車零件', 'auto-parts', 3), ('8512', '車燈', '車燈與雨刷', 'vehicle-lighting', 3), ('8511', '點火', '點火與啟動零件', 'ignition-parts', 3), ('4011', '輪胎', '橡膠輪胎', 'tyres', 3), ('9506', '運動', '運動與健身器材', 'sports-equipment', 3),
     ('3919', '膠帶', '膠帶與自黏膜', 'adhesive-tape', 4), ('3920', '塑膜', '塑膠膜與板片', 'plastic-film', 4), ('3926', '塑件', '其他塑膠製品', 'plastic-articles', 4), ('4016', '橡膠', '橡膠零件', 'rubber-articles', 4), ('5407', '布料', '化纖長纖布', 'synthetic-fabric', 4), ('9401', '座椅', '椅子與座椅', 'seats', 4), ('9403', '家具', '家具', 'furniture', 4), ('9405', '燈具', '燈具', 'lamps', 4),
     ('8501', '馬達', '馬達與發電機', 'motors', 5), ('8503', '馬件', '馬達零件', 'motor-parts', 5), ('8504', '電源', '變壓器與電源供應器', 'power-supplies', 5), ('8536', '連接', '開關與連接器', 'switches-connectors', 5), ('8544', '電線', '電線電纜', 'wires-cables', 5), ('9018', '醫材', '醫療器材', 'medical-devices', 5)]
C = {'TW': '台灣', 'CN': '中國', 'VN': '越南', 'IN': '印度', 'TR': '土耳其', 'TH': '泰國', 'JP': '日本', 'KR': '韓國', 'EXT_EU27_2020': '歐盟外平均'}

EN = {'fasteners': ('Screws', 'Screws, nuts & bolts'), 'wrenches': ('Wrench', 'Wrenches & sockets'), 'hand-tools': ('Tools', 'Hand tools'), 'tool-sets': ('Sets', 'Tool sets'), 'cutting-tools': ('Cutters', 'Cutting tools & dies'), 'locks': ('Locks', 'Locks & keys'), 'hardware-fittings': ('Fittings', 'Door & furniture hardware'), 'power-tools': ('Power', 'Power & air tools'),
      'pipe-fittings': ('Pipe', 'Steel pipe fittings'), 'steel-articles': ('Steel', 'Other steel articles'), 'aluminium-articles': ('Alu', 'Other aluminium articles'), 'valves-taps': ('Valves', 'Valves & taps'), 'bearings': ('Bearing', 'Bearings'), 'transmission-gears': ('Gears', 'Shafts, gears & ball screws'),
      'machining-centres': ('CNC', 'Machining centres'), 'lathes': ('Lathes', 'Lathes'), 'grinding-machines': ('Grind', 'Grinding machines'), 'presses': ('Press', 'Presses & press brakes'), 'machine-tool-parts': ('Parts', 'Machine tool parts'), 'plastics-machinery': ('Plast M', 'Plastics & rubber machinery'), 'pumps': ('Pumps', 'Liquid pumps'), 'fans-compressors': ('Fans', 'Fans & air compressors'), 'construction-machinery-parts': ('Lifting', 'Lifting & construction parts'),
      'bicycles': ('Bikes', 'Bicycles'), 'bicycle-motorcycle-parts': ('Bike P', 'Bicycle & motorcycle parts'), 'auto-parts': ('Auto', 'Auto parts'), 'vehicle-lighting': ('Lights', 'Vehicle lighting & wipers'), 'ignition-parts': ('Ignition', 'Ignition & starter parts'), 'tyres': ('Tyres', 'Rubber tyres'), 'sports-equipment': ('Sports', 'Sports & fitness equipment'),
      'adhesive-tape': ('Tape', 'Adhesive tape & film'), 'plastic-film': ('Film', 'Plastic film & sheet'), 'plastic-articles': ('Plastic', 'Other plastic articles'), 'rubber-articles': ('Rubber', 'Rubber parts'), 'synthetic-fabric': ('Fabric', 'Synthetic filament fabric'), 'seats': ('Seats', 'Seats & chairs'), 'furniture': ('Furnit.', 'Furniture'), 'lamps': ('Lamps', 'Lamps'),
      'motors': ('Motors', 'Motors & generators'), 'motor-parts': ('Motor P', 'Motor parts'), 'power-supplies': ('Supply', 'Transformers & power supplies'), 'switches-connectors': ('Connect', 'Switches & connectors'), 'wires-cables': ('Cables', 'Wires & cables'), 'medical-devices': ('Medical', 'Medical devices')}
GE = ['Hardware & tools', 'Metal parts', 'Machinery', 'Vehicles & sport', 'Plastic, textile, home', 'Electrical & medical']
CE = {'TW': 'Taiwan', 'CN': 'China', 'VN': 'Vietnam', 'IN': 'India', 'TR': 'Türkiye', 'TH': 'Thailand', 'JP': 'Japan', 'KR': 'Korea', 'EXT_EU27_2020': 'Non-EU average'}
L = 'z'
def z(a, b): return a if L == 'z' else b
def PS(p): return z(p[1], EN[p[3]][0])
def PN(p): return z(p[2], E(EN[p[3]][1]))
def CN(c): return z(C, CE)[c]
def DIR(): return z('', 'en/')
def UP(): return z('', '../')

def get(url, **kw):
    import requests
    err = None
    for n in range(4):
        try:
            r = requests.get(url, timeout=(15, 180), headers={'User-Agent': 'Mozilla/5.0 (compatible; export-per-kilo/1.0; open data)'}, **kw)
            if r.status_code == 200: return r
            err = f'{r.status_code} {r.text[:120]}'
        except Exception as e: err = e
        time.sleep(6 * (n + 1))
    raise RuntimeError(f'{url[:110]}：{err}')
def fetch(hs):
    """回傳 {國家: {月份: [歐元, 公斤]}}"""
    if len(sys.argv) > 1: return json.load(open(sys.argv[1]))[hs]
    u = f"https://ec.europa.eu/eurostat/api/comext/dissemination/sdmx/2.1/data/DS-045409/M.EU27_2020.{'+'.join(C)}.{hs}.1.VALUE_IN_EUROS+QUANTITY_IN_100KG?format=SDMX-CSV&startPeriod={date.today().year - 3}-01"; d = {}
    for r in csv.DictReader(io.StringIO(get(u).text)):
        if r.get('OBS_VALUE'): d.setdefault(r['partner'], {}).setdefault(r['TIME_PERIOD'], [0, 0])[0 if r['indicators'] == 'VALUE_IN_EUROS' else 1] = float(r['OBS_VALUE']) * (1 if r['indicators'] == 'VALUE_IN_EUROS' else 100)
    return d
def rates():
    fx = {'EUR': 1}
    if len(sys.argv) > 1: return {'EUR': 1, 'USD': 1.1064, 'TWD': 34.6}
    try:
        j = get('https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/ert_bil_eur_m?format=JSON&currency=USD&unit=NAC&statinfo=AVG&lastTimePeriod=3').json(); fx['USD'] = [v for _, v in sorted(j['value'].items(), key=lambda kv: int(kv[0]))][-1]
        j = get('https://openapi.taifex.com.tw/v1/DailyForeignExchangeRates').json(); r = sorted(j, key=lambda x: x['Date'])[-1]; t = float(next(v for k, v in r.items() if k.upper().startswith('USD/NTD'))); fx['TWD'] = round(t * fx['USD'], 3)
    except Exception as e: print('匯率：', str(e)[:160])
    return fx
def buyers(M):
    """台灣螺絲（7318）今年賣到歐盟各國：{國家: [歐元, 公斤]}。只存進 latest.json 給下一頁用，抓不到就空著，不影響上線"""
    if len(sys.argv) > 1: return {}
    try:
        import requests
        r = requests.get(f'https://ec.europa.eu/eurostat/api/comext/dissemination/sdmx/2.1/data/DS-045409/M..TW.7318.1.VALUE_IN_EUROS+QUANTITY_IN_100KG?format=SDMX-CSV&startPeriod={M[:4]}-01', timeout=(10, 60)); r.raise_for_status(); o = {}
        for q in csv.DictReader(io.StringIO(r.text)):
            if q.get('OBS_VALUE') and len(q['reporter']) == 2 and q['TIME_PERIOD'] <= M: v = q['indicators'] == 'VALUE_IN_EUROS'; o.setdefault(q['reporter'], [0, 0])[0 if v else 1] += float(q['OBS_VALUE']) * (1 if v else 100)
        return dict(sorted(((k, [round(a), round(b)]) for k, (a, b) in o.items()), key=lambda i: -i[1][0]))
    except Exception as e: print('買家國：', str(e)[:160]); return {}
def shift(m, k): q = int(m[:4]) * 12 + int(m[5:]) - 1 + k; return f'{q // 12}-{q % 12 + 1:02d}'

def calc(raw):
    last = max(raw.get('TW', {'0000-01': 0})); ms = [shift(last, k) for k in range(-23, 1)]; o = {'m': ms, 'c': {}}
    med = lambda v: statistics.median(v) if len(v) >= 6 else None; m1, m0 = ms[-1], ms[-2]; mv = []; kg = lambda c, m: raw.get(c, {}).get(m, [0, 0])[1]
    big = lambda c: all(kg(c, m) >= .01 * sum(kg(k, m) for k in C if k != 'EXT_EU27_2020') for m in (m1, m0))      # 量不到 8 國合計 1% 的不比，免得一小批貨就排第一
    for c in C:
        d = raw.get(c, {}); u = {m: d[m][0] / d[m][1] for m in ms if m in d and d[m][1] >= 100 and d[m][0] > 0}; mid = med(list(u.values()))
        if not mid: continue
        ok = {m: v for m, v in u.items() if mid / 3 <= v <= mid * 3}      # 重量填錯的月份：差 3 倍以上不算
        a, b = med([ok[m] for m in ms[12:] if m in ok]), med([ok[m] for m in ms[:12] if m in ok])
        if not a: continue
        o['c'][c] = {'p': round(a, 3), 'q': round(b, 3) if b else None, 'e': round(sum(d.get(m, [0, 0])[0] for m in ms[12:])), 'k': None if any(m in u and m not in ok for m in ms[12:]) else round(sum(d.get(m, [0, 0])[1] for m in ms[12:])), 'l': [round(ok[m], 2) if m in ok else None for m in ms]}
        if c != 'EXT_EU27_2020' and m1 in ok and m0 in ok and big(c): mv.append((abs(ok[m1] / ok[m0] - 1), c, round((ok[m1] / ok[m0] - 1) * 100)))
    if mv: o['mv'] = max(mv)[1:]
    return o

import hashlib
VER = hashlib.sha1(open('src/style.css', 'rb').read() + open('src/app.js', 'rb').read()).hexdigest()[:8]

def main():
    with ThreadPoolExecutor(4) as x: raws = list(x.map(lambda p: fetch(p[0]), P))
    D = {p[0]: calc(r) for p, r in zip(P, raws)}; bad = [h for h, d in D.items() if 'TW' not in d['c'] or 'CN' not in d['c']]
    if bad: raise SystemExit(f'缺台灣或中國：{bad}')
    fx = rates(); M = max(d['m'][-1] for d in D.values()); shutil.rmtree(OUT, ignore_errors=True); shutil.copytree('src/static', OUT)
    for f in ('style.css', 'app.js'): shutil.copy('src/' + f, OUT)
    open(f'{OUT}/{KEY}.txt', 'w').write(KEY)
    order = [p[3] + '.html' for p in P] + ['us-tariff.html', 'eu-cbam.html']; W = lambda f, s: open(f'{OUT}/{f}', 'w', encoding='utf-8').write(s); x = {'D': D, 'fx': fx, 'M': M}
    os.makedirs(OUT + '/en'); global L
    for L in ('z', 'e'):
        W(DIR() + 'index.html', home(x)); W(DIR() + 'us-tariff.html', tariff(x, order[-3], order[-1])); W(DIR() + 'eu-cbam.html', cbam(x, order[-2], order[0]))
        for n, p in enumerate(P): W(DIR() + order[n], page(x, p, order[n - 1], order[n + 1]))
    L = 'z'
    W('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{SITE}{u}</loc><lastmod>{M}-28</lastmod></url>' if 'us-tariff' not in u and 'eu-cbam' not in u else f'<url><loc>{SITE}{u}</loc><lastmod>{CB['day'] if 'cbam' in u else TARIFF_DAY}</lastmod></url>' for u in [a + b for a in ('', 'en/') for b in [''] + order]) + '</urlset>\n')
    W('robots.txt', f'User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n')
    W('llms.txt', f'# 出口一公斤\n\n> 台灣貨在歐盟一公斤賣多少，和中國、越南等國比。數字是歐盟統計局的進口金額除以重量，近 12 個月的中位數，到 {M}。進口價含到港運費和保險。\n\n' + '\n'.join(f"- [{p[2]}]({SITE}{p[3]}.html)：台灣 {D[p[0]]['c']['TW']['p']:.2f} 歐元，中國 {D[p[0]]['c']['CN']['p']:.2f} 歐元" for p in P) + f'\n- [美國對台灣商品的關稅]({SITE}us-tariff.html)\n- [螺絲出口歐盟碳關稅 CBAM，每公斤多少]({SITE}eu-cbam.html)\n\n## English\n\n- [CBAM cost per kg of steel screws and bolts]({SITE}en/eu-cbam.html)\n' + '\n'.join(f"- [{EN[p[3]][1]}]({SITE}en/{p[3]}.html): EU import price per kg, Taiwan €{D[p[0]]['c']['TW']['p']:.2f}, China €{D[p[0]]['c']['CN']['p']:.2f}" for p in P) + '\n')
    json.dump({'month': M, 'fx': fx, 'products': {p[3]: {c.replace('EXT_EU27_2020', 'extra_eu'): v['p'] for c, v in D[p[0]]['c'].items()} for p in P}, 'moves': {p[3]: D[p[0]].get('mv') for p in P}, 'fasteners_24m': {'months': D['7318']['m'], **{c: v['l'] for c, v in D['7318']['c'].items()}}, 'fasteners_eu_buyers': {'from': M[:4] + '-01', 'to': M, 'eur_kg': buyers(M)}}, open('latest.json', 'w'), ensure_ascii=False, indent=1); shutil.copy('latest.json', OUT); print(M, fx, len(order), 'pages'); print({p[1]: (D[p[0]]['c']['TW']['p'], D[p[0]]['c']['CN']['p']) for p in P})

AUTHOR = 'https://opsprooflab.github.io/author.html'
VC = "<script>(function(){try{var S='epk',q=location.search;if(/[?&]nt=1/.test(q))localStorage.setItem('vc-nt','1');if(localStorage.getItem('vc-nt'))return;var d=new Date().toLocaleDateString('sv-SE',{timeZone:'Asia/Taipei'}),k='vc-'+S+'-'+d;if(localStorage.getItem(k))return;localStorage.setItem(k,'1');fetch('https://script.google.com/macros/s/AKfycbwaaGDeiywcLvpfQLHhl3dVi9zabM7cCq-796dW2G9WqoSPL6oQMo26179zSe8xPeps/exec',{method:'POST',mode:'no-cors',keepalive:true,body:JSON.stringify({s:S})}).catch(function(){})}catch(e){}})()</script>"
GIG = 'https://binchang2026.github.io/taiwan-factory-check/'
per = lambda m: z(f'{m[0].replace("-", "/")} 到 {m[-1].replace("-", "/")}', f'{m[0]} to {m[-1]}')
def vs(a, b):
    r = a / b
    if abs(r - 1) < .03: return z('差不多', 'about the same')
    return z(f'貴 {(r - 1) * 100:.0f}%', f'{(r - 1) * 100:.0f}% higher') if 1 < r < 2 else z(f'{r:.1f} 倍', f'{r:.1f}×') if r >= 2 else z(f'便宜 {(1 - r) * 100:.0f}%', f'{(1 - r) * 100:.0f}% lower')
def head(title, desc, path, ld):
    return f"""<!DOCTYPE html>
<html lang="{z('zh-Hant-TW', 'en')}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(html.unescape(title))}</title><meta name="description" content="{E(html.unescape(desc))}"><link rel="canonical" href="{SITE}{DIR()}{path}"><link rel="alternate" hreflang="zh-Hant" href="{SITE}{path}"><link rel="alternate" hreflang="en" href="{SITE}en/{path}"><link rel="alternate" hreflang="x-default" href="{SITE}en/{path}">
<meta property="og:type" content="website"><meta property="og:title" content="{E(html.unescape(title))}"><meta property="og:description" content="{E(html.unescape(desc))}"><meta property="og:url" content="{SITE}{DIR()}{path}"><meta property="og:image" content="{SITE}og.png"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#BDE3F3"><link rel="icon" href="{UP()}icon.svg" type="image/svg+xml"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@500;700;900&family=Noto+Sans+TC:wght@400;700;900&display=swap"><link rel="stylesheet" href="{UP()}style.css?v={VER}">
<script type="application/ld+json">{html.unescape(json.dumps(ld, ensure_ascii=False)).replace('</', '<\\/')}</script><script>document.documentElement.classList.add('js')</script></head>"""
def info(x):
    a = z([('怎麼算', '歐盟 27 國的進口金額，除以進口重量，得到每個月的單價。再取近 12 個月的中間值。單價和平常差 3 倍以上的月份，多半是重量填錯，不算。'), ('含什麼', '進口價含到歐盟港口的運費和保險，不含歐盟關稅。你用出廠價比，要先加上運費。'), ('怎麼看', '同一個稅號裡款式差很多。一公斤比較貴，可能是賣得好，也可能是賣的東西不一樣。'), ('來源', f"歐盟統計局 Eurostat（DS-045409），免費公開，資料到 {x['M'].replace('-', ' 年 ')} 月。每月更新。"), ('匯率', '美元用歐盟統計局月平均，台幣用臺灣期貨交易所公布的參考匯率。'), ('也做了', '<a href="https://binchang2026.github.io/new-factory-radar/">新工廠雷達</a>、<a href="https://binchang2026.github.io/factory-abacus/">工廠算盤</a>')],
          [('How', 'EU-27 import value divided by import weight, month by month, then the median of the last 12 months. Months more than 3 times off the usual price are dropped, because the weight was most likely mistyped.'), ('Includes', 'Freight and insurance to the EU border, but not EU duty. Add freight before you compare an ex-works quote.'), ('Read it', 'One customs code holds many designs. A higher price per kilo can mean better value, or simply a different product.'), ('Source', f"Eurostat DS-045409, data to {x['M']}. Updated monthly."), ('Currency', 'USD: Eurostat monthly average. TWD: Taiwan Futures Exchange reference rate.'), ('Also', '<a href="https://binchang2026.github.io/factory-abacus/en/">Factory Abacus: 12 factory calculators</a>')])
    return f'<dialog id="info"><h2>{z("這些數字怎麼來的", "Where the numbers come from")}</h2><dl>' + ''.join(f'<dt>{k}</dt><dd>{v}</dd>' for k, v in a) + f'</dl><button type="button" class="x" data-close>{z("知道了", "OK")}</button></dialog>'
def foot(x, path): return f'<p class="ft"><i class="sr0">{z("資料：歐盟統計局，到", "Source: Eurostat, to")} {x["M"].replace("-", "/")}</i><button type="button" data-info>{z("怎麼算", "How")}</button><a href="{z("en/", "../")}{path}" hreflang="{z("en", "zh-Hant")}">{z("English", "中文")}</a><a href="{AUTHOR}" rel="author noopener">Bin Chang</a><button type="button" class="tk" data-talk>{z("留話給我", "Contact")}</button>{z("", f"""<a class="fc" href="{GIG}" rel="noopener">Check a supplier</a>""")}</p>'
def scale(t, c, cn):
    """吊秤：兩個貨櫃，一公斤比較貴的那邊往下沉"""
    box = lambda k, n, v: f'<g class="bx {k}"><path class="cb" d="M0 0V44M-92 88L0 44L92 88"/><rect x="-122" y="88" width="244" height="158" rx="6"/><path class="rb" d="{"".join(f"M{q} 97v140" for q in range(-105, 110, 15))}"/><rect class="lb" x="-107" y="110" width="214" height="114" rx="3"/><text class="n" y="149">{n}</text><text class="v" y="207">€{v:.2f}</text></g>'
    return f'<svg class="sc" viewBox="0 0 640 390" role="img" aria-label="{CN("TW")} €{t:.2f}/kg, {cn} €{c:.2f}/kg" data-ta="{t}" data-tb="{c}"><path class="cb" d="M320 6v60"/><path class="hk" d="M296 40h48v30h-48z"/><g class="bm"><path d="M128 88L320 66L512 88L320 100z"/><circle cx="320" cy="84" r="9"/></g>{box("a", CN("TW"), t)}{box("b", cn, c)}</svg>'
def mine(fx):
    opt = ''.join(f'<option value="{k}">{n}</option>' for k, n in (('EUR', z('歐元', 'EUR')), ('USD', z('美元', 'USD')), ('TWD', z('台幣', 'TWD'))) if k in fx)
    return f'<form class="my" onsubmit="return false"><label for="mp">{z("你一公斤賣多少？", "Your price per kilo?")}</label><div><input id="mp" type="number" inputmode="decimal" min="0" step="any" placeholder="{z("例如 3.8", "e.g. 3.8")}"><select id="mc" aria-label="{z("幣別", "Currency")}">{opt}</select></div><p class="ms" role="status">{z("輸入報價，馬上看你站在哪裡。", "Type a quote and see where you stand.")}</p></form>'
def outline(cur):
    ol = ''
    for g, (n, one, col) in enumerate(GROUPS):
        ps = [p for p in P if p[4] == g]; ol += f'<div class="g{" cur" if any(p[3] == cur for p in ps) else ""}" style="--c:{col}"><p data-1="{one}"><b>{z(n, GE[g])}</b></p><div>' + ''.join(f'<a href="{p[3]}.html"{" aria-current=page" if p[3] == cur else ""} title="{PN(p)}">{PS(p)}</a>' for p in ps) + '</div></div>'
    return ol + f'<div class="g gt{" cur" if cur in ("us-tariff", "eu-cbam") else ""}" style="--c:#0B2E4A"><p data-1="稅"><b>{z("關稅", "Tariff")}</b></p><div><a href="us-tariff.html"{" aria-current=page" if cur == "us-tariff" else ""} title="{z("美國對台灣商品的關稅", "US tariff on Taiwan goods")}" data-s="美稅">{z("美國", "US")}</a><a href="eu-cbam.html"{" aria-current=page" if cur == "eu-cbam" else ""} title="{z("歐盟碳關稅 CBAM", "EU carbon border cost, CBAM")}" data-s="歐稅">{z("歐盟", "CBAM")}</a></div></div>'
J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
SHIP = '<div class="wv" aria-hidden="true"><svg class="bt0" viewBox="0 0 44 24"><path d="M2 13h40l-6 10H9z"/><path d="M10 5h7v7h-7zM18 5h7v7h-7zM18 0h7v4h-7z" class="k"/><path d="M31 3h6v9h-6z"/></svg></div>'
def tabs(a): return '<div class="tabs" role="tablist">' + ''.join(f'<button type="button" data-t="{k}"{" class=on" if k == 4 else ""}>{n}</button>' for k, n in zip((3, 4, 5), a)) + '</div>'
def tail(): return f'<script>window.LG="{L}"</script><script src="{UP()}app.js?v={VER}"></script><script src="{UP()}talk.js?v=f9d486c8" data-site="kilo"></script>{VC}</body></html>'
def nav(prev, nxt, x, path, cp=True): return f'<footer class="z6"><a data-b="PV" href="{prev}">{z("上一頁", "Previous")}</a>{"<span data-b=CP></span>" if cp else ""}<a data-b="NX" href="{nxt}">{z("下一頁", "Next")}</a>{foot(x, path)}</footer>{info(x)}<p class="toast" role="status"></p>'
ORG = {'@type': 'Person', 'name': 'Bin Chang', 'url': AUTHOR}; EUS = {'isBasedOn': 'https://ec.europa.eu/eurostat/web/international-trade-in-goods', 'license': 'https://ec.europa.eu/eurostat/help/copyright-notice', 'creator': ORG}
def gig(cls='mo'): return f'<a class="{cls}" href="{GIG}" rel="noopener">Check a Taiwan supplier</a>' if GIG and L == 'e' else ''

def home(x):
    D = x['D']; d0 = D['7318']['c']; t, c = d0['TW']['p'], d0['CN']['p']; data = {p[3]: [html.unescape(PN(p)), D[p[0]]['c']['TW']['p'], D[p[0]]['c']['CN']['p'], {k: v['p'] for k, v in D[p[0]]['c'].items() if k != 'EXT_EU27_2020'}] for p in P}; name = z('出口一公斤', 'Export per Kilo')
    ship = ''.join(f'<div class="st" style="--c:{GROUPS[g][2]}">' + ''.join(f'<a href="{p[3]}.html" data-p="{p[3]}"{" class=on" if p[0] == "7318" else ""} title="{PN(p)}">{PS(p)}</a>' for p in P if p[4] == g) + '</div>' for g in range(6))
    title = z('出口一公斤｜台灣貨在歐洲一公斤賣多少，44 種產品和中國比', 'Taiwan vs China export price per kg: 44 products in the EU | Export per Kilo'); desc = z(f'台灣螺絲在歐盟一公斤賣 {t:.2f} 歐元，中國 {c:.2f} 歐元。螺絲、手工具、自行車、汽車零件等 44 種出口產品，看單價、看走勢，也能輸入自己的報價比一比。', f'Taiwan screws land in the EU at €{t:.2f} per kg, China at €{c:.2f}. Compare 44 products across 8 countries: tools, bicycles, auto parts, valves, cables and more. Free Eurostat data, updated monthly. Check your own quote.')
    ld = {'@context': 'https://schema.org', '@graph': [{'@type': 'WebSite', 'name': name, 'url': SITE + DIR(), 'inLanguage': z('zh-Hant-TW', 'en')}, {'@type': 'Dataset', 'name': z('台灣出口歐盟每公斤單價', 'EU import price per kg, Taiwan vs 7 countries'), 'description': desc, 'url': SITE + DIR(), 'temporalCoverage': x['M'], **EUS}]}
    h1 = z(f'台灣<em id="hn">{PN(P[0])}</em><br>在歐洲，一公斤賣', f'<em id="hn">{PN(P[0])}</em><br>from Taiwan, per kilo')
    return head(title, desc, '', ld) + f"""<body class="home"><header class="hd"><p class="bd">{name}</p><h1><span>{h1}</span><b class="num"><small>€</small><i id="hv">{t:.2f}</i></b></h1><p class="ld">{z('和中國比，', 'In the EU, against China: ')}<b id="hr">{vs(t, c)}</b></p></header>
<main class="mid">{scale(t, c, CN('CN'))}<ol class="rk" aria-label="{z('各國一公斤單價', 'Price per kilo by country')}"></ol></main>{mine(x['fx'])}<section class="ship" aria-label="{z('選產品', 'Pick a product')}"><p class="tip">{z('點一個貨櫃，換產品', 'Pick a container')}</p><div class="stk">{ship}</div><svg class="hull" viewBox="0 0 400 40" preserveAspectRatio="none" aria-hidden="true"><path d="M0 0h400l-22 40H20z"/></svg></section>
<nav class="nx"><a class="go" id="go" href="fasteners.html"><span>{z('看 8 個國家和兩年走勢', '8 countries, 2-year trend')}</span><span>→</span></a><div class="g2"><a href="us-tariff.html">{z('美國關稅現在幾 %', 'US tariff')}</a><a href="eu-cbam.html">{z('歐盟碳費多少', 'EU CBAM cost')}</a>{gig('')}</div></nav><footer>{foot(x, '')}</footer>{info(x)}<script id="d" type="application/json">{J({'p': data, 'fx': x['fx'], 'n': z(C, CE)})}</script>{tail()}"""

def page(x, p, prev, nxt):
    d = x['D'][p[0]]; c = d['c']; t, n = c['TW'], c['CN']; rank = sorted((k for k in c if k != 'EXT_EU27_2020'), key=lambda k: -c[k]['p']); pos = rank.index('TW') + 1; m = d['m'][12:]; path = f'{p[3]}.html'; v = vs(t['p'], n['p']); nm = html.unescape(PN(p))
    li = ''.join(f'<li><button type="button" data-c="{k}"{" class=tw" if k == "TW" else ""}><span>{CN(k)}</span><b>€{c[k]["p"]:.2f}</b><i></i></button></li>' for k in sorted(c, key=lambda k: -c[k]['p']))
    title = z(f'{p[2]}出口歐盟，台灣一公斤 {t["p"]:.2f} 歐元、中國 {n["p"]:.2f}｜出口一公斤', f'{nm} price per kg: Taiwan €{t["p"]:.2f} vs China €{n["p"]:.2f} (EU imports, HS {p[0]})')
    desc = z(f'近 12 個月（{per(m)}），台灣{p[2]}在歐盟的進口單價一公斤 {t["p"]:.2f} 歐元，{"和中國" + v if "差" in v else "是中國的 " + v if "倍" in v else "比中國" + v}，在 {len(rank)} 個國家排第 {pos}。稅號 {p[0]}。', f'{nm} (HS {p[0]}) from Taiwan enter the EU at €{t["p"]:.2f} per kg, China at €{n["p"]:.2f} ({per(m)} median). Taiwan ranks {pos} of {len(rank)} by price. See Vietnam, India, Türkiye, Thailand, Japan and Korea, plus the 2-year trend.')
    ld = {'@context': 'https://schema.org', '@graph': [{'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': z('出口一公斤', 'Export per Kilo'), 'item': SITE + DIR()}, {'@type': 'ListItem', 'position': 2, 'name': nm, 'item': SITE + DIR() + path}]}, {'@type': 'Dataset', 'name': z(f'{p[2]}（HS {p[0]}）歐盟進口每公斤單價', f'{nm} (HS {p[0]}): EU import price per kg'), 'description': desc, 'url': SITE + DIR() + path, 'temporalCoverage': f'{d["m"][0]}/{d["m"][-1]}', **EUS}]}
    more = f'<a class="mo" href="https://b2bworks-taiwan.github.io/" rel="noopener">找螺絲的海外訂單</a>' if p[0] == '7318' and L == 'z' else gig()
    if p[0] in ('7307', '7318', '7326'): more += f'<a class="mo" href="eu-cbam.html">{z("歐盟碳費多少", "CBAM cost per kg")}</a>'
    mon = lambda k: z(f'{int(d["m"][k][5:])} 月', 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()[int(d["m"][k][5:]) - 1]); mv = d.get('mv')
    move = [] if not mv else [(z(f'{mon(-1)}變最多', f'Biggest move, {mon(-1)}'), '<dd>' + (z(f'{CN(mv[0])}，比 {mon(-2)}{"漲" if mv[1] > 0 else "跌"} {abs(mv[1])}%', f'{CN(mv[0])}, {"up" if mv[1] > 0 else "down"} {abs(mv[1])}% on {mon(-2)}') if abs(mv[1]) >= 3 else z('各國都差不多', 'No big change')) + '</dd>')]
    kv = move + [(z('一年前', 'A year ago'), '<dd id="k1"></dd>'), (z('一年賣到歐盟', 'EU sales, 12 months'), '<dd id="k2"></dd>'), (z('重量', 'Weight'), '<dd id="k3"></dd>'), (z('排名', 'Price rank'), f'<dd>{z(f"{len(rank)} 國第 {pos} 貴", f"{pos} of {len(rank)}")}</dd>'), (z('稅號', 'Code'), f'<dd>HS {p[0]}</dd>')]
    return head(title, desc, path, ld) + f"""<body class="lst" data-v="4"><header class="z1"><a class="bk" href="./">{z('← 首頁', '← Home')}</a><h1><span>{PN(p)}</span><b>€{t['p']:.2f}</b><small>{z('台灣一公斤，', 'Taiwan per kg, ')}{per(m)}</small></h1></header>
<nav class="z2" aria-label="{z('產品', 'Products')}">{SHIP}{outline(p[3])}</nav>{tabs(z(['各國', '比一比', '我的報價'], ['Countries', 'Compare', 'My quote']))}
<section class="z3"><h2>{z('點一個國家，和台灣比', 'Pick a country to weigh against Taiwan')}</h2><ul class="fl">{li}</ul></section>
<section class="z4" id="box"><div class="bar"><div class="ty"><button type="button" data-w="s" class="on">{z('吊秤', 'Scale')}</button><button type="button" data-w="l">{z('兩年走勢', '2-year trend')}</button></div><span data-b="FS"></span></div><div class="vw">{scale(t['p'], n['p'], CN('CN'))}<div class="ln" hidden></div></div><p class="say" role="status"></p></section>
<section class="z5">{mine(x['fx'])}<dl class="kv">{''.join(f'<dt>{a}</dt>{b}' for a, b in kv)}</dl><div class="mos">{more}</div></section>
{nav(prev, nxt, x, path)}<script id="d" type="application/json">{J({'m': d['m'], 'c': c, 'n': z(C, CE), 'fx': x['fx']})}</script>{tail()}"""

TARIFF_DAY = '2026-12-25'
def tariff(x, prev, nxt):
    fr = 'https://www.federalregister.gov/documents/2026/12/03/2026-24558/notice-of-determination-and-request-for-comments-concerning-proposed-action-in-the-section-301'; T = json.load(open('src/tariff.json', encoding='utf-8'))[L]
    title = z('美國對台灣商品的關稅：現在 10%，擬議 15%，都含原本關稅｜出口一公斤', 'US tariff on Taiwan goods: 10% now, 15% proposed, base duty included | Export per Kilo'); desc = z('台灣一般工業品輸美，現在最低 10%；美國 2026/12/3 公告擬議提高到 15%，還沒生效。兩個數字都含原本的關稅，不往上疊。輸入你的原本稅率，馬上看差多少。', 'Goods from Taiwan under Section 301 pay at least 10% in total today. The USTR notice of 3 December 2026 proposes up to 15%. Not in force yet. Both figures include the normal duty. Slide your base rate to see the difference.')
    q = list(zip(T['q'], (T['now'], T['next'], T['s232'])))
    ld = {'@context': 'https://schema.org', '@graph': [{'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': z('出口一公斤', 'Export per Kilo'), 'item': SITE + DIR()}, {'@type': 'ListItem', 'position': 2, 'name': z('美國關稅', 'US tariff'), 'item': f'{SITE}{DIR()}us-tariff.html'}]}, {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': a, 'acceptedAnswer': {'@type': 'Answer', 'text': b}} for a, b in q]}]}
    st = ''.join(f'<li class="{s[2]}"><time>{s[0]}</time><span>{s[1]}</span></li>' for s in T['steps'])
    return head(title, desc, 'us-tariff.html', ld) + f"""<body class="lst trf" data-v="4"><header class="z1"><a class="bk" href="./">{z('← 首頁', '← Home')}</a><h1><span>{z('美國關稅', 'US tariff')}</span><b>10%<i>→</i>15%</b><small>{z('台灣一般工業品，', 'Taiwan goods, checked ')}{TARIFF_DAY.replace('-', '/')}{z(' 查', '')}</small></h1></header>
<nav class="z2" aria-label="{z('產品', 'Products')}">{SHIP}{outline('us-tariff')}</nav>{tabs(z(['時間表', '算稅率', '問答'], ['Timeline', 'Calculate', 'Q&A']))}
<section class="z3"><h2>{z('走到哪了', 'Where it stands')}</h2><ol class="tl">{st}</ol></section>
<section class="z4"><h2>{z('你的產品原本稅率幾 %？', 'What is your normal duty rate?')}</h2><div class="rg"><input id="mf" type="range" min="0" max="25" step="0.1" value="2.5" aria-label="{z('原本稅率', 'Normal duty rate')}"><b id="mv">2.5%</b></div><div class="tb"><div class="t1"><span>{z('現在', 'Now')}</span><i></i><b></b></div><div class="t2"><span>{z('擬議', 'Plan')}</span><i></i><b></b></div></div><p class="say" id="ts" role="status"></p><p class="nt">{T['note']}</p></section>
<section class="z5"><dl class="qa">{''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in q)}</dl><p class="lk"><a href="{fr}" rel="noopener">{z('美國聯邦公報原文', 'Federal Register notice')}</a><a href="https://hts.usitc.gov/" rel="noopener">{z('查原本稅率', 'Look up a rate')}</a></p></section>
{nav(prev, nxt, x, 'us-tariff.html', False)}{tail()}"""

CB = json.load(open('src/cbam.json', encoding='utf-8'))
def eur(see, y): return max(0, see - CB['factor'][y] * CB['bm']) * CB['price']      # 每公噸歐元＝（排放 − 當年比例 × 免費額度）× 憑證價
def cbam(x, prev, nxt):
    T = CB[L]; ys = list(CB['factor']); a, b = eur(CB['see'], ys[0]) / 1000, eur(CB['see'], ys[-1]) / 1000; tw = x['D']['7318']['c']['TW']['p']; path = 'eu-cbam.html'
    title = z(f'螺絲出口歐盟碳關稅 CBAM：每公斤多 {a:.2f} 歐元，誰付、要準備什麼｜出口一公斤', f'CBAM cost for steel screws and bolts (HS 7318): €{a:.2f} per kg in 2026, €{b:.2f} by 2034')
    desc = z(f'碳鋼螺絲賣到歐盟，2026 年碳關稅每公斤大約 {a:.2f} 歐元，2034 年約 {b:.2f} 歐元，由歐盟進口商付。拉一拉排放量，看每年多少；工廠要交的資料和日期也整理好了。', f'What CBAM adds to carbon steel screws and bolts from Taiwan: about €{a:.2f} per kg for 2026 and €{b:.2f} by 2034. Slide the emissions figure, see each year, and check who pays, what to ask the factory for and the 2027 dates.')
    ld = {'@context': 'https://schema.org', '@graph': [{'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': z('出口一公斤', 'Export per Kilo'), 'item': SITE + DIR()}, {'@type': 'ListItem', 'position': 2, 'name': z('歐盟碳關稅 CBAM', 'EU CBAM'), 'item': SITE + DIR() + path}]}, {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': t}} for q, t in T['q']]}]}
    st = ''.join(f'<li class="{s[2]}"><time>{s[0]}</time><span>{s[1]}</span></li>' for s in T['steps'])
    cols = ''.join(f'<button type="button" data-y="{y}" data-f="{f}"{" class=on" if y == ys[0] else ""}><b>{eur(CB["see"], y) / 1000:.2f}</b><i><u></u><s></s></i><span>{y}</span></button>' for y, f in CB['factor'].items())
    return head(title, desc, path, ld) + f"""<body class="lst trf cb0" data-v="4"><header class="z1"><a class="bk" href="./">{z('← 首頁', '← Home')}</a><h1><span>{z('歐盟碳費', 'EU CBAM')}</span><b>€{a:.2f}<i>→</i>{b:.2f}</b><small>{z(f'碳鋼螺絲每公斤，2026 到 2034 年，{CB["day"].replace("-", "/")} 查', f'Steel screws per kg, 2026 to 2034, checked {CB["day"].replace("-", "/")}')}</small></h1></header>
<nav class="z2" aria-label="{z('產品', 'Products')}">{SHIP}{outline('eu-cbam')}</nav>{tabs(z(['日期', '算碳費', '問答'], ['Dates', 'Calculate', 'Q&A']))}
<section class="z3"><h2>{z('接下來的日期', 'Dates to watch')}</h2><ol class="tl">{st}</ol></section>
<section class="z4"><h2>{z('做 1 公噸螺絲，排多少公噸 CO₂？', 'Tonnes of CO₂ per tonne of screws')}</h2><div class="rg"><input id="ce" type="range" min="1" max="4" step="0.01" value="{CB['see']}" aria-label="{z('每公噸排放量', 'Emissions per tonne')}"><b id="cv">{CB['see']}</b></div>
<div class="cy" id="cy" data-bm="{CB['bm']}" data-p="{CB['price']}" data-tw="{tw}" role="group" aria-label="{z('每年每公斤歐元', 'Euro per kg by year')}">{cols}</div><p class="kk"><span class="k1">{z('要付', 'To pay')}</span><span class="k2">{z('免費額度', 'Free allowance')}</span><span>{z('數字是每公斤歐元', 'Figures: € per kg')}</span></p><p class="say" id="cs" role="status"></p><p class="nt">{T['cap']}<span>{z('', ' ')}{T['note'].replace('{q}', CB['quarter'][z(0, 1)]).replace('{p}', str(CB['price']))}</span></p></section>
<section class="z5"><dl class="qa">{''.join(f'<dt>{q}</dt><dd>{t}</dd>' for q, t in T['q'])}</dl><p class="lk"><button type="button" data-talk>{z('客戶在問碳排？留話給我', 'Contact Bin')}</button><a href="{CB['src']['price']}" rel="noopener">{z('官方憑證價', 'Official price')}</a><a href="{CB['src']['docs']}" rel="noopener">{z('官方範本', 'EU template')}</a></p></section>
{nav(prev, nxt, x, path, False)}{tail()}"""
if __name__ == '__main__': main()
