# 주성AI NEWS (yoonjoosung.com/ai)

정적 사이트. `tools.py`·`tools_more.py`·`tools_installed.py`(검증한 도구 카드), `posts.py`(소식 글), `directory.json`(전체 목록 원문)을 고치고 빌드하면 `public/ai/`가 다시 만들어집니다.

```bash
python3 src/ai/build.py public     # public/ai/ 재생성 + sitemap.xml에 /ai/ URL 합치기
```

허브(`PROJECTS/hub/src/build.py`)를 다시 빌드하면 sitemap.xml이 새로 써지므로 그 뒤에 위 명령을 한 번 더 돌립니다.
main에 push하면 Cloudflare Workers(summer-bird-c7df)가 자동 배포합니다.

## 매일 갱신 순서

0. **새 도구 발굴:** `python3 /mnt/project-files/aip/PROJECTS/ai-news/scout/scout.py` (GitHub 최근 14일 새 저장소·뜨는 저장소·해커뉴스 → scout/latest.md, candidates.md에 상위 후보 자동 추가). 마켓 등록 전 SNS·릴스에 도는 도구를 먼저 잡기 위한 단계. candidates.md 후보부터 2~3단계로 검증
1. **전체 목록 갱신:** `python3 src/ai/fetch_directory.py` (공식 마켓·커뮤니티 마켓·공식 디렉터리 설치 수 → `directory.json`, `/ai/all/` 페이지)
2. 새 스킬·플러그인·MCP·기능 후보 찾기 (공식 발표, directory.json에서 설치 수 많은데 카드가 없는 것, GitHub, 커뮤니티 반응)
3. 후보마다 [깔기 전 5분 확인법](https://yoonjoosung.com/ai/guides/check/) 순서로 확인: 공식 계정, 라이선스, 관리 상태, 밖으로 나가는 데이터, 로그인·쿠키·키 요구, 유료 기능
   통과한 것만 tools 데이터에 추가 (checked = 확인한 날짜, used = 실제로 써 본 경우만 True + used_note 필수)
4. **기존 도구 변경 확인 (매일 전부):** `python3 src/ai/check_updates.py`
   - 변경 0개면: 그대로 `--save` (upstream.json의 verified가 오늘로 바뀌고, 사이트의 최신 확인일도 자동으로 오늘이 됨)
   - 바뀐 도구가 있으면: 출력된 .diff를 읽고 설치 명령·비용·주의점·판정을 다시 확인해서 tools 데이터를 고침.
     그 도구의 `changes` 맨 앞에 `('YYYY-MM-DD', '무엇이 바뀌었는지 한 줄')` 추가, checked 갱신, 그다음 `--save`
   - 공식 마켓에서 빠졌거나 README를 못 받으면: 판정을 낮추거나 목록에서 빼고 이유를 changes에 남김
   - 의미 없는 변경(오타, 배지)은 changes에 쓰지 않고 checked만 갱신
5. **사람이 다시 읽기 (7일 순번):** `python3 src/ai/review.py due` 로 나온 도구들의 공식 README를 처음부터 다시 읽고
   카드의 모든 문장(설치 명령, 비용, 필요한 것, 주의점, 무엇을 해 주나요)과 맞춰 본다. 틀린 건 고치고 changes에 기록.
   끝나면 `python3 src/ai/review.py done slug1 slug2 --note "확인 내용"`
6. 쓸 만한 내용이 있을 때만 `posts.py` 맨 위에 글 추가. 없으면 글을 쓰지 않음
7. 빌드 → **검사기** → 화면 확인 → main push
8. **오늘의 도구 라인업**을 스레드에 짧게 보고 (새 글이 없어도 매일): 우리 프로젝트(주성AI 영상·쇼츠, 비행 게임, 인테리어 도면, 사이트 디자인, 사장님 수첩 등)에 맞는 것 최대 3개, 각각 한 줄 설명·무료 여부·확인 상태(README 확인/직접 써 봄)·어디에 쓸지. 맞는 게 없으면 "오늘은 없음" 한 줄
   ```bash
   python3 src/ai/build.py public && python3 src/ai/validate.py public
   ```
   검사기가 오류를 1개라도 내면 push하지 않는다. 고친 뒤 다시 빌드·검사.

## 검사기(validate.py)가 보는 것

- 필수 항목, slug 중복, 판정·대상 값, 날짜 형식, used=True인데 used_note 없음
- `install 이름@claude-plugins-official` 의 이름이 실제 공식 마켓 목록에 있는지
- "공식 마켓에 올라 있어요"라고 쓴 도구의 설치 명령이 정말 공식 마켓인지
- `marketplace add 저장소` 의 marketplace.json에 설치 명령의 플러그인·마켓 이름이 맞는지
- npm·PyPI 패키지가 실제로 있는지, README를 받을 수 있는지, MIT·Apache 라이선스가 LICENSE 파일과 맞는지
- 글의 도구 참조와 빌드 결과의 내부 링크

## 쓰기 규칙

- 확인한 사실만. 직접 써 본 도구만 used=True, used_note에 실제 결과를 적음. 써 보지 않은 도구에 사용 후기를 쓰지 않음. 수치·경험 창작 금지
- 설치 명령은 공식 README 그대로, 확인 날짜와 함께
- 판정: rec 추천 / try 써볼 만함 / cond 조건부 / skip 필요할 때만
- 홍보·제휴 링크 넣지 않음
- 주성이 실제로 깔아 둔 도구는 `mine=True` (tools_installed.py의 INSTALLED 항목 또는 MINE 목록). 깔아 둔 것과 써 본 것은 다르다: 써 보고 결과를 적기 전까지 used=False

### 무료 오픈소스 기록·보관 (주성 지시 12-07)
카드로 올린 무료 오픈소스는 같은 날 `/mnt/project-files/aip/OPENSOURCE/README.md` 표에 한 줄 추가하고, `git clone --depth 1` 후 .git 빼고 `archive/<owner>_<repo>_<날짜>_<커밋>.tar.gz`로 저장(150MB 넘으면 링크만). 받은 코드는 실행하지 않는다.
