"""Addon 2.x in a mock client: /pte save, bags, bank memory, Equipment Manager, quests. Then imports the result into the tracker."""
import json, time, sys
from lupa import lua51
ROOT = __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
errs = []
def check(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: errs.append(m)
lua = lua51.LuaRuntime(unpack_returned_tuples=True)
lua.execute(r'''
local tipLines = {}
CHAT = {}; EDITTEXT = nil; EVENTS = {}; FRAMES = {}; RAIDWARN = {}; SOUNDS = {}
_G.DEFAULT_CHAT_FRAME = { AddMessage = function(self, m) CHAT[#CHAT+1] = m end }
local function setTip(l) tipLines = l; for i=1,10 do _G["PTEScanTipTextLeft"..i].text = l[i]; _G["PTEScanTipTextRight"..i].text=nil end end
local function frameObj(name)
  local o = {}
  setmetatable(o, { __index = function(t, k) return function(...) return nil end end })
  o.SetText = function(self, t) self.text = t; if rawget(self,"isEdit") then EDITTEXT = t end end
  o.GetText = function(self) return rawget(self,"text") end
  o.IsShown = function(self) return rawget(self,"text") ~= nil end
  o.CreateFontString = function() return frameObj() end
  o.NumLines = function() return #tipLines end
  o.ClearLines = function() tipLines = {} end
  o.SetInventoryItem = function(self, unit, slot) setTip({"Worn "..INV[slot], "+"..(INV[slot]%40).." Strength"}) end
  o.SetBagItem = function(self, bag, slot) local x = CONT[bag] and CONT[bag][slot]; setTip({"Bag "..x[1], "+7 Stamina"}) end
  o.SetHyperlink = function(self, l) setTip({"Link "..l, "+3 Agility"}) end
  o.RegisterEvent = function(self, e) if e:match("^PLAYER_INTERACTION") then error("unknown event") end EVENTS[e] = true; if not rawget(self, "events") then rawset(self, "events", {}) end; rawget(self, "events")[e] = true; FRAMES[#FRAMES+1] = self end
  o.SetScript = function(self, k, fn) if k == "OnEvent" then rawset(self, "onevent", fn) end; if k == "OnClick" then rawset(self, "onclick", fn) end end
  o.SetSize = function() end
  if name then _G[name] = o end
  return o
end
for i=1,10 do frameObj("PTEScanTipTextLeft"..i); frameObj("PTEScanTipTextRight"..i) end
function CreateFrame(kind, name) local o = frameObj(name); if kind == "EditBox" then o.isEdit = true end; return o end
UIParent, WorldFrame, ChatFontNormal = frameObj(), frameObj(), {}
INV = { [1] = 12640, [2] = 15411, [16] = 280018 }
function GetInventoryItemID(u, s) return INV[s] end
function GetInventoryItemLink(u, s) return INV[s] and ("|cffa335ee|Hitem:"..INV[s]..":1900:0:0|h[x]|h|r") end
function GetItemInfo(id) return "Item"..id end
Enum = { BagIndex = { Backpack = 0, Bag_1 = 1, Bag_2 = 2, Bag_3 = 3, Bag_4 = 4, ReagentBag = 5, Bank = -1, BankBag_1 = 6, AccountBankTab_1 = 12 } }
-- bag 0: runecloth x20 + x5, a ring; bag 1: shield for the Prot set; bank: runecloth x20, bank bag: Mark of the Chosen
CONT = { [0] = { {14047, 20}, {14047, 5}, {13965, 1} }, [1] = { {275000, 1} }, [-1] = { {14047, 20} }, [6] = { {17774, 1} }, [12] = { {99999, 1} } }
BANKOPEN = false
C_Container = {
  GetContainerNumSlots = function(b) if (b == -1 or b == 6 or b == 12) and not BANKOPEN then return 0 end; return CONT[b] and #CONT[b] or 0 end,
  GetContainerItemInfo = function(b, s) local x = CONT[b] and CONT[b][s]; if x then return { itemID = x[1], stackCount = x[2], hyperlink = "|Hitem:"..x[1]..":0|h" } end end,
}
DONE = { [5944] = true, [5102] = true, [1661] = true, [7067] = false, [3373] = true, [3374] = true }
LOG = { {questID=8933, title="Just Compensation", isHeader=false}, {questID=0, title="Silithus", isHeader=true}, {questID=4224, title="The True Masters", isHeader=false} }
C_QuestLog = { IsQuestFlaggedCompleted = function(id) return DONE[id] or false end,
  GetNumQuestLogEntries = function() return #LOG end, GetInfo = function(i) return LOG[i] end, IsComplete = function(id) return id == 4224 end }
C_Reputation = { GetFactionDataByID = function(id) if id == 529 then return { name = "Argent Dawn", reaction = 5, currentStanding = 4200, currentReactionThreshold = 3000, nextReactionThreshold = 9000 } end end }
C_EquipmentSet = {
  GetEquipmentSetIDs = function() return {7, 8} end,
  GetEquipmentSetInfo = function(id) if id == 7 then return "Prot Tank" end return "Fishing" end,
  GetItemIDs = function(id) if id == 7 then return { [1] = 12640, [17] = 275000, [13] = 17774 } end return { [16] = 6256 } end,
}
local timers = {}
C_Timer = { After = function(s, fn) timers[#timers+1] = fn end }
function RUN_TIMERS() while #timers > 0 do table.remove(timers, 1)() end end
function UnitName() return "Kris" end
function UnitLevel() return 59 end
function UnitClass() return "Paladin", "PALADIN" end
function UnitRace() return "Human", "Human" end
function UnitFactionGroup() return "Alliance", "Alliance" end
function GetMoney() return 4512345 end
function GetBuildInfo() return "1.60.1", "70790", "Nov 3 2026", 16001 end
function UnitStat(u, i) return 50, 100+i end
NOW = 1765000000
function time() return NOW end
SlashCmdList = {}
function FIRE(e, ...) local done = {} for _, f in ipairs(FRAMES) do if not done[f] and rawget(f, "events")[e] and rawget(f, "onevent") then done[f] = true; rawget(f, "onevent")(f, e, ...) end end end
function GetTime() return NOW end
RaidWarningFrame = {}; ChatTypeInfo = { RAID_WARNING = {} }
function RaidNotice_AddMessage(f, text) RAIDWARN[#RAIDWARN+1] = text end
function PlaySound(id) SOUNDS[#SOUNDS+1] = id end
SOUNDKIT = { RAID_WARNING = 8959 }
LOOT = {}
function GetNumLootItems() return #LOOT end
function GetLootSlotLink(i) return LOOT[i] end
function GetLootRollItemLink(id) return "|cffa335ee|Hitem:13965::::|h[Blackhand's Breadth]|h|r" end
''')
loader = lua.eval("function(src, name, ns) local fn = assert(loadstring(src, name)); return fn('PaladinTrackerExport', ns) end")
NS = lua.table()
for f in ["ItemIDs.lua", "ItemInfo.lua", "QuestIDs.lua", "Core.lua", "Alerts.lua", "SelfTest.lua"]:
    loader(open(f"{ROOT}/addon/PaladinTrackerExport/{f}").read(), f, NS)
G = lua.globals(); pte = G.SlashCmdList.PALADINTRACKEREXPORT
chat = lambda: list(G.CHAT.values())

check(G.EVENTS["BANKFRAME_OPENED"] and G.EVENTS["BAG_UPDATE_DELAYED"], "registers bank events, survives unknown events")
pte("save ret")
check("saved 3 items as your Retribution set" in chat()[-1], "/pte save ret")
pte("save nonsense"); check("use /pte save ret" in chat()[-1], "bad set name explained")

# first export: no bank yet
pte("")
d = json.loads(G.EDITTEXT)
check(d["pte"] == 2 and d["kind"] == "full", "full export is valid JSON")
check(d["bank"] is None and any("Open your bank once" in c for c in chat()[-3:]), "bank missing is reported")
check(dict((a, b) for a, b in d["bags"]) == {14047: 25, 13965: 1, 275000: 1}, "bags counted and stacks summed (reagent bag included)")
check(d["character"]["faction"] == "Alliance" and d["character"]["gold"] == 451, "faction and gold exported")
check(set(d["sets"]) == {"ret", "prot"}, f"sets exported: {list(d['sets'])}")
check(d["sets"]["prot"]["source"].startswith("Equipment Manager") and len(d["sets"]["prot"]["items"]) == 3, "Prot read from Equipment Manager set 'Prot Tank'")
prot = {x["slot"]: x for x in d["sets"]["prot"]["items"]}
check(prot["offhand"]["lines"][0] == "Bag 275000" and prot["head"]["lines"][0] == "Worn 12640", "EM items scanned from bags and equipped slots")
check(prot["trinket1"]["lines"][0].startswith("Link item:17774"), "EM item not on you falls back to item link")
check(d["quests"]["5944"] is True and d["quests"]["7067"] is False and len(d["quests"]) == len(list(G.PaladinTrackerQuestIDs.values())), "all quest IDs checked")
check(d["equipped"][0]["link"] == "item:12640:1900:0:0", "equipped link keeps enchant")
check(d["questLog"] == [{"id":8933,"title":"Just Compensation","complete":False},{"id":4224,"title":"The True Masters","complete":True}], "quest log exported, headers skipped")
check(d["reps"]["529"] == {"name":"Argent Dawn","standing":"Friendly","value":1200,"max":6000}, "Argent Dawn standing exported")

# visit the bank, then export again later
G.BANKOPEN = True; G.FIRE("BANKFRAME_OPENED"); G.RUN_TIMERS(); G.BANKOPEN = False
G.FIRE("BANKFRAME_CLOSED")
G.NOW = 1765000000 + 7200
pte("")
d = json.loads(G.EDITTEXT)
check(d["bank"] and dict((a, b) for a, b in d["bank"]["items"]) == {14047: 20, 17774: 1}, "bank remembered after closing, warband tab skipped")
check(any("2 h ago" in c for c in chat()[-3:]), "bank age shown")
check({x["slot"]:x for x in d["sets"]["prot"]["items"]}["trinket1"]["lines"][0] == "Link item:17774:0", "EM item in the bank uses the bank link")
pte("sets"); check("Retribution: 3 items" in chat()[-3] and "not saved" in chat()[-2], "/pte sets lists sets")
pte("clear ret"); pte("sets"); check("not saved" in chat()[-3], "/pte clear forgets a set")
pte("save ret")
pte(""); EXPORT = G.EDITTEXT
pte("help"); check(any(c.startswith("|cffe8b04bPaladin Tracker:|r /pte  export everything") for c in chat()[-7:]) and any("/pte test" in c for c in chat()[-7:]), "help text")

# ---------- drop and pickup alerts ----------
rw = lambda: list(G.RAIDWARN.values())
G.FIRE("PLAYER_ENTERING_WORLD"); G.RUN_TIMERS()
G.LOOT[1] = "|cff1eff00|Hitem:2589::::|h[Linen Cloth]|h|r"; G.LOOT[2] = "|cff0070dd|Hitem:15411::::|h[Mark of Fordring]|h|r"
n0 = len(rw()); G.FIRE("LOOT_OPENED")
check(len(rw()) == n0 + 1 and "Mark of Fordring" in rw()[-1] and "Ret BiS" in rw()[-1], "loot window: alert for Mark of Fordring only (Ret BiS)")
G.FIRE("LOOT_READY"); check(len(rw()) == n0 + 1, "same item not alerted twice within 30 s")
check(len(list(G.SOUNDS.values())) >= 1, "alert plays a sound")
G.FIRE("START_LOOT_ROLL", 7); check("Blackhand's Breadth" in rw()[-1] and "roll" in chat()[-1], "group roll alert")
G.FIRE("CHAT_MSG_LOOT", "Bob receives loot: |cffa335ee|Hitem:17774::::|h[Mark of the Chosen]|h|r."); check("Mark of the Chosen" in rw()[-1] and "went to Bob" in rw()[-1], "someone else's loot alert")
n1 = len(rw()); G.FIRE("CHAT_MSG_LOOT", "You receive loot: |cffa335ee|Hitem:12640::::|h[x]|h|r."); check(len(rw()) == n1, "own loot message ignored (the bag check handles it)")
G.FIRE("ENCOUNTER_LOOT_RECEIVED", 1, 13965, None, 1, "Kris"); check(len(rw()) == n1, "boss loot to yourself not double-alerted")
# pickup: a needed item appears in bags
G.CONT[2] = lua.table(); G.CONT[2][1] = lua.table(15411, 1)
G.FIRE("BAG_UPDATE_DELAYED"); check("Got it" in chat()[-1] and "Mark of Fordring" in chat()[-1], "pickup alert when a needed item lands in your bags")
n2 = len(rw()); G.FIRE("BAG_UPDATE_DELAYED"); check(len(rw()) == n2, "no repeat pickup alert without a new item")
# wanted list: only what you still need
items = G.NS_parseWanted if False else None
loaderNS = NS
res = lua.eval("function(ns, t) local items, n = ns.parseWanted(t); return items, n end")(NS, "PTW1|17774:Prot BiS|13180:Charger material, 2 of 5")
check(res[1] == 2 and res[0][13180] == "Charger material, 2 of 5", "wanted list parses")
check(lua.eval("function(ns) return select(2, ns.parseWanted('hello')) end")(NS).startswith("That isn't"), "bad paste explained")
pte("want"); G.PTEFrame.onSave("PTW1|17774:Prot BiS")
check("saved 1 items" in chat()[-1], "/pte want saves the list")
G.LOOT[2] = "|cff0070dd|Hitem:15411::::|h[Mark of Fordring]|h|r"; G.NOW = G.NOW + 100; n3 = len(rw()); G.FIRE("LOOT_OPENED")
check(len(rw()) == n3, "with a wanted list, items not on it don't alert")
G.LOOT[2] = "|cffa335ee|Hitem:17774::::|h[Mark of the Chosen]|h|r"; G.NOW = G.NOW + 100; G.FIRE("LOOT_OPENED"); check(len(rw()) == n3 + 1 and "Prot BiS" in rw()[-1], "and items on it do")
pte("alerts off"); G.NOW = G.NOW + 100; n4 = len(rw()); G.FIRE("LOOT_OPENED"); check(len(rw()) == n4, "/pte alerts off silences alerts")
pte("alerts on"); pte("sound off"); s0 = len(list(G.SOUNDS.values())); G.NOW = G.NOW + 100; G.FIRE("LOOT_OPENED"); check(len(list(G.SOUNDS.values())) == s0 and len(rw()) == n4 + 1, "/pte sound off keeps the message, drops the sound")
pte("sound on")
# winning: a needed item lands in your bags -> crossed off the wanted list, listed as won, cleared after the export
pte("want"); G.PTEFrame.onSave("PTW1|17774:Prot BiS|13180:Charger material, 2 of 5")
G.CONT[3] = lua.table(); G.CONT[3][1] = lua.table(17774, 1); G.CONT[3][2] = lua.table(13180, 1); G.NOW = G.NOW + 100
G.FIRE("BAG_UPDATE_DELAYED")
wl = G.PaladinTrackerExportCharDB.wanted["items"]
check(wl[17774] is None and wl[13180] is not None, "won item crossed off the wanted list; materials stay")
won = [w.name for w in G.PaladinTrackerExportCharDB.won.values()]
wids = {w.id for w in G.PaladinTrackerExportCharDB.won.values()}
check({17774, 13180} <= wids and "Mark of the Chosen" in won, f"won list kept: {won}")
pte("")
ex = json.loads(G.EDITTEXT); WONEXPORT = G.EDITTEXT
check({17774, 13180} <= {w["id"] for w in ex["won"]}, "export includes what you won")
check(any("Won since your last export: " in c for c in chat()[-5:]), "/pte says what you won")
check(G.PaladinTrackerExportCharDB.won is None, "won list cleared after the export")
pte(""); check(json.loads(G.EDITTEXT)["won"] == [], "next export starts empty")
pte("want clear"); check("cleared" in chat()[-1], "/pte want clear")

# ---------- in-game self-test ----------
pte("test")
rep_text = G.EDITTEXT; print(rep_text)
check("Self-test" in rep_text or "self-test" in rep_text, "self-test report window")
check("FAIL" not in rep_text and "All checks passed" in chat()[-1], "self-test passes against the mock client")
pte("test alert"); check("[TEST]" in rw()[-1], "/pte test alert shows a sample alert")
# self-test catches a broken environment
saved = G.GetLootSlotLink; G.GetLootSlotLink = None
fails = lua.eval("function(ns) return (ns.selfTest('')) end")(NS)
check(fails == 1 and "1 check(s) failed" in chat()[-2] and "Loot window API" in chat()[-1], "self-test reports a missing API as a failure")
G.GetLootSlotLink = saved
print("export size KB:", round(len(EXPORT) / 1024, 1))

# ---------- import into the tracker ----------
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1440, "height": 950})
    pg.route("**/tooltips.js", lambda r: r.abort()); pg.route("**nether.wowhead.com/**", lambda r: r.abort()); pg.route("**fonts.g*/**", lambda r: r.abort())
    errors = []; pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(f"file://{ROOT}/tracker.html#/settings"); time.sleep(0.3)
    pg.fill("#gameImport", WONEXPORT); pg.click("[data-act=gameimport]"); time.sleep(0.3)
    wt = pg.locator("#ingame").inner_text()
    check("Won in game since your last export:" in wt and "Mark of the Chosen" in wt and "Marked as Have" in wt, "import summary lists what you won")
    pg.evaluate("localStorage.clear()"); pg.reload(); time.sleep(0.3)
    pg.fill("#gameImport", EXPORT); pg.click("[data-act=gameimport]"); time.sleep(0.3)
    P = pg.evaluate("JSON.parse(localStorage.getItem('wowf-paladin-progress-v1'))")
    txt = pg.locator("#ingame").inner_text()
    print(txt)
    eqr, eqp = P["equipped"].get("ret", {}), P["equipped"].get("prot", {})
    check(eqr.get("neck", {}).get("itemId") == "mark-of-fordring", "Ret set applied (Mark of Fordring in neck)")
    check(eqp.get("offhand", {}).get("gid") == 275000 and eqp.get("trinket1", {}).get("itemId") == "mark-of-the-chosen", "Prot set applied from Equipment Manager")
    check(not P["equipped"].get("aoe"), "what you're wearing not forced onto AoE (matches saved Ret set)")
    check(P["settings"]["faction"] == "A" and P["settings"]["gold"] == 451, "faction and gold set")
    st = lambda i: (P["items"].get(i) or {}).get("status")
    check(st("mark-of-fordring") == "acquired" and st("mark-of-the-chosen") == "acquired" and st("blackhand-s-breadth") == "acquired", "owned items marked Have (worn, bank, bags)")
    check(P["rq"]["in-dreams"]["state"] == "took:mark-of-fordring", "In Dreams resolved: took Mark of Fordring")
    check(st("ornate-adamantium-breastplate") == "notneeded", "other In Dreams choice marked not needed")
    check(P["rq"]["drakkisath-demise"]["state"] == "took:blackhand-s-breadth", "Drakkisath quest: reward found in bags")
    check(P["rq"]["essence-of-eranikus"]["state"] == "lost" and P["items"]["chained-essence-of-eranikus"].get("unobtainable"), "Eranikus follow-up done -> trinket gone")
    check(not (P["rq"].get("pariahs-instructions") or {}).get("state"), "not-done quest left open")
    check(P["quests"]["mount_alliance"]["steps"].get("ma0") is True, "mount step ticked from quest 1661")
    check(P["quests"]["mount_alliance"]["mats"].get("runecloth") == 45, "Runecloth count = bags 25 + bank 20")
    check("Last import" in txt and "Reward quests" in txt, "import summary shown")
    check(not errors, f"no page errors {errors}")
    # chips
    pg.goto(f"file://{ROOT}/tracker.html#/items"); time.sleep(0.3)
    check(pg.locator(".chip:has-text('In bank')").count() >= 1, "In bank chip shown")
    # re-import is idempotent; a quest going back to not done clears auto result
    pg.goto(f"file://{ROOT}/tracker.html#/settings"); time.sleep(0.3)
    e2 = json.loads(EXPORT); e2["quests"]["5944"] = False
    pg.fill("#gameImport", json.dumps(e2)); pg.click("[data-act=gameimport]"); time.sleep(0.3)
    P = pg.evaluate("JSON.parse(localStorage.getItem('wowf-paladin-progress-v1'))")
    check(not P["rq"]["in-dreams"].get("state") and st("mark-of-fordring") == "acquired", "auto result cleared when quest not done; item kept (you own it)")
    # no bank -> checkbank
    e3 = json.loads(EXPORT); e3["bank"] = None; e3["bags"] = []; e3["quests"]["5102"] = True
    pg.evaluate("localStorage.clear()"); pg.reload(); time.sleep(0.3)
    pg.fill("#gameImport", json.dumps(e3)); pg.click("[data-act=gameimport]"); time.sleep(0.3)
    P = pg.evaluate("JSON.parse(localStorage.getItem('wowf-paladin-progress-v1'))")
    check(P["rq"]["drakkisath-demise"]["state"] == "checkbank" and not (P["items"].get("mark-of-tyranny") or {}).get("unobtainable"), "without bank data: 'check bank', nothing written off")
    pg.goto(f"file://{ROOT}/tracker.html#/items"); time.sleep(0.3)
    check(pg.locator(".chip:has-text('Quest done: check bank')").count() >= 1, "check bank chip shown")
    pg.goto(f"file://{ROOT}/tracker.html#/quest-check"); time.sleep(0.3)
    check("/pte checks all of these" in pg.locator("#app").inner_text(), "quest check page points at /pte")
    pg.screenshot(path="/home/claude/tests/qcheck2.png")
    pg.goto(f"file://{ROOT}/tracker.html#/settings"); time.sleep(0.3); pg.locator("#ingame").screenshot(path="/home/claude/tests/import2.png")
    b.close()
print("\nALL PASS" if not errs else f"\n{len(errs)} FAILED"); sys.exit(1 if errs else 0)
