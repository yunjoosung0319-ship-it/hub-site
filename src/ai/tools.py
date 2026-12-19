# 주성AI 도구함 데이터. 도구를 추가하려면 TOOLS에 dict 하나를 더하고 build.py를 다시 돌리면 됩니다.
# 원칙: 확인한 것만 쓴다. 써 보지 않은 도구는 used=False (사이트에 '문서·저장소 확인'으로 표시).
# safety 항목: ('ok', 문장) 안심 / ('warn', 문장) 주의

VERDICTS = {
    'rec':   ('추천', '대부분에게 권해요'),
    'try':   ('써볼 만함', '목적이 맞으면 권해요'),
    'cond':  ('조건부', '조건이 맞는 사람만'),
    'skip':  ('필요할 때만', '대부분은 없어도 돼요'),
}

TOOLS = [
 dict(
  slug='impeccable', cat='디자인', name='Impeccable', kind='스킬 · 플러그인', verdict='rec',
  maker='Paul Bakaus (개인 개발자)', repo='pbakaus/impeccable', site='https://impeccable.style',
  license='Apache 2.0', cost='무료',
  one='AI가 만든 티 나는 화면을 찾아내고 다듬어 주는 디자인 도구.',
  what=['Claude Code에 디자인 명령어를 더해 줘요. "버튼을 더 눈에 띄게(bolder)", "전체적으로 다듬기(polish)"처럼 원하는 걸 정확한 말로 시킬 수 있어요.',
        'critique(사용성 점수 매기기), audit(접근성·속도·반응형 점검) 같은 검사 명령도 있어요.',
        '"AI 티" 탐지기는 정해진 규칙 62개로 돌아가서 API 키나 AI 호출 없이도 쓸 수 있어요. 보라색 그라데이션, 카드 안의 카드 같은 흔한 패턴을 잡아내요.'],
  for_whom=['Claude Code로 웹사이트·앱 화면을 만드는 사람', '결과물이 왠지 다 비슷해 보여서 고민인 사람'],
  not_for=['화면 없는 코드(서버, 스크립트)만 만드는 사람'],
  needs=['Node.js (npx 설치용)', 'Claude Code (Cursor, Codex 등도 지원)'],
  safety=[
   ('ok', '오픈소스(Apache 2.0)라 코드 전체가 공개돼 있어요. Anthropic의 공식 frontend-design 스킬에서 출발했다고 밝히고 있어요.'),
   ('warn', '새 디자인을 처음 시작할 때 익명 사용 통계(어떤 디자인 방향을 골랐는지)를 보낼지 한 번 물어요. 코드·파일은 안 보낸다고 하고, 끄려면 <code>npx impeccable telemetry off</code>. 하루 한 번 업데이트 확인은 따로 돌아서 <code>IMPECCABLE_NO_UPDATE_CHECK=1</code>로 꺼요.'),
   ('warn', '설치할 때 "디자인 훅"을 권해요. 훅은 AI 승인 없이 자동으로 실행되는 명령이라, 처음 실행 때 엔진 파일을 내려받아요. 무엇이 설치됐는지 한 번 확인하세요.'),
   ('warn', 'live 모드는 내 컴퓨터의 개발 서버에서만 쓰라고 안내해요. 실제 공개 사이트에 붙이지 마세요.'),
  ],
  install=[
   ('Claude Code 플러그인으로', '/plugin marketplace add pbakaus/impeccable', '그다음 /plugin 메뉴에서 Impeccable을 골라 설치해요.'),
   ('터미널에서 (프로젝트 폴더)', 'npx impeccable install', '설치 후 Claude Code를 다시 열고 /impeccable init 을 한 번 실행해요.'),
   ('통계 끄기', 'npx impeccable telemetry off', ''),
  ],
  first_try='/impeccable critique 메인 화면',
  checked='2026-12-03', used=False,
 ),
 dict(
  slug='last30days', cat='조사·리서치', name='Last 30 Days', kind='스킬 · 플러그인', verdict='rec',
  maker='Matt Van Horn (개인 개발자)', repo='mvanhorn/last30days-skill', site='',
  license='MIT', cost='무료 (일부 소스는 각 서비스 API 키 필요)',
  one='레딧·해커뉴스·깃허브 등에서 최근 30일 반응을 모아 한 장으로 정리해 주는 조사 도구.',
  what=['"/last30days 주제"라고 치면 여러 커뮤니티를 동시에 검색하고, 좋아요·추천 수 같은 실제 반응으로 점수를 매겨 요약해 줘요.',
        '레딧, 해커뉴스, 폴리마켓, 깃허브는 설정 없이 바로 돼요. X, 유튜브, 틱톡 등은 키나 로그인을 추가해야 해요.',
        '결과는 내 컴퓨터의 문서 폴더(Last30Days)에 저장돼요.'],
  for_whom=['새로 나온 도구·제품의 진짜 반응이 궁금한 사람', '뉴스레터·유튜브용으로 요즘 화제를 조사하는 사람'],
  not_for=['한국 커뮤니티(네이버, 디시 등) 반응이 필요한 사람: 기본 소스에 없어요'],
  needs=['Claude Code (다른 AI 코딩 도구도 지원)', 'Python 3 (내장 엔진 실행용)'],
  safety=[
   ('ok', 'README에 "추적·분석 없음, 조사 내용은 내 컴퓨터에 남음"이라고 적혀 있어요. 검색하는 서비스에만 요청이 나가요.'),
   ('ok', '입력한 API 키는 운영체제 키체인에 저장돼요.'),
   ('warn', 'X(트위터) 검색은 "브라우저에 로그인된 x.com"의 쿠키를 쓰는 방법도 안내해요. 내 계정 로그인 정보가 쓰이는 방식이니, 필요 없으면 X는 켜지 마세요.'),
   ('warn', '첫 실행 때 설정 마법사가 보조 프로그램(arXiv, Techmeme용)을 추가로 설치할 수 있어요. 뭘 설치하는지 읽고 넘어가세요.'),
   ('warn', 'v5부터 첫 설정 때 treg 키 로그인을 권해요. 링크드인·아마존 검색용인데 호출마다 요금이 붙어요(README 기준 건당 약 0.001~0.014달러). 무료로만 쓰려면 이 단계는 건너뛰세요.'),
  ],
  install=[
   ('Claude Code 플러그인으로 (권장)', '/plugin marketplace add mvanhorn/last30days-skill\n/plugin install last30days', ''),
   ('다른 도구 (Codex, Cursor 등)', 'npx skills add mvanhorn/last30days-skill -g', ''),
  ],
  first_try='/last30days Claude Code',
  checked='2026-12-03', used=False,
  changes=[('2026-12-19', 'v5로 올라가며 링크드인·아마존 리뷰 검색이 추가됐어요. 이건 유료 treg 키(호출당 과금)가 있어야 해요. 키 없이 쓰는 기본 기능은 그대로라 판정은 유지하고 주의 문구를 추가했어요.')],
 ),
 dict(
  slug='hyperframes', cat='영상 제작', name='HyperFrames', kind='스킬 · 플러그인', verdict='try',
  maker='HeyGen (회사 공식)', repo='heygen-com/hyperframes', site='https://hyperframes.heygen.com',
  license='Apache 2.0', cost='프레임워크 무료 · Studio 앱 Pro 월 $25 (선택)',
  one='HTML로 화면을 짜면 MP4 영상으로 만들어 주는 영상 제작 도구.',
  what=['웹페이지 만들듯 글자·그림·애니메이션을 배치하면, 프레임 단위로 똑같이 재현되는 MP4 영상을 뽑아 줘요.',
        'Claude Code에 스킬로 넣으면 "10초짜리 제품 소개 영상 만들어 줘"처럼 말로 시킬 수 있어요.',
        '차트 애니메이션, 전환 효과, 자막 같은 부품을 블록으로 가져다 쓸 수 있어요.'],
  for_whom=['쇼츠·인트로·모션그래픽을 코드로 반복 제작하고 싶은 사람', '숫자·차트가 움직이는 설명 영상을 만드는 사람'],
  not_for=['촬영한 영상을 컷 편집만 하는 사람: 일반 편집 앱이 더 편해요'],
  needs=['Node.js 22.19 이상', 'FFmpeg', 'Claude Code (Codex, Cursor 등도 지원)'],
  safety=[
   ('ok', 'HeyGen 회사 공식 저장소이고, 프레임워크는 오픈소스(Apache 2.0)라 렌더링 횟수·상업 사용에 별도 요금이 없다고 밝혀요.'),
   ('warn', '유료 기능과 섞여 있어요. Studio 앱 Pro(월 $25), 클라우드 렌더, AI 영상·음성 생성은 HeyGen 계정·크레딧을 써요. 무료로만 쓰려면 내 컴퓨터 렌더(npx hyperframes render)만 쓰세요.'),
   ('warn', '"커뮤니티 스킬" 저장소는 HeyGen이 아니라 커뮤니티가 관리해요. 공식 README도 "쓰기 전에 검토하라"고 해요.'),
  ],
  install=[
   ('스킬로 (권장)', 'npx skills add heygen-com/hyperframes', '선택 화면에서 "Core Skills"만 고르면 돼요.'),
   ('Claude Code 플러그인으로', 'claude plugin marketplace add heygen-com/hyperframes\nclaude plugin install hyperframes@hyperframes', ''),
   ('직접 만들어 보기', 'npx hyperframes init my-video\ncd my-video\nnpx hyperframes preview\nnpx hyperframes render', ''),
  ],
  first_try='/hyperframes 로 제목이 서서히 나타나는 10초짜리 인트로 만들어 줘',
  checked='2026-12-03', used=False,
 ),
 dict(
  slug='claudex-loop', cat='코드 검토', name='Council (옛 이름 Claudex Loop)', kind='스킬 · 플러그인', verdict='cond',
  maker='Chase AI (개인 유튜버)', repo='chaseai-yt/council', site='',
  license='MIT', cost='무료 (단, Codex나 Gemini 같은 다른 AI 계정이 하나 이상 필요)',
  one='Claude가 짠 계획과 코드를 다른 회사 AI(Codex·Gemini)가 한 번 더 검토하게 하는 교차 검토 도구. 12월에 이름이 Council로 바뀌었어요.',
  what=['한 번 묻기, 주고받기, 넘겨주기, 전체 반복(계획 → 다른 AI 검토 → 구현 → 최종 점검) 네 단계 중 골라 써요. 한 AI가 놓친 걸 다른 AI가 잡게 하는 방식이고, 결정은 내가 해요.',
        '/council live 로 두 AI가 주고받는 대화를 화면에서 지켜볼 수도 있어요(README 기준).',
        '누가 만들고 누가 검토했는지 기록 파일(PLAN-REVIEW-LOG.md)에 남겨요.',
        '예전 명령(/claudex-loop:claudex-loop 등)도 그대로 돼요.'],
  for_whom=['Claude 말고 Codex나 Gemini(Antigravity)도 쓰는 개발자', '큰 기능을 만들기 전에 계획 검토를 꼼꼼히 받고 싶은 사람'],
  not_for=['Claude만 쓰는 사람: 핵심 기능(다른 회사 AI 검토)을 못 써요', '회사 코드를 외부 AI 여러 곳에 보내면 안 되는 사람'],
  needs=['Claude Code와 함께 Codex CLI 또는 Antigravity(agy) 중 하나 이상 설치·로그인', 'Python 3.10 이상'],
  safety=[
   ('ok', '오픈소스(MIT)이고 별도 API 키나 추가 패키지 설치를 요구하지 않아요.'),
   ('warn', '내 계획과 코드가 OpenAI(Codex)나 Google(Gemini) 쪽으로도 전달돼요. 회사·고객 코드라면 규정을 먼저 확인하세요.'),
   ('warn', '개인 유튜버가 만든 도구예요. README 끝에 제작자의 유료 강의 링크가 있지만 도구 자체는 무료예요.'),
  ],
  install=[
   ('Claude Code 플러그인으로', '/plugin marketplace add chaseai-yt/council\n/plugin install claudex-loop@claudex-loop', ''),
   ('설치 전 확인', 'codex --version\nclaude --version', '다른 AI 도구(codex 또는 agy) 하나 이상이 로그인돼 있어야 해요.'),
  ],
  first_try='/claudex-loop:council 이 계획을 Codex한테 한 번 검토받아 줘',
  checked='2026-12-03', used=False,
  changes=[('2026-12-17', '저장소 주소가 chaseai-yt/council로 바뀌어서 마켓 추가 명령을 새 주소로 고쳤어요. 설치 이름(claudex-loop@claudex-loop)은 README 안내대로 그대로예요.'), ('2026-12-16', '이름이 Council로 바뀌고(플러그인 이름·설치 명령은 그대로) Gemini(Antigravity)도 검토 AI로 쓸 수 있게 됐어요. 다른 AI는 하나만 있어도 돼요. 카드 설명·준비물·첫 명령을 새 README에 맞춰 고쳤어요.')],
 ),
 dict(
  slug='playwright-mcp', cat='브라우저 자동화', name='Playwright MCP', kind='MCP 서버', verdict='skip',
  maker='Microsoft (회사 공식)', repo='microsoft/playwright-mcp', site='https://playwright.dev',
  license='Apache 2.0', cost='무료',
  one='Claude가 브라우저를 직접 열고 클릭·입력하며 웹페이지를 확인하게 해 주는 연결 도구.',
  what=['Claude Code에 브라우저 조작 능력을 붙여 줘요. 페이지를 열고, 버튼을 누르고, 폼을 채우고, 결과를 읽어요.',
        '스크린샷 대신 페이지 구조(접근성 트리)를 읽어서 빠르고 정확한 편이에요.',
        '만든 웹사이트가 실제로 잘 동작하는지 AI에게 확인시키는 데 많이 써요.'],
  for_whom=['웹사이트 테스트를 AI에게 맡기고 싶은 개발자', '반복되는 웹 작업을 자동화하려는 사람'],
  not_for=['코딩 에이전트에서 가볍게 쓰려는 사람: 공식 README도 Claude Code 같은 코딩 에이전트에는 토큰을 덜 쓰는 Playwright CLI + 스킬 방식을 먼저 권해요'],
  needs=['Node.js 20 이상', 'Claude Code (Cursor, VS Code 등 MCP 지원 앱)'],
  safety=[
   ('ok', 'Microsoft가 직접 관리하는 공식 저장소이고 오픈소스(Apache 2.0)예요. 같은 이름의 복사본이 많으니 microsoft/playwright-mcp 인지 꼭 확인하세요.'),
   ('warn', '브라우저를 AI가 직접 조작해요. 로그인된 상태 파일(쿠키)을 넘기는 옵션도 있으니, 은행·관리자 페이지 같은 중요한 계정은 연결하지 마세요.'),
  ],
  install=[
   ('Claude Code에 추가', 'claude mcp add playwright npx @playwright/mcp@latest', ''),
   ('빼고 싶을 때', 'claude mcp remove playwright', ''),
  ],
  first_try='playwright로 내 사이트 열어서 버튼이 다 눌리는지 확인해 줘',
  checked='2026-12-03', used=False,
 ),
]

