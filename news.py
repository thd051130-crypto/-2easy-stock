"""증시에 영향을 줄 만한 사건 뉴스 제목을 30분마다 받아요 (구글 뉴스 RSS, 무료·키 없음).

  - 국장·미장마다 금리·환율·관세·유가·전쟁·수출 같은 검색어로 최근 하루 제목을 모아 새 것부터 15개
  - 제목 낱말로 금리·환율·무역·유가 같은 주제를 붙여요
  - 종목 하나하나 뉴스는 안 받아요 (사용자 2026-10-24: 증시 전체에 영향 줄 사건만)
  - 🔥 핫 뉴스: 여러 언론이 같은 사건을 다루면(제목 핵심 낱말 2개 이상 겹치는 기사가 언론 3곳 이상) 따로 묶고,
    big_score(언론 수 + 지수 급변·대형주·거시·큰 사건 − 홍보성)가 HOT_MIN을 넘는 것만 큰 것부터 남겨요.
    24시간이 지나도 HOT_DAYS일 동안 남겨요 (지난 news.json을 --prev로 받아 이어 붙여요).
    앱은 읽기(기사 누르기) 전까지 이 폰에 따로 남겨 둬요 (사용자 2026-10-24 "핫 뉴스는 따로, 읽기 전까지")
결과는 news.json 하나. news 워크플로가 이 파일만 담은 `live` 브랜치로 올리고,
앱은 raw.githubusercontent.com에서 바로 읽어요 (앱 전체를 다시 올리지 않아서 가벼워요).
뉴스는 자동 수집이라 틀릴 수 있어요. 기사 원문을 확인하세요.
"""

import argparse
import concurrent.futures
import datetime as dt
import email.utils
import json
import pathlib
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

