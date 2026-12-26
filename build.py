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
DV = json.load(open('src/dv.json', encoding='utf-8')); DP = 'cbam-default-values.html'      # 歐盟碳費預設值，台灣、越南、印度、中國
FJ = json.load(open('src/fx.json', encoding='utf-8')); FP = 'taiwan-dollar-price.html'; DAYS = dict(json.load(open('latest.json', encoding='utf-8')).get('usd_twd_days', {})) if os.path.exists('latest.json') else {}      # 台幣匯率：央行月平均，之後的月份用期交所每天的數字平均
def rates():
    fx = {'EUR': 1}
    if len(sys.argv) > 1: return {'EUR': 1, 'USD': 1.1064, 'TWD': 36.62, 'NTD': 33.1}
    try:
        j = get('https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/ert_bil_eur_m?format=JSON&currency=USD&unit=NAC&statinfo=AVG&lastTimePeriod=3').json(); fx['USD'] = [v for _, v in sorted(j['value'].items(), key=lambda kv: int(kv[0]))][-1]
        j = get('https://openapi.taifex.com.tw/v1/DailyForeignExchangeRates').json(); r = sorted(j, key=lambda x: x['Date'])[-1]; t = float(next(v for k, v in r.items() if k.upper().startswith('USD/NTD'))); fx['NTD'] = round(t, 3); fx['TWD'] = round(t * fx['USD'], 3)
        for r in j:
            d = re.sub(r'\D', '', str(r['Date']))[:8]; v = next((v for k, v in r.items() if k.upper().startswith('USD/NTD')), '')
            if len(d) == 8 and re.fullmatch(r'\d+\.?\d*', str(v)): DAYS[f'{d[:4]}-{d[4:6]}-{d[6:]}'] = float(v)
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
WJ = json.load(open('src/wanted.json', encoding='utf-8')); WQ = sorted((r for r in WJ['list'] if r['until'] >= date.today().isoformat()), key=lambda r: WJ['list'].index(r)); WP = 'europe-wanted.html'      # 歐洲找供應商：過期的自動不列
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
VER = hashlib.sha1(open('src/style.css', 'rb').read() + open('src/app.js', 'rb').read() + open('src/fx.js', 'rb').read() + open('src/dv.js', 'rb').read()).hexdigest()[:8]

