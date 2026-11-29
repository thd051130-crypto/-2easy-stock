---
name: asset-record
description: 도구 → '자산 기록' 탭 — 증권사→계좌→종목, 날마다 기록, 예수금, 칸 누르면 그래프, 등락 색 안 씀 (2026-11-08~, 지금 규칙만)
metadata:
  type: project
  modified: 2026-11-29T10:12:22.876Z
---
사용자 "내 금융자산 성장과정 기록"(2026-11-08). 코드 site/js/asset.js(★ 도구 LAZY), CSS `.ast-*`, 지도 docs/CODEMAP.md.
- 저장: 이 폰 localStorage 'assets' = { accts:[{id, broker, name}], months/날짜 기록 {memo, date, items:[{id,acct,code,name,qty,cost,div}], cash:{계좌id: 원}} }. 서버 저장 없음. 백업 파일 → [[backup-file]].
- 구조: 증권사 → 계좌 → 종목(사용자 결정). 사다리 그림 내 자산→증권사→계좌→종목. 증권사 칸은 기본 접힘(AST_BOPEN, resetFolds에서 비움).
- '투자금' = 산 돈(매입금액). 총자산 = 투자금 + 예수금. 지금 시세 평가는 켜기·끄기 → [[asset-live]].
- 비교 기준 = 앞에서 종목을 적은 마지막 기록, 같은 계좌·같은 종목끼리. 요약은 종목별 주 수 증감(합계 X, 사용자 결정).
- 그래프: 위 4칸·펼친 요약 칸을 누르면 막대+선(초록 둥근 막대, 눈금 없음, 최근 12칸), '추이|구성'. 배당 구성 = 종목별 받은 배당. 달별|날짜별 → [[asset-daily]].
- 첫 기록 후 경과 줄 astSinceLine.
- ⚠ 사용자 "증감그래프 색깔 빼, 심리를 지켜야해": 자산 기록 안 늘고 줄음은 빨강·파랑 없이 같은 색.
- 사용자 "화면 고정은 내가 확인할게": 이 기능은 화면 고정 자동 점검 생략 가능.
- 미리보기 폴더 /mnt/project-files/asset-*-preview/. 관련 [[goal-card]], [[dividend-calc]], [[design-system]].
