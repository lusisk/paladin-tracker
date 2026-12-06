import json, time, sys
from playwright.sync_api import sync_playwright
URL="file://"+__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__))),"tracker.html")
errs=[]
def check(c,m):
    print(("PASS " if c else "FAIL ")+m); 
    if not c: errs.append(m)
exp={"pte":2,"kind":"full","exportedAt":1765000000,"character":{"name":"Kris","level":59,"faction":"Alliance","gold":323},
     "equipped":[],"sets":{},"bags":[[18249,1]],"bank":{"scannedAt":1765000000,"items":[]},"quests":{}}
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1500,"height":1000})
    pg.route("**/tooltips.js", lambda r: r.abort()); pg.route("**nether.wowhead.com/**", lambda r: r.abort()); pg.route("**fonts.g*/**", lambda r: r.abort())
    er=[]; pg.on("pageerror", lambda e: er.append(str(e)))
    pg.goto(URL+"#/settings"); time.sleep(0.3)
    pg.fill("#gameImport", json.dumps(exp)); pg.click("[data-act=gameimport]"); time.sleep(0.3)
    pg.goto(URL+"#/farming"); time.sleep(0.4)
    names=pg.locator(".runs details.run .rname").all_inner_texts()
    print("ranked:", names)
    later=pg.locator("h2.sec:has-text('Not yet') + .runs .rname").all_inner_texts()
    print("later:", later)
    check(len(names)>8, "runs listed")
    check(not pg.evaluate("Object.keys((P.quests.ubrs_seal||{steps:{}}).steps).length"), "import with no quests done ticks no chain steps (slice bug)")
    check("The Shaper's Terrace" in later, "Shaper's Terrace locked at level 59 (Group Finder 60)")
    check(pg.locator(".keys [data-k=crescent][data-v='1']").get_attribute("aria-pressed")=="true", "Crescent Key detected from bags")
    check(pg.locator(".keys [data-k=skeleton][aria-pressed=true]").count()==0, "Skeleton Key unknown")
    pg.click(".keys [data-k=skeleton][data-v='0']"); time.sleep(0.3)
    later=pg.locator("h2.sec:has-text('Not yet') + .runs .rname").all_inner_texts()
    check("Scholomance" in later, "answering No moves Scholomance to Not yet")
    dme=pg.locator("details.run[data-key=run-dm-east]").inner_text()
    check("Crescent Key" not in dme, "no 'get Crescent Key' task when you have it")
    lb=pg.evaluate("document.querySelector('details.run[data-key=run-lbrs]').textContent")
    check("Seal of Ascension" in lb, "LBRS offers the Seal of Ascension steps")
    sl=pg.locator("details.run[data-key=run-strat-live]").inner_text()
    check("Stratholme Holy Water" in sl and "Lightforge" in sl, "Strat Live has Holy Water and Lightforge pieces")
    check(pg.locator(".runs details.run[open]").count()==3, "top 3 open")
    check("Outside dungeons" in pg.locator("#app").inner_text(), "outside-dungeon section")
    pg.goto(URL+"#/"); time.sleep(0.3)
    check(names[0] in pg.locator("#h-run + div").inner_text() if pg.locator("#h-run + div").count() else names[0] in pg.locator("#app").inner_text(), "overview Run next = top run")
    check(not er, f"no page errors {er}")
    pg.goto(URL+"#/farming"); time.sleep(0.4); pg.screenshot(path="/home/claude/tests/runs.png", full_page=False)
    b.close()
print("ALL PASS" if not errs else f"{len(errs)} FAILED"); sys.exit(1 if errs else 0)
