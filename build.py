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
def shift(m, k): q = int(m[:4]) * 12 + int(m[5:]) - 1 + k; return f'{q // 12}-{q % 12 + 1:02d}'

def calc(raw):
    last = max(raw.get('TW', {'0000-01': 0})); ms = [shift(last, k) for k in range(-23, 1)]; o = {'m': ms, 'c': {}}
    med = lambda v: statistics.median(v) if len(v) >= 6 else None
    for c in C:
        d = raw.get(c, {}); u = {m: d[m][0] / d[m][1] for m in ms if m in d and d[m][1] >= 100 and d[m][0] > 0}; mid = med(list(u.values()))
        if not mid: continue
        ok = {m: v for m, v in u.items() if mid / 3 <= v <= mid * 3}      # 重量填錯的月份：差 3 倍以上不算
        a, b = med([ok[m] for m in ms[12:] if m in ok]), med([ok[m] for m in ms[:12] if m in ok])
        if not a: continue
        o['c'][c] = {'p': round(a, 3), 'q': round(b, 3) if b else None, 'e': round(sum(d.get(m, [0, 0])[0] for m in ms[12:])), 'k': None if any(m in u and m not in ok for m in ms[12:]) else round(sum(d.get(m, [0, 0])[1] for m in ms[12:])), 'l': [round(ok[m], 2) if m in ok else None for m in ms]}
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
    order = [p[3] + '.html' for p in P] + ['us-tariff.html']; W = lambda f, s: open(f'{OUT}/{f}', 'w', encoding='utf-8').write(s); x = {'D': D, 'fx': fx, 'M': M}
    W('index.html', home(x)); W('us-tariff.html', tariff(x, order[-2], order[0]))
    for n, p in enumerate(P): W(order[n], page(x, p, order[n - 1], order[n + 1]))
    W('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{SITE}{u}</loc><lastmod>{M}-28</lastmod></url>' if u != 'us-tariff.html' else f'<url><loc>{SITE}{u}</loc><lastmod>{TARIFF_DAY}</lastmod></url>' for u in [''] + order) + '</urlset>\n')
    W('robots.txt', f'User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n')
    W('llms.txt', f'# 出口一公斤\n\n> 台灣貨在歐盟一公斤賣多少，和中國、越南等國比。數字是歐盟統計局的進口金額除以重量，近 12 個月的中位數，到 {M}。進口價含到港運費和保險。\n\n' + '\n'.join(f"- [{p[2]}]({SITE}{p[3]}.html)：台灣 {D[p[0]]['c']['TW']['p']:.2f} 歐元，中國 {D[p[0]]['c']['CN']['p']:.2f} 歐元" for p in P) + f'\n- [美國對台灣商品的關稅]({SITE}us-tariff.html)\n')
    json.dump({'month': M, 'fx': fx, 'products': {p[3]: {c.replace('EXT_EU27_2020', 'extra_eu'): v['p'] for c, v in D[p[0]]['c'].items()} for p in P}}, open('latest.json', 'w'), ensure_ascii=False, indent=1); shutil.copy('latest.json', OUT); print(M, fx, len(order), 'pages'); print({p[1]: (D[p[0]]['c']['TW']['p'], D[p[0]]['c']['CN']['p']) for p in P})

AUTHOR = 'https://opsprooflab.github.io/author.html'
VC = "<script>(function(){try{var S='epk',q=location.search;if(/[?&]nt=1/.test(q))localStorage.setItem('vc-nt','1');if(localStorage.getItem('vc-nt'))return;var d=new Date().toLocaleDateString('sv-SE',{timeZone:'Asia/Taipei'}),k='vc-'+S+'-'+d;if(localStorage.getItem(k))return;localStorage.setItem(k,'1');fetch('https://script.google.com/macros/s/AKfycbwaaGDeiywcLvpfQLHhl3dVi9zabM7cCq-796dW2G9WqoSPL6oQMo26179zSe8xPeps/exec',{method:'POST',mode:'no-cors',keepalive:true,body:JSON.stringify({s:S})}).catch(function(){})}catch(e){}})()</script>"
per = lambda m: f'{m[0].replace("-", "/")} 到 {m[-1].replace("-", "/")}'
def vs(a, b):
    r = a / b
    return ('差不多' if abs(r - 1) < .03 else f'貴 {(r - 1) * 100:.0f}%' if 1 < r < 2 else f'{r:.1f} 倍' if r >= 2 else f'便宜 {(1 - r) * 100:.0f}%')
