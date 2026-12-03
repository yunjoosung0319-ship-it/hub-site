# 주성AI NEWS 빌드: python3 build.py <public 폴더>
# <public>/ai/ 아래를 다시 쓰고, <public>/sitemap.xml에 /ai/ URL을 합쳐 넣음.
# 허브 build.py가 sitemap.xml을 새로 쓰므로, 허브를 다시 빌드했다면 이 스크립트를 그 뒤에 한 번 더 돌릴 것.
import os, sys, html, json, shutil, re
from datetime import datetime, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tools import TOOLS, VERDICTS, AUDIENCES, DIRECTORY, plugin_name
AUD = {k: (l, d) for k, l, d in AUDIENCES}
VORD = {'rec': 0, 'try': 1, 'cond': 2, 'skip': 3}
from posts import POSTS

PUB = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public')
OUT = os.path.join(PUB, 'ai')
SITE = 'https://yoonjoosung.com'
BASE = '/ai'
NAME = '주성AI NEWS'
YT = 'https://www.youtube.com/@joosungai'
e = html.escape
TBY = {t['slug']: t for t in TOOLS}
POSTS = sorted(POSTS, key=lambda p: p['date'], reverse=True)

def dk(d):
    y, m, dd = d.split('-'); return f'{y}.{m}.{dd}'

UPDATED = max([t['checked'] for t in TOOLS] + [p['date'] for p in POSTS])

GUIDES = [
 dict(slug='basics', title='스킬, 플러그인, MCP는 뭐가 달라요?', summary='클로드 코드에 기능을 더하는 네 가지 방법과 설치·삭제 명령을 3분 만에.', date='2026-12-03', label='처음이라면'),
 dict(slug='check', title='깔기 전 5분 확인법', summary='복사본 저장소, 몰래 켜진 통계, 유료 기능, 쿠키 요구까지 스스로 거르는 여섯 가지 순서.', date='2026-12-03', label='스스로 확인하기'),
 dict(slug='how', title='이 사이트는 내용을 이렇게 검증해요', summary='매일 자동 대조, 배포 전 검사기, 7일마다 사람이 다시 읽기. 틀린 정보를 걸러 내는 세 겹 확인.', date='2026-12-03', label='검증 방식'),
]

def head(title, desc, path, extra='', og_type='website'):
    return f'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-5596703117130875" crossorigin="anonymous"></script>
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}{path}">
<link rel="alternate" type="application/rss+xml" title="{NAME}" href="{SITE}{BASE}/feed.xml">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/og.png">
<meta name="theme-color" content="#F5F2EA">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%232B2724'/%3E%3Ctext x='32' y='43' font-size='30' font-family='sans-serif' font-weight='800' text-anchor='middle' fill='%23D97757'%3E%EC%A3%BC%3C/text%3E%3C/svg%3E">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="{BASE}/style.css">
{extra}</head>
<body>
<div class="w">
<nav>
  <a class="logo" href="{BASE}/"><i>주</i>주성AI <span>NEWS</span></a>
  <div class="links"><a href="{BASE}/news/">소식</a><a href="{BASE}/tools/">도구 모음</a><a href="{BASE}/all/">전체 목록</a><a href="{BASE}/guides/">가이드</a></div>
</nav>
'''

FOOT = f'''<footer>
  <span>© 2026 윤주성 · <a href="{YT}" rel="noopener">유튜브 주성AI</a> · <a href="/">yoonjoosung.com</a></span>
  <span><a href="{BASE}/feed.xml">RSS</a> · <a href="/privacy/">개인정보처리방침</a></span>
</footer>
<p class="disc">자료 조사와 정리는 AI(Claude)와 함께 하고, 판정 기준과 최종 확인은 주성AI가 정해요. 홍보비·제휴 링크는 받지 않아요.</p>
</div>
<script src="{BASE}/app.js" defer></script>
</body>
</html>
'''

def badge(v):
    return f'<span class="vd vd-{v}">{e(VERDICTS[v][0])}</span>'

def mono(t, big=False):
    return f'<span class="mono mono-{t["verdict"]}{" big" if big else ""}" aria-hidden="true">{e(t["name"][0])}</span>'

def status(t):
    return '직접 써 봄' if t['used'] else '저장소·문서 확인'

def tcard(t):
    kw = ' '.join([t['name'], t['cat'], t['kind'], t['one']] + t['tags']).lower()
    return f'''<li data-v="{t['verdict']}" data-a="{' '.join(t['aud'])}" data-k="{e(kw)}"><a class="tc" href="{BASE}/tools/{t['slug']}/">
  {mono(t)}
  <span class="tc-b"><span class="tc-top"><b>{e(t['name'])}</b>{badge(t['verdict'])}{'<span class="vd vd-used">써 봄</span>' if t.get('used') else ''}{'<span class="vd vd-mine">주성 사용 중</span>' if t.get('mine') else ''}</span>
  <span class="tc-one">{e(t['one'])}</span>
  <span class="tc-meta">{e(t['cat'])} · {e(t['kind'])} · {e(t['cost'].split(' (')[0])}{f" · 설치 {fmt_n(t['installs'][0])}" if t.get('installs') else ''} · {dk(t['checked'])} 확인</span></span>
