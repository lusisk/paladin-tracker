-- Paladin Tracker Export
-- /pte              export everything: gear sets, bags, bank, quest checks (one paste)
-- /pte save ret     remember what you're wearing as your Retribution set (also: aoe, prot)
-- /pte sets         list saved sets
-- /pte clear prot   forget a saved set
-- /pte items        export tooltips for every tracked item (rarely needed)
-- /pte want         paste the wanted list from the tracker (drop alerts)
-- /pte test         run the in-game self-test
local ADDON, NS = ...
NS = NS or {}
PaladinTrackerExportDB = PaladinTrackerExportDB or {}
PaladinTrackerExportCharDB = PaladinTrackerExportCharDB or {}

local SLOTS = {
  {1,"head"},{2,"neck"},{3,"shoulders"},{15,"back"},{5,"chest"},{9,"wrists"},{10,"hands"},{6,"waist"},
  {7,"legs"},{8,"feet"},{11,"ring1"},{12,"ring2"},{13,"trinket1"},{14,"trinket2"},{16,"weapon"},{17,"offhand"},{18,"relic"},
}
local SET_NAMES = { ret = "Retribution", aoe = "AoE farming", prot = "Protection" }
local GII = GetItemInfo or (C_Item and C_Item.GetItemInfo)

local function say(msg) DEFAULT_CHAT_FRAME:AddMessage("|cffe8b04bPaladin Tracker:|r " .. msg) end
local function after(sec, fn)
  if C_Timer and C_Timer.After then return C_Timer.After(sec, fn) end
  local f, t = CreateFrame("Frame"), 0
  f:SetScript("OnUpdate", function(self, e) t = t + e; if t >= sec then self:SetScript("OnUpdate", nil); fn() end end)
end
local function safe(fn, ...)
  if type(fn) ~= "function" then return nil end
  local r = { pcall(fn, ...) }
  if r[1] then return select(2, unpack(r)) end
end
local function ago(ts)
  if not ts then return "never" end
  local s = time() - ts
  if s < 3600 then return math.max(1, math.floor(s / 60)) .. " min ago" end
  if s < 86400 then return math.floor(s / 3600) .. " h ago" end
  return math.floor(s / 86400) .. " days ago"
end
local function idOf(link) return link and tonumber(link:match("item:(%d+)")) end
NS.say, NS.after, NS.safe, NS.ago, NS.idOf = say, after, safe, ago, idOf

-- ---------- JSON ----------
local function jstr(s)
  s = tostring(s or "")
  s = s:gsub("|c%x%x%x%x%x%x%x%x", ""):gsub("|r", ""):gsub("|T.-|t", "")
  s = s:gsub("\\", "\\\\"):gsub('"', '\\"'):gsub("\t", "\\t"):gsub("\r", ""):gsub("\n", "\\n"):gsub("%c", " ")
  return '"' .. s .. '"'
end
local function jnum(n)
  if type(n) ~= "number" or n ~= n or n == math.huge or n == -math.huge then return "null" end
  if n == math.floor(n) then return string.format("%d", n) end
  local t = string.format("%.4f", n):gsub("0+$", "")
  return t
end
local function jarr(list) local o = {} for i, v in ipairs(list) do o[i] = jstr(v) end return "[" .. table.concat(o, ",") .. "]" end