def head(title, desc, path, ld):
    return f'''<!DOCTYPE html>
<html lang="zh-Hant-TW"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{SITE}{path}"><meta property="og:image" content="{SITE}og.png"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#BDE3F3"><link rel="icon" href="icon.svg" type="image/svg+xml"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@500;700;900&family=Noto+Sans+TC:wght@400;700;900&display=swap"><link rel="stylesheet" href="style.css?v={VER}">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')}</script><script>document.documentElement.classList.add('js')</script></head>'''
def info(x):
    return f'''<dialog id="info"><h2>這些數字怎麼來的</h2><dl><dt>怎麼算</dt><dd>歐盟 27 國的進口金額，除以進口重量，得到每個月的單價。再取近 12 個月的中間值。單價和平常差 3 倍以上的月份，多半是重量填錯，不算。</dd><dt>含什麼</dt><dd>進口價含到歐盟港口的運費和保險，不含歐盟關稅。你用出廠價比，要先加上運費。</dd><dt>怎麼看</dt><dd>同一個稅號裡款式差很多。一公斤比較貴，可能是賣得好，也可能是賣的東西不一樣。</dd><dt>來源</dt><dd>歐盟統計局 Eurostat（DS-045409），免費公開，資料到 {x['M'].replace('-', ' 年 ')} 月。每月更新。</dd><dt>匯率</dt><dd>美元用歐盟統計局月平均，台幣用臺灣期貨交易所公布的參考匯率。</dd><dt>也做了</dt><dd><a href="https://binchang2026.github.io/new-factory-radar/">新工廠雷達</a>、<a href="https://binchang2026.github.io/factory-abacus/">工廠算盤</a></dd></dl><button type="button" class="x" data-close>知道了</button></dialog>'''
def foot(x): return f'<p class="ft">資料：歐盟統計局，到 {x["M"].replace("-", "/")}<button type="button" data-info>怎麼算</button><a href="{AUTHOR}" rel="author noopener">Bin Chang</a></p>'
def scale(t, c, cn):
    """吊秤：兩個貨櫃，一公斤比較貴的那邊往下沉"""
    box = lambda k, n, v: f'<g class="bx {k}"><path class="cb" d="M0 0V44M-92 88L0 44L92 88"/><rect x="-122" y="88" width="244" height="158" rx="6"/><path class="rb" d="{"".join(f"M{q} 97v140" for q in range(-105, 110, 15))}"/><rect class="lb" x="-107" y="110" width="214" height="114" rx="3"/><text class="n" y="149">{n}</text><text class="v" y="207">€{v:.2f}</text></g>'
    return f'<svg class="sc" viewBox="0 0 640 390" role="img" aria-label="台灣一公斤 {t:.2f} 歐元，{cn} {c:.2f} 歐元" data-ta="{t}" data-tb="{c}"><path class="cb" d="M320 6v60"/><path class="hk" d="M296 40h48v30h-48z"/><g class="bm"><path d="M128 88L320 66L512 88L320 100z"/><circle cx="320" cy="84" r="9"/></g>{box("a", "台灣", t)}{box("b", cn, c)}</svg>'
def mine(fx):
    opt = ''.join(f'<option value="{k}">{n}</option>' for k, n in (('EUR', '歐元'), ('USD', '美元'), ('TWD', '台幣')) if k in fx)
    return f'<form class="my" onsubmit="return false"><label for="mp">你一公斤賣多少？</label><div><input id="mp" type="number" inputmode="decimal" min="0" step="any" placeholder="例如 3.8"><select id="mc" aria-label="幣別">{opt}</select></div><p class="ms" role="status">輸入報價，馬上看你站在哪裡。</p></form>'
