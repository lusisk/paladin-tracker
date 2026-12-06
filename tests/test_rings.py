import json, time, sys, os
from playwright.sync_api import sync_playwright
URL = "file://" + os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tracker.html")
errs=[]
def check(c,m):
    print(("PASS " if c else "FAIL ")+m)
    if not c: errs.append(m)
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page()
    pg.route("**nether.wowhead.com/**", lambda r: r.abort()); pg.route("**/tooltips.js", lambda r: r.abort())
    pg.goto(URL+"#/gear/aoe"); time.sleep(0.3)
    zid=pg.evaluate("DB.items.find(i=>i.name==\"Zarmok's Plated Signet\").id")
    pg.evaluate(f"P.equipped.aoe={{ring1:{{itemId:'{zid}'}}, ring2:{{custom:'Chivalrous Signet'}}}}; P.items['{zid}']={{status:'acquired'}}; save(); render()")
    miss=pg.evaluate("profileProgress('aoe').missing.map(m=>m.pos)")
    check("ring2" in miss, "Ring 2 not on target when its only owned candidate is worn in Ring 1")
    pg.evaluate(f"P.equipped.aoe={{ring2:{{itemId:'{zid}'}}}}; save(); render()")
    check("ring2" not in pg.evaluate("profileProgress('aoe').missing.map(m=>m.pos)"), "worn in its own target slot (Ring 2) it counts")
    b.close()
print("ALL PASS" if not errs else f"{len(errs)} FAILED"); sys.exit(1 if errs else 0)
