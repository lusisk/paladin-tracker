-- Paladin Tracker: in-game self-test
-- /pte test        checks the game APIs the addon uses, fakes a drop and a pickup, and checks the export
-- /pte test alert  shows and plays a sample alert
local ADDON, NS = ...
NS = NS or {}

local function sample()
  local ids = NS.wantedIds()
  table.sort(ids)
  return ids[1]
end

function NS.selfTest(arg)
  if arg == "alert" then
    local id = sample()
    if not id then return NS.say("nothing on your list to show an alert for.") end
    NS.alert("drop", id, nil, "[TEST] This is what a real alert looks and sounds like.", true)
    return
  end

  local results, fails = {}, 0
  local function check(ok, name, detail)
    results[#results + 1] = (ok and "PASS  " or "FAIL  ") .. name .. (detail and detail ~= "" and (" (" .. detail .. ")") or "")
    if not ok then fails = fails + 1 end
  end
  local function info(name, detail) results[#results + 1] = "INFO  " .. name .. (detail and (" (" .. detail .. ")") or "") end
  local function try(name, fn)
    local ok, a, b = pcall(fn)
    if not ok then check(false, name, "error: " .. tostring(a)) else check(a, name, b) end
  end

  -- 1. game APIs the addon relies on
  check((C_Container and C_Container.GetContainerItemInfo) or GetContainerItemInfo, "Bag API available", C_Container and "C_Container" or "old API")
  check((C_QuestLog and C_QuestLog.IsQuestFlaggedCompleted) or IsQuestFlaggedCompleted, "Quest completion API available")
  check((C_QuestLog and C_QuestLog.GetInfo) or GetQuestLogTitle, "Quest log API available")
  check(GetLootSlotLink and GetNumLootItems, "Loot window API available")
  check(GetLootRollItemLink, "Group roll API available")
  check(RaidNotice_AddMessage or UIErrorsFrame, "On-screen alert available", RaidNotice_AddMessage and "raid warning" or "error frame")
  check(PlaySound, "Sound available")
  check(type(PaladinTrackerExportDB) == "table" and type(PaladinTrackerExportCharDB) == "table", "Saved data loaded")

  -- 2. data files
  local nInfo = 0; for _ in pairs(PaladinTrackerItemInfo or {}) do nInfo = nInfo + 1 end
  check(nInfo > 0, "Item labels loaded", nInfo .. " items")
  check(#(PaladinTrackerQuestIDs or {}) > 0, "Quest list loaded", #(PaladinTrackerQuestIDs or {}) .. " quests")
  local w = PaladinTrackerExportCharDB and PaladinTrackerExportCharDB.wanted
  if w and w.items then local n = 0; for _ in pairs(w.items) do n = n + 1 end; info("Wanted list from the tracker", n .. " items, saved " .. NS.ago(w.at))
  else info("No wanted list yet", "alerts cover every tracked item. Paste one with /pte want") end
  local s = PaladinTrackerExportCharDB and PaladinTrackerExportCharDB.alerts or {}
  info("Alerts " .. (s.on == false and "OFF" or "on") .. ", sound " .. (s.sound == false and "OFF" or "on"))

  -- 3. reading your character
  try("Bags can be read", function() local items, slots = NS.readContainers("bags"); return slots > 0, slots .. " slots, " .. #items .. " stacks" end)
  try("Quest completion check answers", function() local d = NS.questDone(1661); return d ~= nil, "Summon Warhorse: " .. tostring(d) end)

  -- 4. simulated drop: an item you need appears in a loot window
  local id = sample()
  if id then
    local before = #NS.alertLog
    local s0 = PaladinTrackerExportCharDB.alerts and PaladinTrackerExportCharDB.alerts.on
    try("Drop alert fires for an item you need", function()
      NS.checkLink("item:" .. id, "drop", "[TEST] simulated drop.", true)
      local last = NS.alertLog[#NS.alertLog]
      return #NS.alertLog == before + 1 and last.id == id, last and last.text:gsub("|c%x%x%x%x%x%x%x%x", ""):gsub("|r", "")
    end)
    try("No alert for an item you don't need", function()
      local n = #NS.alertLog
      NS.checkLink("item:2589", "drop", "[TEST]", true) -- Linen Cloth
      return #NS.alertLog == n
    end)
    -- 5. simulated pickup: the count of a needed item goes up
    try("Pickup is detected", function()
      local up = NS.diffCounts({ [id] = 0 }, { [id] = 1 })
      local none = NS.diffCounts({ [id] = 2 }, { [id] = 1 })
      return #up == 1 and up[1] == id and #none == 0
    end)
    try("Pickup alert fires", function()
      local n = #NS.alertLog
      NS.alert("got", id, nil, "[TEST] simulated pickup.", true)
      return #NS.alertLog == n + 1 and NS.alertLog[#NS.alertLog].kind == "got"
    end)
  else
    check(false, "Simulated drop", "no item on your list to test with")
  end

  -- 6. the export the tracker imports
  try("Export builds", function()
    local out = NS.buildExport()
    local opens, closes = select(2, out:gsub("{", "")), select(2, out:gsub("}", ""))
    local ok = out:sub(1, 19) == '{"pte":2,"kind":"fu' and out:sub(-1) == "}" and out:find('"questLog":', 1, true) and out:find('"bags":', 1, true)
    return ok and opens == closes, math.floor(#out / 102.4) / 10 .. " KB"
  end)

  local head = fails == 0 and "|cff46c17bAll checks passed.|r" or ("|cffe5616b" .. fails .. " check(s) failed.|r Send me the report from the window.")
  NS.say("self-test: " .. head)
  for _, l in ipairs(results) do if l:find("^FAIL") then NS.say(l) end end
  local build = select(4, GetBuildInfo())
  NS.show("Paladin Tracker self-test, interface " .. tostring(build) .. "\n" .. table.concat(results, "\n"), "Self-test report")
  return fails, results
end
