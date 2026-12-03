# 주성AI NEWS 빌드: python3 build.py <public 폴더>
# <public>/ai/ 아래를 다시 쓰고, <public>/sitemap.xml에 /ai/ URL을 합쳐 넣음.
# 허브 build.py가 sitemap.xml을 새로 쓰므로, 허브를 다시 빌드했다면 이 스크립트를 그 뒤에 한 번 더 돌릴 것.
import os, sys, html, json, shutil, re
from datetime import datetime, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tools import TOOLS, VERDICTS, AUDIENCES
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
  <div class="links"><a href="{BASE}/news/">소식</a><a href="{BASE}/tools/">도구 모음</a><a href="{BASE}/guides/">가이드</a></div>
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
  <span class="tc-b"><span class="tc-top"><b>{e(t['name'])}</b>{badge(t['verdict'])}{'<span class="vd vd-used">써 봄</span>' if t.get('used') else ''}</span>
  <span class="tc-one">{e(t['one'])}</span>
  <span class="tc-meta">{e(t['cat'])} · {e(t['kind'])} · {e(t['cost'].split(' (')[0])} · {dk(t['checked'])} 확인</span></span>
</a></li>'''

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
  <div><dt>공식 정보 변경</dt><dd>{dk(t['changes'][0][0]) + ' 반영' if t.get('changes') else '처음 확인 이후 없음'}</dd></div>
</dl>

{used_card(t)}<div class="card"><h2>무엇을 해 주나요</h2>{''.join(f'<p>{e(p)}</p>' for p in t['what'])}</div>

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
    urls += [(f'{BASE}/guides/basics/', GUIDES[0]['date']), (f'{BASE}/guides/check/', GUIDES[1]['date'])]
    update_sitemap(urls)
    print('built', OUT, len(TOOLS), 'tools', len(POSTS), 'posts', len(urls), 'urls')
