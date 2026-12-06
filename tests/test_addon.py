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
CHAT = {}; EDITTEXT = nil; EVENTS = {}; HANDLER = nil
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
  o.RegisterEvent = function(self, e) if e:match("^PLAYER_INTERACTION") then error("unknown event") end EVENTS[e] = true end
  o.SetScript = function(self, k, fn) if k == "OnEvent" then HANDLER = fn end end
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
''')
for f in ["ItemIDs.lua", "QuestIDs.lua"]:
    lua.execute(open(f"{ROOT}/addon/PaladinTrackerExport/{f}").read())
lua.execute(open(f"{ROOT}/addon/PaladinTrackerExport/Core.lua").read().replace("local ADDON = ...", "local ADDON = 'PaladinTrackerExport'"))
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
G.BANKOPEN = True; G.HANDLER(None, "BANKFRAME_OPENED"); G.RUN_TIMERS(); G.BANKOPEN = False
G.HANDLER(None, "BANKFRAME_CLOSED")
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
pte("help"); check(chat()[-4].startswith("|cffe8b04bPaladin Tracker:|r /pte  export everything"), "help text")
print("export size KB:", round(len(EXPORT) / 1024, 1))

# ---------- import into the tracker ----------
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1440, "height": 950})
    pg.route("**/tooltips.js", lambda r: r.abort()); pg.route("**nether.wowhead.com/**", lambda r: r.abort()); pg.route("**fonts.g*/**", lambda r: r.abort())
    errors = []; pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(f"file://{ROOT}/tracker.html#/settings"); time.sleep(0.3)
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
