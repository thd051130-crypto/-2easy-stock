---
name: ui-no-jump-rule
description: 사용자 규칙 — 앱에서 버튼·칩·탭을 눌러도 화면 위치가 절대 움직이면 안 됨, 바는 sticky 금지(일정 달력만 예외), PR 전에 알아서 자동 확인
metadata:
  type: feedback
  modified: 2026-11-29T10:12:53.712Z
---
사용자(2026-10-17): "앞으로 화면 변함 없게 알아서 해, 토큰 낭비한다".
- 버튼·칩·탭·접기를 눌러도 보던 화면 위치 그대로. 선택 바·칩 줄은 sticky 금지.
- 구조(site/js/view.js): render()가 같은 화면이면 scrollY 지킴, keepTap()이 누른 칸(tapBox) 안에서 같은 버튼을 찾아 같은 높이로. 칸만 다시 그려도 keepTap. 맨 아래 접기는 holdHeight()(#app 높이 붙잡기, releaseHold). main grid는 align-content:start 필수. overflow-anchor:none 쓰지 않음.
- 같은 내용이 두 곳이면 키를 나눠(main:/all:) 누른 쪽만 펼치기.
- 가로 버튼 줄은 keepRow(row, key)로 위치 기억(새 가로 줄도 keepRow).
- 예외(사용자 결정): 정책 호재·악재 ↔ 업종 이동 버튼, 종목 #업종 태그, 화면 바꾸는 버튼 → 핸들러에서 render 전 `lastTap = null`. 더 보기 → 다가오는 일정의 달력(.ec-pin)만 sticky.
- 점검: tools/jump-audit.js → [[jump-audit-tool]], 한 명령 [[check-tool]].
**Why:** 사용자는 폰으로만 보고, 누를 때마다 다시 스크롤하는 걸 싫어하며 같은 지적 반복을 싫어함.
**How to apply:** 새 버튼·칸을 만들면 PR 전에 버튼 점검을 돌려 밀림 0 확인. 묻지 말고 알아서. 관련 [[perf-cleanup]].
