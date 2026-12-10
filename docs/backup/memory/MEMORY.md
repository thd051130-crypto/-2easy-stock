# 프로젝트 메모 목차 (백업)
- Goal: 주식 앱(-2easy-stock) 완성. 앱 https://thd051130-crypto.github.io/-2easy-stock/
- Repos: thd051130-crypto/-2easy-stock (메인, 공개), easy-stock (이전 코드)
- User: 민간인 (GitHub thd051130-crypto). 폰만, 한국어, 핵심 먼저, 실행 중심. GitHub 한국어 화면 → "풀 리퀘스트 병합 → 병합 확인"처럼 안내.
- 결정: 유료 API 안 씀. 낙폭 최소화. 국장+미장. 손익에 빨강·파랑 안 씀("심리를 지켜야 해"). 월 3만 원 상한, 유료는 Claude 구독만, 새 유료 서비스는 사전 승인.

## 작업 규칙 (사용자)
- 검수 먼저: PR 전 미리보기 캡처로 검수(새 스레드 instructions에 넣기).
- 머지: **PR 하나면 만든 스레드에서 바로 머지**(11-29, 토큰). 여러 PR이면 합칠지 묻고 한 스레드가 모아 충돌·테스트 후 하나로, 나머지 "#N에 합쳐짐" 닫기. 올릴 PR 생길 때마다 코디네이터가 "합쳐서 머지 | 목록만 보기" 카드 새로(이전 카드 정리). "." = 열린 PR 보여 주고 합칠지 묻기.
- ChatGPT도 같은 저장소: 작업 전 main 최신, ChatGPT PR 덮어쓰기·닫기·머지 전 묻기.
- 화면 위치 그대로·sticky 금지 → [[ui-no-jump-rule]]; 아래 메뉴 → [[nav-reset-folds]]; 디자인 → [[design-system]]; 새 홈 칸은 '더 보기' → [[home-cleanup-pr64]].
- 🗺 코드는 docs/CODEMAP.md(화면 js + 파이썬 함수) → grep → 부분만 → [[code-map]]. 정보 지도 docs/INFOMAP.md, 점검 `python tools/check.py` → [[check-tool]], 버튼 점검 → [[jump-audit-tool]]. 🪙 토큰 줄이기 → [[token-saving]]. 메모는 짧게(4KB↓), 바꾸면 같은 PR에서 docs/backup도.

## 인프라
- 텔레그램 봇(TELEGRAM_BOT_TOKEN/CHAT_ID), DART·ECOS 키. 클라우드: Yahoo 허용, FRED/네이버/구글 뉴스는 Actions에서만. 키움 보류. 실행 기록은 api.github.com 토큰 없이 읽힘.
- ⏰ 예약 실행 지연 → 클라우드플레어 정시 알람 → [[actions-schedule-delay]]. 🔑 키 만료 알림 → [[api-key-expiry]]. 💬 의견 보내기 → [[feedback-page]].
- 🧩 site/js 화면별 파일·열 때 받기 → [[app-split]], 로딩 → [[load-speed]], 자료 다이어트 → [[optimize-audit-2026-11-21]].

## 앱 구조
- 아래 메뉴 홈·리포트·관심·도구·차트. 매매 신호·가상계좌 없음.
- 리포트 5팀(앱 메시지함만) → [[report-desks]], [[report-archive]], [[inbox-report]], [[report-team]]; 분석팀 연결 고리·사례집 → [[market-story]].
- 홈 편집 → [[home-edit]]. 홈 칸: [[world-glance]], [[big-events-pr63]], [[drop-check-pr61]], [[macro-regime-pr22]], [[policies-pr44]](손 자료, 금리 결정 뒤 고치기 → [[fed-rate-actual]]), 일정 [[calendar-split-pr72]]·[[fed-calendar-sync]]·[[market-events-calendar]].
- 뉴스 30분마다·핫 뉴스 → [[live-news]], 악재 판정 → [[bad-news-rule]].
- 차트 → [[compare-search-pr39]], [[ma-settings-pr65]], [[graph-draw-motion]], [[stock-chart-top]]. 검색 → [[search-forgiving]], [[pr18-stock-search-bot]]. 테마 → [[themes-added-2026-10-24]]. 산업 지도 → [[industry-map-pr50]], [[map-spot-mode]], [[industry-map-size]].
- 도구: 자산 기록 → [[asset-record]], [[asset-daily]], [[backup-file]], [[asset-live]], [[dividend-calendar]]; 배당 계산기 → [[dividend-calc]]; 목표 → [[goal-card]]; 적립식 → [[savings-per-stock-pr79]]; 주간·실험실 → [[weekly-lab]]; 없앤 탭 → [[perf-cleanup]]. 백테스트 PR #153 닫음 → [[backtest-tool]].
- 📚 투자 공부 → [[learn-section]] (공부 노트 정기 작업 11-29 꺼 둠, 미검수 5편 브랜치 177r8e).
- 화면 크기 → [[screen-fit]], 처음 안내 → [[first-run-guide]].

## 대기·보류
- 검수 대기: 오너 리스크 이번 주 이슈 → [[owner-risk-issues]]; 테마 지도 제자리 강조.
- 지수 등락률 종가 기준: 사용자 "끝", 브랜치 claude/project-thread-341jzw → [[world-close-basis]].
- 수익화·데이터 공급자 진단(분석만) → [[business-strategy]], [[data-provider-audit]].
- 🗑 V2 설계: 11-29 사용자 요청으로 전부 삭제(아티팩트·파일·브랜치·메모), 되살릴 수 없음. 다시 꺼내지 않기.
- 버그 찾기(11-20) → [[bug-hunt-2026-11-20]]. 앱 기본기 진단: 칸 보호 브랜치 k2chcm, 2~6번 대기 → [[basics-audit-2026-11-21]].
