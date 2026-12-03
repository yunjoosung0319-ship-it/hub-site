# 사람(Claude)이 도구 카드를 공식 문서와 처음부터 다시 읽고 맞춰 보는 '내용 검토' 순번.
# 7일이 지난 도구가 매일 작업에서 먼저 나온다.
# 사용: python3 src/ai/review.py due [개수]                  # 검토할 차례인 도구 (오래된 순, 기본 8개)
#       python3 src/ai/review.py done slug1 slug2 --note "확인 내용"   # 다시 읽고 맞춰 본 뒤 기록
import os, sys, json, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tools import TOOLS

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, 'review_log.json')
DAYS = 7
today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date()

def load(): return json.load(open(LOG)) if os.path.exists(LOG) else {}

def due(n):
    log = load()
    rows = []
    for t in TOOLS:
        d = (log.get(t['slug']) or {}).get('date', '2000-01-01')
        age = (today - datetime.date.fromisoformat(d)).days
        rows.append((age, t['slug'], d))
    rows.sort(reverse=True)
    late = [r for r in rows if r[0] >= DAYS]
    print(f'검토 기한(7일) 지난 도구 {len(late)}개 / 전체 {len(rows)}개')
    for age, s, d in (late or rows)[:n]:
        print(f'- {s}: 마지막 검토 {d} ({age}일 전)')

def done(slugs, note):
    log = load()
    known = {t['slug'] for t in TOOLS}
    for s in slugs:
        if s not in known: sys.exit(f'없는 도구: {s}')
        log[s] = {'date': today.isoformat(), 'note': note}
    json.dump(log, open(LOG, 'w'), ensure_ascii=False, indent=1, sort_keys=True)
    print(f'{len(slugs)}개 검토 기록 ({today})')

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] == 'due': due(int(a[1]) if len(a) > 1 else 8)
    elif a[0] == 'done':
        note = a[a.index('--note') + 1] if '--note' in a else ''
        done([x for x in a[1:] if not x.startswith('--') and x != note], note)