</a></li>'''

def fmt_n(n):
    return f'{n/10000:.0f}만' if n >= 100000 else (f'{n/10000:.1f}만' if n >= 10000 else f'{n:,}')

def pcard(p):
    k = '영상 요약' if p['kind'] == 'video' else '새 소식'
    return f'''<li><a class="pc" href="{BASE}/news/{p['slug']}/"><span class="pc-k">{k} · <time datetime="{p['date']}">{dk(p['date'])}</time></span><b>{e(p['title'])}</b><span>{e(p['summary'])}</span></a></li>'''

def gcard(g):
    return f'<a class="guide" href="{BASE}/guides/{g["slug"]}/"><span class="g-k">{e(g["label"])}</span><b>{e(g["title"])}</b><span>{e(g["summary"])}</span></a>'

def write(path, s):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f: f.write(s)

def search_box(ph='도구·글 검색 (예: 디자인, 영상)'):
    return f'''<div class="search" role="search"><label class="sr" for="q">검색</label>
<input id="q" type="search" placeholder="{ph}" autocomplete="off" enterkeyhint="search">
<ul id="qres" class="qres" hidden></ul></div>'''

def search_index():
    items = []
    for t in TOOLS:
        items.append(dict(t='도구', n=t['name'], u=f'{BASE}/tools/{t["slug"]}/', d=t['one'],
                          k=' '.join([t['name'], t['cat'], t['kind'], t['cost'], VERDICTS[t['verdict']][0], t['one'], t['repo']] + t['tags'] + [AUD[a][0] for a in t['aud']] + t['what'] + t['for_whom'])))
    for p in POSTS:
        items.append(dict(t='소식', n=p['title'], u=f'{BASE}/news/{p["slug"]}/', d=p['summary'],
                          k=p['title'] + ' ' + p['summary'] + ' ' + re.sub('<[^>]+>', ' ', p['body'])))
    for g in GUIDES:
        items.append(dict(t='가이드', n=g['title'], u=f'{BASE}/guides/{g["slug"]}/', d=g['summary'], k=g['title'] + ' ' + g['summary']))
    return items

def chips(scope_counts, attr):
    out = f'<button class="chip on" data-f="all" data-a="{attr}">전체 {len(TOOLS)}</button>'
    for k, (label, n) in scope_counts.items():
        if n: out += f'<button class="chip" data-f="{e(k)}" data-a="{attr}">{e(label)} {n}</button>'
    return out

# ---------- home ----------
def home():
    ld = {"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": f'{SITE}{BASE}/',
          "description": '클로드 코드와 AI 도구 소식, 설치 전에 확인한 스킬·플러그인 모음.'}
    return head(f'{NAME} · 클로드 코드 스킬·플러그인 소식과 확인 노트',
                '클로드 코드(Claude Code) 스킬·플러그인·MCP를 설치 전에 확인하고 한국어로 정리해요. 공식 출처, 무료·유료, 주의점, 설치 명령, 최신 확인일까지.',
                f'{BASE}/', f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n') + f'''
<header class="hero">
  <span class="eyebrow">{dk(UPDATED)} 업데이트</span>
  <h1>클로드 코드 도구,<br><em>깔기 전에</em> 확인하세요</h1>
  <p class="lead">"댓글 남기면 설치법 보내드려요"는 이제 그만. 새로 나온 스킬·플러그인을 공식 저장소부터 확인하고, 무료·유료와 조심할 점, 설치 명령을 한국어로 정리해요.</p>
  {search_box()}
  <nav class="audnav" aria-label="대상별 바로가기">{''.join(f'<a href="#a-{k}">{e(l)}</a>' for k, l, _ in AUDIENCES)}</nav>
</header>

<section aria-labelledby="h-news">
  <div class="sec-h"><h2 id="h-news">새 소식</h2><a class="more" href="{BASE}/news/">전체 보기 →</a></div>
  <ul class="plist">{''.join(pcard(p) for p in POSTS[:5])}</ul>
</section>

{recent_changes()}
<section class="card dirbox"><h2>전체 목록도 있어요</h2><p>여기 도구 모음은 하나씩 확인한 {len(TOOLS)}개예요. Anthropic 공식 마켓에 올라온 플러그인 <b>{len(DIRECTORY['official'])}개</b>와 커뮤니티 마켓 <b>{len(DIRECTORY['community']):,}개</b>는 <a href="{BASE}/all/">전체 목록</a>에서 원문 그대로 검색할 수 있어요. 매일 다시 받아요.</p></section>
{aud_sections()}

<section aria-labelledby="h-guides">
  <div class="sec-h"><h2 id="h-guides">처음이라면</h2><a class="more" href="{BASE}/guides/">가이드 →</a></div>
  <div class="two">{''.join(gcard(g) for g in GUIDES)}</div>
</section>

<section class="card how">
  <h2>판정은 이렇게 해요</h2>
  <ul class="vlist">{''.join(f'<li>{badge(k)}<span>{e(VERDICTS[k][1])}</span></li>' for k in VERDICTS)}</ul>
  <p>도구마다 공식 저장소와 README, 라이선스, 밖으로 나가는 데이터, 유료 기능을 확인하고 날짜를 적어요. 실제로 설치해 써 본 도구에는 <b>직접 써 봄</b> 표시를 따로 붙여요. 확인일이 오래된 도구는 다시 확인해서 개정일을 바꿔요.</p>
