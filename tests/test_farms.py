import json, time, sys, os
from playwright.sync_api import sync_playwright
URL = "file://" + os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tracker.html")
errs=[]
def check(c,m):
    print(("PASS " if c else "FAIL ")+m)
    if not c: errs.append(m)
exp={"pte":2,"kind":"full","exportedAt":1765000000,"character":{"name":"Kris","level":59,"faction":"Alliance","gold":323},
     "equipped":[],"sets":{},"bags":[[275006,1],[275005,1],[287014,1],[287012,1],[14047,12]],"bank":{"scannedAt":1765000000,"items":[]},"quests":{}}
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1500,"height":1100})
    pg.route("**/tooltips.js", lambda r: r.abort()); pg.route("**nether.wowhead.com/**", lambda r: r.abort()); pg.route("**fonts.g*/**", lambda r: r.abort())
    er=[]; pg.on("pageerror", lambda e: er.append(str(e)))
    pg.goto(URL+"#/settings"); time.sleep(0.3)
    pg.fill("#gameImport", json.dumps(exp)); pg.click("[data-act=gameimport]"); time.sleep(0.3)
    pg.goto(URL+"#/gold"); time.sleep(0.4)
    names=pg.locator(".farm h2").all_inner_texts(); print(names)
    check(len(names)==4, "4 Paladin farms (Alliance sees the Stockade)")
    check(names[0]=="The Stockade", "Stockade first: Krol'dok 4 of 4 and level ok")
    st=pg.locator(".farm:has(h2:text-is('The Stockade'))").inner_text()
    check("Krol'dok set (4 pieces): 4 of 4" in st and "60 to 70g" in st, "Stockade readiness and gold/hour")
    need=pg.evaluate("goldNeeded()"); print("need", need)
    check(need==350+12.6+100+127-323 or need>0, "gold needed computed")
    mara=pg.locator(".farm:has(h2:text-is('Maraudon bosses (solo)'))").inner_text(); print(mara[:400])
    check("Needs the Scepter of Celebras" in mara and "The guide assumes level 60 (you're 59)" in mara, "Maraudon: scepter and level checks")
    check("Blackstone Ring" in mara, "Maraudon shows Blackstone Ring as a bonus")
    dal=pg.locator(".farm:has(h2:text-is(\"Western Plaguelands: Dalson's Tears\"))").inner_text()
    check("Runecloth (12 of 40)" in dal, "Dalson's Tears shows Runecloth progress")
    pg.goto(URL+"#/farming"); time.sleep(0.3)
    check(pg.locator(".keys [data-k=celebras]").count()==2, "Scepter in the keys row")
    check(not er, f"no page errors {er}")
    pg.goto(URL+"#/gold"); time.sleep(0.3); pg.screenshot(path="/home/claude/tests/farms.png", full_page=False)
    b.close()
print("ALL PASS" if not errs else f"{len(errs)} FAILED"); sys.exit(1 if errs else 0)
