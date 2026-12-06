"""Questline position: quest flags + quest log + key items decide where you are."""
import json, time, sys, os
from playwright.sync_api import sync_playwright
URL = "file://" + os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tracker.html")
errs=[]
def check(c,m):
    print(("PASS " if c else "FAIL ")+m)
    if not c: errs.append(m)
exp={"pte":2,"kind":"full","exportedAt":1765000000,"character":{"name":"Kris","level":59,"faction":"Alliance","gold":323},
  "equipped":[],"sets":{},"bags":[[12344,1],[17191,1]],"bank":{"scannedAt":1765000000,"items":[]},
  "quests":{"8925":True,"8933":False,"4182":True,"4183":True,"4184":True,"4224":False,"7044":True,"7046":True,"5505":False},
  "questLog":[{"id":8933,"title":"Just Compensation","complete":False},{"id":4185,"title":"The True Masters","complete":False}],
  "reps":{"529":{"name":"Argent Dawn","standing":"Friendly","value":1200,"max":6000}}}
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1500,"height":1100})
    pg.route("**/tooltips.js", lambda r: r.abort()); pg.route("**nether.wowhead.com/**", lambda r: r.abort()); pg.route("**fonts.g*/**", lambda r: r.abort())
    er=[]; pg.on("pageerror", lambda e: er.append(str(e)))
    pg.goto(URL+"#/settings"); time.sleep(0.3)
    pg.fill("#gameImport", json.dumps(exp)); pg.click("[data-act=gameimport]"); time.sleep(0.4)
    summ=pg.locator("#ingame .note").inner_text(); print(summ)
    check("Where you are:" in summ and "Tier 0.5: Just Compensation (in your quest log)" in summ, "import summary says where you are")
    check("Argent Dawn: Friendly" in summ, "rep in summary")
    pos=pg.evaluate("chainPosition('tier05')"); print({k:pos[k] for k in ('index','state','doneCount')})
    check(pos["index"]==7 and pos["state"]=="log" and pos["doneCount"]==7, "T0.5: step 8 in your log implies steps 1-7 are done")
    o=pg.evaluate("chainPosition('ony_alliance')")
    check(o["index"]==1 and o["state"]=="log", "Onyxia: on The True Masters (part 4185 in log)")
    check(pg.evaluate("chainPosition('ubrs_seal').done"), "Seal chain done because the Seal is in your bags")
    k=pg.evaluate("[stepState('keys',DB.questlines.keys.steps[3]), stepState('keys',DB.questlines.keys.steps[4]), chainPosition('keys').step.id]")
    check(k[0]=="done" and k[1]=="done" and k[2]=="k1", "Keys: Scepter steps done, list not linear (Crescent Key next)")
    pg.goto(URL+"#/questlines/tier05"); time.sleep(0.4)
    here=pg.locator(".here").inner_text(); print(here)
    check("You're on, step 8 of 29" in here and "Just Compensation" in here and "In your quest log" in here, "T0.5 'you are here' panel")
    check(pg.locator("#h-rep").count()==1 and "Friendly, 1200 of 6000" in pg.locator("section:has(#h-rep)").inner_text(), "Argent Dawn panel")
    pg.screenshot(path="/home/claude/tests/questpos.png")
    pg.goto(URL+"#/questlines/ony_alliance"); time.sleep(0.3)
    check("Pick up from here" not in pg.locator(".here").inner_text() and "The True Masters" in pg.locator(".here").inner_text(), "Onyxia panel")
    check(pg.locator("nav[aria-label=Attunements] a").count()==3, "3 attunement tabs (Seal, Onyxia, Keys) for Alliance")
    pg.goto(URL+"#/"); time.sleep(0.3)
    dash=pg.locator("#app").inner_text()
    check("Onyxia attunement, step 2 of 11" in dash, "Overview shows the next attunement step")
    pg.goto(URL+"#/farming"); time.sleep(0.3)
    brd=pg.evaluate("document.querySelector('details.run[data-key=run-brd]').textContent")
    check("Onyxia attunement step" in brd or "Marshal Windsor" in brd, "BRD run mentions Onyxia attunement")
    check(not er, f"no page errors {er}")
    b.close()
print("ALL PASS" if not errs else f"{len(errs)} FAILED"); sys.exit(1 if errs else 0)
