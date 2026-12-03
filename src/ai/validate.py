# 배포 전 검사기: 도구 카드와 글의 사실 관계를 공식 출처와 대조한다. 오류가 하나라도 있으면 종료 코드 1 → 배포하지 않는다.
# 사용: python3 src/ai/validate.py [public 폴더]   (public 폴더를 주면 빌드 결과의 내부 링크도 검사)
#       --offline  네트워크 검사 생략 (형식 검사만)
import os, sys, re, json, urllib.request, urllib.error, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tools import TOOLS, VERDICTS, AUDIENCES, DIRECTORY
from posts import POSTS
from check_updates import readme_urls

RAW = 'https://raw.githubusercontent.com/'
OFFLINE = '--offline' in sys.argv
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
PUB = ARGS[0] if ARGS else None
TODAY = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime('%Y-%m-%d')
REQ = ['slug', 'cat', 'aud', 'tags', 'name', 'kind', 'verdict', 'maker', 'repo', 'license', 'cost', 'one', 'what',
       'for_whom', 'not_for', 'needs', 'safety', 'install', 'first_try', 'checked', 'used']
errors, warns = [], []
_cache = {}

def err(slug, msg): errors.append(f'{slug}: {msg}')
def warn(slug, msg): warns.append(f'{slug}: {msg}')

def fetch(url):
    if url in _cache: return _cache[url]
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'ai-news-validator'}), timeout=30) as r:
            v = (r.status, r.read().decode('utf-8', 'replace'))
    except urllib.error.HTTPError as ex:
        v = (ex.code, None)
    except Exception:
        v = (0, None)
    _cache[url] = v
    return v

def market_json(repo):
    for br in ('main', 'master'):
        st, txt = fetch(f'{RAW}{repo}/{br}/.claude-plugin/marketplace.json')
        if txt:
            try: return json.loads(txt)
            except Exception: return None
    return None

# ---------- 1. 형식 ----------
slugs = set()
auds = {k for k, _, _ in AUDIENCES}
for t in TOOLS:
    s = t.get('slug', '?')
    for k in REQ:
        if k not in t or t[k] in ('', None) and k not in ('used',): err(s, f'필수 항목 없음: {k}')
    if s in slugs: err(s, 'slug 중복')
    slugs.add(s)
    if t.get('verdict') not in VERDICTS: err(s, f'판정 값 이상: {t.get("verdict")}')
    for a in t.get('aud', []):
        if a not in auds: err(s, f'대상 값 이상: {a}')
    if not t.get('aud'): err(s, '대상 없음')
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', t.get('checked', '')): err(s, 'checked 날짜 형식')
    elif t['checked'] > TODAY: err(s, 'checked가 미래 날짜')
    if t.get('used') and not t.get('used_note'): err(s, '직접 써 봄(used=True)인데 used_note(실제 결과)가 없음')
    if not t.get('used') and t.get('used_note'): err(s, 'used_note가 있는데 used=False')
    for k, _ in t.get('safety', []):
        if k not in ('ok', 'warn'): err(s, f'safety 종류 이상: {k}')
    for c in t.get('changes') or []:
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', c[0]): err(s, f'changes 날짜 형식: {c[0]}')
    if len(t.get('tags', [])) < 3: warn(s, '태그 3개 미만')
for p in POSTS:
    for ts in p.get('tools', []):
        if ts not in slugs: err('글 ' + p['slug'], f'없는 도구 참조: {ts}')
    for m in re.findall(r'href="(/ai/tools/([^/"]+)/)"', p['body']):
        if m[1] not in slugs: err('글 ' + p['slug'], f'없는 도구 링크: {m[0]}')

