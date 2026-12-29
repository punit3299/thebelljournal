import datetime, json, re, subprocess, sys, numpy as np

def esc(s): return s.replace('&', '&amp;')

def load_words(f):
    d = json.load(open(f)); w = d if isinstance(d, list) else d['words']
    return [(x['text'], x['start'], x['end']) for x in w if x.get('type', 'word') == 'word']

PUNCT=set("!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~\u0964\u0965\u201c\u201d\u2018\u2019\u2013\u2014\u2026")
def norm(t): return ''.join(c for c in t.lower() if c not in PUNCT and not c.isspace())

def find(W, phrase, after=0):
    p = [norm(x) for x in phrase.split()]
    for i in range(after, len(W) - len(p) + 1):
        if all(norm(W[i + k][0]) == p[k] for k in range(len(p))): return i
    raise SystemExit(f'phrase not found: {phrase}')

def envelope(mp3):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp3, '-ac', '1', '-ar', '8000', '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(float) / 32768
    hop = 8000 // 30; n = len(x) // hop
    rms = np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1))
    return np.clip(rms / np.percentile(rms, 98), 0, 1), n / 30

def rows(items):  # [(name, sub, value, dir, cue)]
    out = []
    for name, sub, val, d, cue in items:
        arrow = '▲ ' if d == 'up' else '▼ ' if d == 'dn' else ''
        out.append(f'<div class="row a" data-in="@{cue}"><div class="l">{esc(name)}<small>{esc(sub)}</small></div><div class="r {d}">{arrow}{val}</div></div>')
    return '<div class="rows">' + ''.join(out) + '</div>'

def build(cfg):
    W = load_words(cfg['words'])
    first = re.sub(r'[^\w ]', '', ' '.join(x[0] for x in W[:2]).lower())
    if first.startswith(('hello', 'good ', 'hi ', 'welcome', 'नमस', 'सुप्रभात')):
        raise SystemExit('script opens with a greeting: start with the biggest news fact instead')
    env, dur = envelope(cfg['audio'])
    if dur > 40: print(f'WARNING: {dur:.0f}s is too long, target 25-35 s: cut a story and redo the voice once')
    # scene starts
    starts, k = [], 0
    for sc in cfg['scenes']:
        k = find(W, sc['at'], k); starts.append(k)
    T = [0.0] + [max(0, W[i][1] - 0.12) for i in starts[1:]] + [round(dur, 2)]
    SEG = [(round(T[i], 2), round(T[i + 1], 2)) for i in range(len(starts))]
    # caption lines = sentences (break on . ! ? :)
    lines, cur = [], []
    for i, w in enumerate(W):
        cur.append(i)
        if re.search(r'[.!?:\u0964]$', w[0]) or i == len(W) - 1:
            lines.append(cur); cur = []
    LJ = []
    for li, idx in enumerate(lines):
        s = W[idx[0]][1] - 0.1 if li else 0.0
        e = W[lines[li + 1][0]][1] - 0.1 if li + 1 < len(lines) else dur
        text = ' '.join(W[i][0] for i in idx)
        ws = [[round(W[i][1], 3), round(W[i][2], 3)] for i in idx]
        LJ.append(f'[{s:.2f},{e:.2f},{json.dumps(text)},{json.dumps(ws)}]')
    html = []
    for n, sc in enumerate(cfg['scenes']):
        s0, e0 = SEG[n]
        body = sc['html']
        # @phrase -> seconds after the scene start when that phrase is spoken
        def rep(m):
            return f'{max(0.0, W[find(W, m.group(1), starts[n])][1] - s0 - 0.05):.2f}'
        body = re.sub(r'@\{([^}]*)\}', rep, body)
        body = re.sub(r'"@([^"]*)"', lambda m: '"' + rep(re.match(r'(.*)', m.group(1))) + '"', body)
        html.append(f'<!-- scene {n} -->\n<div class="scene" data-s="{s0}" data-e="{e0}">\n{body}\n</div>')
    out = open('template.html').read()
    look = cfg.get('look', (datetime.date.today().toordinal() + 2 + (1 if 'US' in cfg['date'] else 0)) % 5)
    out = out.replace('__LOOK__', str(look))
    out = out.replace('__DATE__', cfg['date']).replace('__SCENES__', '\n'.join(html) + '\n')
    out = out.replace('__SEG__', 'const SEG=[' + ', '.join(f'[{a}, {b}]' for a, b in SEG) + '];')
    out = out.replace('__LINES__', 'const LINES=[\n ' + ',\n '.join(LJ) + '\n];')
    out = out.replace('__ENV__', 'const ENV=[' + ', '.join(f'{v:.2f}' for v in env) + '];')
    out = out.replace('__WAVE__', str(SEG[-1][0] - 0.1))
    open(cfg['out'], 'w').write(out)
    print(cfg['out'], 'scenes', len(SEG), 'dur', round(dur, 2), SEG)