def main():
    with ThreadPoolExecutor(4) as x: raws = list(x.map(lambda p: fetch(p[0]), P))
    D = {p[0]: calc(r) for p, r in zip(P, raws)}; bad = [h for h, d in D.items() if 'TW' not in d['c'] or 'CN' not in d['c']]
    if bad: raise SystemExit(f'缺台灣或中國：{bad}')
    fx = rates(); M = max(d['m'][-1] for d in D.values()); shutil.rmtree(OUT, ignore_errors=True); shutil.copytree('src/static', OUT)
    for f in ('style.css', 'app.js', 'fx.js', 'dv.js'): shutil.copy('src/' + f, OUT)
    open(f'{OUT}/{KEY}.txt', 'w').write(KEY)
    order = [p[3] + '.html' for p in P] + ['us-tariff.html', 'eu-cbam.html', DP, 'eu-screw-buyers.html', FP]; B = buyers(M); old = json.load(open('latest.json', encoding='utf-8')).get('fasteners_eu_buyers') if os.path.exists('latest.json') else None; BY = {'from': M[:4] + '-01', 'to': M, 'eur_kg': B} if len(B) > 10 or not old else old; W = lambda f, s: open(f'{OUT}/{f}', 'w', encoding='utf-8').write(s); x = {'D': D, 'fx': fx, 'M': M, 'BY': BY}
    os.makedirs(OUT + '/en'); global L
    for L in ('z', 'e'):
        W(DIR() + 'index.html', home(x)); W(DIR() + 'us-tariff.html', tariff(x, order[-6], order[-4])); W(DIR() + 'eu-cbam.html', cbam(x, order[-5], order[-3])); W(DIR() + DP, dvp(x, order[-4], order[-2])); W(DIR() + 'eu-screw-buyers.html', eubuy(x, order[-3], WP if WQ and L == 'z' else FP)); W(DIR() + FP, fxp(x, WP if WQ and L == 'z' else order[-2], order[0]))
        if WQ and L == 'z': W(WP, wanted(x, order[-2], FP))
        for n, p in enumerate(P): W(DIR() + order[n], page(x, p, order[n - 1], order[n + 1]))
    L = 'z'
    W('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{SITE}{u}</loc><lastmod>{M}-28</lastmod></url>' if not u.endswith(('us-tariff.html', 'eu-cbam.html', DP, FP)) else f'<url><loc>{SITE}{u}</loc><lastmod>{DV['day'] if u.endswith(DP) else CB['day'] if 'cbam' in u else FJ['day'] if u.endswith(FP) else TARIFF_DAY}</lastmod></url>' for u in [a + b for a in ('', 'en/') for b in [''] + order]) + (f'<url><loc>{SITE}{WP}</loc><lastmod>{WJ["day"]}</lastmod></url>' if WQ else '') + '</urlset>\n')
    W('robots.txt', f'User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n')
    W('llms.txt', f'# 出口一公斤\n\n> 台灣貨在歐盟一公斤賣多少，和中國、越南等國比。數字是歐盟統計局的進口金額除以重量，近 12 個月的中位數，到 {M}。進口價含到港運費和保險。\n\n' + '\n'.join(f"- [{p[2]}]({SITE}{p[3]}.html)：台灣 {D[p[0]]['c']['TW']['p']:.2f} 歐元，中國 {D[p[0]]['c']['CN']['p']:.2f} 歐元" for p in P) + f'\n- [美國對台灣商品的關稅]({SITE}us-tariff.html)\n- [螺絲出口歐盟碳關稅 CBAM，每公斤多少]({SITE}eu-cbam.html)\n- [螺絲 CBAM 預設值：台灣、越南、印度、中國每公噸要付多少]({SITE}{DP})\n- [台灣螺絲賣到歐盟哪些國家]({SITE}eu-screw-buyers.html)\n- [台幣貶值客戶要降價，最多讓幾 %；台幣升值要漲幾 %，填自己的數字算]({SITE}{FP})\n' + (f'- [歐洲公司正在找供應商，{len(WQ)} 筆，台灣可以接]({SITE}{WP})\n' if WQ else '') + f'\n## English\n\n- [CBAM cost per kg of steel screws and bolts]({SITE}en/eu-cbam.html)\n- [CBAM default values for screws, nuts and washers, CN 7318: Taiwan, Vietnam, India, China, cost per tonne]({SITE}en/{DP})\n- [Which EU countries buy screws and bolts from Taiwan]({SITE}en/eu-screw-buyers.html)\n- [How much the USD price from a Taiwan supplier should change when the NT dollar moves, calculator]({SITE}en/{FP})\n' + '\n'.join(f"- [{EN[p[3]][1]}]({SITE}en/{p[3]}.html): EU import price per kg, Taiwan €{D[p[0]]['c']['TW']['p']:.2f}, China €{D[p[0]]['c']['CN']['p']:.2f}" for p in P) + '\n')
    os.makedirs(OUT + '/data'); q = lambda v: f'"{v}"' if ',' in str(v) else str(v); HD = 'hs_code,product_zh,product_en,country,month,eur_per_kg'      # 開放資料：每個產品一檔，另有一檔全部
    rows = {p[3]: [','.join(map(q, (p[0], p[2], html.unescape(EN[p[3]][1]), CE[c], m, v))) for c in C if c in D[p[0]]['c'] for m, v in zip(D[p[0]]['m'], D[p[0]]['c'][c]['l']) if v is not None] for p in P}
    for k, r in rows.items(): W(f'data/{k}.csv', '\ufeff' + '\r\n'.join([HD] + r) + '\r\n')
    W('data/eu-import-price-per-kg.csv', '\ufeff' + '\r\n'.join([HD] + [i for r in rows.values() for i in r]) + '\r\n'); W('feed.xml', feed(D, 'z')); W('en/feed.xml', feed(D, 'e'))
    json.dump({'month': M, 'fx': fx, 'products': {p[3]: {c.replace('EXT_EU27_2020', 'extra_eu'): v['p'] for c, v in D[p[0]]['c'].items()} for p in P}, 'moves': {p[3]: D[p[0]].get('mv') for p in P}, 'fasteners_24m': {'months': D['7318']['m'], **{c: v['l'] for c, v in D['7318']['c'].items()}}, 'fasteners_eu_buyers': BY, 'usd_twd_days': dict(sorted(DAYS.items())[-800:])}, open('latest.json', 'w'), ensure_ascii=False, indent=1); shutil.copy('latest.json', OUT); print(M, fx, len(order), 'pages'); print({p[1]: (D[p[0]]['c']['TW']['p'], D[p[0]]['c']['CN']['p']) for p in P})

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
<meta name="theme-color" content="#BDE3F3"><link rel="icon" href="{UP()}icon.svg" type="image/svg+xml"><link rel="alternate" type="application/atom+xml" title="{z("出口一公斤：每月更新", "Export per Kilo: monthly update")}" href="{SITE}{DIR()}feed.xml"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@500;700;900&family=Noto+Sans+TC:wght@400;700;900&display=swap"><link rel="stylesheet" href="{UP()}style.css?v={VER}">
<script type="application/ld+json">{html.unescape(json.dumps(ld, ensure_ascii=False)).replace('</', '<\\/')}</script><script>document.documentElement.classList.add('js')</script></head>"""
def feed(D, l):
    """每個月一則：那個月台灣和中國螺絲的單價，和台灣單價變最多的產品"""
    zh = l == 'z'; base = SITE + ('' if zh else 'en/'); T = D['7318']['c']['TW']['l']; N = D['7318']['c']['CN']['l']; e = ''; ms = D['7318']['m']
    for i in range(len(ms) - 1, len(ms) - 13, -1):
        ch = [(abs(r[i] / r[i - 1] - 1), r[i] / r[i - 1] - 1, p) for p in P for r in [D[p[0]]['c']['TW']['l']] if D[p[0]]['m'] == ms and (D[p[0]]['c']['TW']['k'] or 0) >= 5e5 and r[i] and r[i - 1]]; b = max(ch, key=lambda k: k[0]) if ch else None; t = [f'€{v:.2f}' if v else '–' for v in (T[i], N[i])]
        a = f'{ms[i]}：台灣螺絲一公斤 {t[0]}，中國 {t[1]}' if zh else f'{ms[i]}: Taiwan screws {t[0]} per kg in the EU, China {t[1]}'; d = '' if not b else f'台灣貨這個月變最多的是{b[2][2]}，{b[1] * 100:+.0f}%。44 種產品都能查。' if zh else f'Biggest move among Taiwan goods: {html.unescape(EN[b[2][3]][1])}, {b[1] * 100:+.0f}%. 44 products to look up.'
        e += f'<entry><title>{E(a)}</title><id>{base}#m{ms[i]}</id><link href="{base}"/><updated>{ms[i]}-28T00:00:00Z</updated><summary>{E(d)}</summary></entry>'
    return f'<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom"><title>{"出口一公斤：每月更新" if zh else "Export per Kilo: monthly update"}</title><id>{base}</id><link href="{base}"/><link rel="self" href="{base}feed.xml"/><updated>{ms[-1]}-28T00:00:00Z</updated><author><name>Bin Chang</name></author>{e}</feed>\n'
def dist(n): return {'distribution': [{'@type': 'DataDownload', 'encodingFormat': 'text/csv', 'contentUrl': f'{SITE}data/{n}.csv'}]}
def info(x):
    csv1 = lambda t: f'<a href="{UP()}data/eu-import-price-per-kg.csv" download>{t}</a>'
    more = z([('us-tariff.html', '美國關稅'), ('eu-cbam.html', '歐盟碳費'), (DP, '碳費預設值'), ('eu-screw-buyers.html', '台灣螺絲賣去哪'), (FP, '匯率動了怎麼改價')] + ([(WP, '歐洲在找供應商')] if WQ else []), [('us-tariff.html', 'US tariffs'), ('eu-cbam.html', 'EU carbon cost'), (DP, 'CBAM default values'), ('eu-screw-buyers.html', 'Who buys Taiwan screws'), (FP, 'NT dollar and prices')]); more = z('、', ', ').join(f'<a href="{u}">{t}</a>' for u, t in more)      # 首頁走得到每一頁
    a = z([(z('這裡還有', ''), more), ('怎麼算', '歐盟 27 國的進口金額，除以進口重量，得到每個月的單價。再取近 12 個月的中間值。單價和平常差 3 倍以上的月份，多半是重量填錯，不算。'), ('含什麼', '進口價含到歐盟港口的運費和保險，不含歐盟關稅。你用出廠價比，要先加上運費。'), ('怎麼看', '同一個稅號裡款式差很多。一公斤比較貴，可能是賣得好，也可能是賣的東西不一樣。'), ('來源', f"歐盟統計局 Eurostat（DS-045409），免費公開，資料到 {x['M'].replace('-', ' 年 ')} 月。每月更新。"), ('下載', csv1('全部 44 種的 CSV') + '，用的時候註明 Eurostat 和本站。<a href="feed.xml">訂閱更新</a>'), ('匯率', '美元用歐盟統計局月平均，台幣用臺灣期貨交易所公布的參考匯率。'), ('也做了', '<a href="https://binchang2026.github.io/new-factory-radar/">新工廠雷達</a>、<a href="https://binchang2026.github.io/new-factory-radar/factory-registration.html">工廠登記要不要辦</a>、<a href="https://binchang2026.github.io/factory-abacus/">工廠算盤</a>、<a href="https://binchang2026.github.io/factory-abacus/hourly-board.html">每小時生產看板</a>')],
          [('More here', more), ('How', 'EU-27 import value divided by import weight, month by month, then the median of the last 12 months. Months more than 3 times off the usual price are dropped, because the weight was most likely mistyped.'), ('Includes', 'Freight and insurance to the EU border, but not EU duty. Add freight before you compare an ex-works quote.'), ('Read it', 'One customs code holds many designs. A higher price per kilo can mean better value, or simply a different product.'), ('Source', f"Eurostat DS-045409, data to {x['M']}. Updated monthly."), ('Download', csv1('All 44 products as CSV') + '. Credit Eurostat and this site. <a href="feed.xml">Feed</a>'), ('Currency', 'USD: Eurostat monthly average. TWD: Taiwan Futures Exchange reference rate.'), ('Also', '<a href="https://binchang2026.github.io/factory-abacus/en/">Factory Abacus: 12 factory calculators</a>, <a href="https://binchang2026.github.io/taiwan-factory-check/">Taiwan Factory Check</a>')])
    return f'<dialog id="info"><h2>{z("這些數字怎麼來的", "Where the numbers come from")}</h2><dl>' + ''.join(f'<dt>{k}</dt><dd>{v}</dd>' for k, v in a) + f'</dl><button type="button" class="x" data-close>{z("知道了", "OK")}</button></dialog>'
def foot(x, path): return f'<p class="ft"><i class="sr0">{z("資料：歐盟統計局，到", "Source: Eurostat, to")} {x["M"].replace("-", "/")}</i><button type="button" data-info>{z("怎麼算", "How")}</button><a href="{z("en/", "../")}{path}" hreflang="{z("en", "zh-Hant")}">{z("English", "中文")}</a><a href="{AUTHOR}" rel="author noopener">Bin Chang</a><button type="button" class="tk" data-talk>{z("留話給我", "Contact")}</button>{z("", f"""<a class="fc" href="{GIG}" rel="noopener">Check a supplier</a>""")}</p>'
def scale(t, c, cn):
    """吊秤：兩個貨櫃，一公斤比較貴的那邊往下沉"""
    box = lambda k, n, v: f'<g class="bx {k}"><path class="cb" d="M0 0V44M-92 88L0 44L92 88"/><rect x="-122" y="88" width="244" height="158" rx="6"/><path class="rb" d="{"".join(f"M{q} 97v140" for q in range(-105, 110, 15))}"/><rect class="lb" x="-107" y="110" width="214" height="114" rx="3"/><text class="n" y="149">{n}</text><text class="v" y="207">€{v:.2f}</text></g>'
    return f'<svg class="sc" viewBox="0 0 640 390" role="img" aria-label="{CN("TW")} €{t:.2f}/kg, {cn} €{c:.2f}/kg" data-ta="{t}" data-tb="{c}"><path class="cb" d="M320 6v60"/><path class="hk" d="M296 40h48v30h-48z"/><g class="bm"><path d="M128 88L320 66L512 88L320 100z"/><circle cx="320" cy="84" r="9"/></g>{box("a", CN("TW"), t)}{box("b", cn, c)}</svg>'
def mine(fx):
    opt = ''.join(f'<option value="{k}">{n}</option>' for k, n in (('EUR', z('歐元', 'EUR')), ('USD', z('美元', 'USD')), ('TWD', z('台幣', 'TWD'))) if k in fx)
    return f'<form class="my" onsubmit="return false"><p class="mh"><label for="mp">{z("你一公斤賣多少？", "Your price per kilo?")}</label><a href="https://binchang2026.github.io/factory-abacus/{DIR()}quote-price.html">{z("先算成本", "Cost first")}</a></p><div><input id="mp" type="number" inputmode="decimal" min="0" step="any" placeholder="{z("例如 3.8", "e.g. 3.8")}"><select id="mc" aria-label="{z("幣別", "Currency")}">{opt}</select></div><p class="ms" role="status">{z("輸入報價，馬上看你站在哪裡。", "Type a quote and see where you stand.")}</p></form>'
def outline(cur):
    ol = ''
    for g, (n, one, col) in enumerate(GROUPS):
        ps = [p for p in P if p[4] == g]; ol += f'<div class="g{" cur" if any(p[3] == cur for p in ps) else ""}" style="--c:{col}"><p data-1="{one}"><b>{z(n, GE[g])}</b></p><div>' + ''.join(f'<a href="{p[3]}.html"{" aria-current=page" if p[3] == cur else ""} title="{PN(p)}">{PS(p)}</a>' for p in ps) + '</div></div>'
    return ol + f'<div class="g gt{" cur" if cur in ("us-tariff", "eu-cbam", "eu-screw-buyers", "europe-wanted", "fx", "dv") else ""}" style="--c:#0B2E4A"><p data-1="稅"><b>{z("關稅", "Tariff")}</b></p><div><a href="us-tariff.html"{" aria-current=page" if cur == "us-tariff" else ""} title="{z("美國對台灣商品的關稅", "US tariff on Taiwan goods")}" data-s="美稅">{z("美國", "US")}</a><a href="eu-cbam.html"{" aria-current=page" if cur == "eu-cbam" else ""} title="{z("歐盟碳關稅 CBAM", "EU carbon border cost, CBAM")}" data-s="歐稅">{z("歐盟", "CBAM")}</a><a href="{DP}"{" aria-current=page" if cur == "dv" else ""} title="{z("沒有排放數字，碳費要付多少", "CBAM default values for screws, by country")}" data-s="預設">{z("預設", "Default")}</a><a href="eu-screw-buyers.html"{" aria-current=page" if cur == "eu-screw-buyers" else ""} title="{z("台灣螺絲賣到歐盟哪些國家", "EU buyers of Taiwan screws")}" data-s="買家">{z("買家", "Buyers")}</a>' + (f'<a href="{WP}"{" aria-current=page" if cur == "europe-wanted" else ""} title="歐洲公司正在找供應商" data-s="求購">求購</a>' if WQ and L == 'z' else '') + f'<a href="{FP}"{" aria-current=page" if cur == "fx" else ""} title="{z("台幣匯率動了，價格怎麼改", "NT dollar moved: what happens to the price")}" data-s="匯率">{z("匯率", "FX")}</a>' + '</div></div>'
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
    ld = {'@context': 'https://schema.org', '@graph': [{'@type': 'WebSite', 'name': name, 'url': SITE + DIR(), 'inLanguage': z('zh-Hant-TW', 'en')}, {'@type': 'Dataset', 'name': z('台灣出口歐盟每公斤單價', 'EU import price per kg, Taiwan vs 7 countries'), 'description': desc, 'url': SITE + DIR(), 'temporalCoverage': x['M'], **EUS, **dist('eu-import-price-per-kg')}]}
    h1 = z(f'台灣<em id="hn">{PN(P[0])}</em><br>在歐洲，一公斤賣', f'<em id="hn">{PN(P[0])}</em><br>from Taiwan, per kilo')
    return head(title, desc, '', ld) + f"""<body class="home"><header class="hd"><p class="bd">{name}</p><h1><span>{h1}</span><b class="num"><small>€</small><i id="hv">{t:.2f}</i></b></h1><p class="ld">{z('和中國比，', 'In the EU, against China: ')}<b id="hr">{vs(t, c)}</b></p></header>
