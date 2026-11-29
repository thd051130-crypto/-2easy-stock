---
name: jump-audit-tool
description: 버튼 누르기 점검 도구(tools/jump-audit.js) — 가짜 시계로 전체 32초, 밀림·오작동(DEAD·TEXT·LINK·ERR) 잡기, --changed 빠른 모드, PR마다 ui-audit
metadata:
  type: project
  modified: 2026-11-29T10:13:06.645Z
---
사용자가 빠르게·오작동까지 잡게 요청(2026-11-18·11-20). 보통은 `python tools/check.py ui`로 부름 → [[check-tool]].
- 직접: `python dashboard.py --out _site`, 127.0.0.1:8765로 띄우고 `node tools/jump-audit.js [화면들] [--changed] [--quick] [--workers N]`.
- page.clock 가짜 시계(앱 setTimeout·rAF 바로), reducedMotion, 밖 주소 막기, 새 창 안 염(가짜 시계가 끊겨서), guide_v1 사용법 안내 미리 끔. 화면 4개 동시, 오래 걸리는 화면부터. 전체 약 32초.
- `--changed`: git diff로 바뀐 site/js 함수를 쓰는 화면만. 공용 함수·style.css·index.html·dashboard.py가 바뀌면 전부.
- 잡는 것: MOVE(화면 밀림), DEAD(눌러도 반응 없음), TEXT(NaN·undefined·null·[object Object]), LINK(깨진 주소), ERR(pageerror·console.error·404, stocks/·indexes/는 뺌).
- 허용 목록 tools/jump-audit-allow.txt(일부러 움직이는 버튼). 목록 밖 문제면 종료 코드 1 → PR 체크 실패.
- .github/workflows/ui-audit.yml: site/·dashboard.py·paper/·도구가 바뀐 PR마다, playwright 1.63.0 고정.
- 규칙 → [[ui-no-jump-rule]].