KST = dt.timezone(dt.timedelta(hours=9))
# (검색어, 언어). 증시 전체를 움직일 만한 사건 위주로
MARKET_QUERIES = {
    "kr": [("코스피 증시", "ko"), ("한국은행 기준금리", "ko"), ("원달러 환율", "ko"), ("반도체 수출", "ko"),
           ("외국인 순매도 증시", "ko"), ("정부 증시 대책", "ko"),
           ("오너 리스크 주가", "ko"),
           # 시가총액 큰 회사·지수가 크게 움직인 일 (사용자 2026-12-08 "핫뉴스가 핫뉴스가 아니야": 큰 사건이 검색어에 안 걸려 빠졌어요)
           ("삼성전자 OR SK하이닉스 OR 현대차 OR 대형주 주가 급락 OR 급등", "ko"), ("인수 OR 합병 OR 무산 OR 상장폐지 주가", "ko")],  # 경영자 개인 일(사임·수사·스캔들)이 증시를 흔들 때 (사용자 2026-11-15)
    "us": [("뉴욕증시", "ko"), ("연준 금리", "ko"), ("미국 물가 고용 지표", "ko"), ("관세 무역", "ko"),
           ("국제유가", "ko"), ("S&P500 나스닥 마감", "ko"),
           ("CEO 사임 주가 급락", "ko"),
           ("엔비디아 OR 테슬라 OR 애플 OR 빅테크 주가 급락 OR 급등", "ko"), ("미국 기업 인수 OR 합병 OR 무산 주가", "ko")],  # 영어 검색은 종목 하나 기사('X stock trades down')가 많아서 뺐어요
}
QUERY_N = 15    # 검색어마다 몇 개 (핫 뉴스를 세려고 넉넉히 받아요)
MARKET_N = 15   # 시장마다 남길 개수
DAYS = 1        # 최근 며칠 기사 (구글 검색 조건)
MAX_HOURS = 24  # 이보다 오래된 기사는 빼요 (구글 조건이 가끔 더 오래된 것도 섞어서). 시각 없는 기사도 빼요
HOT_SOURCES = 3  # 같은 사건을 다룬 언론이 이만큼 넘으면 핫 뉴스
HOT_SHARE = 2    # 제목 핵심 낱말이 이만큼 겹치면 같은 사건
HOT_N = 8        # 시장마다 핫 뉴스 몇 개까지
HOT_MIN = 4      # 이 점수(big_score)를 넘어야 핫 뉴스. 언론 3곳짜리 이벤트·표창 기사는 못 넘어요
HOT_DAYS = 7     # 핫 뉴스를 며칠 남길지
WEEK_DAYS = 8    # 주간 리포트 '이번 주 이슈'용 핫 뉴스 기록은 며칠 (월~금 + 주말)
WEEK_N = 20      # 그 기록에 시장마다 몇 개까지 (×2)
# 어디에나 나오는 낱말은 같은 사건을 가리는 데 안 써요
STOP = set("""증시 코스피 코스닥 뉴욕증시 국내 미국 한국 국내증시 미 美 韓 中 日 마감 개장 장중 상승 하락 급등 급락 강세 약세 오늘 내일 어제
주가 시장 투자자 전망 종합 속보 단독 지수 기자 뉴스 이번 지난 올해 내년 전날 마켓 포커스 오전 오후 대비 영향 기록 가능성
상승세 하락세 소폭 일제히 출발 거래 뉴욕 월가 연합뉴스 사진 영상 포토 만에 수준 관련 있다 있는 있습니다 정부 경제
the and for stock stocks market markets""".split())
JOSA = "은는을를에의도로와과"  # 이·가·서·만은 낱말 끝에도 많이 와서(국제유가·만에) 안 떼요
# 제목 낱말 → 주제 (앞에 있는 것부터 봐요)
TOPICS = [
    # 경영자·오너 일 (젠슨 황 사임·스캔들 같은 것, 사용자 2026-11-15). 금리·관세 낱말이 같이 있어도 이쪽이 먼저예요
    ("기업·경영자", r"CEO|최고경영자|대표이사|창업자|오너|총수|경영권|사임|퇴진|사퇴|스캔들|횡령|배임|구속|기소|압수수색|"
                  r"젠슨\s?황|머스크|올트먼|저커버그|이재용|최태원|정의선|\bresigns?\b|step(s|ping)? down|ousted|scandal"),
    ("금리", r"금리|연준|Fed|FOMC|한은|기준금리|국채|채권|\brates?\b"),
    ("물가·지표", r"물가|CPI|PCE|고용|실업|GDP|성장률|PMI|소매판매|inflation|jobs|payroll"),
    ("환율", r"환율|원·달러|원달러|달러|엔화|위안|dollar|yen"),
    ("무역·관세", r"관세|무역|수출|수입|제재|tariffs?\b|\btrade war|export"),
    ("유가·원자재", r"유가|원유|OPEC|금값|구리|원자재|oil|crude|gold"),
    ("지정학", r"전쟁|중동|이란|이스라엘|러시아|우크라이나|북한|대만|미사일|war|iran|israel"),
    ("정책", r"정부|대책|규제|법안|세제|예산|policy|regulat"),
    ("실적", r"실적|영업이익|어닝|earnings|revenue|profit"),
]
# 증시에 악재로 읽히는 낱말 (사용자 2026-11-15 "악영향이 가는 뉴스를 강조해서"). 앱 site/app.js BAD_NEWS와 같게 맞춰요
BAD = (r"급락|폭락|추락|붕괴|쇼크|위기|공포|패닉|경고|빨간불|적신호|손실|우려|불안|리스크|악재|투매|이탈|순매도|매도 폭탄|"
       r"반토막|검은 월요일|블랙 ?먼데이|휘청|출렁|위험 신호|매도세|후폭풍|"
       r"스캔들|사임|퇴진|사퇴|수사|기소|구속|제재|디폴트|파산|부도|침체|전쟁|공습|미사일|셧다운|"
       r"\bcrash|plunge|tumble|sell-?off|recession|default|scandal|resign")
# 악재 낱말이 있어도 풀렸다는 뜻이면 악재가 아니에요 ("우려 완화", "급락 후 반등") (사용자 2026-11-24 "차선책 진행해")
# 앱 core.js GOOD_NEWS·NOT_GOOD_NEWS와 같게 맞춰요
GOOD = (r"완화|해소|진정|반등|회복|벗어나|벗어난|안도|불식|딛고|극복|일단락|철회|타결|휴전|"
        r"\bease[sd]?\b|rebound|recover|rall(y|ies|ied)")
