---
name: market-story
description: 분석팀(market_story.py) '오늘의 연결 고리'(A→B→C·D 인과 사슬)·분석가 시각·원인 뉴스 + 투자 공부 '사례집' 탭 — 규칙 엔진, 유료 AI 안 씀 (2026-11-10~)
metadata:
  type: project
  modified: 2026-11-29T10:13:01.158Z
---
사용자 "A사건 때문에 B, B 때문에 C·D 같은 상관관계", "전문가처럼 분석, 사건별 요약 포트폴리오처럼"(2026-11-10), "20년차 경제분석가 견해를 쉽게"(11-11).
- 규칙 엔진(유료 API·AI 안 씀). market_story.py = 리포트 '분석팀'(report_desks.build가 부름 → report.json story{kr,us}). 함수 자리는 docs/CODEMAP.md '파이썬 함수'.
- 경로: 큰 발표 → 금리 → 성장주/원화, 반도체, 환율, 유가, VIX, 밤사이 미국, 엔화, 해외 조용하면 국내. 끝 칸은 업종 하루 r1을 **지수 대비**로 판정. 확인/엇갈림/반대/미미. leaders·spill(연결 산업 번짐).
- 기대와 반영(expectations): 2026-11 사용자 요청으로 앱 화면에선 없앰(코드·텍스트 출력엔 남음).
- analyst_view.py: 쉽게 말하면·오늘의 성격·해석·확인할 것·시나리오 2개·내일 볼 것·성적표 track(story_log 같은 nature 날 뒤 5거래일).
- 🔎 원인 뉴스 causes_of: 사슬마다 같은 주제·같은 방향 뉴스 제목(news.json, 전날 정오~다음 날 정오), 앱 📰 '확정 원인 아님'. 없으면 '원인 뉴스 못 찾음'. 지어내기 금지. 다른 나라 돈 기사 뺌.
- paper/story_log.json 시장마다 250일, `python market_story.py --backfill 60`.
- 앱: 리포트·투자 공부 '오늘 왜' 맨 위 🧠 카드(flowHtml), '사례집' 탭(site/casebook.js 과거 사건 14개, 오늘과 닮은 사례 먼저). '앱이 기록한 최근 사건' 칸은 2026-12-03 사용자 요청으로 없앰 — 다시 넣지 말 것(story_log는 성적표용으로만 남김).
**How to apply:** 검수 통과 전 PR 금지. 사고팔기 신호 금지, '✓는 원인 증명 아님' 문구 유지. 관련 [[learn-section]], [[report-desks]], [[bad-news-rule]].
