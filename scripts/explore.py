import json, re, urllib.request, urllib.parse
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
BASE = "https://kaspi.kz"
out = []
def log(s):
    out.append(s); open("explore-result.txt", "w").write("\n".join(out))
def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json, text/*", "Accept-Language": "ru-RU,ru;q=0.9", "Referer": BASE + "/shop/c/faucets/"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", "replace")
tail = "&ui=d&i=-1&c=750000000"
def flt(q, text="", sort="price-asc", page=0):
    return json.loads(get(BASE + "/yml/product-view/pl/filters?q=%s&text=%s&sort=%s&qs=&page=%d" % (urllib.parse.quote(q), urllib.parse.quote(text), sort, page) + tail))["data"]
d = flt(":category:Faucets")
log("Faucets total=%s" % d["total"])
for f in d["filters"]:
    rows = f.get("rows") or []
    log("FILTER %s | %s | rows=%d" % (f["id"], f["title"], len(rows)))
    if f["id"] not in ("allMerchants",) and len(rows) <= 60:
        log("   %s" % [(r["id"].split(":", 2)[-1], r["count"]) for r in rows])
log("tree: %s" % json.dumps(d.get("treeCategory"), ensure_ascii=False)[:1500])
# text inside category
for t in ("скрытого монтажа", "смеситель скрытого монтажа", "скрытый монтаж"):
    dd = flt(":category:Faucets", t)
    log("text=%r in Faucets: total=%s first=%s" % (t, dd["total"], [(c["title"][:55], c["unitPrice"]) for c in dd["cards"]][:8]))
