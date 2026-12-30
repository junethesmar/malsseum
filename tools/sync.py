"""Claude 저장소에서 내려받은 묵상(JSON Lines)을 data/devotions.json에 합친다.
사용: python3 -I tools/sync.py <내려받은파일>   기존 글은 지우지 않고, 같은 id만 갱신한다."""
import json, re, sys, pathlib
out = pathlib.Path(__file__).resolve().parent.parent / "data" / "devotions.json"
items = {x["id"]: x for x in json.loads(out.read_text("utf-8"))} if out.exists() else {}
before = json.dumps(items, sort_keys=True)
for line in open(sys.argv[1], encoding="utf-8"):
    if not line.strip(): continue
    r = json.loads(line); d = r.get("data") or {}
    ok = (re.fullmatch(r"\d{4}-\d\d-\d\d", str(d.get("date"))) and d.get("slot") in ("am", "pm")
          and d.get("title") and (d.get("passage") or {}).get("verses") and d.get("meditations") and d.get("prayer"))
    if not ok:
        print("건너뜀(내용 부족):", r.get("id")); continue
    items[r["id"]] = {"id": r["id"], "data": d}
if json.dumps(items, sort_keys=True) == before:
    print("변경 없음"); sys.exit()
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(sorted(items.values(), key=lambda x: x["id"]), ensure_ascii=False, indent=1) + "\n", "utf-8")
print("저장:", len(items), "편, 최신", max(items))