def outline(cur):
    ol = ''
    for g, (n, one, col) in enumerate(GROUPS):
        ps = [p for p in P if p[4] == g]; ol += f'<div class="g{" cur" if any(p[3] == cur for p in ps) else ""}" style="--c:{col}"><p data-1="{one}"><b>{n}</b></p><div>' + ''.join(f'<a href="{p[3]}.html"{" aria-current=page" if p[3] == cur else ""} title="{p[2]}">{p[1]}</a>' for p in ps) + '</div></div>'
    return ol + f'<div class="g gt{" cur" if cur == "us-tariff" else ""}" style="--c:#0B2E4A"><p data-1="稅"><b>關稅</b></p><div><a href="us-tariff.html"{" aria-current=page" if cur == "us-tariff" else ""} title="美國對台灣商品的關稅">美國</a></div></div>'
J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

def home(x):
    D = x['D']; d0 = D['7318']['c']; t, c = d0['TW']['p'], d0['CN']['p']; data = {p[3]: [p[2], D[p[0]]['c']['TW']['p'], D[p[0]]['c']['CN']['p'], {k: v['p'] for k, v in D[p[0]]['c'].items() if k != 'EXT_EU27_2020'}] for p in P}
    ship = ''.join(f'<div class="st" style="--c:{GROUPS[g][2]}">' + ''.join(f'<a href="{p[3]}.html" data-p="{p[3]}"{" class=on" if p[0] == "7318" else ""} title="{p[2]}">{p[1]}</a>' for p in P if p[4] == g) + '</div>' for g in range(6))
    title = '出口一公斤｜台灣貨在歐洲一公斤賣多少，44 種產品和中國比'; desc = f'台灣螺絲在歐盟一公斤賣 {t:.2f} 歐元，中國 {c:.2f} 歐元。螺絲、手工具、自行車、汽車零件等 44 種出口產品，看單價、看走勢，也能輸入自己的報價比一比。'
    ld = {'@context': 'https://schema.org', '@graph': [{'@type': 'WebSite', 'name': '出口一公斤', 'url': SITE, 'inLanguage': 'zh-Hant-TW'}, {'@type': 'Dataset', 'name': '台灣出口歐盟每公斤單價', 'description': desc, 'url': SITE, 'isBasedOn': 'https://ec.europa.eu/eurostat/web/international-trade-in-goods', 'license': 'https://ec.europa.eu/eurostat/help/copyright-notice', 'temporalCoverage': x['M'], 'creator': {'@type': 'Person', 'name': 'Bin Chang'}}]}
    return head(title, desc, '', ld) + f'''<body class="home"><header class="hd"><p class="bd">出口一公斤</p><h1><span>台灣<em id="hn">{E(P[0][2])}</em><br>在歐洲，一公斤賣</span><b class="num"><small>€</small><i id="hv">{t:.2f}</i></b></h1><p class="ld">和中國比，<b id="hr">{vs(t, c)}</b></p></header>
<main class="mid">{scale(t, c, '中國')}<ol class="rk" aria-label="各國一公斤單價"></ol></main>{mine(x['fx'])}<section class="ship" aria-label="選產品"><p class="tip">點一個貨櫃，換產品</p><div class="stk">{ship}</div><svg class="hull" viewBox="0 0 400 40" preserveAspectRatio="none" aria-hidden="true"><path d="M0 0h400l-22 40H20z"/></svg></section>
<nav class="nx"><a class="go" id="go" href="fasteners.html"><span>看 8 個國家和兩年走勢</span><span>→</span></a><div class="g2"><a href="us-tariff.html">美國關稅現在幾 %</a></div></nav><footer>{foot(x)}</footer>{info(x)}<script id="d" type="application/json">{J({'p': data, 'fx': x['fx'], 'n': C})}</script><script src="app.js?v={VER}"></script>{VC}</body></html>'''