# 대상별 묶음 (메인 화면 순서)
AUDIENCES = [
    ('starter',  '초보·직장인 기본 세트', '처음 깔기 좋은 것, 문서·업무에 바로 쓰는 것'),
    ('design',   '디자이너', '화면 디자인, 피그마·캔바, 디자인 점검'),
    ('video',    '영상·콘텐츠 제작자', '코드로 만드는 영상, 쇼츠, 트렌드 조사'),
    ('game',     '게임 제작자', '유니티, 언리얼, 고도, 블렌더 3D'),
    ('builder',  '웹·앱 만드는 사람', '기획, 보안, 테스트, 배포까지'),
    ('research', '조사·글·마케팅', '리서치, 블로그·SNS 글, 노션 정리'),
]

from tools_more import MORE, EXTRA
for _t in TOOLS:
    _t.update(EXTRA.get(_t['slug'], {}))
TOOLS.extend(MORE)
from tools_installed import INSTALLED, MINE
TOOLS.extend(INSTALLED)
for _t in TOOLS:
    if _t['slug'] in MINE: _t['mine'] = True

# check_updates.py --save 가 기록한 '자동 확인일'이 더 최근이면 그 날짜를 최신 확인일로 씀
import os as _os, json as _json
_up = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'upstream.json')
if _os.path.exists(_up):
    _st = _json.load(open(_up))
    for _t in TOOLS:
        _v = (_st.get(_t['slug']) or {}).get('verified')
        if _v and _v > _t['checked']:
            _t['checked'] = _v

# 공식 디렉터리 설치 수 (fetch_directory.py가 모은 directory.json)
import re as _re
def plugin_name(t):
    for _, cmd, _n in t['install']:
        m = _re.search(r'install (\S+)@claude-plugins-official', cmd)
        if m: return m.group(1)
    return None
_dir = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'directory.json')
DIRECTORY = _json.load(open(_dir)) if _os.path.exists(_dir) else {'official': [], 'community': [], 'fetched': ''}
_inst = {e['name']: e.get('installs') for e in DIRECTORY['official']}
for _t in TOOLS:
    _n = plugin_name(_t) or _t['slug']
    if _inst.get(_n): _t['installs'] = (_inst[_n], DIRECTORY['fetched'])

# 사람이 다시 읽고 확인한 날 (review.py가 기록)
_rv = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'review_log.json')
REVIEW = _json.load(open(_rv)) if _os.path.exists(_rv) else {}
for _t in TOOLS:
    _t['reviewed'] = (REVIEW.get(_t['slug']) or {}).get('date') or _t['checked']