</section>
''' + FOOT

def aud_sections():
    out = ''
    for k, label, desc in AUDIENCES:
        ts = sorted([t for t in TOOLS if k in t['aud']], key=lambda t: (VORD[t['verdict']], t['aud'].index(k)))
        n = len(ts)
        out += f'''<section id="a-{k}" class="aud" aria-labelledby="h-{k}">
  <div class="sec-h"><div><h2 id="h-{k}">{e(label)}</h2><p class="aud-d">{e(desc)}</p></div><a class="more" href="{BASE}/tools/?a={k}">{n}개 모두 보기 →</a></div>
  <ul class="tlist">{''.join(tcard(t) for t in ts[:4])}</ul>
</section>'''
    return out

def tagcloud(limit=24):
    from collections import Counter
    c = Counter(tag for t in TOOLS for tag in t['tags'])
    return ''.join(f'<a class="tg" href="{BASE}/tools/?q={e(tag)}">#{e(tag)}</a>' for tag, _ in c.most_common(limit))

def mine_card(t):
    if not t.get('mine') or t.get('used'): return ''
    return '<div class="card mine"><h2>주성이 깔아 둔 도구</h2><p>주성AI가 실제로 설치해 둔 도구예요. 다만 아직 써 본 결과를 따로 기록하지 않아서, 이 페이지 내용은 공식 문서를 확인한 범위예요. 써 보면 결과를 여기에 추가할게요.</p></div>'

def used_card(t):
    if not t.get('used_note'): return ''
    return '<div class="card used"><h2>직접 써 봤어요</h2>' + ''.join(f'<p>{e(x)}</p>' for x in t['used_note']) + '</div>'

def changes_card(t):
    ch = t.get('changes') or []
    rows = ''.join(f'<li><time>{dk(d)}</time><span>{e(x)}</span></li>' for d, x in ch)
    body = f'<ul class="chg">{rows}</ul>' if ch else '<p>처음 확인한 뒤로 공식 README나 마켓 등록 정보에 바뀐 내용이 없어요.</p>'
    return f'''<div class="card"><h2>변경 기록</h2>{body}<p class="src">매일 공식 README와 공식 마켓 등록 정보를 자동으로 비교해요. 바뀐 게 있으면 내용을 다시 확인해서 이 페이지를 고치고 날짜를 남겨요.</p></div>'''

def recent_changes():
    ch = sorted([(c[0], c[1], t) for t in TOOLS for c in (t.get('changes') or [])], key=lambda x: x[0], reverse=True)[:5]
    if not ch: return ''
    return '<section><div class="sec-h"><h2>최근 바뀐 도구</h2></div><ul class="chg card">' + ''.join(f'<li><time>{dk(d)}</time><span><a href="{BASE}/tools/{t["slug"]}/"><b>{e(t["name"])}</b></a> {e(x)}</span></li>' for d, x, t in ch) + '</ul></section>'

# ---------- tools collection ----------
def tools_index():
    vc = {k: (VERDICTS[k][0], sum(1 for t in TOOLS if t['verdict'] == k)) for k in VERDICTS}
    ac = {k: (l, sum(1 for t in TOOLS if k in t['aud'])) for k, l, _ in AUDIENCES}
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": f'{NAME} 도구 모음',
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f'{SITE}{BASE}/tools/{t["slug"]}/', "name": t['name']} for i, t in enumerate(TOOLS)]}
    return head(f'클로드 코드 스킬·플러그인 모음 · {NAME}',
                '클로드 코드(Claude Code) 스킬·플러그인·MCP 서버를 초보·직장인, 디자이너, 영상, 게임, 웹·앱 개발 등 대상별로 모았어요. 도구마다 공식 저장소, 비용, 주의점, 설치 명령, 최신 확인일.',
                f'{BASE}/tools/', f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n') + f'''
<header class="hero">
  <span class="eyebrow">도구 {len(TOOLS)}개 · 최신 확인 {dk(max(t['checked'] for t in TOOLS))}</span>
  <h1>클로드 코드 <em>도구 모음</em></h1>
  <p class="lead">설치 전에 확인한 스킬·플러그인·MCP만 올려요. 누구에게 맞는지, 판정, 태그로 거르거나 하고 싶은 일로 검색해 보세요.</p>
  {search_box('하고 싶은 일로 검색 (예: 영상, 리서치)')}
</header>
<section>
  <div class="filters"><div class="chips" role="group" aria-label="판정">{chips(vc, 'v')}</div>
  <div class="chips" role="group" aria-label="대상">{chips(ac, 'a')}</div></div>
  <div class="tags-cloud" aria-label="많이 쓰는 태그">{tagcloud()}</div>
  <p class="qinfo" id="qinfo" hidden></p>
  <ul class="tlist" id="tlist">{''.join(tcard(t) for t in sorted(TOOLS, key=lambda t: VORD[t['verdict']]))}</ul>
  <p class="empty" id="tempty" hidden>조건에 맞는 도구가 없어요.</p>