# 그런데 풀리는 일이 실패·지연이면 다시 악재 ("반등 실패", "회복 지연", "휴전 협상 결렬")
NOT_GOOD = (r"(완화|해소|진정|반등|회복|안도|타결|휴전|극복)[^,.…·]{0,6}"
            r"(실패|무산|불발|지연|좌절|결렬|난망|어려|못|멀어|제한적|역부족|불투명|에도)")
BAD_SHARE = 0.5  # 핫 뉴스 묶음에서 악재 기사가 이 비율 이상이면 악재 (대표 제목 하나로만 정하지 않게)
# 🔥 핫 뉴스 '얼마나 큰 뉴스인지' (사용자 2026-12-08 "핫뉴스가 핫뉴스가 아니야… 테슬라만 찾지 말고").
# 예전엔 언론 수만 셌어요 → 언론 3곳짜리 이벤트·표창·ETF 홍보가 올라오고, 큰 사건은 묻혔어요.
# 이제 언론 수 + 시장을 움직이는 신호(지수 크게 움직임·대형주·거시·큰 사건) − 홍보성 기사로 점수를 매겨 큰 것부터.
INDEX = r"코스피|코스닥|나스닥|S&P|다우|뉴욕증시|닛케이|니케이|필라델피아|증시"
MOVE = (r"\d+(\.\d+)?\s*[%％]|\d+%대|급락|폭락|급등|폭등|추락|붕괴|상한가|하한가|사상 최|역대 최|최고치|최저치|신고가|"
        r"서킷|사이드카|쇼크|서프라이즈|\d+선 (붕괴|회복|탈환|돌파|마감)|crash|plunge|soar|surge|record")
BIG_CO = (r"삼성전자|SK하이닉스|하이닉스|삼전닉스|LG에너지|현대차|셀트리온|삼성바이오|네이버|카카오|포스코|한화에어로|HD현대|"
          r"엔비디아|테슬라|애플|마이크로소프트|아마존|구글|알파벳|메타\b|브로드컴|TSMC|AMD|인텔|넷플릭스|오픈AI|OpenAI|팔란티어|"
          r"빅테크|매그니피센트|nvidia|tesla|apple|microsoft|amazon|alphabet|broadcom")
MACRO = (r"기준금리|금리 ?(인상|인하|동결)|FOMC|연준|파월|한은|CPI|PCE|물가|고용|실업률|GDP|성장률|관세|환율|국채|유가|"
         r"경상수지|수출|외국인.{0,6}(순매도|순매수|팔|샀)|Fed|inflation|tariff")
EVENT = (r"합병|인수|M&A|무산|결렬|파산|부도|상장폐지|분할|유상증자|실적|가이던스|어닝|사임|퇴진|사퇴|기소|구속|압수수색|"
         r"제재|전쟁|공습|휴전|셧다운|탄핵|대선|merger|acquisition|bankrupt")
# 시장 전체보다 회사 홍보·행사·사람 소식에 가까운 기사
NOISE = (r"이벤트|표창|수상|시상|출시|기념|캠페인|세미나|포럼|설명회|업무협약|MOU|협약 체결|선임|칼럼|기고|기자수첩|사설|"
         r"로펌|라운지|인터뷰|순자산.{0,12}돌파|신상품|사회공헌|봉사|기부|후원|채용|맞혀라|퀴즈|경품|\d종 (출시|상장)|"
         r"의원[,，]? |방안 제시|토론회|간담회")
# 지수 하루 시황 (코스피 마감·개장, 뉴욕증시 마감): 언론마다 제목이 달라 여러 묶음으로 갈라져서 하나로 합쳐요
WRAP = (r"(코스피|코스닥|나스닥|S&P|다우|뉴욕증시|미국증시|국내증시).{0,30}"
        r"(마감|개장|출발|반등|하락|상승|급락|급등|\d+선|[%％]|강세|약세|혼조)")
