import json, time, sys, os
from playwright.sync_api import sync_playwright
URL = "file://" + os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tracker.html")
errs=[]
def check(c,m):
    print(("PASS " if c else "FAIL ")+m)
    if not c: errs.append(m)
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1500,"height":1000})
    pg.route("**/tooltips.js", lambda r: r.abort()); pg.route("**nether.wowhead.com/**", lambda r: r.abort()); pg.route("**fonts.g*/**", lambda r: r.abort())
    er=[]; pg.on("pageerror", lambda e: er.append(str(e)))
    pg.goto(URL+"#/farming"); time.sleep(0.4)
    row=pg.locator(".irow:has(a.iname:text-is('Lightforge Gauntlets'))").first
    roles=row.locator(".role").all_inner_texts(); print("roles:", roles)
    check(roles[0]=="Ret T0.5 hand-in" and roles[1]=="Prot spare to wear", "Ret hand-in first, Prot as spare")
    sc=pg.evaluate("[itemScore(ITEM['lightforge-gauntlets']), wantedBy(ITEM['lightforge-gauntlets'])]"); print(sc)
    check(abs(sc[0]-8*(1+0.6*0.35))<1e-6, "score: Ret full weight, Prot spare a third")
    s=pg.locator("details.run[data-key=run-strat-live] .rmain .small").inner_text(); print(s)
    check("for Protection" not in s or "5 for Protection" not in s, "Strat Live summary no longer counts Lightforge for Prot")
    pg.evaluate("P.quests.tier05={steps:{t1:true,t2:true,t3:true,t4:true,t5:true,t6:true,t7:true,t8:true},mats:{}}; save(); render()")
    check(pg.evaluate("wantedBy(ITEM['lightforge-gauntlets'])")==["prot"], "after the t8 hand-in only Prot (spare) wants the gauntlets")
    check(pg.evaluate("itemScore(ITEM['lightforge-gauntlets'])")<3, "and it drops to low value")
    pg.goto(URL+"#/"); time.sleep(0.3)
    check(not er, f"no errors {er}")
    b.close()
print("ALL PASS" if not errs else f"{len(errs)} FAILED"); sys.exit(1 if errs else 0)