</section>
<div class="card"><h2>찾는 도구가 없나요?</h2><p>매일 새 도구를 확인해서 추가하고 있어요. 확인 순서는 <a href="{BASE}/guides/check/">깔기 전 5분 확인법</a>에 있어요.</p></div>
''' + FOOT

def tool_page(t):
    url = f'https://github.com/{t["repo"]}'
    owner = t['repo'].split('/')[0]
    safety = ''.join(f'<li class="s-{k}"><span class="si" aria-hidden="true">{"✓" if k == "ok" else "!"}</span><span>{txt}</span></li>' for k, txt in t['safety'])
    inst = ''.join(f'''<div class="step"><div class="st-h">{e(lbl)}</div><div class="code"><pre><code>{e(cmd)}</code></pre><button class="copy" type="button">복사</button></div>{f'<p class="st-n">{e(note)}</p>' if note else ''}</div>''' for lbl, cmd, note in t['install'])
    related = [p for p in POSTS if t['slug'] in p.get('tools', [])]
    rel = f'<section><div class="sec-h"><h2>이 도구가 나온 글</h2></div><ul class="plist">{"".join(pcard(p) for p in related)}</ul></section>' if related else ''
    others = ''.join(tcard(o) for o in sorted([o for o in TOOLS if o is not t and set(o['aud']) & set(t['aud'])], key=lambda o: (-len(set(o['aud']) & set(t['aud'])), VORD[o['verdict']]))[:4])
    ld = {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": t['name'], "applicationCategory": "DeveloperApplication",
          "description": t['one'], "url": url, "dateModified": t['checked'], "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}
    site_link = f'<a href="{t["site"]}" rel="noopener">{e(t["site"].replace("https://", ""))}</a>' if t['site'] else '없음 (저장소가 공식)'
    return head(f'{t["name"]} 설치법·주의점 ({t["cat"]}) · {NAME}',
                f'{t["name"]}: {t["one"]} 공식 저장소, 무료·유료, 안전 주의점, 클로드 코드 설치 명령. {dk(t["checked"])} 확인.',
                f'{BASE}/tools/{t["slug"]}/', f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n') + f'''
<a class="back" href="{BASE}/tools/">← 도구 모음</a>
<header class="dh">{mono(t, True)}<div><div class="kind">{e(t['cat'])} · {e(t['kind'])}</div><h1>{e(t['name'])}</h1></div></header>
<p class="one">{e(t['one'])}</p>
<div class="tags">{''.join(f'<a class="tg aud-t" href="{BASE}/tools/?a={a}">{e(AUD[a][0])}</a>' for a in t['aud'])}{''.join(f'<a class="tg" href="{BASE}/tools/?q={e(x)}">#{e(x)}</a>' for x in t['tags'])}</div>
<div class="verdict-box">{badge(t['verdict'])}<span>{e(VERDICTS[t['verdict']][1])}</span></div>

<dl class="facts">
  <div><dt>공식 저장소</dt><dd><a href="{url}" rel="noopener"><code>{e(t['repo'])}</code></a></dd></div>
  <div><dt>만든 곳</dt><dd>{e(t['maker'])}</dd></div>
  <div><dt>비용</dt><dd>{e(t['cost'])}</dd></div>
  <div><dt>라이선스</dt><dd>{e(t['license'])}</dd></div>
  <div><dt>공식 사이트</dt><dd>{site_link}</dd></div>
  <div><dt>최신 확인</dt><dd>{dk(t['checked'])} · {status(t)}</dd></div>
  <div><dt>내용 검토</dt><dd>{dk(t['reviewed'])} 사람이 다시 읽음 · <a href="{BASE}/guides/how/">검증 방식</a></dd></div>
  {f'<div><dt>설치 수</dt><dd>{t["installs"][0]:,}회 (Claude 공식 디렉터리, {dk(t["installs"][1])} 기준)</dd></div>' if t.get('installs') else ''}
  <div><dt>공식 정보 변경</dt><dd>{dk(t['changes'][0][0]) + ' 반영' if t.get('changes') else '처음 확인 이후 없음'}</dd></div>
</dl>

{mine_card(t)}{used_card(t)}<div class="card"><h2>무엇을 해 주나요</h2>{''.join(f'<p>{e(p)}</p>' for p in t['what'])}</div>

<div class="fit">
  <div class="card"><h2>이런 분께 맞아요</h2><ul class="can">{''.join(f'<li>{e(x)}</li>' for x in t['for_whom'])}</ul></div>
  <div class="card"><h2>이런 분은 없어도 돼요</h2><ul class="can no">{''.join(f'<li>{e(x)}</li>' for x in t['not_for'])}</ul></div>
</div>

<div class="card"><h2>설치 전에 알아 둘 점</h2><ul class="safe">{safety}</ul>
<p class="fake">⚠ 이름이 같은 복사본 저장소가 있을 수 있어요. 주소가 <code>github.com/{e(owner)}/</code>로 시작하는지 확인하고 설치하세요.</p></div>

<div class="card"><h2>필요한 것</h2><ul class="can">{''.join(f'<li>{e(x)}</li>' for x in t['needs'])}</ul></div>

<div class="card"><h2>설치 방법</h2>{inst}
<div class="step"><div class="st-h">설치 후 처음 해 볼 말</div><div class="code"><pre><code>{e(t['first_try'])}</code></pre><button class="copy" type="button">복사</button></div></div>
<p class="src">명령어는 {dk(t['checked'])} 공식 README 기준이에요. 바뀌었을 수 있으니 <a href="{url}#readme" rel="noopener">공식 README</a>도 함께 보세요.</p></div>
{changes_card(t)}
{rel}
<section>
  <div class="sec-h"><h2>비슷한 사람들이 쓰는 도구</h2><a class="more" href="{BASE}/tools/?a={t['aud'][0]}">더 보기 →</a></div>
  <ul class="tlist">{others}</ul>
