# 주성AI NEWS (yoonjoosung.com/ai)

정적 사이트. `tools.py`(도구 모음), `posts.py`(소식 글)를 고치고 빌드하면 `public/ai/`가 다시 만들어집니다.

```bash
python3 src/ai/build.py public     # public/ai/ 재생성 + sitemap.xml에 /ai/ URL 합치기
```

허브(`PROJECTS/hub/src/build.py`)를 다시 빌드하면 sitemap.xml이 새로 써지므로 그 뒤에 위 명령을 한 번 더 돌립니다.
main에 push하면 Cloudflare Workers(summer-bird-c7df)가 자동 배포합니다.

## 매일 갱신 순서

1. 새 스킬·플러그인·MCP·기능 후보 찾기 (공식 발표, Anthropic 공식 플러그인 목록, GitHub, 커뮤니티 반응)
2. 후보마다 [깔기 전 5분 확인법](https://yoonjoosung.com/ai/guides/check/) 순서로 확인: 공식 계정, 라이선스, 관리 상태, 밖으로 나가는 데이터, 로그인·쿠키·키 요구, 유료 기능
3. 통과한 것만 `tools.py`에 추가 (checked = 확인한 날짜, used = 실제로 써 본 경우만 True)
4. **기존 도구 변경 확인 (매일 전부):** `python3 src/ai/check_updates.py` 실행
   - 변경 0개면: 그대로 `--save` (upstream.json의 verified가 오늘로 바뀌고, 사이트의 최신 확인일도 자동으로 오늘이 됨)
   - 바뀐 도구가 있으면: 출력된 .diff를 읽고 설치 명령·비용·주의점·판정을 다시 확인해서 tools 데이터를 고침.
     그 도구의 `changes` 맨 앞에 `('YYYY-MM-DD', '무엇이 바뀌었는지 한 줄')` 추가, checked 갱신, 그다음 `--save`
   - 공식 마켓에서 빠졌거나 README를 못 받으면: 판정을 낮추거나 목록에서 빼고 이유를 changes에 남김
   - 의미 없는 변경(오타, 배지)은 changes에 쓰지 않고 checked만 갱신
5. 쓸 만한 내용이 있을 때만 `posts.py` 맨 위에 글 추가. 없으면 글을 쓰지 않음
6. 빌드 → 화면 확인 → main push

## 쓰기 규칙

- 확인한 사실만. 직접 써 본 도구만 used=True, used_note에 실제 결과를 적음. 써 보지 않은 도구에 사용 후기를 쓰지 않음. 수치·경험 창작 금지
- 설치 명령은 공식 README 그대로, 확인 날짜와 함께
- 판정: rec 추천 / try 써볼 만함 / cond 조건부 / skip 필요할 때만
- 홍보·제휴 링크 넣지 않음
