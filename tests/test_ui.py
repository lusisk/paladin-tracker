"""End-to-end tests for the v2 interface (offline: Wowhead and fonts blocked)."""
import json, os, time
from playwright.sync_api import sync_playwright
URL = os.environ.get("TRACKER_URL", "file:///home/claude/paladin-tracker/tracker.html")
errs = []
def check(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: errs.append(m)
def prog(pg): return pg.evaluate("JSON.parse(localStorage.getItem('wowf-paladin-progress-v1')||'{}')")
def block(pg):
    pg.route("**/tooltips.js", lambda r: r.abort()); pg.route("**nether.wowhead.com/**", lambda r: r.abort()); pg.route("**fonts.g*/**", lambda r: r.abort())

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 950}, accept_downloads=True, permissions=["clipboard-read", "clipboard-write"])
    pg = ctx.new_page(); block(pg)
    cons = []; pg.on("pageerror", lambda e: cons.append(str(e)))
    pg.goto(URL); time.sleep(0.3)
    check(pg.locator("#app").inner_text().strip() != "" and "Get next" in pg.locator("#app").inner_text(), "overview renders with Get next")
    check(pg.locator(".nav a[aria-current=page]").inner_text().strip() == "Overview", "nav marks current page")

    # every view renders via links, URL updates
    for label, frag in [("Gear","#/gear/ret"),("Items","#/items"),("Farming plan","#/farming"),("Questlines","#/questlines"),("Quest check","#/quest-check"),("Gold","#/gold"),("Settings and data","#/settings"),("Overview","#/")]:
        pg.click(f".nav a:has-text('{label}')"); time.sleep(0.15)
        check(pg.evaluate("location.hash").startswith(frag) and pg.locator("#app").inner_text().strip()!="", f"view {label} renders at {frag}")
    # back button
    pg.click(".nav a:has-text('Gold')"); time.sleep(0.1); pg.click(".nav a:has-text('Items')"); time.sleep(0.1)
    pg.go_back(); time.sleep(0.2)
    check(pg.evaluate("location.hash")=="#/gold" and pg.locator("#pageTitle").inner_text()=="Gold", "back button returns to previous view")

    # settings: faction via select
    pg.goto(URL.split("#")[0] + "#/settings"); time.sleep(0.2)
    pg.select_option("select[data-set=faction]", "A"); time.sleep(0.1)
    check(prog(pg)["settings"]["faction"] == "A", "faction saved")

    # items: have toggle + undo
    pg.goto(URL.split("#")[0] + "#/items"); time.sleep(0.2)
    pg.fill("input[data-filter=q]", "Libram of Law"); time.sleep(0.4)
    pg.click("button.have[data-id=libram-of-law]")
    check(prog(pg)["items"]["libram-of-law"]["status"] == "acquired", "have toggle marks acquired")
    check(pg.locator("button.have[data-id=libram-of-law]").get_attribute("aria-pressed") == "true", "have toggle aria-pressed")
    pg.click(".toast button:has-text('Undo')"); time.sleep(0.1)
    check("libram-of-law" not in prog(pg)["items"], "undo restores previous state")
    pg.click("button.have[data-id=libram-of-law]")
    # menu: farming
    pg.fill("input[data-filter=q]", "Heart of Wyrm"); time.sleep(0.4)
    pg.click("button[data-act=menu][data-id=heart-of-wyrmthalak]")
    check(pg.locator("#menu").is_visible() and pg.evaluate("document.activeElement.closest('#menu')!==null"), "menu opens with focus inside")
    pg.keyboard.press("ArrowDown"); pg.keyboard.press("Enter"); time.sleep(0.1)
    check(prog(pg)["items"]["heart-of-wyrmthalak"]["status"] == "farming", "menu: keyboard selects Mark as farming")
    check(pg.locator("#menu").count() == 0, "menu closes after action")
    pg.click("button[data-act=menu][data-id=heart-of-wyrmthalak]"); pg.keyboard.press("Escape")
    check(pg.locator("#menu").count() == 0 and pg.evaluate("document.activeElement.dataset.act")=="menu", "Escape closes menu and returns focus")

    # filters
    pg.goto(URL.split("#")[0] + "#/gear/ret"); time.sleep(0.2)
    pg.locator(".slot", has_text="Trinket 1").locator("details.alts > summary").click(); time.sleep(0.1)
    pg.locator(".slot", has_text="Trinket 1").locator("details.alts button.have").first.click(); time.sleep(0.2)
    check(pg.locator(".slot", has_text="Trinket 1").locator("details.alts").get_attribute("open") is not None, "expanded options stay open after marking an item")
    pg.locator(".toast button:has-text('Undo')").last.click()
    pg.goto(URL.split("#")[0] + "#/items"); time.sleep(0.2)
    pg.click("[data-act=clearfilters]"); time.sleep(0.2)
    total = pg.locator(".irow").count()
    pg.click("[data-act=setfilter][data-v=aoe]"); time.sleep(0.1)
    n_aoe = pg.locator(".irow").count()
    check(0 < n_aoe < total, f"spec filter AoE: {n_aoe} of {total}")
    pg.click("[data-act=morefilters]"); pg.check("input[data-filter=shared]"); time.sleep(0.1)
    n_sh = pg.locator(".irow").count(); check(0 < n_sh < n_aoe, f"shared filter narrows to {n_sh}")
    pg.click("[data-act=clearfilters]"); pg.select_option("select[data-filter=status]", "acquired"); time.sleep(0.1)
    check(pg.locator(".irow").count() == 1, "status filter shows the 1 acquired item")
    pg.click("[data-act=clearfilters]")

    # drawer: open, deep link, Escape, back
    pg.click("a.iname[data-id=naglering]"); time.sleep(0.2)
    check(pg.locator(".drawer").is_visible() and "item=naglering" in pg.evaluate("location.hash"), "drawer opens and URL has item")
    check(pg.evaluate("document.activeElement.dataset.act")=="closedrawer", "focus moves into drawer")
    pg.click(".drawer [data-act=st][data-st=notneeded]"); time.sleep(0.1)
    check(prog(pg)["items"]["naglering"]["status"]=="notneeded" and pg.locator(".drawer").is_visible(), "status set from drawer, drawer stays open")
    pg.fill(".drawer textarea[data-act=note]", "HR this"); time.sleep(0.6)
    check(prog(pg)["items"]["naglering"]["note"]=="HR this", "notes saved from drawer")
    pg.keyboard.press("Escape"); time.sleep(0.2)
    check(pg.locator(".drawer").count()==0 and "item=" not in pg.evaluate("location.hash"), "Escape closes drawer")
    pg.goto(URL.split("#")[0] + "#/gold?item=arcanoweave-cloak"); time.sleep(0.3)
    check(pg.locator(".drawer").is_visible() and "Arcanoweave" in pg.locator(".drawer").inner_text() and pg.locator("#pageTitle").inner_text()=="Gold", "deep link opens drawer over the right view")
    pg.click(".drawer [data-act=closedrawer]")

    # global search combobox
    pg.keyboard.press("/"); check(pg.evaluate("document.activeElement.id")=="gsearch", "/ focuses search")
    pg.keyboard.type("smolder"); time.sleep(0.1)
    check(pg.locator("#gresults [role=option]").count()>=2 and pg.get_attribute("#gsearch","aria-expanded")=="true", "search shows options")
    pg.keyboard.press("Enter"); time.sleep(0.3)
    check("item=smolderweb-s-eye" in pg.evaluate("location.hash"), "Enter opens first match in drawer")
    pg.keyboard.press("Escape"); time.sleep(0.1)

    # gear: picker equips per profile
    pg.goto(URL.split("#")[0] + "#/gear/ret"); time.sleep(0.2)
    pg.click("button[data-act=pick][data-pos=trinket1]"); time.sleep(0.2)
    check(pg.evaluate("document.getElementById('dlg').open"), "picker opens as modal dialog")
    pg.fill("#pickSearch", "heart"); time.sleep(0.1)
    check(pg.locator("#pickList .pick:not([hidden])").count()==1, "picker filters list")
    pg.click("#pickList .pick[data-id=heart-of-wyrmthalak]"); time.sleep(0.2)
    pr = prog(pg)
    check(pr["equipped"]["ret"]["trinket1"]["itemId"]=="heart-of-wyrmthalak" and not pr["equipped"]["prot"].get("trinket1"), "equipped in Ret only")
    check(pr["items"]["heart-of-wyrmthalak"]["status"]=="acquired", "equipping marks acquired")
    check("Heart of Wyrmthalak" in pg.locator("button[data-act=pick][data-pos=trinket1]").inner_text(), "slot button shows equipped item")
    pg.click("button[data-act=pick][data-pos=head]"); pg.fill("#pickName","Helm of the Lifegiver"); pg.click("[data-act=equipname]"); time.sleep(0.2)
    check(prog(pg)["equipped"]["ret"]["head"]["custom"]=="Helm of the Lifegiver", "custom item name saved")
    pg.click("a[href='#/gear/prot']"); time.sleep(0.2)
    check("Choose what you're wearing" in pg.locator("button[data-act=pick][data-pos=head]").inner_text(), "Prot head unaffected")
    check("On target" in pg.locator(".slot", has_text="Relic").inner_text(), "shared acquisition counts for Prot relic")
    pg.click("a[href='#/gear/ret']"); time.sleep(0.2)
    pg.click("button[data-act=pick][data-pos=head]"); pg.click("[data-act=equipclear]"); time.sleep(0.2)
    check(not prog(pg)["equipped"]["ret"].get("head"), "clear slot")

    # farming: acquired items gone; type filter
    pg.goto(URL.split("#")[0] + "#/farming"); time.sleep(0.2)
    check("Libram of Law" not in pg.locator("#app").inner_text(), "acquired item not in farming plan")
    check(pg.locator(".runs details.run").count() > 5 and "Outside dungeons" in pg.locator("#app").inner_text(), "farming plan ranks dungeon runs")

    # questlines: step + undo, materials
    pg.goto(URL.split("#")[0] + "#/questlines"); time.sleep(0.2)
    check("Charger" in pg.locator(".seg a[aria-current=page]").inner_text() and pg.locator(".seg a[href*=mount_horde]").count()==0, "Alliance chain only")
    pg.check("#q-ma1"); time.sleep(0.1)
    check(prog(pg)["quests"]["mount_alliance"]["steps"].get("ma1") is True, "quest step checked")
    pg.click("button[data-act=mat][data-id=runecloth][data-d='1']"); time.sleep(0.1)
    pg.fill("input[data-act=matset][data-id=arcanite-bar]", "6"); pg.press("input[data-act=matset][data-id=arcanite-bar]", "Tab"); time.sleep(0.1)
    q = prog(pg)["quests"]["mount_alliance"]
    check(q["mats"]["runecloth"]==1 and q["mats"]["arcanite-bar"]==6, "materials counters")
    check("1 of 13" in pg.locator("#app").inner_text(), "quest progress shown")
    # overview quest step checkbox
    pg.goto(URL.split("#")[0] + "#/"); time.sleep(0.2)
    pg.click("#ns-mount_alliance"); time.sleep(0.2)
    check(len(prog(pg)["quests"]["mount_alliance"]["steps"])==2, "step ticked from overview")

    # quest check
    pg.goto(URL.split("#")[0] + "#/quest-check"); time.sleep(0.2)
    lines = pg.evaluate("qcLines()"); check(len(lines)>=2 and all(len(l)<=255 for l in lines), "quest-check lines fit 255 chars")
    pg.evaluate("document.querySelectorAll(\'details[data-key=qc-manual]\').forEach(d=>d.open=true)")
    pg.click("[data-act=copy][data-src=qcl0]"); time.sleep(0.2)
    check(pg.evaluate("navigator.clipboard.readText()").startswith("/run QRC=function"), "copy line 1")
    pg.select_option("select[data-rq=in-dreams]", "took:mark-of-fordring"); time.sleep(0.1)
    pr = prog(pg)
    check(pr["items"]["mark-of-fordring"]["status"]=="acquired" and pr["items"]["ornate-adamantium-breastplate"].get("unobtainable"), "quest result applied")
    pg.select_option("select[data-rq=pariahs-instructions]", "lost"); time.sleep(0.1)
    pg.goto(URL.split("#")[0] + "#/items?q=Mark%20of%20the%20Chosen"); time.sleep(0.3)
    check("Can't get anymore" in pg.locator("#app").inner_text(), "unobtainable chip on item")

    # settings: game import, weights, export, reset dialog, restore, paste progress
    pg.goto(URL.split("#")[0] + "#/settings"); time.sleep(0.2)
    exp = {"pte":1,"kind":"equipped","character":{"name":"Kris","level":59,"hit":3},"equipped":[{"slot":"back","id":12345,"name":"Cloak of the Bear","lines":["Cloak of the Bear","Back","+8 Strength"]},{"slot":"trinket1","id":22321,"name":"Heart of Wyrmthalak","lines":["Heart of Wyrmthalak","Trinket"]}]}
    pg.fill("#gameImport", json.dumps(exp)); pg.click("[data-act=gameimport]"); time.sleep(0.2)
    pr = prog(pg); check(pr["equipped"]["ret"]["back"]["gid"]==12345, "game import sets equipped")
    pg.locator("#weights summary").click(); pg.fill("#weightsEd", "not json"); pg.click("[data-act=saveweights]"); time.sleep(0.2)
    check(pg.evaluate("document.getElementById('dlg').open") and "Weights not saved" in pg.locator("#dlg").inner_text(), "invalid weights shows in-app dialog")
    pg.click("#dlg [data-dlg=ok]")
    with pg.expect_download() as d: pg.click("[data-act=export]")
    path = d.value.path(); backup = json.load(open(path))
    check(backup["schema"]=="wowf-paladin-progress" and backup["items"]["libram-of-law"]["status"]=="acquired", "backup download")
    pg.click("[data-act=reset]"); time.sleep(0.1)
    check("Reset all progress?" in pg.locator("#dlg").inner_text(), "reset asks for confirmation")
    pg.click("#dlg [data-dlg=cancel]"); time.sleep(0.1)
    check(prog(pg)["items"].get("libram-of-law"), "cancel keeps progress")
    pg.click("[data-act=reset]"); pg.click("#dlg [data-dlg=ok]"); time.sleep(0.2)
    check(not prog(pg)["items"], "confirm resets")
    pg.set_input_files("#fileProgress", path); time.sleep(0.3)
    check(prog(pg)["items"]["libram-of-law"]["status"]=="acquired", "restore from backup")
    pg.set_input_files("#fileProgress", "/home/claude/paladin-tracker/items.json"); time.sleep(0.3)
    check("That's the item database" in pg.locator("#dlg").inner_text(), "item database refused as backup"); pg.click("#dlg [data-dlg=ok]")
    pg.click("[data-act=copyprogress]"); time.sleep(0.2); txt = pg.evaluate("navigator.clipboard.readText()")
    check('"libram-of-law"' in txt, "copy progress as text")
    p2 = ctx.browser.new_context(viewport={"width":1200,"height":900}).new_page(); block(p2); p2.goto(URL.split("#")[0] + "#/settings"); time.sleep(0.2)
    p2.fill("#progressPaste", txt); p2.click("[data-act=pasteprogress]"); time.sleep(0.1); p2.click("#dlg [data-dlg=ok]"); time.sleep(0.2)
    check(prog(p2)["items"]["libram-of-law"]["status"]=="acquired", "paste progress on a second device")
    p2.close()
    pg.set_input_files("#fileDb", "/home/claude/paladin-tracker/items.json"); time.sleep(0.3)
    check(pg.evaluate("!!localStorage.getItem('wowf-paladin-db-override-v1')") and prog(pg)["items"]["libram-of-law"], "load database keeps progress")
    pg.click("[data-act=revertdb]")

    # persistence
    pg.reload(); time.sleep(0.3)
    check(prog(pg)["settings"]["faction"]=="A" and pg.locator("#pageTitle").inner_text()=="Settings and data", "reload keeps progress and view")

    # accessibility basics
    unnamed = pg.evaluate("""[...document.querySelectorAll('button,a[href]')].filter(e=>e.offsetParent!==null && !(e.getAttribute('aria-label')||e.textContent.trim())).length""")
    check(unnamed == 0, f"all visible buttons/links have names ({unnamed} unnamed)")
    pg.goto(URL.split("#")[0] + "#/items"); time.sleep(0.2)
    unnamed = pg.evaluate("""[...document.querySelectorAll('button,a[href],input:not([type=hidden]),select,textarea')].filter(e=>e.offsetParent!==null && !(e.getAttribute('aria-label')||e.textContent.trim()||e.labels&&e.labels.length||e.placeholder)).length""")
    check(unnamed == 0, f"items view controls named ({unnamed} unnamed)")

    check(not cons, "no page errors " + "; ".join(cons[:3]))
    b.close()
print("FAILURES:", errs or "none")
