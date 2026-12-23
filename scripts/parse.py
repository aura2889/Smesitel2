"""Ручной парсинг Kaspi Магазина: смесители скрытого монтажа (Способ монтажа = встраиваемый),
от самой низкой цены. -> data.json"""
import json, re, time, html as htmllib, urllib.request, urllib.parse, datetime

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
BASE = "https://kaspi.kz"
lines = []
def log(s):
    print(s, flush=True); lines.append(s)
    open("parse-log.txt", "w").write("\n".join(lines))

def get(url, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json, text/*",
                "Accept-Language": "ru-RU,ru;q=0.9", "Referer": BASE + "/shop/c/faucets/"})
            with urllib.request.urlopen(req, timeout=40) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:
            last = e; time.sleep(2 * (i + 1))
    raise last

TAIL = "&ui=d&i=-1&c=750000000"
def res(q, page, sort="price-asc"):
    return json.loads(get(BASE + "/yml/product-view/pl/results?page=%d&q=%s&text=&sort=%s&qs=" % (page, urllib.parse.quote(q), sort) + TAIL))["data"]
def flt(q, sort="price-asc"):
    return json.loads(get(BASE + "/yml/product-view/pl/filters?q=%s&text=&sort=%s&qs=&page=0" % (urllib.parse.quote(q), sort) + TAIL))["data"]

def crawl(q, label):
    d0 = flt(q)
    total = d0["total"]; pages = min((total + 11) // 12, 300)
    out, seen = [], set()
    for p in range(pages):
        try:
            cards = d0["cards"] if p == 0 else res(q, p)
        except Exception as e:
            log("  [%s] стоп на стр. %d: %s" % (label, p, e)); break
        new = 0
        for c in cards:
            if c["id"] in seen: continue
            seen.add(c["id"]); out.append(c); new += 1
        if new == 0: break
        time.sleep(0.35)
    log("%s: total=%s, собрано=%d" % (label, total, len(out)))
    return out

CAT = ":category:Faucets"
INST = CAT + ":Faucets*Installation style:встраиваемый"
FEAT = CAT + ":Faucets*Features:встраиваемый"
cards = {}
for q, label in ((INST, "способ монтажа=встраиваемый"), (FEAT, "особенность=встраиваемый")):
    for c in crawl(q, label):
        cards.setdefault(c["id"], c)
log("уникальных карточек: %d" % len(cards))

purposes = {}
d0 = flt(INST)
for f in d0["filters"]:
    if f["id"] == "Faucets*Purpose":
        for r in f["rows"]:
            if r["count"] > 0: purposes[r["id"].split(":", 2)[-1]] = r["id"]
log("назначения: %s" % list(purposes))
purpose_of = {}
for name, rid in purposes.items():
    for c in crawl(INST + rid.replace(":Faucets*", ":Faucets*", 1) if rid.startswith(":") else INST + ":" + rid, "назначение=" + name):
        purpose_of.setdefault(c["id"], name)

PART_RE = re.compile(r"скрыт(ая|ой|ую) част|встраиваем(ая|ой|ую) част|монтажн(ая|ой) част|механизм|внутренн(яя|ей|юю) част|базов(ая|ый) (блок|част)", re.I)
items = []
for c in cards.values():
    t = htmllib.unescape(c["title"])
    items.append({
        "id": c["id"], "title": t, "brand": c.get("brand"), "price": c["unitPrice"], "rating": c.get("rating"),
        "url": BASE + "/shop" + c["shopLink"].split("?")[0],
        "image": (c.get("previewImages") or [{}])[0].get("medium"), "created": c.get("createdTime"),
        "purpose": purpose_of.get(c["id"], ""), "part": bool(PART_RE.search(t)),
    })
items.sort(key=lambda x: x["price"])
json.dump({"generated": datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"), "query": "смеситель скрытого монтажа",
           "count": len(items), "items": items}, open("data.json", "w"), ensure_ascii=False)
log("готово: data.json, %d шт., от %s ₸" % (len(items), items[0]["price"] if items else "-"))
