# 문항 글자 파일 (다른 채팅에서 지문·문제 찾기용)

- `texts_lang.json.gz` — 국어·영어. `{"passages": {지문키: 지문}, "items": {문항id: {"p": 지문키, "q": 문제, "e": 해설}}}`
- `texts.json.gz` — 그 밖의 과목. `{문항id: {"q": 문제, "e": 해설}}`
- 문항 id 형식: `시행연도-월-학년-종류|과목|선택|번호` (예: `2022-11-고2-학평|영어|-|36`). 종류는 학평/모평/수능/예시, 연도는 시행연도.
  학년도 ↔ 시행연도: 모평·수능은 학년도 = 시행연도+1, 학평은 같음.

```python
import json, gzip
d = json.load(gzip.open("pipeline/data/texts_lang.json.gz"))
it = d["items"]["2022-11-고2-학평|영어|-|36"]
print(d["passages"].get(it["p"], "") or it["q"])
```
만들기: `python3 pipeline/tools/extract_lang.py` (원본 PDF가 /home/claude/raw 에 있어야 함)