def page(x, p, prev, nxt):
    d = x['D'][p[0]]; c = d['c']; t, n = c['TW'], c['CN']; rank = sorted((k for k in c if k != 'EXT_EU27_2020'), key=lambda k: -c[k]['p']); pos = rank.index('TW') + 1; m = d['m'][12:]
    li = ''.join(f'<li><button type="button" data-c="{k}"{" class=tw" if k == "TW" else ""}><span>{C[k]}</span><b>€{c[k]["p"]:.2f}</b><i></i></button></li>' for k in sorted(c, key=lambda k: -c[k]['p']))
    title = f'{p[2]}出口歐盟，台灣一公斤 {t["p"]:.2f} 歐元、中國 {n["p"]:.2f}｜出口一公斤'; desc = f'近 12 個月（{per(m)}），台灣{p[2]}在歐盟的進口單價一公斤 {t["p"]:.2f} 歐元，{"和中國" + vs(t["p"], n["p"]) if "差" in vs(t["p"], n["p"]) else "是中國的 " + vs(t["p"], n["p"]) if "倍" in vs(t["p"], n["p"]) else "比中國" + vs(t["p"], n["p"])}，在 {len(rank)} 個國家排第 {pos}。稅號 {p[0]}。'
    ld = {'@context': 'https://schema.org', '@graph': [{'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': '出口一公斤', 'item': SITE}, {'@type': 'ListItem', 'position': 2, 'name': p[2], 'item': f'{SITE}{p[3]}.html'}]}, {'@type': 'Dataset', 'name': f'{p[2]}（HS {p[0]}）歐盟進口每公斤單價', 'description': desc, 'url': f'{SITE}{p[3]}.html', 'temporalCoverage': f'{d["m"][0]}/{d["m"][-1]}', 'isBasedOn': 'https://ec.europa.eu/eurostat/web/international-trade-in-goods', 'license': 'https://ec.europa.eu/eurostat/help/copyright-notice', 'creator': {'@type': 'Person', 'name': 'Bin Chang'}}]}
    more = '<a class="mo" href="https://b2bworks-taiwan.github.io/" rel="noopener">找螺絲的海外訂單</a>' if p[0] == '7318' else ''; more = '<div class="mos">' + more + '</div>'
    return head(title, desc, f'{p[3]}.html', ld) + f'''<body class="lst" data-v="4" data-name="{p[2]}"><header class="z1"><a class="bk" href="./">← 首頁</a><h1><span>{p[2]}</span><b>€{t['p']:.2f}</b><small>台灣一公斤，{per(m)}</small></h1></header>
<nav class="z2" aria-label="產品"><div class="wv" aria-hidden="true"><svg class="bt0" viewBox="0 0 44 24"><path d="M2 13h40l-6 10H9z"/><path d="M10 5h7v7h-7zM18 5h7v7h-7zM18 0h7v4h-7z" class="k"/><path d="M31 3h6v9h-6z"/></svg></div>{outline(p[3])}</nav>
<div class="tabs" role="tablist"><button type="button" data-t="3">各國</button><button type="button" data-t="4" class="on">比一比</button><button type="button" data-t="5">我的報價</button></div>
<section class="z3"><h2>點一個國家，和台灣比</h2><ul class="fl">{li}</ul></section>
<section class="z4" id="box"><div class="bar"><div class="ty"><button type="button" data-w="s" class="on">吊秤</button><button type="button" data-w="l">兩年走勢</button></div><span data-b="FS"></span></div><div class="vw">{scale(t['p'], n['p'], '中國')}<div class="ln" hidden></div></div><p class="say" role="status"></p></section>
<section class="z5">{mine(x['fx'])}<dl class="kv"><dt>一年前</dt><dd id="k1"></dd><dt>一年賣到歐盟</dt><dd id="k2"></dd><dt>重量</dt><dd id="k3"></dd><dt>排名</dt><dd>{len(rank)} 國第 {pos} 貴</dd><dt>稅號</dt><dd>HS {p[0]}</dd></dl>{more}</section>
<footer class="z6"><a data-b="PV" href="{prev}">上一頁</a><span data-b="CP"></span><a data-b="NX" href="{nxt}">下一頁</a>{foot(x)}</footer>{info(x)}<p class="toast" role="status"></p><script id="d" type="application/json">{J({'m': d['m'], 'c': c, 'n': C, 'fx': x['fx']})}</script><script src="app.js?v={VER}"></script>{VC}</body></html>'''

