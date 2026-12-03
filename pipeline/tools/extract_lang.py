"""국어·영어 문항의 글자를 뽑아 pipeline/data/texts_lang.json.gz 에 저장한다 (공개 저장소엔 올리지 않고 비공개 gichul-file/texts/ 에 둔다) (다른 채팅에서 지문 찾기용).
{"passages": {지문키: 지문 텍스트}, "items": {item_id: {"p": 지문키 또는 "", "q": 문제 텍스트, "e": 해설 텍스트}}}"""
import os, json, gzip, pymupdf
from concurrent.futures import ProcessPoolExecutor

pymupdf.TOOLS.mupdf_display_errors(False)
RAW, FIXED = "/home/claude/raw", "/home/claude/fixed"
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def txt(part):
    if not part:
        return ""
    d = pymupdf.open(os.path.join(FIXED if part["src"] == "fixed" else RAW, part["file"]))
    return "\n".join(d[s["page"]].get_text(clip=pymupdf.Rect(s["rect"])).strip() for s in part["segs"])


def work(chunk):
    P, I = {}, {}
    for it in chunk:
        p = it.get("passage") or {}
        k = p.get("key", "")
        if k and k not in P:
            P[k] = txt(p)
        I[it["id"]] = {"p": k, "q": txt(it["q"]), "e": txt(it.get("e"))}
    return P, I


if __name__ == "__main__":
    items = json.load(open(os.path.join(REPO, "data/items.json"), encoding="utf-8"))
    items = [it for it in items if it["subj15"] in ("국어", "영어")]
    by_file = {}
    for it in items:
        by_file.setdefault(it["q"]["file"], []).append(it)
    P, I = {}, {}
    with ProcessPoolExecutor(4) as ex:
        for p, i in ex.map(work, by_file.values()):
            P.update(p); I.update(i)
    out = os.path.join(REPO, "pipeline/data/texts_lang.json.gz")
    with gzip.open(out, "wt", encoding="utf-8") as f:
        json.dump({"passages": P, "items": I}, f, ensure_ascii=False)
    print(len(I), "items,", len(P), "passages,", sum(1 for v in I.values() if len(v["q"]) < 20), "short")