SIGNALS = [(None, 3), (BIG_CO, 2), (MOVE, 2), (MACRO, 2), (EVENT, 2)]  # None = 지수가 크게 움직임 (INDEX와 MOVE가 같이)
ROUNDS = 2      # 한 번도 못 받으면 전체를 다시 받는 횟수
ROUND_WAIT = 90  # 다시 받기 전에 쉬는 초 (워크플로 제한 10분 안)
WORKERS = 6     # 동시에 받을 개수 (너무 많으면 구글이 막아요)


def rss_url(query, lang="ko", days=DAYS):
    hl, gl = ("ko", "KR") if lang == "ko" else ("en-US", "US")
    return (f"https://news.google.com/rss/search?q={urllib.parse.quote(query + f' when:{days}d')}"
            f"&hl={hl}&gl={gl}&ceid={gl}:{hl.split('-')[0]}")


def parse(text, n):
    """RSS → [{title, source, at(한국시간), link}], 새 것부터."""
    out = []
    for item in ET.fromstring(text).iter("item"):
        title = (item.findtext("title") or "").strip()
        source = (item.findtext("source") or "").strip()
        if source and title.endswith(" - " + source):
            title = title[: -len(source) - 3]
        try:
            at = email.utils.parsedate_to_datetime(item.findtext("pubDate")).astimezone(KST).isoformat(timespec="minutes")
        except (TypeError, ValueError):
            at = None
        if title:
            out.append(dict(title=title, source=source, at=at, link=(item.findtext("link") or "").strip()))
    out.sort(key=lambda x: x["at"] or "", reverse=True)
    return out[:n]