<main class="mid">{scale(t, c, CN('CN'))}<ol class="rk" aria-label="{z('各國一公斤單價', 'Price per kilo by country')}"></ol></main>{mine(x['fx'])}<section class="ship" aria-label="{z('選產品', 'Pick a product')}"><p class="tip">{z('點一個貨櫃，換產品', 'Pick a container')}</p><div class="stk">{ship}</div><svg class="hull" viewBox="0 0 400 40" preserveAspectRatio="none" aria-hidden="true"><path d="M0 0h400l-22 40H20z"/></svg></section>
<nav class="nx"><a class="go" id="go" href="fasteners.html"><span>{z('看 8 個國家和兩年走勢', '8 countries, 2-year trend')}</span><span>→</span></a><div class="g2"><a href="us-tariff.html">{z('美國關稅現在幾 %', 'US tariff')}</a><a href="{z(WP if WQ else 'eu-cbam.html', 'eu-cbam.html')}">{z(f'歐洲在找供應商，{len(WQ)} 筆' if WQ else '歐盟碳費多少', 'EU CBAM cost')}</a>{gig('')}</div></nav><footer>{foot(x, '')}</footer>{info(x)}<script id="d" type="application/json">{J({'p': data, 'fx': x['fx'], 'n': z(C, CE)})}</script>{tail()}"""

def page(x, p, prev, nxt):
    d = x['D'][p[0]]; c = d['c']; t, n = c['TW'], c['CN']; rank = sorted((k for k in c if k != 'EXT_EU27_2020'), key=lambda k: -c[k]['p']); pos = rank.index('TW') + 1; m = d['m'][12:]; path = f'{p[3]}.html'; v = vs(t['p'], n['p']); nm = html.unescape(PN(p))
    li = ''.join(f'<li><button type="button" data-c="{k}"{" class=tw" if k == "TW" else ""}><span>{CN(k)}</span><b>€{c[k]["p"]:.2f}</b><i></i></button></li>' for k in sorted(c, key=lambda k: -c[k]['p']))
    title = z(f'{p[2]}出口歐盟，台灣一公斤 {t["p"]:.2f} 歐元、中國 {n["p"]:.2f}｜出口一公斤', f'{nm} price per kg: Taiwan €{t["p"]:.2f} vs China €{n["p"]:.2f} (EU imports, HS {p[0]})')
    desc = z(f'近 12 個月（{per(m)}），台灣{p[2]}在歐盟的進口單價一公斤 {t["p"]:.2f} 歐元，{"和中國" + v if "差" in v else "是中國的 " + v if "倍" in v else "比中國" + v}，在 {len(rank)} 個國家排第 {pos}。稅號 {p[0]}。', f'{nm} (HS {p[0]}) from Taiwan enter the EU at €{t["p"]:.2f} per kg, China at €{n["p"]:.2f} ({per(m)} median). Taiwan ranks {pos} of {len(rank)} by price. See Vietnam, India, Türkiye, Thailand, Japan and Korea, plus the 2-year trend.')
    ld = {'@context': 'https://schema.org', '@graph': [{'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': z('出口一公斤', 'Export per Kilo'), 'item': SITE + DIR()}, {'@type': 'ListItem', 'position': 2, 'name': nm, 'item': SITE + DIR() + path}]}, {'@type': 'Dataset', 'name': z(f'{p[2]}（HS {p[0]}）歐盟進口每公斤單價', f'{nm} (HS {p[0]}): EU import price per kg'), 'description': desc, 'url': SITE + DIR() + path, 'temporalCoverage': f'{d["m"][0]}/{d["m"][-1]}', **EUS, **(dist(p[3]) if path == p[3] + '.html' else {})}]}
    more = f'<a class="mo" href="https://b2bworks-taiwan.github.io/" rel="noopener">找螺絲的海外訂單</a>' if p[0] == '7318' and L == 'z' else gig()
    if p[0] in ('7307', '7318', '7326'): more += f'<a class="mo" href="cbam-default-values.html">{z("歐盟碳費多少", "CBAM cost per tonne")}</a>'
    if p[0] == '7318': more = f'<a class="mo" href="eu-screw-buyers.html">{z("歐盟哪國在買", "Who buys in the EU")}</a>' + more
    if L == 'z' and any(r['p'] == p[3] for r in WQ): more = f'<a class="mo" href="{WP}">歐洲有人在找</a>' + more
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
<section class="z5"><dl class="qa">{''.join(f'<dt>{q}</dt><dd>{t}</dd>' for q, t in T['q'])}</dl><p class="lk"><button type="button" data-talk>{z('客戶在問碳排？留話給我', 'Contact Bin')}</button><a href="{CB['src']['price']}" rel="noopener">{z('官方憑證價', 'Official price')}</a><a href="{CB['src']['docs']}" rel="noopener">{z('官方範本', 'EU template')}</a><a href="{DP}">{z('沒數字付多少', 'Default values')}</a></p></section>
{nav(prev, nxt, x, path, False)}{tail()}"""

