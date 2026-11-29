---
name: compare-search-pr39
description: 차트 화면 비교 차트 — 지수·국장·미장 종목 검색(최대 8개), 지수 차트처럼 일/주/월/년·밀기·확대, 같이 출발 0%, 사용자 결정들 (2026-10-10~18)
metadata:
  type: project
  modified: 2026-11-29T10:13:12.695Z
---
사용자 "비교 차트에 검색", "지수차트처럼 똑같이"(2026-10-10).
- 검색은 적립식 계산기와 같은 SYM/queryKeys/scoreOf. 키 `s:<kr|us>:<code>`, CMP_MAX 8, 색 savColor. 코드 site/js/chart.js(지도 docs/CODEMAP.md).
- 기본 항목마다 제 색 캔들(오름 채움, 내림 빈칸), '꺾은선' 토글(localStorage cmp_line), 높이 W*0.62(170~260, 사용자 "넘 높아"). 이동평균 없음(사용자가 뺌). 10배 넘으면 'N배', 8배↑ 로그 눈금.
- 0% = 보이는 구간에서 모든 항목이 다 있는 첫 칸(세로 점선 "같이 출발"), 처음 그릴 때 그 칸부터. 처음엔 가장 오래된 날부터(일봉은 MAX_SHOW 1300). '처음부터 전부' 버튼은 없앰.
- 빠르게: frameBase 캐시(CMP_FRAME WeakMap) + 정렬된 키 병합, #cmp-card만 다시 그림, '지수 바로 넣기' 접기 열린 채 유지. 손짓은 chartGestures 공용.
- 전 종목 파일 일봉은 2년치라 일봉·주봉 비교는 최근 2년부터. 주봉 전체 추가는 Pages 1GB 한도 위험이라 안 함.
- 미리보기 /mnt/project-files/compare-*-preview/. 관련 [[app-compare-features-pr33]], [[phone-dashboard]].