def fetch(query, lang="ko", n=QUERY_N, timeout=10, retries=2):
    """못 받으면 [] (한 줄 실패로 전체가 멈추지 않게)."""
    req = urllib.request.Request(rss_url(query, lang), headers={"User-Agent": "Mozilla/5.0"})
    for i in range(retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return parse(r.read().decode("utf-8", "replace"), n)
        except Exception as e:  # noqa: BLE001 — 네트워크·XML 오류 모두 그 줄만 건너뛰어요
            if i == retries:
                print(f"뉴스를 못 받았어요 ({query}): {e!r}")
                return []
            time.sleep(2 * (i + 1))


def merge(lists, n=MARKET_N):
    """여러 검색 결과를 합쳐 같은 제목은 하나만, 새 것부터 n개."""
    seen, out = set(), []
    for x in sorted((x for l in lists for x in l), key=lambda x: x["at"] or "", reverse=True):
        key = x["title"].replace(" ", "")
        if key not in seen:
            seen.add(key)
            out.append(x)
    return out[:n]


def topic(title):
    for name, pat in TOPICS:
        if re.search(pat, title, re.I):
            return name
    return None


def bad(title):
    """제목이 악재로 읽히면 True. 악재 낱말이 있어도 '완화·반등'처럼 풀렸다는 뜻이면 False ('반등 실패'는 다시 True)."""
    if not re.search(BAD, title, re.I):
        return False
    return not re.search(GOOD, title, re.I) or bool(re.search(NOT_GOOD, title, re.I))


def fresh(items, now, hours=MAX_HOURS):
    """최근 hours시간 안 기사만."""
    cut = (now - dt.timedelta(hours=hours)).isoformat(timespec="minutes")
    return [x for x in items if x.get("at") and x["at"] >= cut]


def words(title):
    """제목 핵심 낱말 (조사 한 글자 떼고, 흔한 낱말·한 글자 빼고)."""
    out = set()
    for w in re.findall(r"[0-9A-Za-z가-힣]+", title):
        if len(w) > 2 and w[-1] in JOSA:
            w = w[:-1]
        w = w.lower()
        if len(w) >= 2 and w not in STOP and not re.fullmatch(r"\d+(일|월|년|주째)?", w):
            out.add(w)
    return out


def big_score(titles, sources):
    """같은 사건 기사 제목들 + 언론 수 → 얼마나 큰 뉴스인지. 신호는 기사 셋 중 하나 이상에 있어야 쳐요."""
    titles = [t for t in titles if t] or [""]
    has = lambda f: sum(bool(f(t)) for t in titles) * 3 >= len(titles)  # noqa: E731
    s = min(sources, 12) / 2
    for pat, w in SIGNALS:
        if pat is None:
            hit = has(lambda t: re.search(INDEX, t, re.I) and re.search(MOVE, t, re.I))
        else:
            hit = has(lambda t, p=pat: re.search(p, t, re.I))
        s += w if hit else 0
    if has(lambda t: re.search(NOISE, t, re.I)):
        s -= 6
    return round(s, 1)


def _merge_groups(groups, ws, items):
    """갈라진 같은 사건 묶음을 하나로: 지수 시황끼리, 또는 묶음 핵심 낱말이 2개 이상 겹칠 때."""
    def core(g):
        c = {}
        for i in g:
            for w in ws[i]:
                c[w] = c.get(w, 0) + 1
        return set(sorted(c, key=lambda w: (-c[w], w))[:4])
    wrap = lambda g: sum(bool(re.search(WRAP, items[i]["title"], re.I)) for i in g) * 2 >= len(g)  # noqa: E731
    out = []
    for g in groups:
        for o in out:
            if (wrap(g) and wrap(o)) or len(core(g) & core(o)) >= HOT_SHARE:
                o.extend(g)
                break
        else:
            out.append(list(g))
    return out


def hot(items, n=HOT_N):
    """같은 사건을 다룬 기사 묶음 중 언론이 HOT_SOURCES곳 넘는 것 → [{대표 기사, sources(언론 수), key(핵심 낱말)}], 큰 묶음부터."""
    ws = [words(x["title"]) for x in items]
    groups = []  # [기사 번호들]
    for i in range(len(items)):
        for g in groups:
            if len(ws[i] & ws[g[0]]) >= HOT_SHARE:  # 묶음 첫 기사와 비교 (줄줄이 이어 붙어 다른 사건까지 묶이지 않게)
                g.append(i)
                break
        else:
            groups.append([i])
    # 언론 2곳짜리 조각도 합치면 같은 사건일 수 있어서, 거르기 전에 합쳐요
    groups = _merge_groups(groups, ws, items)
    out = []
    for g in groups:
        srcs = {items[i].get("source") or items[i]["title"] for i in g}
        if len(srcs) < HOT_SOURCES:
            continue
        common = {}
        for i in g:
            for w in ws[i]:
                common[w] = common.get(w, 0) + 1
        key = sorted(common, key=lambda w: (-common[w], w))[:4]
        best = max(g, key=lambda i: (len(ws[i] & set(key)), items[i]["at"] or ""))  # 핵심 낱말이 가장 많이 든 최신 기사
        first = min(items[i]["at"] or "9" for i in g)
        if any(re.search(WRAP, items[i]["title"], re.I) for i in g):  # 시황은 가장 새 기사가 대표 (오전 급락 → 오후 반등)
            best = max(g, key=lambda i: items[i]["at"] or "")
        score = big_score([items[i]["title"] for i in g], len(srcs))
        if score < HOT_MIN:
            continue
        bads = sum(bad(items[i]["title"]) for i in g)  # 같은 사건 기사 중 악재로 쓴 기사 수
        out.append(dict(items[best], sources=len(srcs), key=key, since=first, score=score,
                        bad=bads >= len(g) * BAD_SHARE, bads=bads, n=len(g)))
    out.sort(key=lambda x: (x["score"], x["sources"], x["at"] or ""), reverse=True)  # 큰 뉴스부터, 같으면 언론 많은 것
    return out[:n]


def keep_hot(new, prev, now, days=HOT_DAYS, n=HOT_N):
    """이번 핫 뉴스 + 지난번 핫 뉴스(HOT_DAYS일 안). 같은 사건(핵심 낱말 2개 이상 겹침)은 이번 것으로, 처음 본 시각은 이어 가요."""
    cut = (now - dt.timedelta(days=days)).isoformat(timespec="minutes")
    out = list(new)
    for p in prev or []:
        if (p.get("at") or "") < cut:  # 마지막 기사가 HOT_DAYS일 넘게 지났으면 빼요
            continue
        if "score" not in p:  # 예전 기준(언론 수만)으로 뽑힌 것도 같은 점수로 다시 봐요
            p = dict(p, score=big_score([p.get("title")], p.get("sources") or 0))
            if p["score"] < HOT_MIN:
                continue
        same = next((x for x in out if len(set(x.get("key") or []) & set(p.get("key") or [])) >= HOT_SHARE), None)
        if same:
            same["since"] = min(same["since"], p["since"])
            same["sources"] = max(same["sources"], p.get("sources") or 0)
            same["score"] = max(same.get("score") or 0, p["score"])
        else:
            out.append(p)
    # 큰 뉴스부터. 지난 것은 하루 지날 때마다 1점씩 낮춰 새 큰 뉴스가 위로 와요
    age = lambda x: max(0.0, (now - dt.datetime.fromisoformat(x["at"])).total_seconds() / 86400) if x.get("at") else 0  # noqa: E731
    out.sort(key=lambda x: ((x.get("score") or 0) - age(x), x.get("at") or ""), reverse=True)
    return out[: n * 2]


def build(fetch=fetch, now=None, prev=None):
    now = now or dt.datetime.now(KST)
    with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
        jobs = {m: [pool.submit(fetch, q, lang, QUERY_N) for q, lang in qs] for m, qs in MARKET_QUERIES.items()}
    got = {m: [fresh(f.result(), now) for f in fs] for m, fs in jobs.items()}
    # 핫 뉴스 묶음은 hot()이 기사 전체로 정한 악재(bads 있음)를 그대로, 나머지는 제목 하나로
    tag = lambda x: dict(x, topic=topic(x["title"]), bad=x["bad"] if "bads" in x else bad(x["title"]))  # noqa: E731
    out = {m: [tag(x) for x in merge(ls)] for m, ls in got.items()}
    # 핫 뉴스는 같은 기사가 여러 검색어에 걸려도 한 번만 세요 (merge로 같은 제목 하나로)
    new_hot = {m: hot(merge(ls, n=10**6)) for m, ls in got.items()}
    prev = prev or {}
    out["hot"] = {m: [tag(x) for x in keep_hot([dict(h) for h in new_hot[m]], (prev.get("hot") or {}).get(m), now)]
                  for m in got}
    # 주간 리포트가 읽는 한 주 핫 뉴스 기록: 앱 핫 칸(8개)보다 길게 모아요
    out["week"] = {m: [tag(x) for x in keep_hot([dict(h) for h in new_hot[m]],
                       (prev.get("week") or prev.get("hot") or {}).get(m), now, days=WEEK_DAYS, n=WEEK_N)]
                   for m in got}
    return dict(updated=now.isoformat(timespec="minutes"), **out)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=pathlib.Path, default=pathlib.Path("news.json"))
    parser.add_argument("--prev", type=pathlib.Path, help="지난번 news.json (핫 뉴스를 이어 가요). 없거나 깨져도 괜찮아요")
    args = parser.parse_args()
    prev = None
    if args.prev:
        try:
            prev = json.loads(args.prev.read_text())
        except (OSError, ValueError):
            print("지난 뉴스 파일이 없어서 핫 뉴스를 새로 시작해요")
    for round_ in range(ROUNDS):
        data = build(prev=prev)
        got = {m: len(data[m]) for m in MARKET_QUERIES}
        if any(got.values()) or round_ == ROUNDS - 1:
            break
        # 구글 뉴스가 잠깐 503(서버 바쁨)을 주면 검색이 한꺼번에 다 막혀요 → 조금 쉬고 한 번 더 (2026-11-22)
        print(f"뉴스를 하나도 못 받아서 {ROUND_WAIT}초 쉬고 다시 받아요")
        time.sleep(ROUND_WAIT)
    print(f"사건 뉴스 국장 {got['kr']}개, 미장 {got['us']}개, 핫 뉴스 국장 {len(data['hot']['kr'])}개·미장 {len(data['hot']['us'])}개 ({data['updated']})")
    for m in MARKET_QUERIES:
        for x in data["hot"][m]:
            print(f"  🔥 {m} 언론 {x['sources']}곳 {x['title']} ({' '.join(x['key'])})")
    if not any(got.values()):
        raise SystemExit("뉴스를 하나도 못 받았어요")  # 빈 파일로 덮지 않게
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
