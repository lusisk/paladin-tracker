"""Farming plan focus tabs, Tier 0.5 valued once, quest chains by best reward."""
import json, time, sys, os
from playwright.sync_api import sync_playwright
URL = "file://" + os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tracker.html")
errs=[]
def check(c,m):
    print(("PASS " if c else "FAIL ")+m)
    if not c: errs.append(m)
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1500,"height":1100})
    pg.route("**nether.wowhead.com/**", lambda r: r.abort()); pg.route("**/tooltips.js", lambda r: r.abort()); pg.route("**fonts.g*/**", lambda r: r.abort())
    er=[]; pg.on("pageerror", lambda e: er.append(str(e)))
    pg.goto(URL+"#/settings"); time.sleep(0.2); pg.select_option("[data-set=faction]","A"); time.sleep(0.2)
    pg.goto(URL+"#/farming"); time.sleep(0.4)
    check(pg.locator("[data-act=farmfocus]").count()==4, "4 focus tabs")
    lf=pg.evaluate("scoreFor(ITEM['lightforge-gauntlets'],'all')"); n=pg.evaluate("lightforgeLeft()")
    check(n==8 and abs(lf-(8/8+8*0.6*0.35))<1e-6, f"a Lightforge piece is worth 1/{n} of T0.5 (+ Prot spare): {lf:.2f}")
    tasks=pg.evaluate("runPlan('all').flatMap(x=>x.tasks.filter(t=>t.qk==='tier05').map(t=>t.v))")
    pg.evaluate("P.quests.tier05={steps:Object.fromEntries(DB.questlines.tier05.steps.slice(0,8).map(x=>[x.id,true])),mats:{}}; save(); render()")
    tasks=pg.evaluate("runPlan('all').flatMap(x=>x.tasks.filter(t=>t.qk==='tier05').map(t=>t.v))")
    check(len(tasks)>0 and all(v==0 for v in tasks), f"Tier 0.5 steps listed in dungeons but add no value ({len(tasks)} listed)")
    qp=pg.evaluate("questPlan('all').map(x=>[x.title, Math.round(x.value*10)/10, x.best?x.best.name:''])"); print(qp[:6])
    check(any(t.startswith("Tier 0.5") for t,_,_ in qp), "Tier 0.5 has its own entry under Quest chains")
    willix=[x for x in qp if x[0]=="Willix the Importer"]
    check(willix and willix[0][2]=="Boar Signet", "Willix the Importer is valued as Boar Signet")
    indreams=[x for x in qp if x[0]=="In Dreams"]
    check(indreams and indreams[0][2]=="Mark of Fordring" and abs(indreams[0][1]-pg.evaluate("scoreFor(ITEM['mark-of-fordring'],'all')"))<0.05, "In Dreams = Mark of Fordring alone (one choice, not the sum)")
    pg.click("[data-act=farmfocus][data-f=aoe]"); time.sleep(0.3)
    aoe=pg.evaluate("runPlan('aoe').map(x=>x.r.id)"); print("aoe:", aoe[:6])
    check(pg.evaluate("runPlan('aoe').every(x=>x.items.every(y=>wantedBy(y.it).includes('aoe')))"), "AoE tab only counts AoE items")
    check(aoe[0] in ("st","kroldok","strat-ud","lbrs","dm-west","brd","rfk","alcaz"), f"AoE tab top run is an AoE gear source ({aoe[0]})")
    check(pg.evaluate("questPlan('aoe').every(x=>x.kind==='quest')") and any(x[0]=="Willix the Importer" for x in pg.evaluate("questPlan('aoe').map(x=>[x.title])")), "AoE quest chains: reward quests only, includes Willix")
    check(pg.locator("[data-act=farmfocus][data-f=aoe]").get_attribute("aria-pressed")=="true", "tab state shown")
    pg.reload(); time.sleep(0.3)
    check(pg.locator("[data-act=farmfocus][data-f=aoe]").get_attribute("aria-pressed")=="true", "tab remembered after reload")
    ret=pg.evaluate("runPlan('ret').map(x=>x.r.id)"); print("ret:", ret[:6])
    check(not pg.evaluate("runPlan('ret').some(x=>x.items.some(y=>!wantedBy(y.it).includes('ret')))"), "Ret tab only counts Ret items")
    check(not er, f"no page errors {er}")
    pg.click("[data-act=farmfocus][data-f=all]"); time.sleep(0.3)
    pg.locator("h2.sec:has-text('Quest chains')").scroll_into_view_if_needed(); pg.screenshot(path="/home/claude/tests/focus.png")
    b.close()
print("ALL PASS" if not errs else f"{len(errs)} FAILED"); sys.exit(1 if errs else 0)
