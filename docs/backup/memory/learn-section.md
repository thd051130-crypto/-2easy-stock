---
name: learn-section
description: 📚 투자 공부 화면(홈 더 보기 → #kr/more/learn) — 오늘 왜·사례 일지·공부 노트·전문가 리포트·대처법·용어집; 공부 노트 정기 작업은 2026-11-29 끔
metadata:
  type: project
  modified: 2026-11-29T10:12:36.912Z
---
사용자 "용어집부터 증시가 변한 이유·요인·대처 방식 등 교육자료"(2026-10-24). 코드 site/js/learn.js(LEARN_TABS why·drivers·read·cope·terms, NOTE_PATS), 지도 docs/CODEMAP.md.
- 사례 일지: learn_cases.py(daily 워크플로) → paper/learn_cases.json 120거래일, 장 마감 전 '오늘' 값 빼기(closed_days).
- 공부 노트: paper/learn_notes.json {notes:[{day, market, title, tags, patterns, body[], quiz, terms}]}. patterns = '이런 상황' 꼬리표(NOTE_PATS 10개), 사례집 '📝 상황별 공부 노트' 칸에 씀.
- 전문가 리포트: reading.py → paper/reading.json, 네이버 리서치 JSON API(stock.naver.com/api/stockSecurity/researches/v2/…). 클라우드에선 naver 막힘 → Actions에서만.
- ⏸ 공부 노트 정기 작업(평일 18:43, trig_01TgY2GtP5D7onJ7eKiVz78X): 2026-11-29 사용자 "없애 그냥" → 끔(지우진 않음, 다시 켜기 가능). 그 전에 지시문도 토큰 줄이게 바꿈(검수 대기 3편↑이면 안 씀, 오늘 날짜 부분만, learn_cases.json 안 읽음). 스레드 "앱에 투자 공부 자료 넣기" 닫음.
- 검수 대기 노트 5편(11.20~11.26)은 브랜치 claude/project-thread-177r8e에 PR 없이 남음.
**How to apply:** 검수 통과 전 PR 금지. 노트는 사실·후보 구분, 사고팔기 신호 금지. 관련 [[market-story]], [[ui-no-jump-rule]], [[report-team]].
