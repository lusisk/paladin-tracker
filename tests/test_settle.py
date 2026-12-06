"""Settled slots: AoE chest settled on Truesilver Breastplate; reload keeps it and keeps import data."""
import json, time, sys, os
from playwright.sync_api import sync_playwright
URL = "file://" + os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tracker.html")
errs = []
def check(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: errs.append(m)
exp = {"pte":2,"kind":"full","exportedAt":1765000000,"character":{"name":"Kris","level":59,"faction":"Alliance","gold":323},
  "equipped":[], "sets":{"aoe":{"source":"saved","savedAt":1765000000,"items":[{"slot":"chest","id":7939,"name":"Truesilver Breastplate","link":"item:7939","lines":["Truesilver Breastplate","Chest\tPlate","+8 Stamina"]}]},
   "ret":{"source":"saved","savedAt":1765000000,"items":[{"slot":"relic","id":1,"name":"Old Libram","link":"item:1","lines":["Old Libram"]}]}},
  "bags":[[18249,1]],"bank":{"scannedAt":1765000000,"items":[]},"quests":{}}
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width":1500,"height":1000})
    pg.route("**/tooltips.js", lambda r: r.abort()); pg.route("**nether.wowhead.com/**", lambda r: r.abort()); pg.route("**fonts.g*/**", lambda r: r.abort())
    er = []; pg.on("pageerror", lambda e: er.append(str(e)))
    pg.goto(URL + "#/settings"); time.sleep(0.3)
    pg.fill("#gameImport", json.dumps(exp)); pg.click("[data-act=gameimport]"); time.sleep(0.3)
    farm = lambda: (pg.goto(URL + "#/farming"), time.sleep(0.3), pg.evaluate("document.getElementById('app').textContent"))[2]
    check("Krol'dok Warplate Chest" in farm(), "Krol'dok chest wanted before settling")
    pg.goto(URL + "#/gear/aoe"); time.sleep(0.3)
    before = pg.locator(".spread .small span").first.inner_text()
    pg.click("[data-act=settle][data-pos=chest]"); time.sleep(0.3)
    after = pg.locator(".spread .small span").first.inner_text()
    check(before != after, f"AoE progress went up: {before} -> {after}")
    check("Settled on Truesilver Breastplate" in pg.locator("#app").inner_text(), "slot shows what it's settled on")
    check("Krol'dok Warplate Chest" not in farm(), "Krol'dok chest gone from farming plan")
    pg.goto(URL + "#/items"); time.sleep(0.3); pg.fill("[data-filter=q]", "Krol'dok Warplate Chest"); time.sleep(0.5)
    check(pg.locator(".chip:has-text('Slot settled')").count() >= 1, "Items view shows 'Slot settled' chip")
    # settling Ret relic keeps Libram of Hope wanted for Prot
    pg.goto(URL + "#/gear/ret"); time.sleep(0.3); pg.click("[data-act=settle][data-pos=relic]"); time.sleep(0.3)
    check(pg.evaluate("wantedBy(ITEM['libram-of-hope'])").__eq__(["prot"]), "Libram of Hope still wanted by Prot only")
    # reload keeps settled + import data (bug fix)
    pg.reload(); time.sleep(0.5)
    P = pg.evaluate("P")
    check(P["settled"]["aoe"].get("chest",{}).get("name") == "Truesilver Breastplate", "settled survives reload")
    check(P["game"].get("lastImport") and P["game"].get("inv"), "import summary and inventory survive reload")
    pg.goto(URL + "#/gear/aoe"); time.sleep(0.3); pg.click("[data-act=unsettle][data-pos=chest]"); time.sleep(0.3)
    check("Krol'dok Warplate Chest" in farm(), "Reopen brings it back")
    check(not er, f"no page errors {er}")
    pg.goto(URL + "#/gear/aoe"); time.sleep(0.3); pg.click("[data-act=settle][data-pos=chest]"); time.sleep(0.3)
    pg.locator(".slot:has-text('Settled')").first.screenshot(path="/home/claude/tests/settled.png")
    b.close()
print("ALL PASS" if not errs else f"{len(errs)} FAILED"); sys.exit(1 if errs else 0)
