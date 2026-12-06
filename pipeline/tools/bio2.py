"""생명과학Ⅱ 문항의 22개정 과목·단원·소단원을 소단원 키워드로 다시 정한다.
생명과학Ⅱ 내용은 세포와 물질대사, 생물의 유전, 생명과학(진화·분류) 세 과목에 흩어져 있어
대단원 키워드만으로는 엉뚱한 곳(예: 단일 클론 항체 → 세포호흡)에 들어가는 일이 많았다.
문제 글(q)과 해설의 [출제 의도](3배 가중)에서 소단원 키워드가 나온 수로 점수를 매겨 가장 높은 곳에 넣는다."""
import re
from subtaxonomy import S

EVO = r"원시 화학적진화 코아세르베이트 마이크로스피어 리포솜 밀러 공생설 세포내공생 원핵생물 진핵생물 3역 세균역 고세균역 진핵생물역 " \
      r"계통수 분류군 학명 이명법 종분화 격리 하디 바인베르크 유전자풀 대립유전자빈도 유전자빈도 자연선택 유전적부동 병목 창시자 " \
      r"진화 상동기관 상사기관 화석 " \
      r"이끼 우산이끼 솔이끼 양치 고사리 쇠뜨기 겉씨 속씨 소철 은행나무 관다발 종자 " \
      r"척삭 척추동물 선구동물 후구동물 탈피동물 촉수담륜 좌우대칭 방사대칭 중배엽 원구 체절 외골격 " \
      r"편형동물 연체동물 환형동물 절지동물 극피동물 자포동물 해면동물 선형동물"
HIST = r"멘델 모건 왓슨 크릭 훅 슐라이덴 슈반 파스퇴르 플레밍 그리피스 에이버리 레이우엔훅 과학자"

# 소단원 키워드를 생명과학Ⅱ에 맞게 보탠다/뺀다 (한 글자 '핵'은 핵상·핵산 등에 다 걸려서 뺀다)
EXTRA = {"세포호흡": "옥살아세트산 아세틸CoA 탈수소 탈탄산 기질수준인산화 내막 막사이공간 ATP합성효소 미토콘드리아기질 크리스타 O2소비 CO2방출",
         "광합성": "광합성속도 빛의세기 보상점 포화점 산소발생 물의광분해 엽록체"}
DROP = {"핵", "미토콘드리아", "엽록체"}   # 세포 구조 쪽에서만 뺀다(호흡·광합성 문제에 늘 나오므로)
CANDS = []
for u in ("세포", "물질대사와 에너지", "세포호흡과 광합성"):
    for n, kw in S[("세포와 물질대사", u)]:
        kw = [k for k in kw if not (u == "세포" and k in DROP)] + EXTRA.get(n, "").split()
        if n == "효소":   # 제한 효소(생명공학)·ATP 합성 효소(세포호흡)는 효소 단원으로 세지 않는다
            kw = [r"(?<!제한)(?<!합성)효소" if k == "효소" else k for k in kw]
        if n == "물질대사와 에너지":   # ATP·ADP는 세포호흡 문제에 늘 나와서 뺀다
            kw = [k for k in kw if k not in ("ATP", "ADP")]
        CANDS.append((("세포와 물질대사", u), n, kw))
CANDS += [(("생물의 유전", u), n, kw) for u in ("유전자와 유전물질", "유전자의 발현", "생명공학기술")
          for n, kw in S[("생물의 유전", u)]]
CANDS += [(("생명과학", "생명의 연속성과 다양성"), "생물의 진화와 다양성", EVO.split())]


def _norm(s):
    s = "".join(" " if 0xE000 <= ord(c) <= 0xF8FF else c for c in (s or ""))
    return re.sub(r"\s+", "", s)


def _intent(e):
    m = re.search(r"출제의도\]?:?(.{0,80})", e or "")
    return m.group(1) if m else ""


def _hits(kw, t):
    try:
        return len(re.findall(kw, t))
    except re.error:
        return t.count(kw)


def classify(q, e):
    q, ie = _norm(q), _intent(_norm(e))
    # 집단 유전(하디·바인베르크, 유전자풀)은 대립유전자·우성 같은 낱말이 많아도 진화 단원이다
    if re.search(r"하디|유전자풀", q):
        return "생명과학", "생명의 연속성과 다양성", "생물의 진화와 다양성"
    best = None
    for (subj, unit), name, kws in CANDS:
        v = sum(min(_hits(k, q), 4) + 3 * min(_hits(k, ie), 2) for k in kws)
        if best is None or v > best[0]:
            best = (v, subj, unit, name)
    if best[0] == 0:
        return None
    # 생명과학 역사 문항(1번에 자주 나옴)은 진화 쪽이 아니면 건드리지 않는다
    if sum(_hits(k, q) for k in HIST.split()) >= 2 and best[3] != "유전물질":
        return None
    return best[1:]


def reclassify(items, texts, manual=()):
    n = 0
    for it in items:
        if it.get("subj15") != "생명과학2" or it["id"] in manual:
            continue
        t = texts.get(it["id"]) or {}
        r = classify(t.get("q"), t.get("e"))
        if not r:
            continue
        subj, unit, sub = r
        if (it["subject"], it.get("unit"), it.get("sub")) != (subj, unit, sub):
            n += 1
        it["subject"], it["unit"], it["sub"] = subj, unit, sub
    return n
