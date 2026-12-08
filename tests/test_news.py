import datetime as dt

import news

RSS = """<rss><channel>
<item><title>코스피 2% 올라 - 한국경제</title><source>한국경제</source><pubDate>Fri, 24 Oct 2026 03:10:00 GMT</pubDate><link>https://n/1</link></item>
<item><title>외국인 순매수 - 연합뉴스</title><source>연합뉴스</source><pubDate>Fri, 24 Oct 2026 04:00:00 GMT</pubDate><link>https://n/2</link></item>
</channel></rss>"""


def test_parse_newest_first_in_kst():
    out = news.parse(RSS, 5)
    assert [x["title"] for x in out] == ["외국인 순매수", "코스피 2% 올라"]
    assert out[0]["at"] == "2026-10-24T13:00+09:00" and out[0]["source"] == "연합뉴스"
    assert len(news.parse(RSS, 1)) == 1


def test_merge_drops_same_title():
    a = [dict(title="코스피 상승", at="2026-10-24T10:00+09:00")]
    b = [dict(title="코스피  상승", at="2026-10-24T09:00+09:00"), dict(title="환율", at="2026-10-24T11:00+09:00")]
    assert [x["title"] for x in news.merge([a, b])] == ["환율", "코스피 상승"]


def test_build_merges_queries_and_tags_topics():
    def fake(q, lang="ko", n=6):
        if q == "코스피 증시":
            return [dict(title="한은 기준금리 동결", source="s", at="2026-10-24T10:00+09:00", link="https://x")]
        if q == "원달러 환율":
            return [dict(title="환율 1,380원대 마감", source="s", at="2026-10-24T11:00+09:00", link="https://y"),
                    dict(title="한은 기준금리  동결", source="s2", at="2026-10-24T09:00+09:00", link="https://z")]
        return []
    now = dt.datetime(2026, 10, 24, 13, 43, tzinfo=news.KST)
    out = news.build(fetch=fake, now=now)
    assert out["updated"] == "2026-10-24T13:43+09:00"
    assert [(x["title"], x["topic"]) for x in out["kr"]] == [("환율 1,380원대 마감", "환율"), ("한은 기준금리 동결", "금리")]
    assert out["us"] == []


def test_topic():
    assert news.topic("트럼프, 중국산 관세 인상 예고") == "무역·관세"
    assert news.topic("Fed signals rate cut") == "금리"
    assert news.topic("corporate earnings beat") == "실적"  # corporate의 rate는 금리가 아니에요
    assert news.topic("삼성전자 신제품 공개") is None
    assert news.topic("American Express (AXP) stock trades down") is None  # trades는 무역이 아니에요


def test_old_news_dropped():
    now = dt.datetime(2026, 10, 24, 16, 0, tzinfo=news.KST)
    items = [dict(title="새 것", at="2026-10-24T10:00+09:00"), dict(title="어제 아침", at="2026-10-23T15:00+09:00"),
             dict(title="시각 없음", at=None)]
    assert [x["title"] for x in news.fresh(items, now)] == ["새 것"]
    out = news.build(fetch=lambda q, lang="ko", n=6: items, now=now)
    assert [x["title"] for x in out["kr"]] == ["새 것"]


def test_hot_needs_three_sources_and_keeps_until_old():
    now = dt.datetime(2026, 10, 24, 16, 0, tzinfo=news.KST)
    a = [dict(title="중동 긴장에 국제유가 급등 116달러", source=f"언론{i}", at=f"2026-10-24T1{i}:00+09:00", link="https://x") for i in range(3)]
    b = [dict(title="한은 기준금리 동결", source="한경", at="2026-10-24T12:00+09:00", link="https://y"),
         dict(title="한은 기준금리 동결 매파적", source="매경", at="2026-10-24T12:30+09:00", link="https://z")]
    h = news.hot(a + b)
    assert len(h) == 1 and h[0]["sources"] == 3 and {"중동", "국제유가"} <= set(h[0]["key"])
    assert h[0]["since"] == "2026-10-24T10:00+09:00"
    # 다음 실행: 이번엔 핫이 없어도 지난 핫은 7일 동안 남고, 같은 사건이면 하나로
    old = dict(h[0], since="2026-10-20T09:00+09:00")
    assert news.keep_hot([], [old], now) == [old]
    assert news.keep_hot(h, [old], now)[0]["since"] == "2026-10-20T09:00+09:00" and len(news.keep_hot(h, [old], now)) == 1
    stale = dict(old, at="2026-10-16T09:00+09:00")
    assert news.keep_hot([], [stale], now) == []


