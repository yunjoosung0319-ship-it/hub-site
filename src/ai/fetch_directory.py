# 전체 목록 수집: 공식 마켓(claude-plugins-official) + 커뮤니티 마켓(claude-plugins-community) + claude.com 디렉터리 설치 수.
# 사용: python3 src/ai/fetch_directory.py   → src/ai/directory.json 갱신
# 원문 그대로 모은 '미검토' 목록이다. 검증 카드(tools*.py)와 섞지 않는다.
import os, re, json, urllib.request, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'directory.json')
RAW = 'https://raw.githubusercontent.com/'
SRC = {
    'official': 'anthropics/claude-plugins-official/main/.claude-plugin/marketplace.json',
    'community': 'anthropics/claude-plugins-community/main/.claude-plugin/marketplace.json',
}

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (ai-news-directory)'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode('utf-8', 'replace')

def src_url(p, repo):
    s = p.get('source')
    if isinstance(s, dict):
        if s.get('url'): return re.sub(r'\.git$', '', s['url'])
        if s.get('repo'): return 'https://github.com/' + s['repo'] + ('/tree/main/' + s['path'] if s.get('path') else '')
    if isinstance(s, str) and s.startswith('./'):
        return f'https://github.com/{repo}/tree/main/' + s[2:]
    return p.get('homepage') or ''

def installs():
    try:
        s = get('https://claude.com/plugins')
    except Exception:
        return {}
    s = re.sub(r'"\]\)</script><script nonce="[^"]+">self\.__next_f\.push\(\[1,"', '', s).replace('\\"', '"')
    out = {}
    for t, sl, v, i in re.findall(r'"title":"([^"]+)","slug":"([^"]+)","subheading":"[^"]*".{0,400}?"anthropicVerified":(true|false),"installs":(\d+|null)', s):
        if i != 'null':
            out[sl] = {'installs': int(i), 'verified': v == 'true', 'title': t}
    return out

def main():
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime('%Y-%m-%d')
    inst = installs()
    data = {'fetched': today, 'official': [], 'community': [], 'installs_ok': bool(inst)}
    for kind, path in SRC.items():
        m = json.loads(get(RAW + path))
        repo = path.split('/main/')[0]
        for p in m['plugins']:
            e = {'name': p['name'], 'desc': (p.get('description') or '').strip()[:300],
                 'cat': p.get('category') or '', 'url': src_url(p, repo)}
            a = p.get('author')
            if isinstance(a, dict) and a.get('name'): e['by'] = a['name']
            if kind == 'official' and p['name'] in inst:
                e['installs'] = inst[p['name']]['installs']
                e['av'] = inst[p['name']]['verified']
            data[kind].append(e)
    data['official'].sort(key=lambda e: -e.get('installs', 0))
    data['community'].sort(key=lambda e: e['name'].lower())
    json.dump(data, open(OUT, 'w'), ensure_ascii=False, indent=0)
    print(f"공식 {len(data['official'])}개 (설치 수 {sum(1 for e in data['official'] if 'installs' in e)}개), 커뮤니티 {len(data['community'])}개 → {OUT}")

if __name__ == '__main__':
    main()