TARIFF_DAY = '2026-12-25'
def tariff(x, prev, nxt):
    fr = 'https://www.federalregister.gov/documents/2026/12/03/2026-24558/notice-of-determination-and-request-for-comments-concerning-proposed-action-in-the-section-301'; T = json.load(open('src/tariff.json', encoding='utf-8'))
    title = '美國對台灣商品的關稅：現在 10%，擬議 15%，都含原本關稅｜出口一公斤'; desc = '台灣一般工業品輸美，現在最低 10%；美國 2026/12/3 公告擬議提高到 15%，還沒生效。兩個數字都含原本的關稅，不往上疊。輸入你的原本稅率，馬上看差多少。'
    q = [('台灣貨現在輸美關稅多少？', T['now']), ('15% 生效了嗎？', T['next']), ('鋼鐵、鋁、汽車零件也一樣嗎？', T['s232'])]
    ld = {'@context': 'https://schema.org', '@graph': [{'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': '出口一公斤', 'item': SITE}, {'@type': 'ListItem', 'position': 2, 'name': '美國關稅', 'item': f'{SITE}us-tariff.html'}]}, {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': a, 'acceptedAnswer': {'@type': 'Answer', 'text': b}} for a, b in q]}]}
    st = ''.join(f'<li class="{s[2]}"><time>{s[0]}</time><span>{s[1]}</span></li>' for s in T['steps'])
    return head(title, desc, 'us-tariff.html', ld) + f'''<body class="lst trf" data-v="4"><header class="z1"><a class="bk" href="./">← 首頁</a><h1><span>美國關稅</span><b>10%<i>→</i>15%</b><small>台灣一般工業品，{TARIFF_DAY.replace('-', '/')} 查</small></h1></header>
<nav class="z2" aria-label="產品"><div class="wv" aria-hidden="true"><svg class="bt0" viewBox="0 0 44 24"><path d="M2 13h40l-6 10H9z"/><path d="M10 5h7v7h-7zM18 5h7v7h-7zM18 0h7v4h-7z" class="k"/><path d="M31 3h6v9h-6z"/></svg></div>{outline('us-tariff')}</nav>
<div class="tabs" role="tablist"><button type="button" data-t="3">時間表</button><button type="button" data-t="4" class="on">算稅率</button><button type="button" data-t="5">問答</button></div>
<section class="z3"><h2>走到哪了</h2><ol class="tl">{st}</ol></section>
<section class="z4"><h2>你的產品原本稅率幾 %？</h2><div class="rg"><input id="mf" type="range" min="0" max="25" step="0.1" value="2.5" aria-label="原本稅率"><b id="mv">2.5%</b></div><div class="tb"><div class="t1"><span>現在</span><i></i><b></b></div><div class="t2"><span>擬議</span><i></i><b></b></div></div><p class="say" id="ts" role="status"></p><p class="nt">適用照 301 條款的商品。鋼鐵、鋁、銅、汽車零件、木製品、半導體等另照 232 條款，不看這個。</p></section>
<section class="z5"><dl class="qa">{''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in q)}</dl><p class="lk"><a href="{fr}" rel="noopener">美國聯邦公報原文</a><a href="https://hts.usitc.gov/" rel="noopener">查原本稅率</a></p></section>
<footer class="z6"><a data-b="PV" href="{prev}">上一頁</a><a data-b="NX" href="{nxt}">下一頁</a>{foot(x)}</footer>{info(x)}<p class="toast" role="status"></p><script src="app.js?v={VER}"></script>{VC}</body></html>'''
if __name__ == '__main__': main()