def test_words_drop_josa_and_common():
    assert news.words("트럼프가 관세를 올렸다…증시 급락") == {"트럼프가", "관세", "올렸다"}
    assert "국제유가" in news.words("국제유가는 23주째 상승")


def test_topic_owner_risk():
    """경영자 개인 일은 금리·관세 낱말이 같이 있어도 '기업·경영자' (사용자 2026-11-15)."""
    assert news.topic("젠슨황 스캔들 APEC 미중 정상회담 변수...무역은 협력") == "기업·경영자"
    assert news.topic("[젠슨황 퇴진] 트럼프, 반도체 수출통제 풀어주고") == "기업·경영자"
    assert news.topic("Nvidia CEO steps down") == "기업·경영자"
    assert news.topic("한은 기준금리 동결") == "금리"


def test_bad_news():
    """악재로 읽히는 제목 (사용자 2026-11-15 '악영향이 가는 뉴스를 강조')."""
    assert news.bad("'9천피'에 발행된 ELS, 내달 만기 도래…원금 손실 우려")
    assert news.bad("외국인, 한국 주식 193억 달러 팔았다…AI 투자 불안에 흔들리는 코스피")
    assert not news.bad("AI 특수에 ICT 수출 703억달러…증가율 202% '역대 최고'")


def test_bad_news_eased_is_not_bad():
    """풀렸다는 뜻이면 악재 아님, 풀리는 일이 실패면 다시 악재 (사용자 2026-11-24)."""
    assert not news.bad("미중 갈등 우려 완화에 코스피 상승")
    assert not news.bad("코스피, 장 초반 급락 딛고 반등")
    assert not news.bad("Stocks rebound after sell-off")
    assert news.bad("코스피 반등 실패…외국인 순매도 계속")
    assert news.bad("경기 침체 우려 속 회복 지연")
    assert news.bad("중동 휴전 협상 결렬…유가 급등 우려")
    assert news.bad("엔비디아 반등에도 달러 강세는 위험 신호")


def test_hot_bad_by_group_share():
    """핫 뉴스 악재는 대표 제목 하나가 아니라 같은 사건 기사 절반 이상으로."""
    mk = lambda ts: [dict(title=t, source=f"언론{i}", at=f"2026-11-24T1{i}:00+09:00", link="https://x") for i, t in enumerate(ts)]  # noqa: E731
    h = news.hot(mk(["엔비디아 실적 발표 시장 주목", "엔비디아 실적 쇼크 급락", "엔비디아 실적 우려 확산"]))
    assert h[0]["bad"] and h[0]["bads"] == 2 and h[0]["n"] == 3
    h = news.hot(mk(["엔비디아 실적 발표 시장 주목", "엔비디아 실적 호조 기대", "엔비디아 실적 우려 일부"]))
    assert not h[0]["bad"]
    # build의 tag가 묶음 판정을 제목 판정으로 덮지 않아요
    data = news.build(fetch=lambda q, lang, n: mk(["엔비디아 실적 발표 시장 주목", "엔비디아 실적 쇼크 급락", "엔비디아 실적 우려 확산"]),
                      now=dt.datetime(2026, 11, 24, 16, 0, tzinfo=news.KST))
    assert data["hot"]["kr"][0]["bad"] is True