</section>
''' + FOOT

# ---------- all (directory) ----------
def all_json():
    card = {}
    for t in TOOLS:
        n = plugin_name(t)
        if n: card[n] = t['slug']
    o = [[x['name'], x['desc'], x.get('cat', ''), x['url'], x.get('installs', 0), card.get(x['name'], '')] for x in DIRECTORY['official']]
    c = [[x['name'], x['desc'], x['url'], ''] for x in DIRECTORY['community']]
    return {'f': DIRECTORY['fetched'], 'o': o, 'c': c}

def all_page():
    d = DIRECTORY
    rows = ''.join(f'''<li data-k="{e((x['name'] + ' ' + x['desc'] + ' ' + x.get('cat', '')).lower())}"><a href="{e(x['url'])}" rel="noopener nofollow"><b>{e(x['name'])}</b>{f'<span class="n">{fmt_n(x["installs"])}</span>' if x.get('installs') else ''}<small>{e(x['desc'])}</small></a></li>''' for x in d['official'][:60])
    return head(f'클로드 코드 플러그인 전체 목록 (공식 {len(d["official"])}개 · 커뮤니티 {len(d["community"]):,}개) · {NAME}',
                f'Anthropic 공식 마켓 플러그인 {len(d["official"])}개와 커뮤니티 마켓 {len(d["community"]):,}개를 설치 수 순으로 검색해요. 매일 원문을 다시 받아요.',
                f'{BASE}/all/') + f'''
<header class="hero"><span class="eyebrow">{dk(d['fetched'])} 기준 · 매일 갱신</span>
<h1>플러그인 <em>전체 목록</em></h1>
<p class="lead">클로드 코드 플러그인은 생각보다 훨씬 많아요. Anthropic 공식 마켓 <b>{len(d['official'])}개</b>, 커뮤니티 마켓 <b>{len(d['community']):,}개</b>예요. 여기 목록은 마켓 원문을 그대로 옮긴 거라 <b>주성AI가 확인하지 않은 것</b>도 섞여 있어요. 확인을 마친 것만 <a href="{BASE}/tools/">도구 모음</a>에 올라가요.</p>
<div class="search"><label class="sr" for="dq">목록 검색</label><input id="dq" type="search" placeholder="영어 이름·설명으로 검색 (예: youtube, figma)" autocomplete="off"></div>
</header>
<div class="chips" role="group" aria-label="목록"><button class="chip on" data-d="o">공식 마켓 {len(d['official'])}</button><button class="chip" data-d="c">커뮤니티 {len(d['community']):,}</button></div>
<p class="dnote" id="dnote">공식 마켓(claude-plugins-official)은 Claude Code에 처음부터 등록돼 있어서 (Anthropic이 직접 만든 것보다 회사·개발자가 올린 것이 더 많아요) <code>/plugin install 이름@claude-plugins-official</code> 로 바로 깔 수 있어요. 숫자는 Claude 공식 디렉터리에 표시된 설치 수예요.</p>
<ul class="dlist" id="dlist">{rows}</ul>
<button class="more-btn" id="dmore" type="button">더 보기</button>
<div class="card"><h2>커뮤니티 마켓은 조심해서</h2><p>커뮤니티 마켓(claude-plugins-community)은 Anthropic이 공식 마켓과 따로 운영하는 두 번째 목록이에요. 공식 마켓과 달리 처음부터 등록돼 있지 않아서 직접 추가해야 해요. 플러그인은 내 컴퓨터에서 명령을 실행할 수 있으니 깔기 전에 <a href="{BASE}/guides/check/">깔기 전 5분 확인법</a>을 꼭 거치세요.</p>
<div class="code"><pre><code>/plugin marketplace add anthropics/claude-plugins-community
/plugin install 이름@claude-community</code></pre><button class="copy" type="button">복사</button></div></div>
''' + FOOT

def how():
    return head(f'이 사이트는 내용을 이렇게 검증해요 · {NAME}', '주성AI NEWS가 틀린 정보를 걸러 내는 방법: 매일 공식 정보 자동 대조, 배포 전 자동 검사기, 7일마다 사람이 다시 읽기.', f'{BASE}/guides/how/') + f'''
