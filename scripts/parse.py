"""Ручной парсинг Kaspi Магазина: «смеситель скрытого монтажа», от самой низкой цены. -> data.json"""
import json, re, time, html as htmllib, urllib.request, urllib.parse, datetime, sys

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
BASE = "https://kaspi.kz"
QUERY = "смеситель скрытого монтажа"
lines = []
def log(s):
    print(s, flush=True); lines.append(s)
    open("parse-log.txt", "w").write("\n".join(lines))

def get(url, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json, text/*",
                "Accept-Language": "ru-RU,ru;q=0.9", "Referer": BASE + "/shop/search/?text=" + urllib.parse.quote(QUERY)})
            with urllib.request.urlopen(req, timeout=40) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:
            last = e; time.sleep(2 * (i + 1))
    raise last

def page(p, q="", sort="price-asc"):
    u = BASE + "/yml/product-view/pl/results?page=%d&q=%s&text=%s&sort=%s&qs=&ui=d&i=-1&c=750000000" % (
        p, urllib.parse.quote(q), urllib.parse.quote(QUERY), sort)
    return json.loads(get(u))["data"]

def filters(q="", sort="price-asc"):
    u = BASE + "/yml/product-view/pl/filters?q=%s&text=%s&sort=%s&qs=&page=0&ui=d&i=-1&c=750000000" % (
        urllib.parse.quote(q), urllib.parse.quote(QUERY), sort)
    return json.loads(get(u))["data"]

f0 = filters()
log("total (поиск): %s; категории: %s" % (f0.get("total"), json.dumps(f0.get("treeCategory"), ensure_ascii=False)[:900]))
log("фильтры: %s" % [(f["id"], f["title"]) for f in f0.get("filters", [])])
log("первая страница: %s" % [(c["title"][:60], c["unitPrice"]) for c in f0["cards"]])

total = f0.get("total") or 0
pages = min((total + 11) // 12, 300)
log("страниц к обходу: %d" % pages)
raw, seen = [], set()
for p in range(pages):
    try:
        d = page(p)
    except Exception as e:
        log("стоп на странице %d: %s" % (p, e)); break
    if not d: break
    new = 0
    for c in d:
        if c["id"] in seen: continue
        seen.add(c["id"]); raw.append(c); new += 1
    if new == 0: break
    if p % 20 == 0: log("стр. %d, собрано %d, последняя цена %s" % (p, len(raw), d[-1]["unitPrice"]))
    time.sleep(0.4)
log("собрано карточек всего: %d" % len(raw))

def clean(t): return htmllib.unescape(t)
items = []
for c in raw:
    items.append({
        "id": c["id"], "title": clean(c["title"]), "brand": c.get("brand"), "price": c["unitPrice"],
        "rating": c.get("rating"), "url": BASE + "/shop" + c["shopLink"].split("?")[0],
        "image": (c.get("previewImages") or [{}])[0].get("medium"), "created": c.get("createdTime"),
        "category": c.get("categoryRu") or c.get("category"),
    })
json.dump({"generated": datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"), "query": QUERY,
           "count": len(items), "items": items}, open("data.json", "w"), ensure_ascii=False)
log("готово: data.json")
