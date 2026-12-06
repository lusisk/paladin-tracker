-- Paladin Tracker: drop and pickup alerts
-- Fires when an item you need shows up in a loot window, a group roll or a boss drop,
-- and when one lands in your bags (loot, quest reward, mail, Auction House, trade).
local ADDON, NS = ...
NS = NS or {}

local function cdb() PaladinTrackerExportCharDB = PaladinTrackerExportCharDB or {}; return PaladinTrackerExportCharDB end
local function settings()
  local db = cdb(); db.alerts = db.alerts or {}
  if db.alerts.on == nil then db.alerts.on = true end
  if db.alerts.sound == nil then db.alerts.sound = true end
  return db.alerts
end

-- ---------- what counts as wanted ----------
-- With a wanted list from the tracker: only those items. Without one: every tracked item for your faction.
local function myFaction()
  local f = NS.safe(UnitFactionGroup, "player")
  return f == "Alliance" and "A" or f == "Horde" and "H" or nil
end
function NS.wantedLabel(id)
  if not id then return nil end
  local w = cdb().wanted
  if w and w.items then return w.items[id] end
  local info = PaladinTrackerItemInfo and PaladinTrackerItemInfo[id]
  if not info then return nil end
  local f = myFaction()
  if info.f ~= "both" and f and info.f ~= f then return nil end
  return info.r ~= "" and info.r or "on your list"