-- ---------- tooltip scanning ----------
local tip = CreateFrame("GameTooltip", "PTEScanTip", nil, "GameTooltipTemplate")
local function readTip()
  local lines = {}
  for i = 1, tip:NumLines() do
    local l, r = _G["PTEScanTipTextLeft" .. i], _G["PTEScanTipTextRight" .. i]
    local lt = l and l:GetText()
    local rt = r and r:IsShown() and r:GetText()
    if lt and lt ~= "" then
      if rt and rt ~= "" then lt = lt .. "\t" .. rt end
      lines[#lines + 1] = lt
    end
  end
  return lines
end
local function scanInventory(slot)
  tip:SetOwner(WorldFrame, "ANCHOR_NONE"); tip:ClearLines()
  tip:SetInventoryItem("player", slot)
  return readTip()
end
local function scanLink(link)
  tip:SetOwner(WorldFrame, "ANCHOR_NONE"); tip:ClearLines()
  tip:SetHyperlink(link)
  return readTip()
end
local function scanBag(bag, slot)
  tip:SetOwner(WorldFrame, "ANCHOR_NONE"); tip:ClearLines()
  if tip.SetBagItem then tip:SetBagItem(bag, slot) end
  return readTip()
end

-- ---------- containers (bags and bank) ----------
-- Works with both the modern C_Container API and the old global functions.
local function numSlots(bag)
  if C_Container and C_Container.GetContainerNumSlots then return safe(C_Container.GetContainerNumSlots, bag) or 0 end
  return safe(GetContainerNumSlots, bag) or 0
end
local function slotInfo(bag, slot)
  if C_Container and C_Container.GetContainerItemInfo then
    local i = safe(C_Container.GetContainerItemInfo, bag, slot)
    if i then return i.itemID or idOf(i.hyperlink), i.stackCount or 1, i.hyperlink end
    return nil
  end
  local _, count, _, _, _, _, link, _, _, id = safe(GetContainerItemInfo, bag, slot)
  if link then return id or idOf(link), count or 1, link end
end
local function bagList(kind)
  local out, E = {}, Enum and Enum.BagIndex
  if E then
    for k, v in pairs(E) do
      if kind == "bags" and (k == "Backpack" or k:match("^Bag_%d+$") or k == "ReagentBag" or k == "Keyring") then out[#out + 1] = v end
      if kind == "bank" and (k == "Bank" or k:match("^BankBag_%d+$") or k:match("^CharacterBankTab_%d+$") or k == "Reagentbank") then out[#out + 1] = v end
    end
  end
  if #out == 0 then
    local nb, nbank = NUM_BAG_SLOTS or 4, NUM_BANKBAGSLOTS or 6
    if kind == "bags" then for b = 0, nb do out[#out + 1] = b end; if KEYRING_CONTAINER then out[#out + 1] = KEYRING_CONTAINER end
    else out[1] = BANK_CONTAINER or -1; for b = nb + 1, nb + nbank do out[#out + 1] = b end end
  end
  table.sort(out)
  return out
end
-- returns { {id=, count=, link=, bag=, slot=}, ... } and the number of slots that exist
local function readContainers(kind)
  local items, slots = {}, 0
  for _, bag in ipairs(bagList(kind)) do
    local n = numSlots(bag)
    slots = slots + n
    for s = 1, n do
      local id, count, link = slotInfo(bag, s)
      if id then items[#items + 1] = { id = id, count = count, link = link, bag = bag, slot = s } end
    end
  end
  return items, slots
end

NS.readContainers = readContainers

-- The bank can only be read while it's open, so remember it every time you visit.
local function rememberBank()
  local items, slots = readContainers("bank")
  if slots == 0 then return end
  local keep = {}
  for i, x in ipairs(items) do keep[i] = { id = x.id, count = x.count, link = x.link } end
  PaladinTrackerExportCharDB.bank = { at = time(), items = keep }
end
local ev = CreateFrame("Frame")
local bankOpen = false
for _, e in ipairs({ "BANKFRAME_OPENED", "BANKFRAME_CLOSED", "PLAYERBANKSLOTS_CHANGED", "BAG_UPDATE_DELAYED",
                     "PLAYER_INTERACTION_MANAGER_FRAME_SHOW", "PLAYER_INTERACTION_MANAGER_FRAME_HIDE" }) do
  pcall(ev.RegisterEvent, ev, e)
end
ev:SetScript("OnEvent", function(_, e, arg)
  local banker = Enum and Enum.PlayerInteractionType and Enum.PlayerInteractionType.Banker
  if e == "BANKFRAME_OPENED" or (e == "PLAYER_INTERACTION_MANAGER_FRAME_SHOW" and banker and arg == banker) then
    bankOpen = true; after(0.5, rememberBank)
  elseif e == "BANKFRAME_CLOSED" or (e == "PLAYER_INTERACTION_MANAGER_FRAME_HIDE" and banker and arg == banker) then
    bankOpen = false
  elseif bankOpen and (e == "PLAYERBANKSLOTS_CHANGED" or e == "BAG_UPDATE_DELAYED") then
    rememberBank()
  end
end)

-- ---------- quests ----------
local function questDone(id)
  return NS.questDone(id)
end
function NS.questDone(id)
  local f = (C_QuestLog and C_QuestLog.IsQuestFlaggedCompleted) or IsQuestFlaggedCompleted
  if not f then return nil end
  local ok, r = pcall(f, id)
  if ok then return r and true or false end
end

-- quests currently in your log: { {id=, title=, complete=} }
local function questLog()
  local out = {}
  if C_QuestLog and C_QuestLog.GetNumQuestLogEntries and C_QuestLog.GetInfo then
    for i = 1, (safe(C_QuestLog.GetNumQuestLogEntries) or 0) do
      local q = safe(C_QuestLog.GetInfo, i)
      if q and not q.isHeader and q.questID and q.questID > 0 then
        local c = safe(C_QuestLog.IsComplete, q.questID)
        out[#out + 1] = { id = q.questID, title = q.title or "", complete = c and true or false }
      end
    end
  elseif GetNumQuestLogEntries and GetQuestLogTitle then
    for i = 1, (safe(GetNumQuestLogEntries) or 0) do
      local title, _, _, isHeader, _, isComplete, _, id = safe(GetQuestLogTitle, i)
      if title and not isHeader then out[#out + 1] = { id = id or 0, title = title, complete = (isComplete == 1 or isComplete == true) } end
    end
  end
  return out
end

-- reputation standing by faction ID, falling back to the name
local STANDING = { "Hated", "Hostile", "Unfriendly", "Neutral", "Friendly", "Honored", "Revered", "Exalted" }
local function repInfo(id, wantName)
  if C_Reputation and C_Reputation.GetFactionDataByID then
    local d = safe(C_Reputation.GetFactionDataByID, id)
    if d and d.name then return d.name, STANDING[d.reaction] or tostring(d.reaction), (d.currentStanding or 0) - (d.currentReactionThreshold or 0), (d.nextReactionThreshold or 0) - (d.currentReactionThreshold or 0) end
  end
  if GetFactionInfoByID then
    local name, _, standing, lo, hi, val = safe(GetFactionInfoByID, id)
    if name then return name, STANDING[standing] or tostring(standing), (val or 0) - (lo or 0), (hi or 0) - (lo or 0) end
  end
  if GetNumFactions and GetFactionInfo then
    for i = 1, (safe(GetNumFactions) or 0) do
      local name, _, standing, lo, hi, val = safe(GetFactionInfo, i)
      if name == wantName then return name, STANDING[standing] or tostring(standing), (val or 0) - (lo or 0), (hi or 0) - (lo or 0) end
    end
  end
end

-- ---------- copy window ----------
local frame
local function show(text, title, onSave)
  if not onSave then PaladinTrackerExportDB.last = text end
  if not frame then
    local ok, f = pcall(CreateFrame, "Frame", "PTEFrame", UIParent, "BasicFrameTemplateWithInset")
    if not ok or not f then f = CreateFrame("Frame", "PTEFrame", UIParent) end
    f:SetSize(620, 420); f:SetPoint("CENTER"); f:SetFrameStrata("DIALOG")
    f:EnableMouse(true); f:SetMovable(true); f:RegisterForDrag("LeftButton")
    f:SetScript("OnDragStart", f.StartMoving); f:SetScript("OnDragStop", f.StopMovingOrSizing)
    f.label = f:CreateFontString(nil, "OVERLAY", "GameFontHighlight"); f.label:SetPoint("TOPLEFT", 14, -30)
    local sf = CreateFrame("ScrollFrame", "PTEScroll", f, "UIPanelScrollFrameTemplate")
    sf:SetPoint("TOPLEFT", 12, -50); sf:SetPoint("BOTTOMRIGHT", -32, 14)
    local eb = CreateFrame("EditBox", "PTEEdit", sf)
    eb:SetMultiLine(true); eb:SetMaxLetters(0); eb:SetFontObject(ChatFontNormal); eb:SetWidth(560); eb:SetAutoFocus(true)
    eb:SetScript("OnEscapePressed", function() f:Hide() end)
    sf:SetScrollChild(eb); f.eb = eb
    if not f.CloseButton then
      local c = CreateFrame("Button", nil, f, "UIPanelCloseButton"); c:SetPoint("TOPRIGHT", 0, 0)
    end
    local sb = CreateFrame("Button", nil, f, "UIPanelButtonTemplate")
    sb:SetSize(90, 22); sb:SetPoint("TOPRIGHT", -30, -26); sb:SetText("Save")
    sb:SetScript("OnClick", function() if f.onSave then f.onSave(f.eb:GetText()); f:Hide() end end)
    f.save = sb
    frame = f
  end
  frame.onSave = onSave
  if onSave then frame.save:Show() else frame.save:Hide() end
  frame.label:SetText(onSave and (title .. ": paste with Ctrl+V, then click Save") or ((title or "Export") .. ": press Ctrl+A, then Ctrl+C, then paste into the tracker"))
  frame.eb:SetText(text or ""); frame:Show(); frame.eb:SetFocus(); if not onSave then frame.eb:HighlightText() end
end
NS.show = show

-- ---------- character ----------
local function charJson()
  local s = {}
  local function add(k, v) s[#s + 1] = jstr(k) .. ":" .. (type(v) == "string" and jstr(v) or jnum(v)) end
  add("name", UnitName("player")); add("level", UnitLevel("player"))
  add("class", select(2, UnitClass("player"))); add("race", select(2, UnitRace("player")))
  add("faction", safe(UnitFactionGroup, "player"))
  add("build", select(4, GetBuildInfo()))
  add("gold", math.floor((safe(GetMoney) or 0) / 10000))
  local names = { "str", "agi", "sta", "int", "spi" }
  for i = 1, 5 do local _, v = UnitStat("player", i); add(names[i], v) end
  local db, dm = safe(UnitDefense, "player"); if db then add("defense", db + (dm or 0)) end
  local _, eff = safe(UnitArmor, "player"); add("armor", eff)
  local b, p, n = safe(UnitAttackPower, "player"); if b then add("ap", b + (p or 0) + (n or 0)) end
  add("hit", safe(GetHitModifier)); add("spellHit", safe(GetSpellHitModifier))
  add("crit", safe(GetCritChance)); add("holyDmg", safe(GetSpellBonusDamage, 2))
  add("block", safe(GetBlockChance)); add("dodge", safe(GetDodgeChance)); add("parry", safe(GetParryChance))
  add("blockValue", safe(GetShieldBlock))
  return "{" .. table.concat(s, ",") .. "}"
end

-- ---------- gear ----------
-- one equipped item as a plain table (slot, id, name, link, tooltip lines)
NS.equippedIds = function()
  local t = {}
  for _, s in ipairs(SLOTS) do local id = GetInventoryItemID("player", s[1]); if id then t[#t + 1] = id end end
  return t
end
local function equippedNow()
  local list = {}
  for _, s in ipairs(SLOTS) do
    local id = GetInventoryItemID("player", s[1])
    if id then
      local link = GetInventoryItemLink("player", s[1]) or ""
      list[#list + 1] = { slot = s[2], id = id, name = GII(id) or "", link = link:match("item:[%-%d:]+") or "", lines = scanInventory(s[1]) }
    end
  end
  return list
end
local function gearJson(list)
  local parts = {}
  for i, x in ipairs(list) do
    parts[i] = string.format('{"slot":%s,"id":%d,"name":%s,"link":%s,"lines":%s}', jstr(x.slot), x.id, jstr(x.name), jstr(x.link), jarr(x.lines or {}))
  end
  return "[" .. table.concat(parts, ",") .. "]"
end

-- Equipment Manager sets named like "Ret", "AoE"/"Farm", "Prot"/"Tank" are read live, no swapping needed.
local function setKeyFromName(name)
  local n = (" " .. (name or ""):lower() .. " ")
  if n:find("%Wret") then return "ret" end
  if n:find("aoe") or n:find("farm") then return "aoe" end
  if n:find("%Wprot") or n:find("tank") then return "prot" end
end
local function findItem(id, bags, bank)
  for _, s in ipairs(SLOTS) do
    if GetInventoryItemID("player", s[1]) == id then
      local link = GetInventoryItemLink("player", s[1]) or ""
      return link:match("item:[%-%d:]+") or "", scanInventory(s[1])
    end
  end
  for _, x in ipairs(bags) do
    if x.id == id then return (x.link or ""):match("item:[%-%d:]+") or "", scanBag(x.bag, x.slot) end
  end
  for _, x in ipairs(bank) do
    if x.id == id and x.link then local l = x.link:match("item:[%-%d:]+") or ("item:" .. id); return l, scanLink(l) end
  end
  return "item:" .. id, scanLink("item:" .. id)
end
local function managerSets(bags, bank)
  local out = {}
  local CE = C_EquipmentSet
  if not (CE and CE.GetEquipmentSetIDs and CE.GetEquipmentSetInfo and CE.GetItemIDs) then return out end
  for _, setID in ipairs(safe(CE.GetEquipmentSetIDs) or {}) do
    local name = safe(CE.GetEquipmentSetInfo, setID)
    local key = setKeyFromName(name)
    if key and not out[key] then
      local ids, list = safe(CE.GetItemIDs, setID) or {}, {}
      for _, s in ipairs(SLOTS) do
        local id = ids[s[1]]
        if id and id > 0 then
          local link, lines = findItem(id, bags, bank)
          list[#list + 1] = { slot = s[2], id = id, name = GII(id) or "", link = link, lines = lines }
        end
      end
      out[key] = { source = "Equipment Manager set \"" .. name .. "\"", at = time(), items = list }
    end
  end
  return out
end

-- ---------- full export ----------
-- returns the export text and the chat summary lines
function NS.buildExport()
  local bags = readContainers("bags")
  local bankSnap = PaladinTrackerExportCharDB.bank
  local bank = (bankSnap and bankSnap.items) or {}
  local saved = PaladinTrackerExportCharDB.sets or {}
  local fromManager = managerSets(bags, bank)

  local setParts, summary = {}, {}
  for _, key in ipairs({ "ret", "aoe", "prot" }) do
    local s = fromManager[key] or saved[key]
    if s then
      setParts[#setParts + 1] = string.format('%s:{"source":%s,"savedAt":%s,"items":%s}', jstr(key), jstr(s.source or "saved with /pte save"), jnum(s.at), gearJson(s.items))
      summary[#summary + 1] = SET_NAMES[key] .. (fromManager[key] and " (Equipment Manager)" or " (saved " .. ago(s.at) .. ")")
    end
  end

  local function counts(list)
    local c, order, parts = {}, {}, {}
    for _, x in ipairs(list) do
      if not c[x.id] then order[#order + 1] = x.id; c[x.id] = 0 end
      c[x.id] = c[x.id] + (x.count or 1)
    end
    for i, id in ipairs(order) do parts[i] = "[" .. id .. "," .. c[id] .. "]" end
    return "[" .. table.concat(parts, ",") .. "]", #order
  end
  local bagJson, nBag = counts(bags)
  local bankJson = "null"
  if bankSnap then bankJson = '{"scannedAt":' .. jnum(bankSnap.at) .. ',"items":' .. counts(bank) .. "}" end

  local qParts, nq, nDone = {}, 0, 0
  for _, id in ipairs(PaladinTrackerQuestIDs or {}) do
    local d = questDone(id)
    if d ~= nil then
      nq = nq + 1; if d then nDone = nDone + 1 end
      qParts[#qParts + 1] = '"' .. id .. '":' .. (d and "true" or "false")
    end
  end

  local logParts = {}
  for i, q in ipairs(questLog()) do logParts[i] = string.format('{"id":%d,"title":%s,"complete":%s}', q.id, jstr(q.title), q.complete and "true" or "false") end
  local repParts = {}
  for _, r in ipairs({ { 529, "Argent Dawn" } }) do
    local name, standing, val, max = repInfo(r[1], r[2])
    if name then repParts[#repParts + 1] = string.format('"%d":{"name":%s,"standing":%s,"value":%s,"max":%s}', r[1], jstr(name), jstr(standing), jnum(val), jnum(max)) end
  end

  local wonParts, wonNames = {}, {}
  for i, w in ipairs(PaladinTrackerExportCharDB.won or {}) do
    wonParts[i] = string.format('{"id":%d,"name":%s,"at":%s}', w.id, jstr(w.name), jnum(w.at)); wonNames[i] = w.name
  end
  local wonJson = "[" .. table.concat(wonParts, ",") .. "]"

  local out = '{"pte":2,"kind":"full","exportedAt":' .. jnum(time())
    .. ',"character":' .. charJson()
    .. ',"equipped":' .. gearJson(equippedNow())
    .. ',"sets":{' .. table.concat(setParts, ",") .. "}"
    .. ',"bags":' .. bagJson
    .. ',"bank":' .. bankJson
    .. ',"quests":{' .. table.concat(qParts, ",") .. "}"
    .. ',"questLog":[' .. table.concat(logParts, ",") .. "]"
    .. ',"reps":{' .. table.concat(repParts, ",") .. "}"
    .. ',"won":' .. wonJson .. "}"
  local lines = {
    "exported what you're wearing, " .. nBag .. " different items in your bags, " .. nq .. " quest checks (" .. nDone .. " done) and " .. #logParts .. " quests in your log.",
    "Gear sets: " .. (#summary > 0 and table.concat(summary, ", ") or "none saved yet. Wear a set and type /pte save ret (or aoe, prot)."),
    bankSnap and ("Bank: as of your last visit, " .. ago(bankSnap.at) .. ".") or "Bank: not seen yet. Open your bank once, then run /pte again to include it.",
  }
  if #wonNames > 0 then lines[#lines + 1] = "Won since your last export: " .. table.concat(wonNames, ", ") .. ". The import marks them as Have." end
  return out, lines, #wonNames
end
local function exportAll()
  local out, lines = NS.buildExport()
  show(out, "Paladin Tracker export")
  for _, l in ipairs(lines) do say(l) end
  -- they're in this export now; the export text also stays saved in case you paste it later
  PaladinTrackerExportCharDB.won = nil
end

-- ---------- saved sets ----------
local function saveSet(key)
  if not SET_NAMES[key] then return say("use /pte save ret, /pte save aoe or /pte save prot.") end
  PaladinTrackerExportCharDB.sets = PaladinTrackerExportCharDB.sets or {}
  local list = equippedNow()
  PaladinTrackerExportCharDB.sets[key] = { source = "saved with /pte save", at = time(), items = list }
  say("saved " .. #list .. " items as your " .. SET_NAMES[key] .. " set. Run /pte to export everything.")
end
local function listSets()
  local sets = PaladinTrackerExportCharDB.sets or {}
  for _, key in ipairs({ "ret", "aoe", "prot" }) do
    local s = sets[key]
    say(SET_NAMES[key] .. ": " .. (s and (#s.items .. " items, saved " .. ago(s.at)) or "not saved (wear it and type /pte save " .. key .. ")"))
  end
end
local function clearSet(key)
  if PaladinTrackerExportCharDB.sets and PaladinTrackerExportCharDB.sets[key] then
    PaladinTrackerExportCharDB.sets[key] = nil; say("forgot your " .. SET_NAMES[key] .. " set.")
  else say("no saved set called " .. tostring(key) .. ".") end
end

-- ---------- item tooltips (legacy) ----------
local function exportItems()
  local ids = PaladinTrackerItemIDs or {}
  if #ids == 0 then return say("no item list found (ItemIDs.lua missing).") end
  for _, id in ipairs(ids) do
    if C_Item and C_Item.RequestLoadItemDataByID then pcall(C_Item.RequestLoadItemDataByID, id) else GII(id) end
  end
  say("loading " .. #ids .. " items from the server, a few seconds...")
  local tries = 0
  local function finish()
    tries = tries + 1
    local missing = 0
    for _, id in ipairs(ids) do if not GII(id) then missing = missing + 1 end end
    if missing > 0 and tries < 12 then return after(1, finish) end
    local parts, got = {}, 0
    for _, id in ipairs(ids) do
      local name = GII(id)
      if name then
        got = got + 1
        parts[#parts + 1] = string.format('{"id":%d,"name":%s,"lines":%s}', id, jstr(name), jarr(scanLink("item:" .. id)))
      end
    end
    show('{"pte":1,"kind":"items","exportedAt":' .. jnum(time()) .. ',"items":[' .. table.concat(parts, ",") .. "]}", "Item tooltips")
    say(got .. " of " .. #ids .. " items exported" .. (got < #ids and " (run /pte items again to retry the rest)" or "") .. ".")
  end
  after(1, finish)
end

local function help()
  say("/pte  export everything (gear sets, bags, bank, quests) for one paste")
  say("/pte want  paste your wanted list from the tracker (drop alerts)    /pte want clear")
  say("/pte alerts on|off    /pte sound on|off    /pte test  self-test    /pte test alert  sample alert")
  say("/pte save ret|aoe|prot  remember what you're wearing as that set")
  say("/pte sets  list saved sets    /pte clear ret|aoe|prot  forget one")
  say("Tip: Equipment Manager sets with Ret, AoE/Farm or Prot/Tank in the name are picked up automatically.")
end

SLASH_PALADINTRACKEREXPORT1 = "/pte"
SlashCmdList.PALADINTRACKEREXPORT = function(msg)
  msg = (msg or ""):lower():gsub("^%s+", ""):gsub("%s+$", "")
  local cmd, arg = msg:match("^(%S*)%s*(.*)$")
  if cmd == "" then exportAll()
  elseif cmd == "save" then saveSet(arg)
  elseif cmd == "sets" then listSets()
  elseif cmd == "clear" then clearSet(arg)
  elseif cmd == "items" then exportItems()
  elseif cmd == "want" and NS.wantCommand then NS.wantCommand(arg)
  elseif (cmd == "alerts" or cmd == "sound") and NS.toggle then NS.toggle(cmd, arg)
  elseif cmd == "test" and NS.selfTest then NS.selfTest(arg)
  else help() end
end