# ---------- 2. 공식 출처 대조 ----------
if not OFFLINE:
    off = market_json('anthropics/claude-plugins-official')
    off_names = {x['name'] for x in off['plugins']} if off else {e['name'] for e in DIRECTORY['official']}
    if not off: warns.append('공식 마켓 JSON을 못 받아서 directory.json으로 대조함')
    for t in TOOLS:
        s = t['slug']
        cmds = '\n'.join(c for _, c, _ in t['install'])
        # 공식 마켓 설치 명령
        for name in re.findall(r'install (\S+)@claude-plugins-official', cmds):
            if name not in off_names: err(s, f'공식 마켓에 없는 플러그인 이름: {name}')
        claims_off = any('Anthropic 공식 마켓(claude-plugins-official)에 올라 있는' in txt for _, txt in t['safety'])
        if claims_off and '@claude-plugins-official' not in cmds:
            err(s, '"공식 마켓에 올라 있어요"라고 썼는데 설치 명령이 공식 마켓이 아님')
        # marketplace add 저장소에 그 플러그인이 있는지
        inst = re.findall(r'plugin install ([^\s@]+)(?:@(\S+))?', cmds)
        for repo in re.findall(r'marketplace add (\S+)', cmds):
            mj = market_json(repo)
            if mj is None: err(s, f'{repo} 에 .claude-plugin/marketplace.json 이 없음'); continue
            names = {x['name'] for x in mj.get('plugins', [])}
            mine = [(n, m) for n, m in inst if m != 'claude-plugins-official']
            for name, mk in mine:
                if mk and mk != mj.get('name'): err(s, f'설치 명령의 마켓 이름({mk})이 {repo} 의 marketplace 이름({mj.get("name")})과 다름')
                elif name not in names: err(s, f'{repo} 마켓에 {name} 플러그인이 없음')
            if not mine and not names: err(s, f'{repo} 마켓에 플러그인이 하나도 없음')
        # npm / PyPI 패키지
        pkgs = re.findall(r'npx (?:-y )?(\S+)', cmds) + [x for line in re.findall(r'npm install -g ([^\n]+)', cmds) for x in line.split()]
        for pkg in pkgs:
            if pkg.startswith('-'): continue
            pkg = re.sub(r'(?<=.)@[^/@]*$', '', pkg)  # 끝의 @latest·@버전 제거 (앞쪽 @scope는 유지)
            st, _ = fetch('https://registry.npmjs.org/' + pkg.replace('/', '%2f'))
            if st != 200: err(s, f'npm 패키지 없음: {pkg} ({st})')
        for pkg in re.findall(r'(?:pip|pipx|uv tool) install ([\w.-]+)', cmds) + re.findall(r'uvx ([\w.-]+)', cmds):
            st, _ = fetch(f'https://pypi.org/pypi/{pkg}/json')
            if st != 200: err(s, f'PyPI 패키지 없음: {pkg} ({st})')
        # README
        ok = any(fetch(u)[1] for u in readme_urls(t))
        if not ok: err(s, 'README를 받을 수 없음 (저장소 이동·삭제·비공개 확인)')
        # 라이선스
        lic = t['license']
        if t['repo'].startswith('anthropics/claude-plugins-official'): continue
        key = 'MIT' if lic.startswith('MIT') else ('Apache' if lic.startswith('Apache') else None)
        if key:
            body = fetch(RAW + t['license_file'])[1] if t.get('license_file') else None
            for f in ([] if body else ['LICENSE', 'LICENSE.md', 'LICENSE.txt']):
                for br in ('main', 'master'):
                    body = fetch(f'{RAW}{t["repo"]}/{br}/{f}')[1]
                    if body: break
                if body: break
            if not body: warn(s, f'LICENSE 파일을 못 찾음 (적힌 값: {lic})')
            elif key not in body[:600]: err(s, f'라이선스가 {lic}라고 적었는데 LICENSE 파일 첫 부분에 {key}가 없음')

# ---------- 3. 빌드 결과 내부 링크 ----------
if PUB:
    root = os.path.join(PUB, 'ai')
    for dp, _, fs in os.walk(root):
        for f in fs:
            if not f.endswith('.html'): continue
            txt = open(os.path.join(dp, f), encoding='utf-8').read()
            for href in set(re.findall(r'href="(/ai/[^"?#]*)', txt)):
                path = os.path.join(PUB, href.lstrip('/'))
                if not (os.path.isfile(path) or os.path.isfile(os.path.join(path, 'index.html'))):
                    err(os.path.relpath(os.path.join(dp, f), PUB), f'깨진 내부 링크 {href}')

print(f'검사: 도구 {len(TOOLS)}개, 글 {len(POSTS)}개 · 오류 {len(errors)}개 · 경고 {len(warns)}개')
for x in errors: print('  오류', x)
for x in warns: print('  경고', x)
sys.exit(1 if errors else 0)