def hook(kick, title, value, sub, d='nu'):
    """Opening scene. value = the day's biggest number (or a short name); d = up | dn | nu. Visible from frame 1."""
    arrow = '▲ ' if d == 'up' else '▼ ' if d == 'dn' else ''
    size = ' long' if len(arrow + value) > 6 else ''
    return (f'<div class="hook"><div class="hk">{kick}</div><div class="ht">{title}</div>'
            f'<div class="hv {d}{size}">{arrow}{value}</div><div class="hs">{sub}</div></div>')

def end_card(title, sub):
    """Short closing scene (2-4 s). Links in Shorts descriptions/comments are not clickable, so the site name is shown here."""
    return (f'<div class="cta a" data-in="0" style="font-size:100px">{title}</div>'
            f'<div class="a" data-in=".1"><span class="pill">thebelljournal.pages.dev</span></div>'
            f'<div class="follow a" data-in=".2">{sub}</div>')

def card(kick, cnt, badge, co, amt, what):
    return (f'<div class="kick a" data-in="0">{kick}</div><div class="cnt2 a" data-in="0">{cnt}</div>'
            f'<div style="position:relative;height:700px"><div class="card a" data-in=".1"><span class="badge">{badge}</span>'
            f'<div class="co">{esc(co)}</div><div class="amt" style="color:#f3f5f8">{amt}</div><div class="what">{what}</div></div></div>')

def deal(tag, name, val, line, cue):
    return (f'<div class="deal a" data-in="@{cue}"><span class="tag">{tag}</span><div class="h"><div class="n">{esc(name)}</div>'
            f'<div class="v">{val}</div></div><p>{line}</p></div>')

def cta(when, anchor="india"):
    return (f'<div class="cta a" data-in="0">Full brief<br><span>every day</span><br>{when}</div>'
            f'<div class="a" data-in="@{{Link}}"><span class="pill">Link in description ↓</span></div>'
            f'<div class="follow a" data-in="@{{follow}}">Follow so you don\'t miss tomorrow\'s</div>')


INDIA = dict(audio='hi_in_narr2.mp3', words='hi_in_words2.json', out='reel_hi_in.html', date='THU 10 DEC · INDIA', scenes=[
 dict(at='नमस्ते', html='''<div class="kick a" data-in="0">Before the bell · GIFT Nifty</div>
<div class="num a" data-in="@{44}" style="font-size:330px;line-height:.9;text-align:right;white-space:nowrap"><span>▲ +</span><span class="c" data-to="44" data-t0="@{44}" data-t1="@{अंक}">0</span><div style="font-size:90px;text-align:right">PTS</div></div>
<div class="sub a" data-in="@{ऊपर}">vs Nifty 50's Wednesday close<br><span style="font-size:34px;color:#9aa3b2">At 7:01 AM IST · an indicator, not a forecast</span></div>'''),
 dict(at='रात भर में', html='<div class="kick a" data-in="0">While India slept</div>' + rows([
    ('S&P 500', 'US stocks · Wed close', '+0.01%', 'up', 'S&P'),
    ('Nasdaq', 'Composite · Wed close', '+0.16%', 'up', 'Nasdaq'),
    ('Brent (crude oil)', 'Asian trade, Thu', '−0.33%', 'dn', 'Brent'),
    ('Gold', 'Futures', '−0.37%', 'dn', 'gold'),
    ('Silver', 'Futures', '−1.67%', 'dn', 'silver')])),
 dict(at='बुधवार को', html='''<div class="kick a" data-in="0">Money flow · Wednesday</div>
<div class="flow a" data-in=".15">
 <div><b>Foreign investors</b><span class="up">₹<i class="c" data-to="3412" data-comma="1" data-t0="@{3412}" data-t1="@{करोड़ रुपये}" style="font-style:normal">0</i> cr</span><small class="up">▲ Net bought</small></div>
 <div><b>Domestic funds</b><span class="dn">₹<i class="c" data-to="654" data-comma="1" data-t0="@{654}" data-t1="@{रुपये बेचे}" style="font-style:normal">0</i> cr</span><small class="dn">▼ Net sold</small></div>
</div>
<div class="sub a" data-in="@{घरेलू}" style="font-size:34px;color:#9aa3b2">Provisional exchange data, cash market</div>'''),
 dict(at='बड़े सौदों में', html='<div class="kick a" data-in="0">Bulk &amp; block deals</div>' +
    deal('Reported · not confirmed', 'Mphasis', '~₹4,159 cr', 'Blackstone plans to sell about 9.5% in a block deal today', 'Blackstone') +
    deal('Block deals', 'Paytm', '~₹2,000 cr', 'About 1.83% changed hands as SAIF and Elevation sold', 'Paytm') +
    deal('Govt offer for sale', 'SAIL', 'up to ₹4,279 cr', 'Up to 7% on offer; retail investors bid on 11 Dec', 'SAIL')),
 dict(at='अब टॉप कंपनी', html=card('Top company news', '1 / 6', 'Project allotted', 'Power Grid', '₹31,428 cr', 'Transmission scheme to carry 7.5 GW of renewable power from Leh, Ladakh')),
 dict(at='Coal India', html=card('Top company news', '2 / 6', 'Letter of award', 'Coal India', '₹8,000 cr', '975 MW solar plus 2,540 MWh battery project at Bikaner, Rajasthan')),
 dict(at='NPST', html=card('Top company news', '3 / 6', 'Order win', 'NPST', '₹109 cr', 'About 46% of yearly revenue · payment switch for Sahakar Sarathi')),
 dict(at='UPL', html=card('Top company news', '4 / 6', 'Restructuring', 'UPL', '7.91% stake', 'Separate crop-protection listing dropped; Upswing swaps its holding into UPL shares')),
 dict(at='DCB Bank', html=card('Top company news', '5 / 6', 'Preferential issue', 'DCB Bank', '₹700 cr', 'New shares issued to five insurance companies')),
 dict(at='Zydus', html=card('Top company news', '6 / 6', 'Licensing deal', 'Zydus Lifesciences', 'US &amp; Canada', 'Exclusive deal with Polpharma Biologics for a guselkumab biosimilar')),
 dict(at='बस इतना', html=cta('8:30 AM IST')),
])