EUC = {'DE': ('德國', 'Germany'), 'NL': ('荷蘭', 'Netherlands'), 'FR': ('法國', 'France'), 'IT': ('義大利', 'Italy'), 'ES': ('西班牙', 'Spain'), 'PL': ('波蘭', 'Poland'), 'SE': ('瑞典', 'Sweden'), 'AT': ('奧地利', 'Austria'), 'CZ': ('捷克', 'Czechia'), 'BE': ('比利時', 'Belgium'), 'DK': ('丹麥', 'Denmark'), 'FI': ('芬蘭', 'Finland'), 'IE': ('愛爾蘭', 'Ireland'), 'SK': ('斯洛伐克', 'Slovakia'), 'HU': ('匈牙利', 'Hungary'), 'RO': ('羅馬尼亞', 'Romania'), 'PT': ('葡萄牙', 'Portugal'), 'BG': ('保加利亞', 'Bulgaria'), 'EE': ('愛沙尼亞', 'Estonia'), 'GR': ('希臘', 'Greece'), 'LT': ('立陶宛', 'Lithuania'), 'SI': ('斯洛維尼亞', 'Slovenia'), 'LV': ('拉脫維亞', 'Latvia'), 'CY': ('賽普勒斯', 'Cyprus'), 'HR': ('克羅埃西亞', 'Croatia'), 'MT': ('馬爾他', 'Malta'), 'LU': ('盧森堡', 'Luxembourg')}
def treemap(V, X, Y, W, H):
    """把一塊長方形按金額切開：每一列挑最接近正方形的切法"""
    out = []; V = list(V); S = sum(V)
    while V:
        side = min(W, H); a = W * H / sum(V); best = None
        for n in range(1, len(V) + 1):
            r = sum(V[:n]) * a / side; w = max(max(r / (v * a / r), (v * a / r) / r) for v in V[:n])
            if best is not None and w > best: n -= 1; break
            best = w
        t = sum(V[:n]) * a / side; o = 0
        for v in V[:n]:
            q = v * a / t; out.append((X, Y + o, t, q) if W >= H else (X + o, Y, q, t)); o += q
        if W >= H: X += t; W -= t
        else: Y += t; H -= t
        V = V[n:]
    return out