<a class="back" href="{BASE}/guides/">← 가이드</a>
<article class="post"><header><span class="eyebrow">검증 방식</span><h1>이 사이트는 내용을 이렇게 검증해요</h1></header>
<p>도구 정보는 금방 바뀌어요. 설치 명령이 바뀌기도 하고, 무료였던 기능이 유료가 되기도 하고, 공식 마켓에서 빠지기도 해요. 그래서 한 번 쓰고 끝내지 않고 세 겹으로 계속 확인해요.</p>
<h2>1. 매일 공식 정보와 자동 대조</h2>
<p>매일 아침 도구마다 공식 README와 공식 마켓 등록 정보를 다시 받아서 지난번과 비교해요. 한 글자라도 바뀌면 무엇이 바뀌었는지 비교 파일을 만들고, 설치 명령·비용·주의점을 다시 확인해서 페이지를 고쳐요. 바뀐 내용은 도구 페이지의 <b>변경 기록</b>에 날짜와 함께 남겨요.</p>
<h2>2. 배포 전 자동 검사기</h2>
<p>사이트를 올리기 전에 검사기가 모든 도구 카드를 훑어요. 하나라도 걸리면 그날은 올리지 않아요.</p>
<ul><li>설치 명령에 적힌 플러그인 이름이 실제 공식 마켓 목록에 있는지</li>
<li>"공식 마켓에 올라 있어요"라고 쓴 도구가 진짜 공식 마켓에 있는지</li>
<li><code>marketplace add</code>로 적은 저장소에 실제로 그 플러그인이 있는지</li>
<li>npm·PyPI 패키지 이름이 실제로 있는지</li>
<li>공식 저장소 README를 실제로 받을 수 있는지 (저장소 이동·삭제 감지)</li>
<li>적어 둔 라이선스가 저장소의 LICENSE 파일과 맞는지</li>
<li>글 속 링크가 없는 페이지를 가리키지 않는지</li></ul>
<h2>3. 7일마다 사람이 다시 읽기</h2>
<p>자동 대조로는 "문장이 그대로인데 뜻이 틀린 것"을 못 잡아요. 그래서 도구마다 7일에 한 번은 공식 문서를 처음부터 다시 읽고 카드 내용과 맞춰 봐요. 도구 페이지의 <b>내용 검토</b> 날짜가 그날이에요. 7일이 지난 도구는 매일 작업에서 먼저 다시 읽어요.</p>
<h2>쓰는 원칙</h2>
<ul><li>확인한 것만 써요. 확인 못 한 건 "확인 못 함"이라고 써요.</li>
<li><b>직접 써 봄</b> 표시는 실제로 설치해서 돌려 본 도구에만 붙여요. 써 보지 않은 도구에 후기를 쓰지 않아요.</li>
<li>설치 수·가격 같은 숫자는 출처와 날짜를 같이 적어요.</li>
<li>홍보비·제휴 링크는 받지 않아요.</li></ul>
<p>틀린 내용을 발견하면 <a href="{YT}" rel="noopener">유튜브 주성AI</a> 댓글로 알려 주세요. 확인해서 바로 고칠게요.</p>
</article>
''' + FOOT

# ---------- news ----------
def news_index():
    return head(f'새 소식 · {NAME}', '클로드 코드 스킬·플러그인·AI 도구 새 소식과 주성AI 영상 요약을 날짜순으로.', f'{BASE}/news/') + f'''
<header class="hero"><span class="eyebrow">글 {len(POSTS)}개</span>
<h1>새 <em>소식</em></h1>
<p class="lead">새로 나온 도구, 바뀐 기능, 주성AI 유튜브·라이브 요약을 날짜순으로 모아요. 확인할 만한 게 없는 날은 억지로 쓰지 않아요.</p></header>
<section><ul class="plist">{''.join(pcard(p) for p in POSTS)}</ul></section>
''' + FOOT

def post_page(p):
    i = POSTS.index(p)
    newer, older = (POSTS[i - 1] if i > 0 else None), (POSTS[i + 1] if i + 1 < len(POSTS) else None)
    tl = [TBY[s] for s in p.get('tools', []) if s in TBY]
    tools_html = f'<section><div class="sec-h"><h2>이 글에 나온 도구</h2></div><ul class="tlist">{"".join(tcard(t) for t in tl)}</ul></section>' if tl else ''
    nav = ''
    if newer or older:
        nav = '<div class="pnav">' + (f'<a href="{BASE}/news/{older["slug"]}/">← {e(older["title"])}</a>' if older else '<span></span>') + (f'<a href="{BASE}/news/{newer["slug"]}/">{e(newer["title"])} →</a>' if newer else '') + '</div>'
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": p['title'], "datePublished": p['date'], "dateModified": p.get('updated', p['date']),
          "author": {"@type": "Person", "name": "윤주성"}, "publisher": {"@type": "Organization", "name": NAME}, "description": p['summary']}
    k = '영상 요약' if p['kind'] == 'video' else '새 소식'
    return head(f'{p["title"]} · {NAME}', p['summary'], f'{BASE}/news/{p["slug"]}/',
                f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n', 'article') + f'''
<a class="back" href="{BASE}/news/">← 새 소식</a>
<article class="post">
<div class="pc-k">{k} · <time datetime="{p['date']}">{dk(p['date'])}</time></div>
<h1>{e(p['title'])}</h1>
<p class="lead">{e(p['summary'])}</p>
<div class="prose">{p['body']}</div>
</article>
{tools_html}
{nav}
''' + FOOT

# ---------- guides ----------
def guides_index():
    return head(f'가이드 · {NAME}', '클로드 코드 처음 쓰는 사람을 위한 한국어 가이드. 스킬·플러그인·MCP 차이, 설치 전 확인법, 주성AI 영상 요약.', f'{BASE}/guides/') + f'''