US = dict(audio='hi_us_narr2.mp3', words='hi_us_words2.json', out='reel_hi_us.html', date='THU 10 DEC · US', scenes=[
 dict(at='नमस्ते', html='''<div class="kick a" data-in="0">Before the bell</div>
<div class="huge a" data-in=".1" style="font-size:112px">S&amp;P 500 futures</div>
<div class="num red a" data-in="@{नीचे}"><span>▼ −0.84%</span></div>
<div class="sub a" data-in="@{खुलने}">vs Wednesday's close<br><span style="font-size:34px;color:#9aa3b2">At 8:44 AM ET (7:14 PM IST) · an indicator, not a forecast</span></div>'''),
 dict(at='बुधवार को', html='<div class="kick a" data-in="0">Overnight &amp; this morning</div>' + rows([
    ('S&P 500', 'Wed close', '+0.01%', 'up', 'S&P'),
    ('Nasdaq', 'Composite · Wed close', '+0.16%', 'up', 'Nasdaq'),
    ('Brent (crude oil)', 'Thu morning', '+0.98%', 'up', 'crude'),
    ('Gold', 'Spot, early US trade', '−1.57%', 'dn', 'gold'),
    ('Silver', 'Spot, early US trade', '−2.79%', 'dn', 'silver')])),
 dict(at='नवंबर की', html='''<div class="kick a" data-in="0">Inflation &amp; the Fed</div>
<div class="flow a" data-in=".15">
 <div><b>November CPI</b><span>3.7%</span><small style="color:#9aa3b2">Year on year · in line</small></div>
 <div><b>Fed rate</b><span class="up" style="color:#f3f5f8">+0.25</span><small style="color:#9aa3b2">Point hike · to 4.00–4.25%</small></div>
</div>
<div class="sub a" data-in="@{Fed}" style="font-size:34px;color:#9aa3b2">CPI per BLS · Fed decided Wednesday</div>'''),
 dict(at='अब टॉप कंपनी', html=card('Top company news', '1 / 6', 'Results', 'Broadcom', '$35.4B', 'Q4 revenue, up 97% · new $20B buyback')),
 dict(at='Ciena', html=card('Top company news', '2 / 6', 'Outlook raised', 'Ciena', '$8.6B', 'FY2027 revenue outlook · new $5B buyback')),
 dict(at='Frequency Electronics', html=card('Top company news', '3 / 6', 'Results', 'Frequency Electronics', '+35%', 'Quarterly revenue growth · backlog up 50% to about $123M')),
 dict(at='Adobe', html=card('Top company news', '4 / 6', 'Outlook', 'Adobe', '~3%', 'Expected recurring-revenue (ARR) growth in FY2027')),
 dict(at='Oxford', html=card('Top company news', '5 / 6', 'Outlook cut', 'Oxford Industries', '$0.80–1.00', 'New full-year adjusted EPS range · owns Tommy Bahama')),
 dict(at='Vail', html=card('Top company news', '6 / 6', 'Season passes', 'Vail Resorts', '−12%', 'Pass units sold to 7 Dec vs a year ago; pass dollars −5%')),
 dict(at='बस इतना', html=cta('7:30 PM IST', 'us')),
])

if __name__ == '__main__':
    for c in (INDIA, US) if len(sys.argv) < 2 else ([INDIA] if sys.argv[1] == 'in' else [US]):
        build(c)
