"""Wanted list: built by the tracker, parsed by the real addon code."""
import time, sys, os
from playwright.sync_api import sync_playwright
from lupa import lua51
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); URL="file://"+ROOT+"/tracker.html"
errs=[]
def check(c,m):
    print(("PASS " if c else "FAIL ")+m)
    if not c: errs.append(m)
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page()
    pg.route("**nether.wowhead.com/**", lambda r: r.abort()); pg.route("**/tooltips.js", lambda r: r.abort())
    pg.goto(URL+"#/settings"); time.sleep(0.3); pg.select_option("[data-set=faction]","A"); time.sleep(0.2)
    w1=pg.evaluate("wantedListText()")
    pg.evaluate("P.items['mark-of-fordring']={status:'acquired'}; P.settled.aoe={chest:{name:'Truesilver Breastplate'}}; P.quests.mount_alliance={steps:{},mats:{'strat-holy-water':2}}; save()")
    w2=pg.evaluate("wantedListText()"); text=w2["text"]
    check(text.startswith("PTW1|") and w2["count"]>50, f"list built ({w2['count']} items, {len(text)} chars)")
    check("|15411:" in w1["text"] and "|15411:" not in text, "items you have are left out")
    check("|275005:" in w1["text"] and "|275005:" not in text, "settled slot's target (Krol'dok chest) left out")
    check("13180:Charger material, 2 of 5" in text, "Charger materials you're short on are included")
    check("16724:Ret T0.5 hand-in, Prot spare" in text, "labels say what the item is for")
    check(not any(h in text for h in ["|275955:","|274955:"]), "Horde-only items left out for Alliance")
    b.close()
L=lua51.LuaRuntime(unpack_returned_tuples=True)
L.execute('CreateFrame=function() local o={} setmetatable(o,{__index=function() return function() end end}) return o end; time=function() return 1 end')
NS=L.table(); loader=L.eval("function(src, ns) return assert(loadstring(src))('PTE', ns) end")
loader(open(ROOT+"/addon/PaladinTrackerExport/Alerts.lua").read(), NS)
items,n=L.eval("function(ns,t) return ns.parseWanted(t) end")(NS, text)
check(n==w2["count"] and items[17774] is not None, f"the addon parses all {n} entries")
print("ALL PASS" if not errs else f"{len(errs)} FAILED"); sys.exit(1 if errs else 0)
