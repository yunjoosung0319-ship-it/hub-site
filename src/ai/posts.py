# 주성AI NEWS 소식 글. 새 글은 맨 위에 추가. body는 HTML(직접 쓴 것만).
# kind: 'news'(새 소식) / 'video'(유튜브·라이브 요약 가이드)
# tools: 글에서 다룬 도구 slug 목록(도구 페이지와 서로 연결)

POSTS = [
 dict(
  slug='2026-12-03-five-claude-code-tools', date='2026-12-03', kind='news',
  title='SNS에서 도는 클로드 코드 도구 5개, 공식인지 직접 확인했어요',
  summary='Impeccable, Last 30 Days, HyperFrames, Claudex Loop, Playwright MCP. 다섯 개 모두 진짜 공식 오픈소스였고, 설치법은 댓글·DM 없이 공식 저장소에 다 있어요.',
  tools=['impeccable', 'last30days', 'hyperframes', 'claudex-loop', 'playwright-mcp'],
  body='''
<p>요즘 인스타·스레드에 "클로드 코드 필수 도구 5개, 댓글 남기면 설치법 보내드려요" 같은 글이 많이 보여요. 그중 자주 보이는 다섯 개를 골라 공식 저장소, 라이선스, 유료 기능, 밖으로 나가는 데이터를 하나씩 확인했어요.</p>
<h2>결론부터</h2>
<ul>
<li>다섯 개 모두 <b>진짜 있는 무료 오픈소스</b>예요. 설치 방법도 전부 공식 저장소 첫 화면(README)에 공개돼 있어요.</li>
<li>다만 이름이 비슷한 <b>복사본 저장소</b>가 있을 수 있어서, 주소의 첫 칸(만든 사람 이름)을 꼭 확인해야 해요.</li>
<li>"무료"여도 유료 기능이 섞인 도구가 있어요(HyperFrames의 Pro 플랜, Claudex Loop의 Codex 계정).</li>
</ul>
<h2>도구별 한 줄 판정</h2>
<ul>
<li><a href="/ai/tools/impeccable/">Impeccable</a> <b>추천</b>: AI 티 나는 디자인을 잡아 줘요. 익명 통계는 끄고 쓰세요.</li>
<li><a href="/ai/tools/last30days/">Last 30 Days</a> <b>추천</b>: 최근 30일 커뮤니티 반응 조사. X 쿠키 연결은 안 해도 돼요.</li>
<li><a href="/ai/tools/hyperframes/">HyperFrames</a> <b>써볼 만함</b>: HTML로 영상 만들기. 내 컴퓨터 렌더만 쓰면 무료예요.</li>
<li><a href="/ai/tools/claudex-loop/">Claudex Loop</a> <b>조건부</b>: Claude와 Codex를 둘 다 쓰는 사람만 의미가 있어요.</li>
<li><a href="/ai/tools/playwright-mcp/">Playwright MCP</a> <b>필요할 때만</b>: Microsoft 공식이지만, 코딩 에이전트엔 공식 README도 CLI 방식을 먼저 권해요.</li>
</ul>
<h2>저는 이렇게 쓰기로 했어요</h2>
<p>제 사이트 작업에는 Impeccable, AI 뉴스 조사에는 Last 30 Days, 쇼츠·모션그래픽 시험에는 HyperFrames를 넣기로 했어요. 셋 다 무료 범위 안에서만 쓰고, 통계 전송과 로그인 쿠키 연결은 끄고 시작해요. 실제로 써 본 결과는 도구 페이지에 <b>직접 써 봄</b> 표시와 함께 덧붙일게요.</p>
<h2>스스로 확인하고 싶다면</h2>
<p>제가 확인한 순서를 <a href="/ai/guides/check/">깔기 전 5분 확인법</a>에 정리해 뒀어요. 새 도구를 볼 때마다 이 순서로 보면 대부분 걸러져요.</p>
''',
 ),
]