<header class="hero"><span class="eyebrow">가이드</span>
<h1>처음이라면 <em>여기부터</em></h1>
<p class="lead">클로드 코드에 도구를 더하기 전에 알아 두면 좋은 것들이에요. 주성AI 유튜브·라이브 내용도 따라 하기 쉬운 가이드로 정리해서 여기에 올려요.</p></header>
<section><div class="two">{''.join(gcard(g) for g in GUIDES)}</div></section>
<div class="card"><h2>영상 가이드</h2><p>주성AI 유튜브·라이브를 보고 따라 할 수 있게 정리한 글은 <a href="{BASE}/news/">새 소식</a>에 "영상 요약"으로 올라와요. 채널은 <a href="{YT}" rel="noopener">youtube.com/@joosungai</a>예요.</p></div>
''' + FOOT

def basics():
    rows = [
     ('스킬 (Skill)', 'AI에게 주는 "작업 설명서" 폴더예요. 안에 SKILL.md 파일이 있고, 필요할 때 Claude가 읽고 그대로 따라 해요.', '<code>~/.claude/skills/</code>(모든 프로젝트) 또는 프로젝트 안 <code>.claude/skills/</code>에 폴더째 넣기'),
     ('플러그인 (Plugin)', '스킬, 명령어, 훅, MCP 연결을 한 묶음으로 포장한 것. 설치·업데이트를 한 번에 할 수 있어요.', '<code>/plugin marketplace add 주인/저장소</code> 다음 <code>/plugin</code> 메뉴에서 설치'),
     ('MCP 서버', 'Claude를 바깥 프로그램(브라우저, 노션, DB 등)과 연결해 주는 통로예요.', '<code>claude mcp add 이름 명령어</code>'),
     ('훅 (Hook)', '파일을 고칠 때마다 자동 검사하기처럼, 정해진 순간에 자동으로 실행되는 명령이에요.', '보통 플러그인이 같이 설치해요. <b>AI 승인 없이 실행</b>되니 무엇이 들어왔는지 확인하세요.'),
    ]
    tbl = ''.join(f'<div class="kc"><h3>{n}</h3><p>{d}</p><p class="how-i"><span>설치</span>{i}</p></div>' for n, d, i in rows)
    cmds = [('설치된 플러그인 보기·끄기·지우기', '/plugin'), ('연결된 MCP 서버 보기', 'claude mcp list'), ('MCP 서버 빼기', 'claude mcp remove 이름')]
    cm = ''.join(f'<div class="step"><div class="st-h">{e(l)}</div><div class="code"><pre><code>{e(c)}</code></pre><button class="copy" type="button">복사</button></div></div>' for l, c in cmds)
    g = GUIDES[0]
    return head(f'클로드 코드 스킬·플러그인·MCP 차이와 설치법 · {NAME}',
                '클로드 코드(Claude Code)의 스킬, 플러그인, MCP 서버, 훅이 무엇이 다른지와 설치·삭제 명령을 한국어로 쉽게 정리.',
                f'{BASE}/guides/basics/') + f'''
<a class="back" href="{BASE}/guides/">← 가이드</a>
<header class="hero"><span class="eyebrow">처음이라면 · {dk(g['date'])}</span>
<h1>스킬, 플러그인, MCP는<br><em>뭐가 달라요?</em></h1>
<p class="lead">클로드 코드에 기능을 더하는 방법은 네 가지예요. 이름은 어렵지만 한 줄로 보면 간단해요.</p></header>
<section class="kgrid">{tbl}</section>
<div class="card"><h2>한 줄로 고르기</h2><ul class="can">
<li>일하는 방식을 가르치고 싶다 → <b>스킬</b></li>
<li>남이 만든 기능 묶음을 통째로 쓰고 싶다 → <b>플러그인</b></li>
<li>Claude가 다른 앱·서비스를 직접 만지게 하고 싶다 → <b>MCP 서버</b></li></ul></div>
<div class="card"><h2>지우거나 끄고 싶을 때</h2>{cm}
<p class="src">Anthropic 공식 플러그인 목록은 <a href="https://claude.com/plugins" rel="noopener">claude.com/plugins</a>에서 볼 수 있어요.</p></div>
<a class="cta" href="{BASE}/guides/check/">설치 전 5분 확인법 보기 →</a>
''' + FOOT

def check():
    steps = [
     ('공식 계정인지 보기', '제작사 공식 사이트나 공식 계정 글에 걸린 저장소 링크로 들어가세요. 검색해서 나온 같은 이름 저장소는 복사본일 수 있어요. 주소의 첫 칸(예: <code>github.com/microsoft/</code>)이 만든 곳과 맞는지 보면 돼요.'),
     ('"댓글 남기면 DM"은 건너뛰기', '설치 방법은 거의 다 저장소 첫 화면(README)에 공개돼 있어요. 댓글·DM을 거치게 하는 건 팔로워를 모으려는 경우가 많아요. README를 먼저 찾아보세요.'),
     ('라이선스와 관리 상태', '저장소 오른쪽에 MIT, Apache 2.0 같은 라이선스가 있는지, 최근에도 수정되고 있는지 보세요. 몇 달째 멈춘 도구는 Claude Code 업데이트 뒤에 고장 날 수 있어요.'),
     ('밖으로 보내는 데이터', 'README에서 telemetry(사용 통계), analytics, privacy를 찾아보세요. 기본으로 켜져 있으면 끄는 방법도 보통 같이 적혀 있어요.'),
     ('로그인·쿠키·API 키 요구', '"브라우저 쿠키를 쓴다", "계정에 로그인한다"는 문장이 있으면 내 계정 정보가 쓰인다는 뜻이에요. 꼭 필요한 기능이 아니면 켜지 마세요.'),
     ('유료 기능이 섞였는지', '"무료 오픈소스"라도 클라우드 렌더, AI 생성, Pro 플랜은 따로 돈이 드는 경우가 많아요. pricing, credits, Pro 같은 단어를 찾아보세요.'),
    ]
    st = ''.join(f'<li><span class="n">{i+1}</span><div><h3>{e(a)}</h3><p>{b}</p></div></li>' for i, (a, b) in enumerate(steps))
    g = GUIDES[1]
    return head(f'클로드 코드 플러그인 설치 전 5분 확인법 · {NAME}',
                '가짜 복사본 저장소, 몰래 켜진 통계, 유료 기능, 쿠키 요구까지. 클로드 코드 스킬·플러그인을 깔기 전에 직접 확인하는 여섯 가지 방법.',
                f'{BASE}/guides/check/') + f'''