end
function NS.wantedIds()
  local ids, w = {}, cdb().wanted
  if w and w.items then for id in pairs(w.items) do ids[#ids + 1] = id end
  elseif PaladinTrackerItemInfo then for id in pairs(PaladinTrackerItemInfo) do if NS.wantedLabel(id) then ids[#ids + 1] = id end end end
  return ids
end

-- ---------- showing an alert ----------
NS.alertLog = {}
local recent = {}
local function itemText(id, link)
  if link and link:find("|H") then return link end
  local info = PaladinTrackerItemInfo and PaladinTrackerItemInfo[id]
  return "[" .. ((info and info.n) or ("item " .. id)) .. "]"
end
-- kind: "drop" (seen on a boss or in a roll) or "got" (now in your bags)
function NS.alert(kind, id, link, extra, force)
  local s = settings()
  local label = NS.wantedLabel(id)
  if not label then return false end
  local key = kind .. ":" .. id
  local now = (GetTime and GetTime()) or time()
  if not force and recent[key] and now - recent[key] < 30 then return false end
  recent[key] = now
  local head = kind == "got" and "|cff46c17bGot it:|r " or "|cffe8b04bNeeded drop:|r "
  local text = head .. itemText(id, link) .. " (" .. label .. ")" .. (extra and extra ~= "" and (" " .. extra) or "")
  NS.alertLog[#NS.alertLog + 1] = { kind = kind, id = id, text = text, at = now }
  if not s.on and not force then return true end
  NS.say(text .. (kind == "got" and " Run /pte and import to update the tracker." or ""))
  if RaidNotice_AddMessage and RaidWarningFrame then
    pcall(RaidNotice_AddMessage, RaidWarningFrame, (text:gsub("|c%x%x%x%x%x%x%x%x", ""):gsub("|r", "")), (ChatTypeInfo and ChatTypeInfo["RAID_WARNING"]) or { r = 1, g = 0.8, b = 0.3 })
  elseif UIErrorsFrame then
    pcall(UIErrorsFrame.AddMessage, UIErrorsFrame, text, 1, 0.8, 0.3)
  end
  if s.sound and PlaySound then
    pcall(PlaySound, (SOUNDKIT and SOUNDKIT.RAID_WARNING) or 8959, "Master")
  end
  return true
end
function NS.checkLink(link, kind, extra, force)
  local id = NS.idOf(link)
  if id then return NS.alert(kind, id, link, extra, force) end
  return false
end

-- ---------- pickups: count wanted items in bags + equipped and alert on increases ----------
local baseline
function NS.countWanted()
  local counts, want = {}, {}
  for _, id in ipairs(NS.wantedIds()) do want[id] = true end
  for _, x in ipairs((NS.readContainers("bags"))) do if want[x.id] then counts[x.id] = (counts[x.id] or 0) + (x.count or 1) end end
  for _, id in ipairs(NS.equippedIds()) do if want[id] then counts[id] = (counts[id] or 0) + 1 end end
  return counts
end
-- ids whose count went up between two snapshots
function NS.diffCounts(old, new)
  local up = {}
  for id, n in pairs(new) do if n > (old[id] or 0) then up[#up + 1] = id end end
  table.sort(up)
  return up
end
-- Something you needed is now yours: remember it for the next export, and cross it off the wanted list
-- (materials stay on it, since you usually need several).
function NS.won(id, link)
  local db = cdb()
  db.won = db.won or {}
  for _, w in ipairs(db.won) do if w.id == id then return end end
  local info = PaladinTrackerItemInfo and PaladinTrackerItemInfo[id]
  local name = (link and link:match("%[(.-)%]")) or (info and info.n) or NS.safe(GetItemInfo, id) or ("item " .. id)
  db.won[#db.won + 1] = { id = id, name = name, at = time() }
  local w = db.wanted
  if w and w.items and w.items[id] and not w.items[id]:find("material") then w.items[id] = nil end
end
local function checkBags()
  local now = NS.countWanted()
  if baseline then for _, id in ipairs(NS.diffCounts(baseline, now)) do if NS.alert("got", id) then NS.won(id) end end end
  baseline = now
end
NS.resetBaseline = function() baseline = NS.countWanted() end

-- ---------- events ----------
local ev = CreateFrame("Frame")
for _, e in ipairs({ "PLAYER_ENTERING_WORLD", "LOOT_OPENED", "LOOT_READY", "START_LOOT_ROLL", "ENCOUNTER_LOOT_RECEIVED", "CHAT_MSG_LOOT", "BAG_UPDATE_DELAYED" }) do
  pcall(ev.RegisterEvent, ev, e)
end
NS.alertEvents = ev
ev:SetScript("OnEvent", function(_, e, a1, a2, a3, a4, a5)
  if e == "PLAYER_ENTERING_WORLD" then
    NS.after(2, NS.resetBaseline)
  elseif e == "LOOT_OPENED" or e == "LOOT_READY" then
    for i = 1, (NS.safe(GetNumLootItems) or 0) do
      local link = NS.safe(GetLootSlotLink, i)
      if link then NS.checkLink(link, "drop", "is in the loot window.") end
    end
  elseif e == "START_LOOT_ROLL" then
    local link = NS.safe(GetLootRollItemLink, a1)
    if link then NS.checkLink(link, "drop", "is up for a roll.") end
  elseif e == "ENCOUNTER_LOOT_RECEIVED" then
    -- encounterID, itemID, itemLink, quantity, playerName
    local me = NS.safe(UnitName, "player")
    if a5 and a5 ~= me then NS.alert("drop", a2, a3, "went to " .. a5 .. ".") end
  elseif e == "CHAT_MSG_LOOT" then
    -- someone else looting it ("Name receives loot: [item]"); your own loot is caught by the bag check
    if type(a1) == "string" and not a1:find("^You ") then
      local who = a1:match("^(%S+) receive") or a1:match("^(%S+) won")
      for link in a1:gmatch("|H(item:[%-%d:]+)|h") do NS.checkLink(link, "drop", who and ("went to " .. who .. ".") or "") end
    end
  elseif e == "BAG_UPDATE_DELAYED" then
    checkBags()
  end
end)

-- ---------- commands ----------
-- Wanted list format from the tracker: PTW1|<itemId>:<label>|<itemId>:<label>...
function NS.parseWanted(text)
  text = (text or ""):gsub("%s+", " "):gsub("^ ", ""):gsub(" $", "")
  if not text:find("^PTW1|") then return nil, "That isn't a wanted list. In the tracker: Settings and data, Copy wanted list for the addon." end
  local items, n = {}, 0
  for part in text:sub(6):gmatch("[^|]+") do
    local id, label = part:match("^(%d+):(.*)$")
    if id then items[tonumber(id)] = (label ~= "" and label or "on your list"); n = n + 1 end
  end
  return items, n
end
function NS.wantCommand(arg)
  if arg == "clear" then
    cdb().wanted = nil; NS.resetBaseline()
    return NS.say("wanted list cleared. Alerts now fire for every tracked item.")
  end
  NS.show("", "Wanted list from the tracker", function(text)
    local items, n = NS.parseWanted(text)
    if not items then return NS.say(n) end
    cdb().wanted = { at = time(), items = items }
    NS.resetBaseline()
    NS.say("saved " .. n .. " items you still need. Alerts now only fire for these. /pte test to check it works.")
  end)
end
function NS.toggle(which, arg)
  local s = settings()
  local key = which == "alerts" and "on" or "sound"
  if arg == "on" then s[key] = true elseif arg == "off" then s[key] = false else s[key] = not s[key] end
  NS.say((which == "alerts" and "alerts " or "alert sound ") .. (s[key] and "on" or "off") .. ".")
end