def eubuy(x, prev, nxt):
    b = x['BY']; q = b['eur_kg']; path = 'eu-screw-buyers.html'; te, tk = q['EU']; R = sorted(((k, *v) for k, v in q.items() if k in EUC and v[0] > 0), key=lambda i: -i[1]); assert abs(sum(r[1] for r in R) / te - 1) < .01, '各國加總和歐盟合計對不上'
    nm = lambda k: z(*EUC[k]); m = lambda s: s.replace('-', '/'); y, m2 = b['to'].split('-'); pr = z(f'{y} 年 1 到 {int(m2)} 月', f'January to {["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"][int(m2) - 1]} {y}')
    mo = lambda v: z(f'{v / 1e8:.2f} 億', f'€{v / 1e6:.1f}M'); av = te / tk; top3 = [nm(r[0]) for r in R[:3]]; s3 = round(100 * sum(r[1] for r in R[:3]) / te); hi = sorted((r for r in R if r[2] >= tk * .01), key=lambda r: -r[1] / r[2])
    title = z(f'台灣螺絲賣到歐盟哪些國家：{"、".join(top3)}佔 {s3}%｜出口一公斤', f'EU buyers of screws and bolts from Taiwan: {top3[0]}, {top3[1]} and {top3[2]} take {s3}%')
    desc = z(f'{pr}，歐盟向台灣買了 {te / 1e8:.2f} 億歐元的螺絲螺帽（稅號 7318），{tk / 1e7:.1f} 萬公噸。看 27 國各買多少、一公斤付多少，{nm(hi[0][0])}付得最高。', f'{pr}: the EU bought €{te / 1e6:.0f} million of screws, bolts and nuts (HS 7318) from Taiwan, {tk / 1e6:,.0f} thousand tonnes. See all 27 countries by value and price per kg. {nm(hi[0][0])} pays the most.')
    qa = z([('歐盟誰買最多台灣螺絲？', f'{pr}，{"、".join(f"{nm(r[0])} {mo(r[1])}歐元" for r in R[:3])}，三國合計佔 {s3}%。'), ('哪一國付得比較高？', f'一公斤單價前三名：{"、".join(f"{nm(r[0])} {r[1] / r[2]:.2f} 歐元" for r in hi[:3])}。歐盟平均 {av:.2f} 歐元。只比買超過總量 1% 的國家。'), ('荷蘭真的用這麼多？', '不一定。貨在鹿特丹進港，算荷蘭進口，之後常常再送到德國等國家。')],
           [('Who buys the most?', f'{pr}: ' + ', '.join(f'{nm(r[0])} {mo(r[1])}' for r in R[:3]) + f'. Together {s3}%.'), ('Who pays the most per kg?', ', '.join(f'{nm(r[0])} €{r[1] / r[2]:.2f}' for r in hi[:3]) + f'. EU average €{av:.2f}. Only countries that take over 1% of the weight.'), ('Does the Netherlands use that much?', 'Not all of it. Goods that land in Rotterdam count as Dutch imports, and many move on to Germany and other countries.')])
    ld = {'@context': 'https://schema.org', '@graph': [{'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': z('出口一公斤', 'Export per Kilo'), 'item': SITE + DIR()}, {'@type': 'ListItem', 'position': 2, 'name': z('歐盟買家國', 'EU buyers'), 'item': SITE + DIR() + path}]}, {'@type': 'Dataset', 'name': z('歐盟各國向台灣進口螺絲（HS 7318）', 'EU imports of screws and bolts from Taiwan by country (HS 7318)'), 'description': desc, 'url': SITE + DIR() + path, 'temporalCoverage': f'{b["from"]}/{b["to"]}', **EUS}, {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': a, 'acceptedAnswer': {'@type': 'Answer', 'text': t}} for a, t in qa]}]}
    lo, up = hi[-1][1] / hi[-1][2], hi[0][1] / hi[0][2]; T = R[:12]; rest = [sum(r[i] for r in R[12:]) for i in (1, 2)]; V = [r[1] for r in T] + [rest[0]]; col = lambda p: round(max(0, min(1, (p - lo) / (up - lo))) * 100)
    def cell(i, g):
        k, e, w = (*T[i],) if i < len(T) else ('', *rest); X, Y, WW, HH = g; p = e / w; name = nm(k) if k else z(f'其他 {len(R) - 12} 國', f'{len(R) - 12} more'); c = col(p); c = round(c * .6 if c < 50 else 66 + (c - 50) * .68); sz = 'l' if WW * HH > 900 else 'm' if WW * HH > 260 else 's'
        return f'<button type="button" class="{sz}{" w" if c > 45 else ""}{" h" if HH < 14 else ""}" style="left:{X:.2f}%;top:{Y:.2f}%;width:{WW:.2f}%;height:{HH:.2f}%;--o:{c}%" data-g="{z(f"{name}：{mo(e)}歐元，{w / 1e7:.2f} 萬公噸，一公斤 {p:.2f} 歐元，佔 {100 * e / te:.0f}%", f"{name}: {mo(e)}, {w / 1e6:.1f} thousand tonnes, €{p:.2f} per kg, {100 * e / te:.0f}% of the total")}"><b data-k="{k or '+'}">{name}</b><span>€{p:.2f}</span></button>'
    big = max(r[1] for r in R); li = ''.join(f'<li><span>{nm(r[0])}</span><b>{mo(r[1])}</b><i style="width:{max(2, round(100 * r[1] / big))}%"></i></li>' for r in R[:10]); G = treemap(V, 0, 0, 100, 100)
    return head(title, desc, path, ld) + f"""<body class="lst trf eb" data-v="4"><header class="z1"><a class="bk" href="./">{z('← 首頁', '← Home')}</a><h1><span>{z('台灣螺絲賣歐盟', 'Taiwan screws, EU')}</span><b>€{te / 1e6:.0f}M</b><small>{z(f'{pr}，{tk / 1e7:.1f} 萬公噸', f'{pr}, {tk / 1e6:,.0f} thousand tonnes')}</small></h1></header>
<nav class="z2" aria-label="{z('產品', 'Products')}">{SHIP}{outline('eu-screw-buyers')}</nav>{tabs(z(['排名', '誰在買', '問答'], ['Ranking', 'Who buys', 'Q&A']))}
<section class="z3"><h2>{z('買最多的 10 國', 'Top 10 by value')}</h2><ol class="fl">{li}</ol></section>
<section class="z4"><h2>{z('面積＝買多少，顏色越深＝一公斤付越多', 'Area: how much. Darker: more paid per kg')}</h2><div class="tm">{''.join(cell(i, g) for i, g in enumerate(G))}</div><p class="say" id="gs" role="status">{z(f'歐盟平均一公斤 {av:.2f} 歐元。點一塊看細節', f'EU average €{av:.2f} per kg. Tap a country')}</p></section>
<section class="z5"><dl class="qa">{''.join(f'<dt>{a}</dt><dd>{t}</dd>' for a, t in qa)}</dl><p class="lk"><button type="button" data-talk>{z('想知道你的螺絲該賣哪國？留話給我', 'Need a screw supplier in Taiwan? Ask Bin')}</button><a href="fasteners.html">{z('和中國、越南比價', 'Compare with China, Vietnam')}</a></p></section>
{nav(prev, nxt, x, path, False)}{tail()}"""
EENTW = 'https://een.ec.europa.eu/local-contact-points/tw/taiwan-external-trade-development-council'
def wanted(x, prev, nxt):
    """歐洲公司正在找供應商：左邊一筆一筆，中間一張貨櫃單，右邊怎麼接"""
    cs = list(dict.fromkeys(r['c'] for r in WQ)); n = len(WQ); m = lambda d: d.replace('-', '/'); pn = {p[3]: p[2] for p in P}; ts = '、'.join(r['t'] for r in WQ[:3])
    title = f'歐洲公司正在找供應商：{ts}，{n} 筆台灣可以接｜出口一公斤'; desc = f'{"、".join(cs)}的公司在歐洲企業網公開找供應商，對全世界開放，還沒過期的有 {n} 筆。中文看懂他要買什麼、你要準備什麼、怎麼從台灣窗口聯絡。'
    ld = {'@context': 'https://schema.org', '@graph': [{'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': '出口一公斤', 'item': SITE}, {'@type': 'ListItem', 'position': 2, 'name': '歐洲找供應商', 'item': SITE + WP}]}, {'@type': 'ItemList', 'name': title, 'numberOfItems': n, 'dateModified': WJ['day'], 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': f'{r["c"]}：{r["t"]}（到 {r["until"]}）', 'url': SITE + WP + '#' + r['id']} for i, r in enumerate(WQ)]}]}
    li = ''.join(f'<li><button type="button" data-q="{r["id"]}" data-u="{r["until"]}"{" class=on" if i == 0 else ""}><em>{r["cc"]}</em><span>{r["t"]}</span><b></b><i></i></button></li>' for i, r in enumerate(WQ))
    ar = ''.join(f'''<article class="rq" id="q-{r["id"]}"{"" if i == 0 else " hidden"} data-t="{r["c"]}的{r["t"]}"><p class="wh"><b>{r["c"]}</b>{r["who"]}</p><h2>要買{r["t"]}</h2><ul class="ct">{"".join(f"<li>{E(w)}</li>" for w in r["want"])}</ul><h3>你要準備</h3><ul class="ck">{"".join(f"<li>{E(w)}</li>" for w in r["need"])}</ul><p class="un"><span>到 {m(r["until"])}</span><a href="{r["url"]}" rel="noopener" target="_blank">看英文原文</a>{f'<a href="{r["p"]}.html">{pn[r["p"]]}一公斤多少</a>' if r["p"] in pn else ""}</p></article>''' for i, r in enumerate(WQ))
    st = [('看原文，對規格', '原文是英文。先確認你做得到，再往下走。'), ('寫英文介紹', '按下面那顆，勾一勾就有一封英文信。'), ('找台灣窗口', f'歐洲企業網不公開公司名稱，要由當地窗口轉。台灣的窗口是<a href="{EENTW}" rel="noopener" target="_blank">外貿協會</a>，附上案號就找得到。')]
    s = head(title, desc, WP, ld).replace(f'<link rel="alternate" hreflang="en" href="{SITE}en/{WP}"><link rel="alternate" hreflang="x-default" href="{SITE}en/{WP}">', '') + f"""<body class="lst trf ew" data-v="4"><header class="z1"><a class="bk" href="./">← 首頁</a><h1><span>歐洲在找供應商</span><b>{n} 筆</b><small>{'、'.join(cs)}，{m(WJ['day'])} 查</small></h1></header>
<nav class="z2" aria-label="產品">{SHIP}{outline('europe-wanted')}</nav>{tabs(['誰在找', '要什麼', '怎麼接'])}
<section class="z3"><h2>點一筆，右邊看細節</h2><ol class="fl">{li}</ol></section>
<section class="z4">{ar}</section>
<section class="z5"><h2>三步接下來</h2><ol class="s3">{''.join(f'<li><b>{a}</b><span>{b}</span></li>' for a, b in st)}</ol><p class="cn">案號 <b id="qid">{WQ[0]['id']}</b></p><button type="button" class="ask" data-mail>做一封英文介紹</button></section>
{nav(prev, nxt, x, WP, False)}<dialog id="ml"><h2>英文介紹：<span id="mt"></span></h2><div class="mg"><div><b>你能做哪些</b><div class="mk" id="mw"></div><b>有哪些認證</b><div class="mk" id="mc2">{''.join(f'<button type="button" data-on="0">{c}</button>' for c in ('ISO 9001', 'IATF 16949', 'ISO 14001', 'ISO 13485', 'CE', 'RoHS'))}</div><div class="mn2"><label>成立哪年<input id="my2" type="number" inputmode="numeric" placeholder="1998"></label><label>幾個人<input id="mp2" type="number" inputmode="numeric" placeholder="45"></label><label>最少訂幾件<input id="mq" type="number" inputmode="numeric" placeholder="500"></label><label>交期幾天<input id="md" type="number" inputmode="numeric" placeholder="45"></label></div></div><textarea id="mo" readonly aria-label="英文信" spellcheck="false"></textarea></div><div class="mb"><button type="button" class="ask" id="mcp">複製英文信</button><button type="button" id="mask">幫我看過再寄，留話給 Bin</button><button type="button" class="x" id="mx">關閉</button></div></dialog><script id="wq" type="application/json">{J({r['id']: [r['t'], r['te'], r['want'], r['we']] for r in WQ})}</script><script>(()=>{{const $=(q,r=document)=>r.querySelector(q),$$=q=>[...document.querySelectorAll(q)],B=$$('[data-q]'),day=u=>Math.ceil((new Date(u+'T23:59:59+08:00')-Date.now())/864e5);let on=B[0].dataset.q;
B.forEach(b=>{{const d=day(b.dataset.u);if(d<0){{b.parentNode.remove();return}}$('b',b).textContent=`剩 ${{d}} 天`;$('i',b).style.width=Math.min(100,d/3.65)+'%'}});
const go=(k,t)=>{{if(!$('#q-'+k))return;on=k;$$('.rq').forEach(a=>a.hidden=a.id!=='q-'+k);$$('[data-q]').forEach(b=>{{b.classList.toggle('on',b.dataset.q===k);b.setAttribute('aria-pressed',b.dataset.q===k)}});$('#qid').textContent=k;if(t){{history.replaceState(null,'','#'+k);if(getComputedStyle($('.tabs')).display!=='none')$('.tabs [data-t="4"]').click()}}}};
document.addEventListener('click',e=>{{const b=e.target.closest('[data-q]');if(b)go(b.dataset.q,1);if(e.target.closest('[data-mail]'))mail();const c=e.target.closest('.mk button');if(c){{c.dataset.on=c.dataset.on==='1'?0:1;c.setAttribute('aria-pressed',c.dataset.on==='1');wr()}}if(e.target===M||e.target.closest('#mx'))M.close();if(e.target.closest('#mcp'))cp();if(e.target.closest('#mask')){{const w=$('#mo').value,z=$('#q-'+on).dataset.t;M.close();$('.tk').click();setTimeout(()=>{{const t=$('#tk-n');if(t)t.value=(`想接${{z}}（${{on}}）。請幫我看這封信：\n\n`+w).slice(0,1500)}},30)}}}});
const M=$('#ml'),Q=JSON.parse($('#wq').textContent),mail=()=>{{const q=Q[on];$('#mt').textContent=q[0];$('#mw').replaceChildren(...q[2].map((n,i)=>{{const b=document.createElement('button');b.type='button';b.textContent=n;b.dataset.on=0;b.dataset.e=q[3][i];return b}}));wr();M.showModal()}},P=q=>[...document.querySelectorAll(q+' button[data-on="1"]')],
wr=()=>{{const q=Q[on],w=P('#mw').map(b=>'- '+b.dataset.e),c=P('#mc2').map(b=>b.textContent),n=i=>{{const v=parseInt($(i).value);return v>0?v:0}},y=n('#my2'),p=n('#mp2'),k=n('#mq'),d=n('#md'),L=[];L.push(`Subject: Expression of interest, ${{on}}`,'','Dear EEN Taiwan team,','',`We are a manufacturer in Taiwan. We would like to contact the company behind profile ${{on}}, which is looking for ${{q[1]}}.`,'','What we can supply:',...(w.length?w:['- [your products]']),'');if(c.length)L.push('Certificates: '+c.join(', '));if(k)L.push(`Minimum order: ${{k.toLocaleString('en-US')}} pcs`);if(d)L.push(`Lead time: ${{d}} days`);if(y||p)L.push('Company: '+[y?'founded in '+y:'',p?p+' people':''].filter(Boolean).join(', '));L.push('','Could you please pass this on and tell us the next step? We can send a catalogue, drawings we have made and samples.','','Best regards,','[Your name, title]','[Company name, tax ID]','[Phone, website]');$('#mo').value=L.join('\\n')}},
cp=async()=>{{const t=$('#mo');let ok=true;try{{await navigator.clipboard.writeText(t.value)}}catch{{t.select();ok=document.execCommand('copy')}}$('#mcp').textContent=ok?'已複製，改掉 [ ] 裡的字就能寄':'請長按上面的字複製';setTimeout(()=>$('#mcp').textContent='複製英文信',2600)}};M.addEventListener('input',e=>{{if(e.target.matches('.mn2 input'))wr()}});go(location.hash.slice(1)||on)}})()</script>{tail()}"""
    return s.replace(f'<a href="en/{WP}" hreflang="en">English</a>', '<a href="en/" hreflang="en">English</a>').replace(f'資料：歐盟統計局，到 {x["M"].replace("-", "/")}', f'來源：歐洲企業網，{m(WJ["day"])} 查')
def fxmonths():
    """近 11 個完整月份的美元兌台幣月平均。央行表上沒有的月份，用存下來的期交所每日匯率平均（滿 10 天才算）"""
    m = dict(FJ['m']); g = {}; now = date.today().isoformat()[:7]
    for d, v in DAYS.items(): g.setdefault(d[:7], []).append(v)
    for k, v in g.items():
        if k not in m and k < now and len(v) >= 10: m[k] = round(sum(v) / len(v), 3)
    return sorted((k, v) for k, v in m.items() if k < now)[-11:]
def fxp(x, prev, nxt):
    """匯率動了，價格怎麼改：左邊填數字，中間點月份，右邊看這張單賺多少。中文給出口廠，英文給跟台灣買貨的買家"""
    ms = fxmonths(); now = round(x['fx'].get('NTD') or (DAYS[max(DAYS)] if DAYS else ms[-1][1]), 3); pick = ms[-6] if len(ms) > 5 else ms[0]; q = pick[1]; s = .85 * .3; mv = q / now - 1; lim = abs((1 - s) * mv) * 100; vs_ = [v for _, v in ms] + [now]; lo, hi = min(vs_) - (max(vs_) - min(vs_)) * .45 - .1, max(vs_) + .02
    title = z('台幣貶值客戶要降價，最多讓幾 %？升值要漲幾 %？匯率報價試算｜出口一公斤', "Taiwan supplier's price and the NT dollar: how much should the USD price change?")
    desc = z(f'1 美元從 {q:.2f} 元變 {now:.2f} 元，客戶開口要降價。點哪個月談的價，填毛利和美元成本，馬上看最多讓幾 %、這張單賺多少台幣，還有一封可以直接寄的英文信。', f'One US dollar went from NT${q:.2f} to NT${now:.2f}. Pick the month you agreed the price and see how much of a cut, or an increase, the exchange rate really explains. Includes a ready email to your supplier.')
    qa = z([('台幣貶 5%，就要降 5% 嗎？', '不用。進口料和運費付美元的那一塊沒有變便宜。毛利 15%、成本三成付美元，讓 3.7% 就和原本賺一樣多。'), ('最多讓幾 %，怎麼算？', '先算美元成本佔售價多少，剩下的比例，乘上台幣貶的幅度。讓到這裡，賺的台幣和談價那時一樣。'), ('怕談完又動？', '報價單寫一句「匯率動超過 3% 就重談」。也可以問往來銀行遠期外匯的價錢。')],
           [('The NT dollar fell 5%. Should the price fall 5%?', 'No. Imported material and freight paid in US dollars did not get cheaper. With a 15% margin and 30% of cost in dollars, 3.7% leaves the supplier where they started.'), ('How is the limit worked out?', 'Take the share of the price that is not spent in dollars, times the currency move. At that point the supplier earns the same NT dollars as before.'), ('I don’t know their margin.', 'Keep 15% and 30% as a start, then ask how much of the cost is paid in US dollars. That one matters most.')])
    ld = {'@context': 'https://schema.org', '@graph': [{'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': z('出口一公斤', 'Export per Kilo'), 'item': SITE + DIR()}, {'@type': 'ListItem', 'position': 2, 'name': z('匯率動了怎麼改價', 'NT dollar and prices'), 'item': SITE + DIR() + FP}]}, {'@type': 'WebApplication', 'name': html.unescape(title), 'url': SITE + DIR() + FP, 'applicationCategory': 'BusinessApplication', 'operatingSystem': 'Any', 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}, 'author': ORG}, {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': a, 'acceptedAnswer': {'@type': 'Answer', 'text': b}} for a, b in qa]}]}
    MN = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(); ht = lambda v: f'{max(4, min(100, (v - lo) / (hi - lo) * 100)):.1f}'
    td = ''.join(f'<button type="button" data-m="{m}" data-r="{v}"{" class=on" if m == pick[0] else ""} aria-label="{m} NT${v}"><b>{v:.1f}</b><i><u style="height:{ht(v)}%"></u></i><span>{z(str(int(m[5:])) + "月", MN[int(m[5:]) - 1])}</span></button>' for m, v in ms)
    f = lambda k, n, v, st, i='': f'<label><span{i}>{n}</span><input data-k="{k}" type="number" inputmode="decimal" min="0" step="{st}" value="{v}"></label>'
    fs = f('q', z('談價那時的匯率', 'Agreed rate'), f'{q:.2f}', .01) + f('r', z('現在的匯率', 'Rate now'), f'{now:.2f}', .01) + f('a', z('這張單，美元', 'Order, US$'), 100000, 1000) + f('g', z('那時毛利 %', 'Their margin, %'), 15, 1) + f('u', z('成本付美元的 %', 'Cost in US$, %'), 30, 5) + f('k', z('客戶要降幾 %', 'Cut you want, %'), 5, .5, ' id="kl"')
    br = ''.join(f'<li id="{i}"><span>{n}</span><b></b><i></i></li>' for i, n in (('p0', z('談價那時', 'When agreed')), ('p1', z('現在，不改價', 'Now, same price')), ('p2', z('降 5%', 'Price cut 5%'))))
    return head(title, desc, FP, ld) + f"""<body class="lst trf fxb" data-v="4"><header class="z1"><a class="bk" href="./">{z('← 首頁', '← Home')}</a><h1><span>{z('匯率動了，價格怎麼改', 'NT dollar has moved')}</span><b id="hb">{abs(mv) * 100:.1f}%</b><small id="hs">{q:.2f} → {now:.2f}</small></h1></header>
<nav class="z2" aria-label="{z('產品', 'Products')}">{SHIP}{outline('fx')}</nav>{tabs(z(['填數字', '最多讓多少', '這張單'], ['Numbers', 'Fair change', 'This order']))}
<section class="z3"><h2>{z('換成你的數字', 'Your numbers')}</h2><div class="fi">{fs}</div><dl class="qa">{''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in qa)}</dl></section>
<section class="z4"><h2>{z('那張單哪個月談的？點一下', 'When did you agree the price? Tap a month')}</h2><div class="td" id="td" role="group" aria-label="{z('一美元換多少台幣，月平均', 'NT dollars per US dollar, monthly average')}" data-now="{now}" data-lo="{lo:.3f}" data-hi="{hi:.3f}"><em class="wl" aria-hidden="true"></em>{td}<div class="now"><b>{now:.1f}</b><i><u style="height:{ht(now)}%"></u></i><span>{z('現在', 'Now')}</span></div><svg class="bt1" viewBox="0 0 44 24" aria-hidden="true"><path d="M2 13h40l-6 10H9z"/><path d="M10 5h7v7h-7zM18 5h7v7h-7zM18 0h7v4h-7z" class="k"/><path d="M31 3h6v9h-6z"/></svg></div>
<p class="fs" id="fs" role="status">{z(f'最多讓 <b>{lim:.1f}%</b>', f'A fair change is up to <b>{lim:.1f}%</b>')}</p><p class="nt">{z(f'水位是 1 美元換多少台幣，不是從 0 畫起。月平均來自<a href="{FJ["src"]}" rel="noopener">中央銀行</a>，現在用期交所參考匯率。這是試算，不是預測。', f'Water level: NT dollars per US dollar, not drawn from zero. Monthly averages from <a href="{FJ["src"]}" rel="noopener">Taiwan’s central bank</a>; today from the Taiwan Futures Exchange. An estimate, not a forecast.')}</p></section>
<section class="z5"><h2>{z('這張單，廠裡賺多少台幣', 'What the supplier earns on this order')}</h2><ol class="pb">{br}</ol><p class="vd" id="vd" role="status"></p><button type="button" class="ask" id="cta">{z('差的從哪省？問 Bin', 'Ask Bin to check this supplier')}</button><p class="lk"><button type="button" id="lt">{z('寫英文信給客戶', 'Email to the supplier')}</button><a href="https://binchang2026.github.io/{z('factory-abacus/quote-price.html', 'taiwan-factory-check/')}" rel="noopener">{z('重算成本', 'Real factory?')}</a><button type="button" class="q0" data-qd>{z('常見問題', 'Q&amp;A')}</button></p><p class="nt">{z('打平匯率', 'Supplier breaks even at')} <b id="be"></b></p></section>
{nav(prev, nxt, x, FP, False)}<dialog id="qd"><h2>{z('常見的問題', 'Questions')}</h2><dl>{''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in qa)}</dl><button type="button" class="x" data-qx>{z('知道了', 'OK')}</button></dialog><dialog id="ml"><h2>{z('給客戶的英文信', 'Email to the supplier')}</h2><div class="mg"><div><div class="mn2 m1"><label>{z('信裡寫幾 %', 'Change to write, %')}<input id="mof" type="number" inputmode="decimal" min="0" step="0.1"></label><label>{z('品名（英文）', 'Product')}<input id="mit" type="text" maxlength="60" placeholder="M8 hex bolts"></label></div><p class="nt">{z('降價的信先寫一半，留空間談。信裡不會寫出你的毛利。', 'Starts from the part the exchange rate explains.')}</p></div><textarea id="mo" readonly aria-label="{z('英文信', 'Email')}" spellcheck="false"></textarea></div><div class="mb"><button type="button" class="ask" id="mcp">{z('複製英文信', 'Copy email')}</button><button type="button" class="x" id="mx">{z('關閉', 'Close')}</button></div></dialog>{tail().replace('<script src="' + UP() + 'talk.js', f'<script src="{UP()}fx.js?v={VER}"></script><script src="{UP()}talk.js')}""".replace(f'{z("資料：歐盟統計局，到", "Source: Eurostat, to")} {x["M"].replace("-", "/")}', z(f'匯率：中央銀行、期交所，{FJ["day"].replace("-", "/")} 查', f'Rates: CBC, TAIFEX, checked {FJ["day"].replace("-", "/")}'))
def dvcost(c, i, y): return max(0, DV['v'][c][i] * (1 + DV['mk'][y]) - CB['bm'] * CB['factor'][y]) * CB['price']
def dvp(x, prev, nxt):
    """沒有排放數字，碳費要付多少：四個國家四支煙囪，煙的高度是每公噸歐元"""
    ys = list(DV['mk']); it = DV['items'][0]; k = it[0]; c = {q: dvcost(q, k, '2026') for q in DV['v']}; g = max(c.values()); v = DV['v']
    title = z(f"螺絲 CBAM 預設值：台灣 {v['TW'][k]}，2026 年每公噸 €{c['TW']:.0f}，中國 €{c['CN']:.0f}｜出口一公斤", f"CBAM default values for screws and bolts, CN 7318: Taiwan €{c['TW']:.0f} per tonne, China €{c['CN']:.0f}")
    desc = z(f"工廠沒有查證過的排放數字，歐盟客戶就要用預設值算碳費。台灣螺栓是 {v['TW'][k]}，2026 年每公噸約 €{c['TW']:.0f}；越南 €{c['VN']:.0f}，印度 €{c['IN']:.0f}，中國 €{c['CN']:.0f}。選品項、年份、公噸數就看得到，附給歐洲客戶的英文信。", f"No verified factory data? The EU default value applies. Carbon steel bolts, 2026 imports: Taiwan about €{c['TW']:.0f} per tonne, Viet Nam €{c['VN']:.0f}, India €{c['IN']:.0f}, China €{c['CN']:.0f}. Pick the product, year and tonnage. Figures from Regulation (EU) 2026/1740.")
    qa = z([('台灣螺絲的預設值是多少？', f"碳鋼螺栓、螺帽、墊圈、自攻螺絲都是 {v['TW'][k]}，單位是每公噸產品排幾公噸 CO₂。2026 年再加 10%，2027 年加 20%，2028 年起加 30%。"), ('台灣碳費可以抵嗎？', '可以，<a href="' + DV['fee'] + '" rel="noopener">歐盟名單</a>上有台灣碳費，但只抵真的有繳的，一公噸 300 元，約憑證價的一成。年排放不到 2.5 萬公噸的廠不用繳，就沒得抵，要問線材廠。用預設值還不能抵，要等歐盟公布預設碳價。')],
           [('What is the default value for Taiwan?', f"{v['TW'][k]} tonnes of CO₂ per tonne for carbon steel screws, bolts, nuts and washers. Add 10% for 2026, 20% for 2027 and 30% from 2028."), ('Can Taiwan’s carbon fee be deducted?', 'Yes, it is <a href="' + DV['fee'] + '" rel="noopener">on the EU list</a>, but only what was really paid: NT$300 a tonne, about a tenth of the certificate price. Plants under 25,000 tonnes a year do not pay it, so ask about the wire rod mill. On default values, wait for the EU default carbon price.')])
    ld = {'@context': 'https://schema.org', '@graph': [{'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': z('出口一公斤', 'Export per Kilo'), 'item': SITE + DIR()}, {'@type': 'ListItem', 'position': 2, 'name': z('螺絲 CBAM 預設值', 'CBAM default values, CN 7318'), 'item': SITE + DIR() + DP}]}, {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': a, 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub(r'<[^>]+>', '', b)}} for a, b in qa]}]}
    ch = ''.join(f'<button type="button" data-co="{q}"{" class=on" if q == "CN" else ""}{" tabindex=-1" if q == "TW" else ""}><b>€{c[q]:.0f}</b><i><u style="height:{v[q][k] * .1 * CB["price"] / g * 100:.1f}%"></u><s style="height:{(c[q] - v[q][k] * .1 * CB["price"]) / g * 100:.1f}%"></s></i><em></em><span>{CN(q)}</span></button>' for q in v)
    dj = {'items': DV['items'], 'v': v, 'mk': DV['mk'], 'f': {y: CB['factor'][y] for y in ys}, 'bm': CB['bm'], 'p': CB['price'], 'n': {q: html.unescape(CN(q)) for q in v}, 'ne': {q: CE[q] for q in v}}
    return head(title, desc, DP, ld) + f"""<body class="lst trf dvb" data-v="4"><header class="z1"><a class="bk" href="./">{z('← 首頁', '← Home')}</a><h1><span>{z('沒數字，碳費付多少', 'CBAM without data')}</span><b id="hb">€{c['TW']:.0f}</b><small id="hs">{z('台灣螺栓每公噸，2026 年進口', 'Taiwan bolts, per tonne, 2026 imports')}</small></h1></header>
<nav class="z2" aria-label="{z('產品', 'Products')}">{SHIP}{outline('dv')}</nav>{tabs(z(['選品項', '四國比', '一年多少'], ['Product', 'Compare', 'Per year']))}
<section class="z3"><h2>{z('哪一種？', 'Which product?')}</h2><div class="di">{''.join(f'<button type="button" data-i="{i[0]}"{" class=on" if i[0] == k else ""}><span>{z(i[1], E(i[2]))}</span><small>{i[3]}</small></button>' for i in DV['items'])}</div><h2>{z('哪一年進口？', 'Import year')}</h2><div class="dy">{''.join(f'<button type="button" data-yr="{y}"{" class=on" if y == "2026" else ""}>{y}</button>' for y in ys)}</div><dl class="qa">{''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in qa)}</dl></section>
<section class="z4"><h2>{z('用預設值，每公噸要付幾歐元？點一國來比', 'Euro per tonne on default values. Tap a country')}</h2><div class="ch">{ch}</div><p class="kk"><span class="k3">{z('加成', 'Mark-up')}</span><span class="k1">{z('預設值本身', 'Default value')}</span><span>{z('碳鋼，不含白鐵', 'Carbon steel only')}</span></p><p class="fs" id="ds" role="status"></p><p class="nt">{z(f'出自歐盟公報 <a href="{DV["reg"]}" rel="noopener">2026/1740</a>；免費額度 {CB["bm"]}，憑證 €{CB["price"]}（{CB["quarter"][0]}）。之後的年份先用同一個價。', f'From <a href="{DV["reg"]}" rel="noopener">Regulation (EU) 2026/1740</a>; free allowance {CB["bm"]}, certificate €{CB["price"]} ({CB["quarter"][1]}), same price assumed for later years.')}</p></section>
<section class="z5"><p class="dn"><label for="qn">{z('一年進口幾公噸？', 'Tonnes a year')}</label><input id="qn" type="number" inputmode="decimal" min="0" step="10" value="200"></p><ol class="pb"><li><span>{z('買台灣', 'From Taiwan')}</span><b id="a1"></b><i id="i1"></i></li><li class="low"><span id="a2n"></span><b id="a2"></b><i id="i2"></i></li><li><span>{z('台灣這邊的加成', 'Mark-up in the Taiwan figure')}</span><b id="a3"></b></li></ol><p class="vd" id="av" role="status"></p><button type="button" class="ask" id="cta">{z('工廠要準備什麼？問 Bin', 'Get factory data: ask Bin')}</button><p class="lk"><button type="button" id="lt">{z('給歐洲客戶的英文信', 'Email to the factory')}</button><button type="button" class="q0" data-qd>{z('台灣碳費能抵嗎？', 'Taiwan carbon fee?')}</button></p></section>
{nav(prev, nxt, x, DP, False)}<dialog id="qd"><h2>{z('常見的問題', 'Questions')}</h2><dl>{''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in qa)}</dl><button type="button" class="x" data-qx>{z('知道了', 'OK')}</button></dialog><dialog id="ml"><h2>{z('給歐洲客戶的英文信', 'Email to the factory')}</h2><textarea id="mo" class="m2" readonly aria-label="{z('英文信', 'Email')}" spellcheck="false"></textarea><div class="mb"><button type="button" class="ask" id="mcp">{z('複製英文信', 'Copy email')}</button><button type="button" class="x" id="mx">{z('關閉', 'Close')}</button></div></dialog><script id="dvd" type="application/json">{J(dj)}</script>{tail().replace('<script src="' + UP() + 'talk.js', f'<script src="{UP()}dv.js?v={VER}"></script><script src="{UP()}talk.js')}""".replace(f'{z("資料：歐盟統計局，到", "Source: Eurostat, to")} {x["M"].replace("-", "/")}', z(f'來源：歐盟公報，{DV["day"].replace("-", "/")} 查', f'Source: EU Official Journal, checked {DV["day"].replace("-", "/")}'))
if __name__ == '__main__': main()