<a class="back" href="{BASE}/guides/">← 가이드</a>
<header class="hero"><span class="eyebrow">스스로 확인하기 · {dk(g['date'])}</span>
<h1>깔기 전 <em>5분</em> 확인법</h1>
<p class="lead">스킬과 플러그인은 내 컴퓨터에서 실행돼요. 아래 여섯 가지만 보면 대부분의 위험은 거를 수 있어요. 주성AI NEWS도 같은 순서로 확인해요.</p></header>
<ol class="steps">{st}</ol>
<div class="card"><h2>그래도 애매하면</h2><p>Claude Code에 저장소 주소를 주고 "이 플러그인이 설치하는 파일, 훅, 외부로 보내는 데이터를 정리해 줘"라고 물어보세요. 설치하기 전에 내용을 읽게 하는 것만으로도 많이 걸러져요.</p></div>
<a class="cta" href="{BASE}/tools/">확인한 도구 모음 보기 →</a>
''' + FOOT

def feed():
    def rfc(d): return datetime.strptime(d, '%Y-%m-%d').replace(hour=9, tzinfo=timezone.utc).strftime('%a, %d %b %Y %H:%M:%S +0000')
    items = ''.join(f'<item><title>{e(p["title"])}</title><link>{SITE}{BASE}/news/{p["slug"]}/</link><guid>{SITE}{BASE}/news/{p["slug"]}/</guid><pubDate>{rfc(p["date"])}</pubDate><description>{e(p["summary"])}</description></item>' for p in POSTS[:30])
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{NAME}</title><link>{SITE}{BASE}/</link><description>클로드 코드 스킬·플러그인 소식과 확인 노트</description><language>ko</language>{items}</channel></rss>\n'

def update_sitemap(urls):
    sm = os.path.join(PUB, 'sitemap.xml')
    if not os.path.exists(sm): return
    s = open(sm, encoding='utf-8').read()
    s = re.sub(r'<url><loc>' + re.escape(SITE + BASE) + r'/[^<]*</loc>(?:<lastmod>[^<]*</lastmod>)?</url>', '', s)
    add = ''.join(f'<url><loc>{SITE}{u}</loc><lastmod>{d}</lastmod></url>' for u, d in urls)
    s = s.replace('</urlset>', add + '</urlset>')
    open(sm, 'w', encoding='utf-8').write(s)

if __name__ == '__main__':
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(OUT)
    shutil.copy(os.path.join(here, 'style.css'), OUT)
    shutil.copy(os.path.join(here, 'app.js'), OUT)
    write(os.path.join(OUT, 'search.json'), json.dumps(search_index(), ensure_ascii=False))
    write(os.path.join(OUT, 'feed.xml'), feed())
    urls = [(f'{BASE}/', UPDATED), (f'{BASE}/tools/', max(t['checked'] for t in TOOLS)), (f'{BASE}/news/', UPDATED), (f'{BASE}/guides/', max(g['date'] for g in GUIDES))]
    write(os.path.join(OUT, 'index.html'), home())
    write(os.path.join(OUT, 'tools', 'index.html'), tools_index())
    for t in TOOLS:
        write(os.path.join(OUT, 'tools', t['slug'], 'index.html'), tool_page(t)); urls.append((f'{BASE}/tools/{t["slug"]}/', t['checked']))
    write(os.path.join(OUT, 'news', 'index.html'), news_index())
    for p in POSTS:
        write(os.path.join(OUT, 'news', p['slug'], 'index.html'), post_page(p)); urls.append((f'{BASE}/news/{p["slug"]}/', p.get('updated', p['date'])))
    write(os.path.join(OUT, 'guides', 'index.html'), guides_index())
    write(os.path.join(OUT, 'guides', 'basics', 'index.html'), basics())
    write(os.path.join(OUT, 'guides', 'check', 'index.html'), check())
    write(os.path.join(OUT, 'guides', 'how', 'index.html'), how())
    write(os.path.join(OUT, 'all', 'index.html'), all_page())
    write(os.path.join(OUT, 'all.json'), json.dumps(all_json(), ensure_ascii=False, separators=(',', ':')))
    urls += [(f'{BASE}/guides/basics/', GUIDES[0]['date']), (f'{BASE}/guides/check/', GUIDES[1]['date']), (f'{BASE}/guides/how/', GUIDES[2]['date']), (f'{BASE}/all/', DIRECTORY['fetched'])]
    update_sitemap(urls)
    print('built', OUT, len(TOOLS), 'tools', len(POSTS), 'posts', len(urls), 'urls')