def test_main_retries_whole_round_when_nothing_came(tmp_path, monkeypatch):
    """구글 뉴스가 잠깐 503을 줘서 하나도 못 받으면 쉬었다가 전체를 한 번 더 받아요."""
    calls = []

    def fake_build(prev=None):
        calls.append(1)
        n = 1 if len(calls) > 1 else 0
        item = [dict(title="t", source="s", at=None, link="")] * n
        return dict(updated="x", kr=item, us=item, hot={"kr": [], "us": []})

    monkeypatch.setattr(news, "build", fake_build)
    monkeypatch.setattr(news.time, "sleep", lambda s: None)
    out = tmp_path / "news.json"
    monkeypatch.setattr("sys.argv", ["news.py", "--out", str(out)])
    news.main()
    assert len(calls) == 2 and out.exists()


def test_main_stops_after_last_round(tmp_path, monkeypatch):
    monkeypatch.setattr(news, "build", lambda prev=None: dict(updated="x", kr=[], us=[], hot={"kr": [], "us": []}))
    monkeypatch.setattr(news.time, "sleep", lambda s: None)
    out = tmp_path / "news.json"
    monkeypatch.setattr("sys.argv", ["news.py", "--out", str(out)])
    import pytest
    with pytest.raises(SystemExit):
        news.main()
    assert not out.exists()


def test_big_score_picks_market_movers_not_promo():
    """핫 뉴스는 언론 수만이 아니라 큰 뉴스인지로 (사용자 2026-12-08 '핫뉴스가 핫뉴스가 아니야')."""
    s = news.big_score
    assert s(["머스크 제국 합병 무산…테슬라 주가 10%대 급락"], 5) >= news.HOT_MIN
    assert s(["美 고용 쇼크…연준, 금리 인상 속도 늦추나"], 15) >= news.HOT_MIN
    assert s(["“코스피 연말 종가 맞혀라”…한양증권, ‘하이 시그널’ 이벤트"], 7) < news.HOT_MIN
    assert s(["[로펌라운지] 무역구제 자문 27년…광장 진성백 회계사, 국무총리 표창"], 3) < news.HOT_MIN
    assert s(["삼성자산운용, 만기매칭형 회사채 ETF 2종 순자산 1조4000억원 돌파"], 3) < news.HOT_MIN
    assert s(["민주당 안도걸 의원, 대미 통상 압박 대응 3대 방안 제시"], 3) < news.HOT_MIN
    assert s(["코스피 2% 급락"], 3) > s(["코스피 2% 급락"], 3) - 1 > s(["반도체 수출 늘어"], 3)


def test_hot_drops_promo_and_merges_index_wraps():
    mk = lambda t, src: dict(title=t, source=src, at="2026-12-08T17:00+09:00", link="https://x/" + src + t[:3])  # noqa: E731
    items = ([mk("한양증권 코스피 연말 종가 맞혀라 이벤트", f"a{i}") for i in range(5)]
             + [mk("코스피 2% 반등 5300선 회복 외국인 순매도", f"b{i}") for i in range(3)]
             + [mk("클로징벨 코스피 2% 반등 배터리 철강 강세", f"c{i}") for i in range(3)]
             + [mk("머스크 합병 무산 테슬라 주가 10%대 급락", f"d{i}") for i in range(4)])
    h = news.hot(items)
    titles = [x["title"] for x in h]
    assert not any("이벤트" in t for t in titles)
    assert sum("코스피" in t for t in titles) == 1 and h[0]["sources"] == 6  # 시황 두 묶음 → 하나
    assert any("테슬라" in t for t in titles) and all("score" in x for x in h)


def test_keep_hot_rescores_old_and_sorts_big_first():
    now = dt.datetime(2026, 12, 8, 18, 0, tzinfo=news.KST)
    promo = dict(title="한양증권 코스피 종가 맞혀라 이벤트", sources=7, key=["한양증권"], since="2026-12-08T10:00+09:00", at="2026-12-08T15:00+09:00")
    big = dict(title="테슬라 합병 무산 주가 10% 급락", sources=4, key=["테슬라"], since="2026-12-08T02:00+09:00", at="2026-12-08T02:00+09:00")
    out = news.keep_hot([], [promo, big], now)
    assert [x["title"] for x in out] == [big["title"]]
