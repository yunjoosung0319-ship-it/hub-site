# 도구 변경 감지: 각 도구의 공식 README와 마켓 등록 정보를 받아 지난번과 비교한다.
# 사용: python3 src/ai/check_updates.py            # 비교만, 바뀐 도구와 diff 경로 출력
#       python3 src/ai/check_updates.py --save     # 비교 후 현재 상태를 기준값으로 저장
# 기준값: src/ai/upstream.json (해시) + CACHE 폴더(README 원문, diff용)
import os, sys, re, json, hashlib, difflib, urllib.request, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tools import TOOLS

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, 'upstream.json')
CACHE = os.environ.get('AI_NEWS_CACHE', '/mnt/project-files/aip/PROJECTS/ai-news/upstream_cache')
RAW = 'https://raw.githubusercontent.com/'
MARKETS = {
    'claude-plugins-official': 'anthropics/claude-plugins-official/main/.claude-plugin/marketplace.json',
    'knowledge-work-plugins': 'anthropics/knowledge-work-plugins/main/.claude-plugin/marketplace.json',
    'anthropic-agent-skills': 'anthropics/skills/main/.claude-plugin/marketplace.json',
}

def get(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'ai-news-checker'}), timeout=30) as r:
            return r.read().decode('utf-8', 'replace')
    except Exception:
        return None

def plugin_ref(t):
    for _, cmd, _ in t['install']:
        m = re.search(r'install (\S+)@(\S+)', cmd)
        if m: return m.group(1), m.group(2)
    return None, None

def readme_urls(t):
    name, market = plugin_ref(t)
    repo = t['repo']
    if t.get('readme'): return [RAW + t['readme']]
    if repo == 'anthropics/claude-plugins-official' and name:
        return [f'{RAW}{repo}/main/plugins/{name}/README.md', f'{RAW}{repo}/main/external_plugins/{name}/README.md']
    if repo == 'anthropics/knowledge-work-plugins' and name:
        return [f'{RAW}{repo}/main/{name}/README.md']
    return [f'{RAW}{repo}/main/README.md', f'{RAW}{repo}/master/README.md']

def sha(s): return hashlib.sha256(s.encode()).hexdigest()[:16] if s is not None else None

def main(save):
    os.makedirs(CACHE, exist_ok=True)
    old = json.load(open(STATE)) if os.path.exists(STATE) else {}
    markets = {}
    for k, path in MARKETS.items():
        txt = get(RAW + path)
        markets[k] = {p['name']: p for p in json.loads(txt)['plugins']} if txt else None
    new, report = {}, []
    for t in TOOLS:
        slug = t['slug']
        readme = None
        for u in readme_urls(t):
            readme = get(u)
            if readme: break
        name, market = plugin_ref(t)
        entry = None
        if market in markets and markets[market] is not None:
            entry = markets[market].get(name)
        cur = {'readme': sha(readme), 'entry': sha(json.dumps(entry, sort_keys=True)) if entry else None,
               'listed': bool(entry) if market in MARKETS else None}
        today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime('%Y-%m-%d')
        cur['verified'] = today if readme else (old.get(slug) or {}).get('verified')
        new[slug] = cur
        prev = old.get(slug)
        notes = []
        if readme is None: notes.append('README를 못 받음 (저장소 이동·삭제 확인 필요)')
        if prev:
            if cur['readme'] and prev.get('readme') and cur['readme'] != prev['readme']:
                cf = os.path.join(CACHE, slug + '.md')
                before = open(cf, encoding='utf-8').read() if os.path.exists(cf) else ''
                diff = ''.join(difflib.unified_diff(before.splitlines(1), readme.splitlines(1), 'before', 'after', n=1))
                df = os.path.join(CACHE, slug + '.diff')
                open(df, 'w', encoding='utf-8').write(diff)
                notes.append(f'README 변경 → {df}')
            if cur['entry'] != prev.get('entry') and prev.get('entry'):
                notes.append('마켓 등록 정보 변경 (설명·버전·출처)')
            if prev.get('listed') and cur['listed'] is False:
                notes.append('공식 마켓에서 빠짐!')
        else:
            notes.append('첫 기준값')
        if readme and save:
            open(os.path.join(CACHE, slug + '.md'), 'w', encoding='utf-8').write(readme)
        if notes: report.append((slug, notes))
    if save:
        json.dump(new, open(STATE, 'w'), indent=1, ensure_ascii=False)
    changed = [r for r in report if r[1] != ['첫 기준값']]
    print(f'도구 {len(TOOLS)}개 확인, 변경·문제 {len(changed)}개')
    for slug, notes in changed:
        print(f'- {slug}: ' + ' / '.join(notes))
    return changed

if __name__ == '__main__':
    main('--save' in sys.argv)
