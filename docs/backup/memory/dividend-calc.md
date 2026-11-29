---
name: dividend-calc
description: 도구 → '배당 계산기' 탭 — 자산 기록 종목 주 수 바꿔 1년 배당(세전/세후·세제혜택), 목표 배당 포트폴리오, 종목 창(아래 시트), 지금 규칙만 (2026-11-28~29)
metadata:
  type: project
  modified: 2026-11-29T10:12:30.311Z
---
사용자 "내가 가진 주식 배당 계산기"(2026-11-28): 입력해 둔 종목만, 그래프 없이 등락만, 현재 보유로 시작.
- 코드 site/js/divcalc.js(★ 도구 LAZY), PERF_TABS 키 "div"(자산 기록 다음), asset.js dvHold·dvHist·DV_TAX·dvFx 재사용, CSS `.dc-*`. 저장 localStorage divcalc(BK_KEYS에도).
- 1년 배당 = 최근 1회 × 1년 횟수 × 주 수. 최근 1회가 평소 3배 넘으면 특별 배당으로 보고 평소 크기로.
- 🛡 세제혜택: 계좌 이름 ISA → isa, 연금·IRP·퇴직 → pen(dvTaxKind). 국장은 혜택 몫 세금 0, 미장 직접은 15% 그대로.
- 등락 색: 늘면 초록 good-fg, 줄면 주황 wait-fg. 빨강·파랑 안 씀(사용자).
- 직전 대비는 returns.py r[7](13~24달 전 배당). 10년 내역은 <시장>_divs.json → 종목 파일 divs(토요일 returns 실행 뒤부터).
- 목표: '지금 비중 그대로' / '모자란 만큼 같은 돈씩', 팔기 없음, 소수점 사기 옵션. ↻ 초기화(두 번 눌러야) = 자산 기록 보유로.
- 국장/미장 구역, 주기 이모지 📅매달·🍀분기·🌗반년·🎁1년1번, 다음 배당락(확정 또는 'N월쯤').
- 1년 최고점 대비 −20% 이하면 🛒 매수 신호 꼬리표(주황) + '단순 규칙, 이유 확인' 안내(사용자 요청).
- 종목 창: 아래에서 올라오는 시트(사용자가 좋아함, 꽉 찬 화면으로 바꾸지 말 것). 폰 뒤로 가기는 CloseWatcher로 창만 닫음(없으면 pushState), core.js sheetBack — 다른 떠 있는 창도 이걸 쓰기.
- 미리보기 /mnt/project-files/dividend-calc-preview/. 관련 [[dividend-calendar]], [[asset-record]].
