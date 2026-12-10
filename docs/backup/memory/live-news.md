---
name: live-news
description: 증시 사건 뉴스 30분마다(news.py → live 브랜치 news.json → 앱이 raw에서 읽음), 핫 뉴스 보관·접기·묶기, 종목 뉴스 없음 — 사용자 결정 (2026-10-24~)
metadata:
  type: project
  modified: 2026-11-29T10:12:43.558Z
---
사용자 "뉴스를 빠릿빠릿하게" → **뉴스만 자주** 고름, "증시에 영향을 줄 사건 뉴스면 돼"(2026-10-24).
- news.py + news.yml: 30분마다 구글 뉴스 RSS, 국장·미장 검색어 6개씩, 최근 하루, 새 것 15개, 제목 낱말로 topic. live 브랜치 orphan 커밋 force push(배포 안 함). 24시간 지난 기사는 news.py·앱 둘 다 뺌.
- 앱: data.json news_url(raw.githubusercontent) → loadNews, 2.5초만 기다림. 홈 더 보기 📰 지금 뉴스(#kr/more/news, 뉴스만).
- 핫 뉴스 (12-08 사용자 "미장 국장 가릴거 없이 한 화면" + "화면 따로, 초기화면엔 1~3위만"): 국장·미장 합침(hotAll, 국장/미장 꼬리표). 홈 맨 위 칸 hottop = 1~3위 + '전체 보기' → 따로 화면 #kr/more/hot(hotCard 전부). 홈 편집에서 끄기 가능.
- 🔥 핫 뉴스: 같은 사건 언론 3곳↑ + **큰 뉴스 점수** big_score ≥ HOT_MIN(4) (12-08 사용자 "핫뉴스가 핫뉴스가 아니야… 테슬라만 찾지 말고"): 언론 수/2(최대 6) + 지수 급변 3·대형주 2·급변 낱말 2·거시 2·큰 사건(합병·무산 등) 2 − 홍보성(이벤트·표창·출시·의원 방안) 6. 지수 시황 묶음은 하나로 합침. 큰 것부터, 지난 것은 하루 1점씩 낮춤. 앱 hotOf도 score순(같으면 악재 먼저), score 없는 안 읽은 옛 핫 뉴스는 정리. 땜질(종목 하나 검색어) 말고 규칙으로. keep_hot이 7일 이어 감. 앱 localStorage hot_news·hot_read로 읽기 전까지 남김. 읽은 것도 '읽은 핫 뉴스' 칸에 7일, '모두 읽음'은 두 번 눌러야 + 6초 되돌리기.
- 접기(hot_fold, resetFolds에 안 넣음)·같은 topic 2건↑ 한 줄로 묶기(HOT_GRP_OPEN).
- 악재 판정 → [[bad-news-rule]].
- 고장 알림: 국장·미장 둘 다 쉬는 날엔 안 보냄(health.py fail --market-days, 사용자 "주말엔 보내지마").
- 클라우드에선 news.google.com 막힘 → Actions에서만 확인.
**How to apply:** 종목 뉴스 다시 넣지 말 것(요청 시만). 장중 시세를 원하면 같은 live 브랜치 방식. 관련 [[home-cleanup-pr64]], [[ui-no-jump-rule]].
