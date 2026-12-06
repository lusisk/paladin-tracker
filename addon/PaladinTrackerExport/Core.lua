-- Paladin Tracker Export
-- /pte        export equipped gear + character sheet
-- /pte items  export tooltips for every item in the tracker database (takes a few seconds)
local ADDON = ...
PaladinTrackerExportDB = PaladinTrackerExportDB or {}

local SLOTS = {
  {1,"head"},{2,"neck"},{3,"shoulders"},{15,"back"},{5,"chest"},{9,"wrists"},{10,"hands"},{6,"waist"},
  {7,"legs"},{8,"feet"},{11,"ring1"},{12,"ring2"},{13,"trinket1"},{14,"trinket2"},{16,"weapon"},{17,"offhand"},{18,"relic"},
}
local GII = GetItemInfo or (C_Item and C_Item.GetItemInfo)

local function say(msg) DEFAULT_CHAT_FRAME:AddMessage("|cffe8b04bPaladin Tracker Export:|r " .. msg) end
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
local function scanItem(id)
  tip:SetOwner(WorldFrame, "ANCHOR_NONE"); tip:ClearLines()
  tip:SetHyperlink("item:" .. id)
  return readTip()
end

-- ---------- copy window ----------
local frame
local function show(text, title)
  PaladinTrackerExportDB.last = text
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
    frame = f
  end
  frame.label:SetText((title or "Export") .. ": press Ctrl+A, then Ctrl+C, then paste into the tracker")
  frame.eb:SetText(text); frame:Show(); frame.eb:SetFocus(); frame.eb:HighlightText()
end

-- ---------- exports ----------
local function charJson()
  local s = {}
  local function add(k, v) s[#s + 1] = jstr(k) .. ":" .. (type(v) == "string" and jstr(v) or jnum(v)) end
  add("name", UnitName("player")); add("level", UnitLevel("player"))
  add("class", select(2, UnitClass("player"))); add("race", select(2, UnitRace("player")))
  add("build", select(4, GetBuildInfo()))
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

local function exportEquipped()
  local parts = {}
  for _, s in ipairs(SLOTS) do
    local id = GetInventoryItemID("player", s[1])
    if id then
      local link = GetInventoryItemLink("player", s[1]) or ""
      local name = GII(id) or ""
      parts[#parts + 1] = string.format('{"slot":%s,"id":%d,"name":%s,"link":%s,"lines":%s}',
        jstr(s[2]), id, jstr(name), jstr(link:match("item:[%-%d:]+") or ""), jarr(scanInventory(s[1])))
    end
  end
  local out = '{"pte":1,"kind":"equipped","exportedAt":' .. jnum(time()) .. ',"character":' .. charJson() .. ',"equipped":[' .. table.concat(parts, ",") .. "]}"
  show(out, "Equipped gear")
  say("exported " .. #parts .. " equipped items. Tip: remove buffs first so the character sheet values are clean.")
end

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
        parts[#parts + 1] = string.format('{"id":%d,"name":%s,"lines":%s}', id, jstr(name), jarr(scanItem(id)))
      end
    end
    show('{"pte":1,"kind":"items","exportedAt":' .. jnum(time()) .. ',"items":[' .. table.concat(parts, ",") .. "]}", "Item tooltips")
    say(got .. " of " .. #ids .. " items exported" .. (got < #ids and " (run /pte items again to retry the rest)" or "") .. ".")
  end
  after(1, finish)
end

SLASH_PALADINTRACKEREXPORT1 = "/pte"
SlashCmdList.PALADINTRACKEREXPORT = function(msg)
  msg = (msg or ""):lower():gsub("^%s+", ""):gsub("%s+$", "")
  if msg == "items" then exportItems() else exportEquipped() end
end
