"""Generates items.json (the researched database) for the WoW Forever Paladin tracker.
Edit the data below, then run:  python3 build/build_db.py
Every entry records which source(s) state it and how well it is verified.
"""
import json, re, os

WH = "https://www.wowhead.com/forever/item={}"
def wh_search(name):
    return "https://www.wowhead.com/forever/search?q=" + name.replace(" ", "+").replace("'", "%27")

SOURCES = {
    "CC_RET":  {"title": "ConquestCapped: Retribution Paladin Pre-Raid BiS (updated 1 Dec 2026)", "url": "https://conquestcapped.com/guides/wow-forever/wow-forever-retribution-paladin-bis/"},
    "CC_PROT": {"title": "ConquestCapped: Protection Paladin Pre-Raid BiS (updated 1 Dec 2026)", "url": "https://conquestcapped.com/guides/wow-forever/wow-forever-protection-paladin-bis/"},
    "CC_AOE":  {"title": "ConquestCapped: Paladin AoE Farming Gear (updated 3 Dec 2026)", "url": "https://conquestcapped.com/guides/wow-forever/paladin-aoe-farming-gear/"},
    "CC_MOUNT":{"title": "ConquestCapped: Paladin Mount Guide", "url": "https://conquestcapped.com/guides/wow-forever/wow-forever-paladin-mount/"},
    "CC_T05":  {"title": "ConquestCapped: Tier 0.5 Questline", "url": "https://conquestcapped.com/guides/wow-forever/wow-forever-tier-0-5-questline/"},
    "CC_TUR":  {"title": "ConquestCapped: Tarnished Undermine Real", "url": "https://conquestcapped.com/guides/wow-forever/wow-forever-tarnished-undermine-real/"},
    "LEP_T0":  {"title": "Leprestore: WoW Forever Tier 0 farming guide (Lightforge sources)", "url": "https://leprestore.com/guides/world-of-warcraft-forever/wow-forever-tier-0-dungeon-set-farming-guide/"},
    "WT_T05":  {"title": "Warcraft Tavern: WoW Forever Tier 0.5 quests", "url": "https://www.warcrafttavern.com/forever/guides/dungeon-set-2-quests/"},
    "WIKI_IND": {"title": "Warcraft Wiki: In Dreams (reward choice)", "url": "https://warcraft.wiki.gg/wiki/In_Dreams"},
    "WIKI_GDD": {"title": "Warcraft Wiki: General Drakkisath's Demise", "url": "https://warcraft.wiki.gg/wiki/General_Drakkisath%27s_Demise"},
    "WIKI_WWD": {"title": "Warcraft Wiki: Work Well Done (Forever)", "url": "https://warcraft.wiki.gg/wiki/Work_Well_Done"},
    "WIKI_GFL": {"title": "Warcraft Wiki: Greater Friend of the Library", "url": "https://warcraft.wiki.gg/wiki/Greater_Friend_of_the_Library"},
    "WIKI_EOE": {"title": "Warcraft Wiki: The Essence of Eranikus", "url": "https://warcraft.wiki.gg/wiki/The_Essence_of_Eranikus"},
    "WIKI_FV":  {"title": "Warcraft Wiki: Falrin's Vendetta", "url": "https://warcraft.wiki.gg/wiki/Falrin%27s_Vendetta"},
    "WIKI_ACT": {"title": "Warcraft Wiki: The Active Agent", "url": "https://warcraft.wiki.gg/wiki/The_Active_Agent"},
    "CDB": {"title": "classicdb.ch (Classic quest IDs)", "url": "https://classicdb.ch/"},
    "API_QC": {"title": "Warcraft Wiki: C_QuestLog.IsQuestFlaggedCompleted", "url": "https://warcraft.wiki.gg/wiki/API_C_QuestLog.IsQuestFlaggedCompleted"},
    "RFK_Q": {"title": "Mobalytics: WoW Forever Razorfen Kraul quest loot", "url": "https://mobalytics.gg/wow-forever/dungeons/razorfen-kraul-guide"},
    "METHOD_TUR": {"title": "Method.gg: Tarnished Undermine Reals (vendor location)", "url": "https://www.method.gg/wow-forever/tarnished-undermine-reals-in-wow-forever-how-to-farm-them-and-all-items"},
}

ITEMS = []
def I(name, slot, profiles, pri, group, stype, how, *, wid=None, boss=None, drop=None,
      stats=None, why=None, notes=None, faction="both", ver="guide", src=None,
      avail=None, cost=None, hit=None, defense=None, bv=None):
    iid = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    ITEMS.append({
        "id": iid, "name": name, "slot": slot, "profiles": profiles, "priority": pri,
        "source": {"group": group, "type": stype, "boss": boss, "how": how, "dropType": drop or "unknown"},
        "stats": stats or "Not listed in the guides. Check the in-game tooltip.",
        "why": why or "", "notes": notes or "", "faction": faction, "verification": ver,
        "sources": src or [], "availableNow": avail or "Level 60 dungeon content",
        "cost": cost, "hit": hit, "defense": defense, "blockValue": bv,
        "wowheadId": wid, "link": WH.format(wid) if wid else wh_search(name),
    })

R, P, A = "CC_RET", "CC_PROT", "CC_AOE"
STRAT, SCHOLO, UBRS, LBRS, DM, BRD = "Stratholme", "Scholomance", "Upper Blackrock Spire", "Lower Blackrock Spire", "Dire Maul", "Blackrock Depths"
PIX, T05, BS, LW, ENCH = "Pix Xizzix (Tarnished Undermine Reals)", "Tier 0.5 questline", "Blacksmithing", "Leatherworking", "Enchanting"
AH, PVP, REP, WQ = "World drop / Auction House", "PvP (battleground reputation)", "Reputation vendor", "Open-world quest"
KROL, ALCAZ = "Krol'dok Stronghold", "Alcaz Prison"
PIX_AV = "Requires level 60 (Pix Xizzix items) plus Reals from level 55+ dungeon bosses"

# ---------------------------------------------------------------- Tier 0 (prerequisites for Tier 0.5)
T0 = "Lightforge (Tier 0) is handed in during the Tier 0.5 questline. You need the piece, not to wear it."
LF_HANDIN = {"Lightforge Bracers": "t1", "Lightforge Belt": "t8", "Lightforge Gauntlets": "t8", "Lightforge Boots": "t17",
             "Lightforge Legplates": "t17", "Lightforge Spaulders": "t17", "Lightforge Helm": "t29", "Lightforge Breastplate": "t29"}
for nm, sl, grp, bs, dt, stage in [
    ("Lightforge Bracers", "Wrists", SCHOLO, "Dungeon trash", "Random BoE trash drop", "Stage 1 (starts the chain)"),
    ("Lightforge Belt", "Waist", STRAT, "Dungeon trash", "Random BoE trash drop", "Stage 2"),
    ("Lightforge Gauntlets", "Hands", STRAT, "Timmy the Cruel (Main Gate / Live)", "Boss drop, BoE", "Stage 2"),
    ("Lightforge Boots", "Feet", STRAT, "Balnazzar (Main Gate / Live)", "Boss drop, BoP", "Stage 3"),
    ("Lightforge Legplates", "Legs", STRAT, "Baron Rivendare (Service Gate / Undead)", "Boss drop, BoP", "Stage 3"),
    ("Lightforge Spaulders", "Shoulders", UBRS, "The Beast", "Boss drop, BoP", "Stage 3"),
    ("Lightforge Helm", "Head", SCHOLO, "Darkmaster Gandling", "Boss drop, BoP", "Stage 4"),
    ("Lightforge Breastplate", "Chest", UBRS, "General Drakkisath", "Boss drop, BoP", "Stage 4"),
]:
    I(nm, sl, {"ret": "prereq", "prot": "spare"}, "Critical", grp, "dungeon",
      f"Drops in {grp}. Handed in at Tier 0.5 {stage}.", boss=bs, drop=dt,
      why=T0 + " You do the chain once and pick the Retribution version. A second copy is only worth keeping to wear on Protection (rec).",
      notes="BoE pieces (bracers, belt, gauntlets) can also be bought on the Auction House. Price unknown; check in-game. Drop rates for Forever are not published.",
      ver="verified", src=["LEP_T0", "CC_T05"], avail="Yes (group, level 58+). Tier 0.5 chain starts at 58 with the bracers.")

# ---------------------------------------------------------------- Soulforge (Tier 0.5)
SF_SET = "Set (Forever): 2 pc 8 all resist; 3 pc 8 mp5; 4 pc proc up to 65 spell damage for 10s; 5 pc 7% silence on harmful spells (60s ICD); 6 pc 23 spell damage."
SF_HOW = "Tier 0.5 questline (Deliana, Ironforge / Mokvar, Orgrimmar). Pick the {v} version at the hand-in. Other spec versions are sold by Deliana/Mokvar after the chain (price not published)."
for nm, sl, stage, extra in [
    ("Soulforge Bracers", "Wrists", "Stage 1: An Earnest Proposition", ""),
    ("Soulforge Belt", "Waist", "Stage 2: Just Compensation", "Only Retribution Soulforge piece with hit (1%)."),
    ("Soulforge Gauntlets", "Hands", "Stage 2: Just Compensation", ""),
    ("Soulforge Warboots", "Feet", "Stage 3: Anthion's Parting Words", ""),
    ("Soulforge Legplates", "Legs", "Stage 3: Anthion's Parting Words", ""),
    ("Soulforge Spaulders", "Shoulders", "Stage 3: Anthion's Parting Words", "Reduces chance to be dodged or parried by 1%."),
    ("Soulforge Greathelm", "Head", "Stage 4: Saving the Best for Last", ""),
    ("Soulforge Breastplate", "Chest", "Stage 4: Saving the Best for Last", ""),
]:
    wid = {"Soulforge Bracers": 226970, "Soulforge Belt": 226971, "Soulforge Gauntlets": 226975, "Soulforge Warboots": 226974,
           "Soulforge Legplates": 226972, "Soulforge Spaulders": 226969, "Soulforge Greathelm": 226976, "Soulforge Breastplate": 226973}[nm]
    role = "realistic" if nm in ("Soulforge Gauntlets", "Soulforge Legplates") else "bis"
    I(nm, sl, {"ret": role}, "Critical", T05, "questline", SF_HOW.format(v="Retribution") + f" Received at {stage}.",
      wid=wid, boss="Quest reward (choice per spec)", drop="Guaranteed quest reward",
      stats="Retribution version has Strength (only Ret pieces do). " + extra + " " + SF_SET,
      why="Core of the Retribution pre-raid set; the 6-piece bonus and Strength make the set the guide's default in 6 of 16 slots.",
      notes="Share names with the original-game Soulforge items: use the Forever links with the Paladin requirement.",
      ver="verified", src=[R, "CC_T05"], avail="Chain starts at level 58; most steps need level 60 group content.",
      hit=1 if nm == "Soulforge Belt" else None)

for nm, sl, stage, d, wid, role in [
    ("Soulforge Wristguards", "Wrists", "Stage 1", 3, 226985, "bis"),
    ("Soulforge Waistguard", "Waist", "Stage 2", 3, 226986, "realistic"),
    ("Soulforge Handguards", "Hands", "Stage 2", 5, 226990, "bis"),
    ("Soulforge Sabatons", "Feet", "Stage 3", 3, 226991, "bis"),
    ("Soulforge Legguards", "Legs", "Stage 3", 9, 226988, "bis"),
    ("Soulforge Pauldrons", "Shoulders", "Stage 3", 5, 226987, "realistic"),
    ("Soulforge Faceguard", "Head", "Stage 4", 4, 226989, "bis"),
    ("Soulforge Chestguards", "Chest", "Stage 4", 5, 226992, "bis"),
]:
    st = f"{d} Defense." + (" 1.2% Expertise." if nm == "Soulforge Chestguards" else "") + " " + SF_SET
    I(nm, sl, {"prot": role}, "Medium", T05, "questline",
      SF_HOW.format(v="Protection") + f" ({stage}). Because Retribution is your main spec, plan to pick Ret pieces in the chain and buy these from Deliana/Mokvar afterwards.",
      wid=wid, boss="Quest reward or post-chain vendor", drop="Quest reward / vendor (vendor price unpublished)",
      stats=st, defense=d, ver="verified", src=[P, "CC_T05"],
      why="Protection pre-raid core with Defense and the 6-piece spell damage bonus that powers Holy Shield/Consecration threat.",
      notes="You only get ONE version per hand-in. Buying the second version from the vendor: cost not published. Check in-game.",
      avail="After the full Tier 0.5 chain (vendor) or by choosing Prot at hand-in.")

# ---------------------------------------------------------------- RETRIBUTION
I("Mark of Fordring", "Neck", {"ret": "bis"}, "High", WQ, "quest", "Quest 'In Dreams', Western Plaguelands (end of the Scarlet/Plaguelands chain).",
  wid=15411, drop="Quest reward (choice)", src=[R], avail="Yes (quest chain, group for Scholomance steps in Classic; check Forever).",
  why="BiS and realistic neck for Retribution.",
  notes="CONFLICT (derived from both guides): the Protection guide lists Ornate Adamantium Breastplate from the same quest 'In Dreams'. Quest rewards are usually a single choice, so you likely cannot have both. Ret priority: take Mark of Fordring.")
I("Beads of Ogre Might", "Neck", {"ret": "swap"}, "Medium", T05, "questline", "Falrin's Vendetta (Dire Maul library, Tier 0.5 step 14): choose Beads of Ogre Might or Beads of Ogre Mojo.",
  drop="Quest reward (choice)", hit=1, stats="+1% hit (per Ret guide).", src=[R, "CC_T05"], ver="verified",
  why="Hit swap if you are under the cap. You get it for free on the Tier 0.5 chain.",
  notes="Same choice as Beads of Ogre Mojo (Protection alternative). Ret priority: take Might.")
I("Amulet of the Darkmoon", "Neck", {"ret": "alt"}, "Low", "Darkmoon Faire", "vendor", "Listed as an alternative in the Ret guide. Source not stated; in Classic it was a Darkmoon Faire card-deck reward (unverified for Forever).", ver="unverified", src=[R])
I("Star of Mystaria", "Neck", {"ret": "alt"}, "Low", SCHOLO, "quest", "Listed as an alternative. Source not stated in the guide (Classic: Scholomance quest 'The Lich, Ras Frostwhisper'; unverified for Forever).", ver="unverified", src=[R])
I("Pendant of Celerity", "Neck", {"ret": "alt"}, "Low", AH, "world", "Listed as an alternative. Source not stated in the guide.", ver="unverified", src=[R])

I("Lionheart Helm", "Head", {"ret": "alt"}, "Low", BS, "crafted", "Blacksmithing plans (very rare). Ret guide is inconsistent: text says plans drop from Smolderthorn Headhunters (LBRS), table says Blacksmithing.",
  wid=12640, hit=2, stats="2% hit.", drop="Very rare plans", ver="guide", src=[R], avail="Very hard (rare plans).",
  why="Strongest non-set helm but the plans are very rare; would break the Soulforge set bonus.")
I("Stalwart Helm", "Head", {"ret": "alt", "prot": "alt"}, "Medium", BS, "crafted", "Blacksmithing. Plans drop from Bloodaxe Veteran in Lower Blackrock Spire (about 4.85% per the Ret guide).",
  wid=250599, hit=2, stats="2% hit.", drop="Plans: ~4.85% from Bloodaxe Veteran (guide figure)", src=[R, P],
  why="Shared hit option for both specs if you are short on hit. Plans item: wowhead item 251451.",
  notes="Costs a Soulforge set piece in either spec.")
I("Mask of the Unforgiven", "Head", {"ret": "swap"}, "Low", STRAT, "dungeon", "Listed as a hit swap; source not stated in the guide (Classic: Timmy the Cruel, Stratholme; unverified for Forever).", hit=2, stats="2% hit.", ver="unverified", src=[R])
I("Scarlet Executioner's Guise", "Head", {"ret": "alt"}, "Low", "Unknown", "unknown", "Listed as an alternative; source not stated. Likely a Forever addition. Check the database.", ver="unverified", src=[R])
I("Eye of Rend", "Head", {"ret": "alt"}, "Low", UBRS, "dungeon", "Listed as an alternative; source not stated (Classic: Warchief Rend Blackhand, UBRS; unverified for Forever).", ver="unverified", src=[R])

I("Highlander's Lamellar Spaulders", "Shoulders", {"ret": "alt"}, "Low", PVP, "pvp", "Arathi Basin reputation, Exalted.", faction="A", src=[R], why="No spell damage or set bonus.", avail="Long-term (Exalted AB rep).")
I("Defiler's Lamellar Spaulders", "Shoulders", {"ret": "alt"}, "Low", PVP, "pvp", "Arathi Basin reputation, Exalted.", faction="H", src=[R], why="No spell damage or set bonus.", avail="Long-term (Exalted AB rep).")
I("Truestrike Shoulders", "Shoulders", {"ret": "swap"}, "Low", "Unknown", "unknown", "Listed as a hit swap; source not stated in the guide.", hit=1.5, stats="1.5% hit.", ver="unverified", src=[R])

I("Arcanoweave Cloak", "Back", {"ret": "bis", "prot": "alt"}, "Critical", PIX, "currency", "Pix Xizzix, Booty Bay: 75 Tarnished Undermine Reals.",
  wid=272411, hit=1, stats="+8 Int, +1% hit, +16 spell damage.", cost="75 Reals", drop="Vendor (currency)", src=[R, P, "CC_TUR"], ver="verified",
  why="Ret BiS back and a Protection hit option. The Ret guide says to buy it first.", avail=PIX_AV)
I("Howler's Furs", "Back", {"ret": "alt"}, "Medium", PIX, "currency", "Pix Xizzix: 75 Reals.", wid=272414, hit=1, cost="75 Reals",
  stats="+8 Sta, +1% hit, +28 attack power.", src=[R, "CC_TUR"], ver="verified",
  why="Same price and hit as Arcanoweave. The Real guide's Ret purchase order lists it second (after Vindicator's Belt); the Ret BiS guide prefers Arcanoweave. Flagged conflict.", avail=PIX_AV)
I("Cloak of the Honor Guard", "Back", {"ret": "alt"}, "Low", PVP, "pvp", "Listed as an alternative; source not stated (Classic: PvP rank reward).", ver="unverified", src=[R])
I("Deathguard's Cloak", "Back", {"ret": "alt"}, "Low", "Unknown", "unknown", "Listed as an alternative; source not stated.", ver="unverified", src=[R])
I("Cape of the Black Baron", "Back", {"ret": "alt"}, "Low", STRAT, "dungeon", "Listed as an alternative; source not stated (Classic: Baron Rivendare; unverified).", ver="unverified", src=[R])

I("Timbermaw Tunic", "Chest", {"ret": "alt"}, "Low", "Unknown", "unknown", "Listed as an alternative; source not stated.", stats="33 Str, 18 Agi.", why="Loses the Soulforge set bonus and 18 spell damage.", ver="guide", src=[R])
I("Savage Gladiator Chain", "Chest", {"ret": "alt"}, "Low", BRD, "dungeon", "Listed as an alternative; source not stated (Classic: Gorosh the Dervish, BRD; unverified).", ver="unverified", src=[R])

I("Berserker Bracers", "Wrists", {"ret": "alt"}, "Low", "Unknown", "unknown", "Listed as an alternative; source not stated.", ver="unverified", src=[R])
I("Battleborn Armbraces", "Wrists", {"ret": "swap"}, "Low", "Unknown", "unknown", "Listed as a hit swap; source not stated.", hit=1, stats="1% hit.", ver="unverified", src=[R])
I("Spike Crested Bracers", "Wrists", {"ret": "alt"}, "Low", "Unknown", "unknown", "Listed as an alternative; source not stated.", hit=0.9, stats="0.9% hit.", ver="unverified", src=[R])

I("Storm Gauntlets", "Hands", {"ret": "bis"}, "Medium", LW, "crafted", "Leatherworking (plate gloves from a leatherworker per the guide).",
  wid=12632, hit=1, stats="1% hit.", drop="Crafted (buy from a crafter / AH)", src=[R],
  why="Ret BiS hands, but the Soulforge Gauntlets (realistic) keep the set bonus. Buy only if gold allows.", avail="Yes if you can buy it (price unknown).")
I("Raider Gauntlets", "Hands", {"ret": "alt"}, "Low", "Unknown", "unknown", "Listed as an alternative ('Raider Gauntlets'); exact name/source not confirmed.", ver="unverified", src=[R])
I("Devilsaur Gauntlets", "Hands", {"ret": "alt"}, "Low", LW, "crafted", "Leatherworking.", hit=1, stats="2% hit together with Devilsaur Leggings (set).", src=[R])

I("Vindicator's Belt", "Waist", {"ret": "alt", "prot": "alt"}, "Medium", PIX, "currency", "Pix Xizzix: 100 Reals. Paladin only.",
  wid=272404, cost="100 Reals", stats="+24 Str, +16 spell damage. No hit.", src=[R, P, "CC_TUR"], ver="verified",
  why="Shared Ret/Prot belt. The Reals guide puts it first in its Ret order, but it replaces the Soulforge Belt (which carries your only set hit). Flagged conflict.", avail=PIX_AV)
I("Brigam Girdle", "Waist", {"ret": "alt"}, "Low", "Unknown", "unknown", "Listed as an alternative; source not stated.", hit=1, stats="1% hit.", ver="unverified", src=[R])

I("Champion's Legplates", "Legs", {"ret": "bis"}, "Medium", BS, "crafted", "Blacksmithing. The guide says the plans' source is unconfirmed.",
  wid=250598, drop="Crafted (plans source unconfirmed)", src=[R], ver="guide", why="Ret BiS legs; Soulforge Legplates are the realistic choice.", avail="Unknown (plans source unconfirmed).")
I("Sentinel's Lamellar Legguards", "Legs", {"ret": "alt", "prot": "alt"}, "Low", PVP, "pvp", "Warsong Gulch reputation (Alliance).",
  wid=22753, hit=1, faction="A", stats="1% hit, 25 spell damage.", src=[R, P])
I("Outrider's Plate Legguards", "Legs", {"ret": "alt"}, "Low", PVP, "pvp", "Warsong Gulch reputation (Horde).", hit=1, faction="H", stats="1% hit.", src=[R])
I("Legplates of Reinforced Crystal", "Legs", {"ret": "alt"}, "Low", "Unknown", "unknown", "Listed as an alternative; source not stated.", ver="unverified", src=[R])
I("Devilsaur Leggings", "Legs", {"ret": "alt"}, "Low", LW, "crafted", "Leatherworking.", stats="Set with Devilsaur Gauntlets for 2% hit.", src=[R])

I("Furbolg Berserker's Boots", "Feet", {"ret": "alt"}, "Low", "Unknown", "unknown", "Listed as an alternative; source not stated (likely a Forever addition).", ver="unverified", src=[R])
I("Battlechaser's Greaves", "Feet", {"ret": "alt"}, "Low", "Unknown", "unknown", "Listed as an alternative; source not stated.", ver="unverified", src=[R])

I("Channeler's Ring", "Ring", {"ret": "bis"}, "High", PIX, "currency", "Pix Xizzix: 75 Reals.", wid=272406, hit=1, cost="75 Reals",
  stats="+14 Int, +1% hit, +9 spell damage.", src=[R, "CC_TUR"], ver="verified", why="Ret BiS ring 1. The Ret guide buys it second (after the cloak).", avail=PIX_AV)
I("Blackstone Ring", "Ring", {"ret": "realistic"}, "High", "Maraudon", "dungeon", "Princess Theradras, Maraudon.", wid=17713, boss="Princess Theradras", hit=1, stats="1% hit.",
  drop="Boss drop (rate unpublished)", src=[R], avail="Yes, now (Maraudon is a level 45-52 dungeon; soloable-ish at 59 depending on gear).",
  why="Realistic ring 1 you can farm right now at level 59.")
I("Don Mauricio's Band of Domination", "Ring", {"ret": "bis"}, "Medium", SCHOLO, "dungeon", "Darkmaster Gandling, Scholomance.", wid=22433, boss="Darkmaster Gandling", drop="Boss drop (rate unpublished)", src=[R],
  why="Ret BiS ring 2. Same boss as Lightforge Helm: every Gandling kill progresses two goals.")
I("Ring of Demonic Guile", "Ring", {"ret": "realistic"}, "High", DM, "dungeon", "Alzzin the Wildshaper, Dire Maul East.", wid=18314, boss="Alzzin the Wildshaper", hit=1, stats="1% hit.", drop="Boss drop (rate unpublished)", src=[R],
  why="Realistic ring 2. Alzzin also drops Ring of Demonic Potency (Prot).")
I("Don Julio's Band", "Ring", {"ret": "alt", "prot": "alt"}, "Low", PVP, "pvp", "Alterac Valley, Exalted.", wid=19325, hit=1, stats="1% hit.", src=[R, P], avail="Long-term (Exalted AV rep).")

I("Heart of Wyrmthalak", "Trinket", {"ret": "bis"}, "Critical", LBRS, "dungeon", "Overlord Wyrmthalak, Lower Blackrock Spire.", wid=22321, boss="Overlord Wyrmthalak", drop="Boss drop (rate unpublished)", src=[R],
  why="Default Ret trinket for any fight (both BiS and realistic).")
I("Smolderweb's Eye", "Trinket", {"ret": "bis"}, "High", LBRS, "dungeon", "Mother Smolderweb, Lower Blackrock Spire.", wid=13213, boss="Mother Smolderweb", hit=1, stats="1% hit.", drop="Boss drop (rate unpublished)", src=[R],
  why="Covers the last 1% of hit. Same dungeon as Heart of Wyrmthalak.")
I("Behemoth Bones", "Trinket", {"ret": "alt"}, "Medium", "Blackmaw Hold", "dungeon", "Blackmaw Behemoth, Blackmaw Hold.", wid=280065, boss="Blackmaw Behemoth", src=[R], why="Replaces Smolderweb's Eye once another slot covers the last 1% hit.")
I("Blackhand's Breadth", "Trinket", {"ret": "alt"}, "Medium", UBRS, "quest", "Quest 'For The Horde!' (Horde) or 'General Drakkisath's Demise' (Alliance), Upper Blackrock Spire.", wid=13965, src=[R], why="Burst windows; swap for Smolderweb's Eye if over the hit cap.")
I("Weakness Analyzer", "Trinket", {"ret": "alt"}, "Low", PIX, "currency", "Pix Xizzix: 125 Reals.", wid=272438, cost="125 Reals", stats="+18 spell damage/healing; use: +5% crit for 20s.", src=[R, "CC_TUR"], ver="verified",
  why="For high spell-damage builds. Shares a Unique-Equipped group with other Pix trinkets (per Prot guide; verify).", avail=PIX_AV)
I("Hand of Justice", "Trinket", {"ret": "alt"}, "Low", BRD, "dungeon", "Emperor Dagran Thaurissan and Blackrock Depths.", boss="Emperor Dagran Thaurissan", src=[R], why="Long single-target fights.")
I("Counterattack Lodestone", "Trinket", {"ret": "alt"}, "Low", DM, "dungeon", "Mizzle the Crafty / Dire Maul North tribute chest.", boss="Tribute chest (DM North)", src=[R], why="Mechanical enemies.")
I("Seal of the Dawn", "Trinket", {"ret": "alt"}, "Medium", STRAT, "quest", "Quest 'The Active Agent', Stratholme.", src=[R], why="Undead fights: Stratholme, Scholomance. Useful while you farm your Tier 0 and mount there.")
I("Rune of the Guard Captain", "Trinket", {"ret": "swap"}, "Low", WQ, "quest", "Quest 'Job Opening: Guard Captain of Revantusk Village'.", hit=0.7, faction="H", stats="0.7% hit.", src=[R])
I("Cleansed Vilebranch Medallion", "Trinket", {"ret": "swap"}, "Low", "Unknown", "unknown", "Listed as a hit swap; source not stated.", hit=0.7, stats="0.7% hit.", ver="unverified", src=[R])
I("Burst of Knowledge", "Trinket", {"ret": "alt"}, "Low", BRD, "dungeon", "Ambassador Flamelash, Blackrock Depths.", boss="Ambassador Flamelash", src=[R], why="Mana in long fights and dungeon runs.")

I("Nightfall", "Two-Hand", {"ret": "bis"}, "Medium", BS, "crafted", "Blacksmithing (Master Axesmith). Plans from Lokhtos Darkbargainer at Exalted with the Thorium Brotherhood.",
  wid=19169, stats="67.0 DPS / 3.50 speed. No stats. Debuff: target takes 15% more spell damage for 5s.", drop="Crafted (rep-gated plans)", src=[R], avail="Long-term (Exalted Thorium Brotherhood).",
  why="Ret BiS weapon. Raid utility (spell damage debuff). Buy from an axesmith if one has the plans.")
I("Hammer of Thundering Hooves", "Two-Hand", {"ret": "realistic"}, "Critical", "The Shaper's Terrace", "dungeon", "Thunderhoof, The Shaper's Terrace.",
  wid=280018, boss="Thunderhoof", stats="53.9 DPS / 3.30. 24 Str, 17 Sta, 1% crit.", src=[R],
  why="Realistic Ret weapon. A weapon is the single biggest Ret upgrade; prioritise this early.",
  notes="The Shaper's Terrace is a Forever-specific location; level/requirements not checked here (ConquestCapped has a dedicated page).")
I("Blackblade of Shahram", "Two-Hand", {"ret": "alt"}, "Low", UBRS, "dungeon", "General Drakkisath, Upper Blackrock Spire.", wid=12592, boss="General Drakkisath",
  stats="59.4 DPS / 3.50.", drop="About 1 in 75 kills (guide figure)", src=[R], why="Very rare. Only if it drops on your Lightforge Breastplate runs; don't farm it.")
I("The Unstoppable Force", "Two-Hand", {"ret": "alt"}, "Low", PVP, "pvp", "Alterac Valley, Exalted.", wid=19323, stats="56.5 DPS / 3.60. 18 Str, 17 Sta, 2% crit, stun proc.", src=[R], avail="Long-term (Exalted AV).")
I("Stormcarver", "Two-Hand", {"ret": "alt"}, "Low", BS, "crafted", "Blacksmithing; plans need Revered with Timbermaw Hold.", wid=250617, stats="53.9 DPS / 3.60. 15 Str, 11 Sta, 32 spell damage.", src=[R], avail="Long-term (Revered Timbermaw).")
I("Flameslash Crescent", "Two-Hand", {"ret": "swap"}, "Low", "Unknown", "unknown", "Listed as an alternative; source not stated.", wid=280056, hit=1.5, stats="50.6 DPS / 3.60. 19 Str, 8 Int, 1.5% hit, 1% crit.", ver="guide", src=[R])
I("Seeping Willow", "Two-Hand", {"ret": "alt"}, "Low", "Unknown", "unknown", "Listed as an alternative; source not stated (Classic: Lord Alexei Barov, Scholomance; unverified).", wid=12969, stats="53.9 DPS / 3.60. Proc: 51 Nature over 10s to nearby enemies.", ver="guide", src=[R])
I("Darkspear Raider's Reaper", "Two-Hand", {"ret": "alt"}, "Low", REP, "rep", "Darkspear Raiders reputation, Revered.", stats="53.9 DPS / 3.10. 33 Str, 8 Sta.", src=[R], notes="Faction availability of Darkspear Raiders not confirmed.")
I("Arcanite Reaper", "Two-Hand", {"ret": "budget"}, "Low", BS, "crafted", "Blacksmithing (Auction House).", wid=12784, stats="53.8 DPS / 3.80. 13 Sta, 62 AP.", src=[R], why="Budget AH weapon if the Hammer won't drop. Price unknown.")

I("Libram of Law", "Relic", {"ret": "bis", "prot": "bis"}, "Critical", PIX, "currency", "Pix Xizzix: 50 Reals.", wid=272435, cost="50 Reals",
  stats="+4% Judgement damage (also works with Judgement of Command).", src=[R, P, "CC_TUR"], ver="verified",
  why="BiS relic for BOTH specs and the cheapest Pix purchase. Best value-per-Real shared upgrade.", avail=PIX_AV)
I("Libram of Hope", "Relic", {"ret": "realistic", "prot": "realistic"}, "Medium", DM, "dungeon", "Isalien (summoned), Dire Maul East.", wid=22401, boss="Isalien (Brazier summon)",
  src=[R, P], why="Filler for both specs until you buy Libram of Law. Isalien is also a Tier 0.5 amulet-summon boss.", notes="Requires a Brazier of Beckoning summon (Tier 0.5 chain).")
I("Libram of Invocation", "Relic", {"ret": "alt"}, "Low", ENCH, "crafted", "Enchanting.", src=[R], why="Mana in long dungeon runs, enchanters only.")

# ---------------------------------------------------------------- PROTECTION
I("Museum Keeper's Chain", "Neck", {"prot": "bis"}, "Medium", WQ, "quest", "Quest 'Greater Friend of the Library': Jennea Cannon (Stormwind) or Oran Snakewrithe (Undercity).", wid=281636, src=[P],
  notes="Antique Bulwark (shield alt) comes from the same quest; likely a single choice.")
I("Horn of Ve'han", "Neck", {"prot": "realistic"}, "Medium", WQ, "quest", "Quest 'Work Well Done', Mount Hyjal.", wid=275736, defense=5, hit=1.3, stats="5 Defense, 1.3% hit.", src=[P], why="Realistic and Defense-cap neck; also the hit fix.")
I("Medallion of Grand Marshal Morris", "Neck", {"prot": "swap"}, "Low", AH, "world", "World drop.", wid=13091, defense=10, stats="10 Defense.", src=[P], why="Defense swap toward 440.")
I("Beads of Ogre Mojo", "Neck", {"prot": "alt"}, "Low", T05, "questline", "Falrin's Vendetta, Dire Maul (choice vs Beads of Ogre Might).", wid=22149, src=[P, "CC_T05"], ver="verified", notes="Ret priority: take Beads of Ogre Might instead.")

I("Darkspear Mantle", "Shoulders", {"prot": "bis"}, "Low", REP, "rep", "Creeg Bothunk, Darkspear Raiders reputation, Exalted.", wid=272107, src=[P], avail="Long-term (Exalted).", notes="Faction availability not confirmed.")
I("Stockade Pauldrons", "Shoulders", {"prot": "defcap"}, "Low", AH, "world", "World drop.", wid=14552, defense=10, stats="10 Def, 20 Sta, 12 spell damage.", src=[P])
I("Warder's Pauldrons", "Shoulders", {"prot": "alt"}, "Low", BS, "crafted", "Blacksmithing, 60 Merchant's Favor at Friendly.", wid=250578, defense=10, stats="10 Defense.", src=[P], notes="Warder's pieces bind on pickup: only a Blacksmith can wear them.")
I("Theramore Mantle", "Shoulders", {"prot": "swap"}, "Low", "Unknown", "unknown", "Mentioned only in the Defense swap list; source not stated.", wid=271957, ver="guide", src=[P])

I("Redoubt Cloak", "Back", {"prot": "bis"}, "Medium", DM, "dungeon", "Mizzle the Crafty, Dire Maul North tribute chest.", wid=18495, boss="Tribute chest (DM North)", defense=7, stats="7 Defense.", src=[P])
I("Stalwart Cloak", "Back", {"prot": "alt"}, "Low", PIX, "currency", "Pix Xizzix: 75 Reals.", wid=272415, cost="75 Reals", hit=1, stats="+14 Sta, +80 armor, +1% hit.", src=[P, "CC_TUR"], ver="verified", avail=PIX_AV,
  why="Arcanoweave Cloak (Ret BiS) gives the same 1% hit for Protection, so buy Arcanoweave once and skip this.")

I("Enriched Thorium Breastplate", "Chest", {"prot": "alt"}, "Low", BS, "crafted", "Blacksmithing.", wid=250595, defense=9, stats="9 Defense.", src=[P])
I("Ornate Adamantium Breastplate", "Chest", {"prot": "alt"}, "Low", WQ, "quest", "Quest 'In Dreams', Western Plaguelands.", wid=15413, defense=10, stats="10 Defense.", src=[P],
  notes="Same quest as Mark of Fordring (Ret BiS neck). Take the neck.")
I("Deathbone Chestplate", "Chest", {"prot": "alt"}, "Low", SCHOLO, "dungeon", "Scholomance (Deathbone Guardian set).", wid=14624, defense=17, stats="17 Defense.", src=[P], why="Wear if it drops; don't farm the set (guide).")

I("Warder's Wristguards", "Wrists", {"prot": "alt"}, "Low", BS, "crafted", "Blacksmithing, 90 Merchant's Favor.", wid=250583, defense=8, stats="8 Defense.", src=[P], notes="Bind on pickup: Blacksmiths only.")
I("Warder's Gloves", "Hands", {"prot": "defcap"}, "Low", BS, "crafted", "Blacksmithing.", wid=250553, defense=11, stats="11 Defense.", src=[P], notes="Bind on pickup: Blacksmiths only. Plans item 251405.")
I("Stonegrip Gauntlets", "Hands", {"prot": "alt"}, "Low", AH, "world", "World drop.", wid=13072, defense=10, stats="10 Defense.", src=[P])

I("Warder's Waistguard", "Waist", {"prot": "bis"}, "Low", BS, "crafted", "Blacksmithing, plans for 90 Merchant's Favor at Honored.", wid=250573, defense=10, stats="10 Defense.", src=[P],
  notes="Bind on pickup: only a Blacksmith can wear it. If you are not a Blacksmith, Soulforge Waistguard is your real target.")
I("Deathbone Girdle", "Waist", {"prot": "alt"}, "Low", SCHOLO, "dungeon", "Scholomance.", wid=14620, defense=9, stats="9 Defense.", src=[P])

I("Legplates of Vigilance", "Legs", {"prot": "defcap"}, "Low", STRAT, "dungeon", "Jarien and Sothos (summoned), Stratholme.", wid=22328, boss="Jarien and Sothos (Brazier summon)", defense=15, hit=1, stats="15 Defense, 1% hit.", src=[P])
I("Enriched Thorium Leggings", "Legs", {"prot": "alt"}, "Low", BS, "crafted", "Blacksmithing.", wid=250596, defense=9, stats="9 Defense.", src=[P])
I("Deathbone Legguards", "Legs", {"prot": "alt"}, "Low", SCHOLO, "dungeon", "Scholomance.", wid=14623, defense=13, stats="13 Defense.", src=[P])

I("Warder's Sabatons", "Feet", {"prot": "alt"}, "Low", BS, "crafted", "Blacksmithing, 90 Merchant's Favor.", wid=250563, defense=9, stats="9 Defense.", src=[P], notes="Bind on pickup: Blacksmiths only.")
I("Boots of Avoidance", "Feet", {"prot": "alt", "aoe": "avoid"}, "High", AH, "world", "World drop; Auction House.", wid=14549, stats="1.5% dodge.", src=[P, A], why="Shared AoE (avoidance set) and Protection boots. Buy on the AH if the price is reasonable.", avail="Yes, now (AH; price unknown).")

I("Ring of Awareness", "Ring", {"prot": "bis"}, "Medium", PIX, "currency", "Pix Xizzix: 75 Reals.", wid=272409, cost="75 Reals", defense=9, stats="+8 Str, +10 Sta, +9 Defense.", src=[P, "CC_TUR"], ver="verified", avail=PIX_AV,
  why="First Prot Pix purchase per the Prot guide (the Reals guide says Defender's Grip Stabilizer first).")
I("Blood of the Martyr", "Ring", {"prot": "bis"}, "Medium", STRAT, "quest", "Quest 'Aurius' Reckoning', Stratholme.", wid=17045, stats="12 spell damage.", src=[P], why="Free from a Stratholme quest you can do on your Tier 0 farming runs.")
I("Ring of Demonic Potency", "Ring", {"prot": "realistic"}, "Medium", DM, "dungeon", "Alzzin the Wildshaper, Dire Maul East.", wid=18315, boss="Alzzin the Wildshaper", defense=7, stats="7 Defense.", src=[P], why="Same boss as Ring of Demonic Guile (Ret).")
I("Band of the Steadfast Hero", "Ring", {"prot": "defcap"}, "Low", SCHOLO, "dungeon", "Kormok (summoned), Scholomance.", wid=22331, boss="Kormok (Brazier summon)", defense=7, stats="7 Defense.", src=[P])
I("Naglering", "Ring", {"prot": "alt", "aoe": "avoid"}, "High", BRD, "dungeon", "Golem Lord Argelmach, Blackrock Depths.", wid=11669, boss="Golem Lord Argelmach", defense=5,
  stats="5 Defense; deals 3 Arcane to every attacker on hit.", src=[P, A], why="Best ring for big AoE pulls and a Prot alternative. BRD is farmable now.", avail="Yes, now (BRD, level 52-60).")

I("Mark of the Chosen", "Trinket", {"prot": "bis"}, "Medium", "Maraudon", "quest", "Quest 'The Pariah's Instructions', Maraudon.", wid=17774, src=[P], avail="Yes, now (Maraudon quest).", why="Prot BiS trinket 1, obtainable at 59.")
I("Adaptive Combat Assistant", "Trinket", {"prot": "bis", "ret": "alt"}, "Medium", PIX, "currency", "Pix Xizzix: 125 Reals.", wid=272437, cost="125 Reals",
  stats="Reduces chance to be dodged/parried (1.1% Expertise per Prot guide); use: absorbs 450 damage.", src=[P, R, "CC_TUR"], ver="verified", avail=PIX_AV,
  why="Prot BiS and a Ret raid option once hit-capped. Shares a Unique-Equipped group with Defender's Grip Stabilizer: only one can be worn.")
I("Force of Will", "Trinket", {"prot": "realistic", "aoe": "swap"}, "High", BRD, "dungeon", "General Angerforge, Blackrock Depths.", wid=11810, boss="General Angerforge", defense=4, stats="4 Defense.", src=[P, A],
  why="Realistic Prot trinket and the AoE swap while Chained Essence is on cooldown.", avail="Yes, now (BRD).")
I("Defender's Grip Stabilizer", "Trinket", {"prot": "defcap"}, "Low", PIX, "currency", "Pix Xizzix: 125 Reals.", wid=272440, cost="125 Reals", defense=13, stats="+13 Defense; use: +8% block for 15s.", src=[P, "CC_TUR"], ver="verified", avail=PIX_AV,
  why="Defense-cap trinket. Unique-Equipped with Adaptive Combat Assistant. Expensive for an offspec.")
I("The Lion Horn of Stormwind", "Trinket", {"prot": "defcap"}, "Low", AH, "world", "World drop.", wid=14557, defense=8, stats="8 Defense.", src=[P])
I("Frostwolf Insignia Rank 6", "Trinket", {"prot": "alt"}, "Low", PVP, "quest", "Alterac Valley quest 'The Eye of Command'.", wid=17909, faction="H", src=[P])
I("Mark of Tyranny", "Trinket", {"prot": "alt"}, "Low", UBRS, "quest", "Quest 'General Drakkisath's Demise' (Alliance) / 'For The Horde!' (Horde), Upper Blackrock Spire. Same reward choice as Blackhand's Breadth and Eye of the Beast.", wid=13966, src=[P, "WIKI_GDD"], ver="verified", notes="Ret takes Blackhand's Breadth from this quest, so you can't also get Mark of Tyranny from it.")

I("Sageblade", "Main Hand", {"prot": "bis"}, "Medium", BS, "crafted", "Blacksmithing (Master Swordsmith), binds when equipped.", wid=22383, hit=1, stats="1% hit.", src=[P], why="BoE: buy from a swordsmith. Price unknown.")
I("Mastersmith's Hammer", "Main Hand", {"prot": "realistic"}, "Medium", UBRS, "dungeon", "Goraluk Anvilcrack, Upper Blackrock Spire.", wid=18048, boss="Goraluk Anvilcrack", hit=1, stats="1% hit.", src=[P])
I("Hand of Edward the Odd", "Main Hand", {"prot": "alt", "aoe": "alt"}, "Low", AH, "world", "Rare world drop (BoE).", wid=2243, stats="90 spell power; proc makes spells instant.", src=[P, A], why="Very expensive. Postpone.")
I("Mind Carver", "Main Hand", {"prot": "alt"}, "Low", DM, "dungeon", "Prince Tortheldrin, Dire Maul West.", wid=18396, boss="Prince Tortheldrin", drop="About 24% (guide figure)", src=[P])
I("Blade of Necromancy", "Main Hand", {"prot": "alt"}, "Low", SCHOLO, "dungeon", "Kormok (summoned), Scholomance.", wid=22332, boss="Kormok (Brazier summon)", src=[P])

I("Draconian Aegis of the Legion", "Shield", {"prot": "bis"}, "Low", UBRS, "dungeon", "Lord Valthalak (summoned), Upper Blackrock Spire.", wid=22336, boss="Lord Valthalak", src=[P],
  why="You kill Valthalak at the end of the Tier 0.5 chain anyway, so you get a shot at it for free.")
I("Draconian Deflector", "Shield", {"prot": "realistic"}, "Medium", UBRS, "dungeon", "General Drakkisath, Upper Blackrock Spire.", wid=12602, boss="General Drakkisath", defense=10, stats="10 Defense.", src=[P],
  why="Same boss as Lightforge Breastplate.")
I("Antique Bulwark", "Shield", {"prot": "alt"}, "Low", WQ, "quest", "Same quest as Museum Keeper's Chain ('Greater Friend of the Library').", wid=281637, defense=8, stats="8 Defense.", src=[P], notes="Likely a single choice vs Museum Keeper's Chain.")
I("Skullflame Shield", "Shield", {"prot": "alt", "aoe": "avoid"}, "High", AH, "world", "BoE world drop; Auction House.", wid=1168,
  stats="2% of hits: 90-140 Fire to everything around you; 3% of melee hits: steals 270 health. No longer scales with spell power. Breaks quickly.",
  src=[P, A], why="Top AoE shield for whole-room pulls (farmer measured ~35,000 damage in one SM Armory pull). Also good for dungeon trash tanking.",
  avail="Yes, now (AH; price unknown and likely high).")

I("Steadfast Libram", "Relic", {"prot": "alt", "aoe": "bv"}, "Medium", ENCH, "crafted", "Enchanting, Bind on Equip.", wid=279247, stats="+30% shield block value while Holy Shield is up.", src=[P, A], why="Block-value farming relic; buy from an enchanter.")
I("Libram of Fervor", "Relic", {"prot": "alt"}, "Low", AH, "world", "World drop.", wid=23203, src=[P])
I("Enriched Thorium Helm", "Head", {"prot": "alt"}, "Low", BS, "crafted", "Blacksmithing, 120 Merchant's Favor.", wid=250597, defense=8, stats="8 Def, 23 spell damage.", src=[P])
I("Enchanted Thorium Helm", "Head", {"prot": "alt"}, "Low", BS, "crafted", "Blacksmithing (Armorsmith).", wid=12620, defense=9, stats="9 Defense.", src=[P])

# ---------------------------------------------------------------- AOE FARMING
KROL_SET = "Krol'dok Battlegear (4 pc): chance on block (1/sec) heal 14-23, doubled in Strongholds and Cities. 5th piece (chest) adds stacking Stamina while taking damage."
I("Krol'dok Warplate Helmet", "Head", {"aoe": "avoid"}, "Critical", KROL, "dungeon", "Nar'gurk, Krol'dok Stronghold.", wid=275006, boss="Nar'gurk", stats=KROL_SET, src=[A], why="Set piece 1 of 4: the 4-piece block heal is the core of both AoE sets.", notes="Krol'dok Stronghold is a Forever-only instance; level range not stated in the guide.")
I("Krol'dok Warplate Chest", "Chest", {"aoe": "avoid"}, "Critical", KROL, "dungeon", "Nar'gurk, Krol'dok Stronghold.", wid=275005, boss="Nar'gurk", defense=13, stats="13 Defense. " + KROL_SET, src=[A], why="Preferred over Demon Forged Breastplate in packs (guide FAQ).")
I("Krol'dok Warplate Pauldrons", "Shoulders", {"aoe": "avoid"}, "High", AH, "world", "Bind on Equip; Auction House.", wid=287014, stats=KROL_SET, src=[A], avail="Yes, now (AH; price unknown).", notes="Block-value set uses Justice Pauldrons here and keeps 4 pieces via the chest.")
I("Krol'dok Warplate Gauntlets", "Hands", {"aoe": "avoid"}, "Critical", AH, "world", "Bind on Equip; Auction House.", wid=287012, stats=KROL_SET, src=[A], avail="Yes, now (AH; price unknown).")
I("Krol'dok Warplate Legplates", "Legs", {"aoe": "avoid"}, "Critical", AH, "world", "Bind on Equip; Auction House.", wid=287013, defense=8, stats="8 Defense. " + KROL_SET, src=[A], avail="Yes, now (AH; price unknown).")
I("Talisman of Evasion", "Neck", {"aoe": "avoid"}, "High", LBRS, "dungeon", "War Master Voone, Lower Blackrock Spire.", wid=13177, boss="War Master Voone", defense=6, stats="6 Defense, 1% dodge.", src=[A])
I("Clobrok's Block Rock", "Neck", {"aoe": "bv"}, "Medium", WQ, "quest", "Horde quest 'Jom-jom's Escape'.", wid=274955, bv=10, faction="H", stats="10 block value, 7 Str.", src=[A])
I("Dragon's Blood Necklace", "Neck", {"aoe": "alt"}, "Low", WQ, "quest", "Horde quest 'Into The Scarlet Monastery'.", wid=10711, bv=8, faction="H", stats="8 block value.", src=[A])
I("Semblance of Twilight", "Neck", {"aoe": "alt"}, "Low", KROL, "quest", "Horde quest 'A Token of Vengeance', Krol'dok.", wid=267090, bv=8, faction="H", stats="8 block value.", src=[A])
I("Justice Pauldrons", "Shoulders", {"aoe": "bv"}, "Medium", BS, "crafted", "Blacksmithing, Bind on Equip, Paladin only.", wid=273918, bv=11, defense=5, stats="11 block value, 5 Defense.", src=[A])
I("Razorsteel Shoulders", "Shoulders", {"aoe": "alt"}, "Low", "Unknown", "unknown", "Source not stated.", wid=20517, hit=1, stats="3 Physical to attacker on hit, 1% hit.", src=[A], why="Only when short on Krol'dok pieces (costs a set slot).")
I("Bristlecone Cloak", "Back", {"aoe": "avoid"}, "High", WQ, "quest", "Quest, Mount Hyjal.", wid=275833, stats="3 Nature damage to every attacker on hit.", src=[A], why="In both AoE sets. An 'of Defense' cloak is the avoidance alternative.")
I("Demon Forged Breastplate", "Chest", {"aoe": "alt"}, "Low", "Unknown", "unknown", "Source not stated in the guide.", wid=12628, stats="3% of hits: steals 240 health over 4s (one attacker).", src=[A], why="Keeps the 4-pc heal but weak in packs.")
I("Truesilver Breastplate", "Chest", {"aoe": "budget"}, "Medium", BS, "crafted", "Blacksmithing, Bind on Equip, level 44.", wid=7939, stats="3% of hits: heals 60-100.", src=[A], avail="Yes, now (AH/crafter; price unknown).", why="Budget chest swap usable today.")
I("Iron-Wrought Cuffs", "Wrists", {"aoe": "avoid"}, "High", ALCAZ, "dungeon", "Bind on Equip, Alcaz Prison trash.", wid=287023, defense=8, stats="8 Defense.", src=[A], notes="Also tradeable (BoE): check AH.")
I("Razor Gauntlets", "Hands", {"aoe": "alt"}, "Low", "Unknown", "unknown", "Source not stated.", wid=18326, stats="7 Nature to every attacker on hit.", src=[A], why="Use only if you have 4 Krol'dok pieces elsewhere.")
I("Girdle of Extracted Answers", "Waist", {"aoe": "avoid"}, "Critical", ALCAZ, "dungeon", "The Questioner, Alcaz Prison.", wid=276742, boss="The Questioner", stats="20-30 Physical damage per block.", src=[A], why="In both AoE sets; one of the main damage sources.")
I("Twilight Lord Girdle", "Waist", {"aoe": "alt"}, "Low", "Blackfathom Deeps", "dungeon", "Twilight Lord Kelris, Blackfathom Deeps (leveling).", wid=273846, bv=6, stats="6 block value.", src=[A])
I("Master Cannoneer Boots", "Feet", {"aoe": "bv"}, "Medium", STRAT, "dungeon", "Cannon Master Willey, Stratholme.", wid=13381, boss="Cannon Master Willey", stats="1% block chance.", src=[A], why="Drops on your Lightforge/mount Stratholme runs.")
I("Boar Signet", "Ring", {"aoe": "avoid"}, "Medium", "Razorfen Kraul", "quest", "Quest, Razorfen Kraul.", wid=274078, stats="1% block chance.", src=[A], avail="Yes, now (low-level quest).")
I("Sawyer Family Seal", "Ring", {"aoe": "bv"}, "Medium", WQ, "quest", "Horde quest 'Wood Remains'.", wid=276333, bv=14, faction="H", stats="14 block value.", src=[A])
I("Zarmok's Plated Signet", "Ring", {"aoe": "bv"}, "Medium", KROL, "dungeon", "Twilight Commander Zarmok, Krol'dok Stronghold.", wid=275000, boss="Twilight Commander Zarmok", bv=11, hit=0.5, stats="11 block value, 0.5% hit.", src=[A])
I("Flame Seared Signet", "Ring", {"aoe": "alt"}, "Low", AH, "world", "Bind on Equip.", wid=282080, stats="2 Fire to attacker on hit.", src=[A])
I("Uther's Strength", "Trinket", {"aoe": "avoid"}, "High", AH, "world", "World drop; Auction House.", wid=11302, stats="2% of melee hits (4% in Wasteland/Haunted areas): absorb 216 for 15s.", src=[A], avail="Yes, now (AH; price unknown).", why="~11,000 absorb in one SM Armory pull (farmer figure).")
I("Chained Essence of Eranikus", "Trinket", {"aoe": "avoid"}, "Critical", "Temple of Atal'Hakkar", "quest", "Quest, Temple of Atal'Hakkar (Sunken Temple).", wid=10455, stats="Use (10 min CD): 140 Nature every 2s for 20s to everything around you.", src=[A], avail="Yes, now (level 50s quest).", why="Biggest area damage in the AoE kit, and obtainable right now.")
I("Scaleguard Scimitar", "Main Hand", {"aoe": "bv"}, "Medium", "Open world (Direhorn Matriarch)", "world", "Direhorn Matriarch (about 32%).", wid=280022, boss="Direhorn Matriarch", bv=12, stats="12 block value (only weapon with block value).", src=[A], notes="Location of Direhorn Matriarch not stated in the guide.")
I("Skullforge Reaver", "Main Hand", {"aoe": "alt"}, "Low", STRAT, "dungeon", "Baron Rivendare, Stratholme.", wid=13361, boss="Baron Rivendare", stats="Drains 21 health/sec for 10s (single target).", src=[A])
I("Flurry Axe", "Main Hand", {"aoe": "alt"}, "Low", AH, "world", "World drop.", wid=871, stats="Fast; extra attack on proc (can proc from Seal of Fury).", src=[A])
I("Crest of Retribution", "Shield", {"aoe": "avoid"}, "Critical", STRAT, "dungeon", "Ramstein the Gorger, Stratholme.", wid=13375, boss="Ramstein the Gorger", stats="1.2% block; 6-39 Physical per block.", src=[A], why="Best damage shield. Same dungeon as most of your Lightforge and the mount Holy Water.")
I("Petrified Bark Shield", "Shield", {"aoe": "bv"}, "High", DM, "dungeon", "Tendris Warpwood, Dire Maul West (about 25%).", wid=18352, boss="Tendris Warpwood", bv=24, stats="38 base block + 24 block value.", src=[A], why="Tendris is also the mount step 'Ancient Equine Spirit'.")
I("Barrier Shield", "Shield", {"aoe": "alt"}, "Low", DM, "dungeon", "Mizzle the Crafty, Dire Maul North tribute.", wid=18499, bv=23, stats="39 + 23 block value, 2% block.", src=[A])
I("Intricately Runed Shield", "Shield", {"aoe": "alt"}, "Low", SCHOLO, "dungeon", "Ras Frostwhisper, Scholomance (about 16%).", wid=18696, boss="Ras Frostwhisper", bv=23, stats="39 + 23 block value.", src=[A])
I("Bloodfur Bulwark", "Shield", {"aoe": "alt"}, "Low", "Blackmaw Hold", "dungeon", "Withermaw, Blackmaw Hold (about 29%).", wid=280063, boss="Withermaw", bv=15, stats="38 + 15 block value, 2% block.", src=[A])
I("Avalanchion's Stony Hide", "Shield", {"aoe": "alt"}, "Low", "Open world (Azshara)", "world", "Avalanchion, Azshara, Bind on Equip.", wid=18673, bv=12, src=[A])
I("Fatebound Buckler", "Shield", {"aoe": "budget"}, "Low", WQ, "quest", "Quest from Tor'Rel, level 48.", wid=279831, bv=12, src=[A], avail="Yes, now.")
I("Force Reactive Disk", "Shield", {"aoe": "alt"}, "Low", ENG := "Engineering", "crafted", "Source not stated in the guide (Classic: Engineering; unverified).", wid=18168, stats="On block (1/sec): damage to nearby enemies; may damage the shield.", ver="guide", src=[A])
I("Argent Defender", "Shield", {"aoe": "alt"}, "Low", "Unknown", "unknown", "Source not stated.", wid=13243, stats="18% block proc; hidden charges run out fast.", src=[A], why="Low uptime per the guide.")

# Enhancements (enchants / consumables) tracked as items so you can tick them off
for nm, wid, note, pf in [
    ("Thorium Shield Spike", 12645, "Shield attachment (250 Blacksmithing to attach). Carry 3-4 shields each with one.", {"aoe": "enh"}),
    ("Steel Weapon Chain", 6041, "Weapon attachment: prevents disarm (which stops parries and Holy Strike).", {"aoe": "enh"}),
    ("Enchant Chest - Absorption", None, "About 10 healing/sec in a pull.", {"aoe": "enh"}),
    ("Enchant Necklace - Deflection", None, "+5 Defense (spell 1249060). Lets Prot reach 440 with Mark of the Chosen.", {"aoe": "enh", "prot": "enh"}),
    ("Enchant Bracer - Superior Deflection", None, "+9 Defense (spell 1248665).", {"aoe": "enh", "prot": "enh"}),
    ("Enchant Gloves - Agility", None, "Dodge for avoidance builds.", {"aoe": "enh"}),
    ("Enchant Boots - Minor Speed", None, "Move between packs faster.", {"aoe": "enh"}),
    ("Dragonbreath Chili", 12217, "Food: fire on hit; stacks with Tender Wolf Steak.", {"aoe": "enh"}),
    ("Tender Wolf Steak", 287973, "Food (stacks with Dragonbreath Chili).", {"aoe": "enh"}),
    ("Elixir of Greater Agility", 9187, "Consumable.", {"aoe": "enh"}),
    ("Elixir of Greater Defense", 13445, "Consumable.", {"aoe": "enh"}),
]:
    I(nm, "Enhancement", pf, "Medium", "Enchants & consumables", "consumable", note, wid=wid, src=[A] + ([P] if "prot" in pf else []), avail="Yes, now (AH/crafters; prices unknown).", drop="Crafted / AH")

# ---------------------------------------------------------------- IDs for items the guides list without IDs in my first pass
# Taken from the Ret guide's Wowhead links / Lightforge set listing, and verified: Wowhead's WoW Forever
# tooltip API returns exactly this item name for each ID (see build/verify_ids.py).
_EXTRA = json.load(open(os.path.join(os.path.dirname(__file__), "extra_ids.json")))
for _it in ITEMS:
    if not _it["wowheadId"] and _it["name"] in _EXTRA:
        _it["wowheadId"] = _EXTRA[_it["name"]]; _it["link"] = WH.format(_it["wowheadId"])
for _it in ITEMS:
    if _it["name"] == "Enchant Necklace - Deflection": _it["spellId"] = 1249060; _it["link"] = "https://www.wowhead.com/forever/spell=1249060"
    if _it["name"] == "Enchant Bracer - Superior Deflection": _it["spellId"] = 1248665; _it["link"] = "https://www.wowhead.com/forever/spell=1248665"

# ---------------------------------------------------------------- ONE-TIME REWARD QUESTS (for the in-game completion check)
CLASSIC_ID = "Classic quest ID. Forever kept Classic IDs for the quests checked (e.g. the Charger chain), so this should work, but it is not confirmed for this quest."
def RQ(rid, name, rewards, *, qid=None, faction="both", other=None, giver=None, loss=None, notes="", src=None, idver=None):
    return {"id": rid, "name": name, "questId": qid, "faction": faction, "rewards": rewards, "otherChoices": other or [],
            "giver": giver, "lossCheck": loss, "notes": notes, "sources": src or [],
            "idVerification": idver or ("classic" if qid else "unknown"),
            "link": f"https://www.wowhead.com/forever/quest={qid}" if qid else wh_search(name).replace("/search?q=", "/search?q="),
            }
REWARD_QUESTS = [
  RQ("in-dreams", "In Dreams", ["mark-of-fordring", "ornate-adamantium-breastplate"], qid=5944, giver="Highlord Taelan Fordring, Hearthglen (end of the Tirion Fordring chain)",
     other=["Shimmering Platinum Warhammer", "Shroud of the Exile", "Fordring's Seal"], src=["WIKI_IND", "CDB"],
     notes="Pick ONE reward. Ret: Mark of Fordring."),
  RQ("drakkisath-demise", "General Drakkisath's Demise", ["blackhand-s-breadth", "mark-of-tyranny"], qid=5102, faction="A", giver="Marshal Maxwell, Burning Steppes",
     other=["Eye of the Beast"], src=["WIKI_GDD", "CDB"], notes="Pick ONE: Blackhand's Breadth (Ret) or Mark of Tyranny (Prot alt). Chain starts from General Drakkisath's Command."),
  RQ("for-the-horde", "For The Horde!", ["blackhand-s-breadth", "mark-of-tyranny"], faction="H", other=["Eye of the Beast"], src=[R], notes="Horde version of the UBRS trinket quest."),
  RQ("active-agent", "The Active Agent", ["seal-of-the-dawn"], qid=5213, giver="Betina Bigglezink, Light's Hope Chapel", other=["Rune of the Dawn"], src=["WIKI_ACT", "CDB"],
     notes="In Classic, Betina Bigglezink would replace a lost Seal of the Dawn (or swap it for the Rune). Not confirmed for Forever: ask her before writing it off."),
  RQ("aurius-reckoning", "Aurius' Reckoning", ["blood-of-the-martyr"], qid=5125, giver="Aurius, Stratholme (after The Medallion of Faith)", other=["Will of the Martyr"], src=["CDB"],
     notes="Pick ONE: Blood of the Martyr (ring) or Will of the Martyr (neck)."),
  RQ("pariahs-instructions", "The Pariah's Instructions", ["mark-of-the-chosen"], qid=7067, giver="Centaur Pariah, southern Desolace", src=["CDB"]),
  RQ("falrins-vendetta", "Falrin's Vendetta", ["beads-of-ogre-might", "beads-of-ogre-mojo"], qid=8949, giver="Falrin Treeshaper, Dire Maul (Tier 0.5 step 14)", src=["WIKI_FV", "CDB"],
     notes="Pick ONE. Ret: Beads of Ogre Might."),
  RQ("essence-of-eranikus", "The Essence of Eranikus", ["chained-essence-of-eranikus"], qid=3373, giver="Essence of Eranikus (drops from Shade of Eranikus, Sunken Temple)", src=["WIKI_EOE", "CDB"],
     loss={"questId": 3374, "label": "The Essence of Eranikus (2): handing the trinket to Itharius"},
     notes="In Classic the follow-up quest (3374) takes the trinket away for nothing. If that one shows DONE, the trinket is gone. One Forever guide says the trinket was removed from that follow-up's data, so this may not apply."),
  RQ("willix", "Willix the Importer", ["boar-signet"], qid=1144, giver="Willix the Importer, inside Razorfen Kraul (escort)", other=["Monkey Ring", "Snake Hoop", "Tiger Band"], src=["RFK_Q", "CDB"],
     notes="Razorfen Kraul was reworked in Forever; the quest ID may have changed. Pick ONE ring."),
  RQ("work-well-done", "Work Well Done", ["horn-of-ve-han"], giver="Tiala Whitemane / Ketharas, Mount Hyjal", src=["WIKI_WWD"],
     other=["Wild Wristguards", "Ring of Nature's Cycles", "Ketharas' Linked Belt", "Hermit's Pauldron"],
     notes="Forever-only quest; ID not published in sources I could read. Pick ONE reward."),
  RQ("greater-friend-library-60", "Greater Friend of the Library (level 60, 35 books)", ["museum-keeper-s-chain", "antique-bulwark"], giver="Garion Wendell (Stormwind library) / Owen Thadd (Undercity)", src=["WIKI_GFL", P],
     notes="Three different quests share this name (20, 25 and 35 books). Only the level 60 one gives these items. ID not published in sources I could read."),
  RQ("bristlecone-cloak-quest", "Bristlecone Cloak quest (Mount Hyjal)", ["bristlecone-cloak"], src=[A], notes="The AoE guide doesn't name the quest. Find it on Wowhead Forever via the cloak's page."),
  RQ("fatebound-buckler-quest", "Tor'Rel quest (Fatebound Buckler)", ["fatebound-buckler"], src=[A], notes="Quest name not given in the guide."),
  RQ("jom-jom", "Jom-jom's Escape", ["clobrok-s-block-rock"], faction="H", src=[A]),
  RQ("wood-remains", "Wood Remains", ["sawyer-family-seal"], faction="H", src=[A]),
  RQ("into-sm-horde", "Into The Scarlet Monastery", ["dragon-s-blood-necklace"], faction="H", src=[A]),
  RQ("token-of-vengeance", "A Token of Vengeance", ["semblance-of-twilight"], faction="H", src=[A]),
  RQ("job-opening", "Job Opening: Guard Captain of Revantusk Village", ["rune-of-the-guard-captain"], faction="H", src=[R]),
  RQ("eye-of-command", "The Eye of Command", ["frostwolf-insignia-rank-6"], faction="H", src=[P]),
]
_ids = {i["id"] for i in ITEMS}
for q in REWARD_QUESTS:
    for r in q["rewards"]:
        assert r in _ids, (q["id"], r)
        it = next(i for i in ITEMS if i["id"] == r)
        it.setdefault("rewardQuests", []).append(q["id"])

# ---------------------------------------------------------------- PROFILE TARGET TABLES (from the guide tables)
def ids(d): return {k: re.sub(r"[^a-z0-9]+", "-", v.lower()).strip("-") for k, v in d.items()}
POSITIONS = ["head","neck","shoulders","back","chest","wrists","hands","waist","legs","feet","ring1","ring2","trinket1","trinket2","weapon","offhand","relic"]
PROFILES = {
  "ret": {"name": "Retribution", "color": "#e8b04b", "positions": ["head","neck","shoulders","back","chest","wrists","hands","waist","legs","feet","ring1","ring2","trinket1","trinket2","weapon","relic"],
    "sets": {"bis": {"label": "Pre-Raid BiS", "items": ids({"head":"Soulforge Greathelm","neck":"Mark of Fordring","shoulders":"Soulforge Spaulders","back":"Arcanoweave Cloak","chest":"Soulforge Breastplate","wrists":"Soulforge Bracers","hands":"Storm Gauntlets","waist":"Soulforge Belt","legs":"Champion's Legplates","feet":"Soulforge Warboots","ring1":"Channeler's Ring","ring2":"Don Mauricio's Band of Domination","trinket1":"Heart of Wyrmthalak","trinket2":"Smolderweb's Eye","weapon":"Nightfall","relic":"Libram of Law"})},
             "realistic": {"label": "Realistic", "items": ids({"head":"Soulforge Greathelm","neck":"Mark of Fordring","shoulders":"Soulforge Spaulders","back":"Arcanoweave Cloak","chest":"Soulforge Breastplate","wrists":"Soulforge Bracers","hands":"Soulforge Gauntlets","waist":"Soulforge Belt","legs":"Soulforge Legplates","feet":"Soulforge Warboots","ring1":"Blackstone Ring","ring2":"Ring of Demonic Guile","trinket1":"Heart of Wyrmthalak","trinket2":"Smolderweb's Eye","weapon":"Hammer of Thundering Hooves","relic":"Libram of Hope"})}},
    "notes": "Raid hit target 8%; Precision 3/3 gives 3%, so 5% from gear (guide). Dwarves +1% from Artisan's Precision. Talents assumed: 12/8/31 raid, 16/4/31 dungeon."},
  "aoe": {"name": "AoE Farming", "color": "#5bc0be", "positions": ["head","neck","shoulders","back","chest","wrists","hands","waist","legs","feet","ring1","ring2","trinket1","trinket2","weapon","offhand","relic"],
    "sets": {"avoid": {"label": "Avoidance set", "items": ids({"head":"Krol'dok Warplate Helmet","neck":"Talisman of Evasion","shoulders":"Krol'dok Warplate Pauldrons","back":"Bristlecone Cloak","chest":"Krol'dok Warplate Chest","wrists":"Iron-Wrought Cuffs","hands":"Krol'dok Warplate Gauntlets","waist":"Girdle of Extracted Answers","legs":"Krol'dok Warplate Legplates","feet":"Boots of Avoidance","ring1":"Naglering","ring2":"Boar Signet","trinket1":"Uther's Strength","trinket2":"Chained Essence of Eranikus","offhand":"Crest of Retribution"})},
             "bv": {"label": "Block-value set", "items": ids({"head":"Krol'dok Warplate Helmet","neck":"Clobrok's Block Rock","shoulders":"Justice Pauldrons","back":"Bristlecone Cloak","chest":"Krol'dok Warplate Chest","wrists":"Iron-Wrought Cuffs","hands":"Krol'dok Warplate Gauntlets","waist":"Girdle of Extracted Answers","legs":"Krol'dok Warplate Legplates","feet":"Master Cannoneer Boots","ring1":"Sawyer Family Seal","ring2":"Zarmok's Plated Signet","trinket1":"Uther's Strength","trinket2":"Chained Essence of Eranikus","weapon":"Scaleguard Scimitar","offhand":"Petrified Bark Shield","relic":"Steadfast Libram"})}},
    "notes": "Avoidance set for mobs 15-20 levels below you (SM Armory, Cathedral courtyard, Stockade). Block-value set for near-level mobs (Krol'dok trash, Dire Maul, SM at 55-58). Main hand in the avoidance set is 'any slow one-hander' (more Seal of Light heals). Alliance block-value set swaps in Talisman of Evasion and Boar Signet (guide: 96 BV vs Horde 120)."},
  "prot": {"name": "Protection", "color": "#7aa2f7", "positions": ["head","neck","shoulders","back","chest","wrists","hands","waist","legs","feet","ring1","ring2","trinket1","trinket2","weapon","offhand","relic"],
    "sets": {"bis": {"label": "Pre-Raid BiS (375 Def, 4% hit)", "items": ids({"head":"Soulforge Faceguard","neck":"Museum Keeper's Chain","shoulders":"Darkspear Mantle","back":"Redoubt Cloak","chest":"Soulforge Chestguards","wrists":"Soulforge Wristguards","hands":"Soulforge Handguards","waist":"Warder's Waistguard","legs":"Soulforge Legguards","feet":"Soulforge Sabatons","ring1":"Ring of Awareness","ring2":"Blood of the Martyr","trinket1":"Mark of the Chosen","trinket2":"Adaptive Combat Assistant","weapon":"Sageblade","offhand":"Draconian Aegis of the Legion","relic":"Libram of Law"})},
             "realistic": {"label": "Realistic (399 Def, 5.3% hit)", "items": ids({"head":"Soulforge Faceguard","neck":"Horn of Ve'han","shoulders":"Soulforge Pauldrons","back":"Redoubt Cloak","chest":"Soulforge Chestguards","wrists":"Soulforge Wristguards","hands":"Soulforge Handguards","waist":"Soulforge Waistguard","legs":"Soulforge Legguards","feet":"Soulforge Sabatons","ring1":"Ring of Awareness","ring2":"Ring of Demonic Potency","trinket1":"Mark of the Chosen","trinket2":"Force of Will","weapon":"Mastersmith's Hammer","offhand":"Draconian Deflector","relic":"Libram of Hope"})},
             "defcap": {"label": "Defense cap (440)", "items": ids({"head":"Soulforge Faceguard","neck":"Horn of Ve'han","shoulders":"Stockade Pauldrons","back":"Redoubt Cloak","chest":"Soulforge Chestguards","wrists":"Soulforge Wristguards","hands":"Warder's Gloves","waist":"Warder's Waistguard","legs":"Legplates of Vigilance","feet":"Soulforge Sabatons","ring1":"Ring of Awareness","ring2":"Band of the Steadfast Hero","trinket1":"Defender's Grip Stabilizer","trinket2":"The Lion Horn of Stormwind","weapon":"Sageblade","offhand":"Draconian Deflector","relic":"Libram of Law"})}},
    "notes": "440 Defense removes raid-boss crits (level 63); 435 for level 62 dungeon bosses. Anticipation 5/5 = +20 Def. 8% hit stops Holy Strike/melee misses. Defense enchants (neck +5, bracer +9) are not counted in the guide totals. Warder's pieces are Blacksmith-only (BoP)."},
}
SLOT_OF_POSITION = {"head":["Head"],"neck":["Neck"],"shoulders":["Shoulders"],"back":["Back"],"chest":["Chest"],"wrists":["Wrists"],"hands":["Hands"],"waist":["Waist"],"legs":["Legs"],"feet":["Feet"],"ring1":["Ring"],"ring2":["Ring"],"trinket1":["Trinket"],"trinket2":["Trinket"],"weapon":["Two-Hand","Main Hand"],"offhand":["Shield"],"relic":["Relic"]}

# ---------------------------------------------------------------- QUESTLINES
def S(sid, title, where, task, *, qid=None, qids=None, parts=None, npc=None, gold=0, group=False, mats=None, note=None, ver="guide", extra=0):
    # qids: any of these completed = step done (faction or variant copies). parts: earlier quests of a multi-quest step.
    qids = qids or ([qid] if qid else [])
    qid = qid or (qids[0] if qids else None)
    return {"id": sid, "title": title, "where": where, "task": task, "questId": qid, "questIds": qids, "partIds": parts or [], "extraGold": extra,
            "link": f"https://www.wowhead.com/forever/quest={qid}" if qid else None,
            "npc": npc, "gold": gold, "group": group, "materials": mats or [], "note": note, "verification": ver}

MOUNT_MATS = [
    {"id":"runecloth","name":"Runecloth","need":40,"source":"Humanoids level 50-60; Auction House","wowheadId":14047},
    {"id":"arcanite-bar","name":"Arcanite Bar","need":6,"source":"Alchemy transmute (Arcane Crystal + Thorium Bar, cooldown); Auction House","wowheadId":12360},
    {"id":"arthas-tears","name":"Arthas' Tears","need":10,"source":"Herbalism in the Plaguelands and Felwood; Auction House","wowheadId":8836},
    {"id":"strat-holy-water","name":"Stratholme Holy Water","need":5,"source":"Supply crates in both sides of Stratholme; binds on pickup (cannot be bought)","wowheadId":13180},
    {"id":"manna-biscuit","name":"Enriched Manna Biscuit","need":20,"source":"Argent Dawn quartermasters (Friendly required), about 63 silver each per the guide","wowheadId":13724},
    {"id":"azerothian-diamond","name":"Azerothian Diamond","need":1,"source":"Rich Thorium Veins; Auction House","wowheadId":12800},
    {"id":"pristine-black-diamond","name":"Pristine Black Diamond","need":1,"source":"World drop from level 55-60 mobs; Auction House","wowheadId":18335},
]
QUESTLINES = {
 "mount_alliance": {"name": "Paladin Charger (Alliance: Human/Dwarf)", "faction": "A", "goldTotal": 350, "sources": ["CC_MOUNT"],
   "prereq": "Level 60. Summon Warhorse (level 40, The Tome of Nobility, quest 1661, Duthorian Rall, Cathedral of Light, Stormwind ~50.6,47.5) teaches Apprentice Riding for free. Argent Dawn Friendly for biscuits.",
   "materials": MOUNT_MATS,
   "steps": [
     S("ma0","Summon Warhorse (prerequisite)","Stormwind City","The Tome of Nobility from Duthorian Rall. Free; teaches Apprentice Riding.",qid=1661,npc="Duthorian Rall (Cathedral of Light ~50.6, 47.5)"),
     S("ma1","Lord Grayson Shadowbreaker","Stormwind City","Talk to Duthorian Rall, then Lord Grayson Shadowbreaker (Cathedral of Light ~48.5, 50.0). Accept both branches.",qid=7638,npc="Lord Grayson Shadowbreaker"),
     S("ma2a","Emphasis on Sacrifice","Ironforge, Mystic Ward","Pay High Priest Rohan 150g for Rohan's Exorcism Censer.",qid=7637,npc="High Priest Rohan",gold=150),
     S("ma2b","To Show Due Judgment","Ironforge -> Stormwind","Return the censer to Grayson.",qid=7639,npc="Lord Grayson Shadowbreaker"),
     S("ma2c","Exorcising Terrordale","Eastern Plaguelands (Terrordale, NW)","Kill 25 Terrordale Spirits: stand in a green circle and use the censer (1-3 spirits per use). Best spot SE of the ruined town near the Terrorweb Tunnel exit (~21.6, 34.8). ~30 min solo.",qid=7640,note="Buy the 20 biscuits on this trip (Light's Hope Chapel)."),
     S("ma3a","The Work of Grimand Elmore","Stormwind, Dwarven District","Speak with Grimand Elmore (~59.6, 34.0; may walk to the forge).",qid=7641,npc="Grimand Elmore"),
     S("ma3b","Collection of Goods","Stormwind","Hand in 40 Runecloth, 6 Arcanite Bar, 10 Arthas' Tears, 5 Stratholme Holy Water and 150g.",qid=7642,npc="Grimand Elmore",gold=150,mats=["runecloth","arcanite-bar","arthas-tears","strat-holy-water"]),
     S("ma3c","Grimand's Finest Work","Stormwind","Grimand forges the Arcanite Barding; take it to Grayson (he keeps it until Terrordale is done).",qid=7648),
     S("ma4b","Manna-Enriched Horse Feed","Southshore, Hillsbrad Foothills","Merideth Carlson (stable master, ~52.0, 55.6): 20 Enriched Manna Biscuits + 50g. Free replacement if lost.",qid=7645,npc="Merideth Carlson",gold=50,mats=["manna-biscuit"],extra=12.6),
     S("ma4a","Ancient Equine Spirit","Dire Maul West, Feralas","Kill Tendris Warpwood (clear Ironbark Protectors first). Feed the ghost horse. Crescent Key or a Rogue needed for the door. Everyone in the group gets the spirit.",qid=7643,npc="Tendris Warpwood",group=True),
     S("ma4c","Blessed Arcanite Barding","Dire Maul -> Stormwind","Starts automatically; return the blessed barding to Grayson.",qid=7644),
     S("ma5","The Divination Scryer","Stormwind","Hand in 1 Azerothian Diamond + 1 Pristine Black Diamond. Accept Judgment and Redemption at once (Lord Grayson's Satchel).",qid=7646,mats=["azerothian-diamond","pristine-black-diamond"]),
     S("ma6","Judgment and Redemption","Scholomance (Great Ossuary / Rattlegore's room)","Full group. Clear the room incl. Rattlegore, use the scryer, judge 4 spirit waves with the right seal, kill Death Knight Darkreaver, judge Charger's Lost Soul, give it and the barding to Darkreaver's Fallen Charger. Teaches Summon Charger + Journeyman Riding.",qid=7647,group=True,
       note="Classic seal order: 1 Wisdom, 2 Justice, 3 Righteousness, 4 Light. The guide warns Forever reworked seals, so the order may differ (UNVERIFIED). Train top-rank seals. Cleanse ready for wave 3 disease. One attempt per scryer; on failure abandon and retake for a new satchel."),
   ]},
 "mount_horde": {"name": "Forsaken Charger (Undead)", "faction": "H", "goldTotal": 350, "sources": ["CC_MOUNT"],
   "prereq": "Level 60. Summon Warhorse (level 40): Report to Danitha (97022) then A Paladin's Steed (94971), Danitha Morr, Bandarion Keep, Tirisfal Glades (22.0, 44.6). Free. Argent Dawn Friendly for biscuits.",
   "materials": MOUNT_MATS,
   "steps": [
     S("mh0","A Paladin's Steed (prerequisite)","Bandarion Keep, Tirisfal Glades","Report to Danitha (97022), then A Paladin's Steed. Free warhorse + Apprentice Riding.",qid=94971,npc="Danitha Morr (22.0, 44.6)"),
     S("mh1","A Worthy Endeavor","Bandarion Keep","From Alodan the Hopeful, Breton Samuels or Garen Largo at level 60; talk to Danitha Morr.",qid=97174,npc="Danitha Morr"),
     S("mh2","Due Sacrifice","Orgrimmar","Pay High Priest Zayus 150g for the censer.",qid=97175,npc="High Priest Zayus",gold=150),
     S("mh3","Exorcising Terrordale","Terrordale, Eastern Plaguelands","Destroy 25 Terrordale Spirits with the censer.",qid=97176),
     S("mh4","Acts of Mercy","Bandarion Keep","Return the censer to Danitha.",qid=97177),
     S("mh5","Ott of Tarren Mill","Tarren Mill, Hillsbrad Foothills","Talk to Ott.",qid=97178,npc="Ott"),
     S("mh6","Collection of Goods","Tarren Mill","Bring 40 Runecloth, 6 Arcanite Bar, 10 Arthas' Tears, 5 Stratholme Holy Water, 150g.",qid=97179,npc="Ott",gold=150,mats=["runecloth","arcanite-bar","arthas-tears","strat-holy-water"]),
     S("mh7","Ott's Finest Work","Bandarion Keep","Take the Arcanite Barding to Danitha.",qid=97180),
     S("mh9","Manna-Enriched Horse Feed","Eastern Plaguelands","Bring Nathanos Blightcaller 20 biscuits + 50g.",qid=97186,npc="Nathanos Blightcaller",gold=50,mats=["manna-biscuit"],extra=12.6),
     S("mh8","An Offering of Vengeance","Dire Maul West, Feralas","Free the spirit from Tendris Warpwood; give feed and barding. Group required.",qid=97182,group=True,note="If it doesn't appear, confirm Ott's Finest Work is turned in (some players report it missing anyway)."),
     S("mh10","Blessed Arcanite Barding","Bandarion Keep","Return the blessed barding to Danitha.",qid=97183),
     S("mh11","The Divination Scryer","Bandarion Keep","Bring 1 Azerothian Diamond + 1 Pristine Black Diamond.",qid=97184,mats=["azerothian-diamond","pristine-black-diamond"]),
     S("mh12","Justice and Retribution","Scholomance","Use the scryer, beat the 4 waves and Death Knight Darkreaver. Teaches Summon Forsaken Charger + Journeyman Riding.",qid=97185,group=True,note="Mechanics match the Alliance chain; seal order may differ in Forever (UNVERIFIED)."),
   ]},
 "tier05": {"name": "Tier 0.5 (Soulforge) questline", "faction": "both", "linear": True,
   "idNote": "Quest IDs from Wowhead's WoW Forever data. Class-specific hand-ins use the Alliance Paladin versions (8908, 8933, 8954, 9002); Horde Paladin versions are not checked.", "goldTotal": 227, "sources": ["CC_T05", "WT_T05"],
   "prereq": "Level 58 to start (quests are level 60). Argent Dawn Honored to buy the Hallowed Brazier. Lightforge pieces handed in at each stage (bracers first). Starts with Deliana (Ironforge 43.5, 52.6) or Mokvar (Orgrimmar 35.0, 38.3).",
   "materials": [
     {"id":"t05-samples","name":"Winterspring Blood Sample (A) / Silithus Venom Sample (H)","need":15,"source":"Winterspring beasts (Alliance) or Silithus spiders/scorpions (Horde)"},
     {"id":"t05-converter","name":"Delicate Arcanite Converter","need":1,"source":"Engineering (needs an Arcanite Bar) or Auction House"},
     {"id":"t05-gee","name":"Greater Eternal Essence","need":4,"source":"Disenchanting or Auction House"},
     {"id":"t05-stonescale","name":"Stonescale Oil","need":10,"source":"Alchemy or Auction House"},
     {"id":"t05-ash","name":"Volcanic Ash","need":25,"source":"Burning Steppes lava pools"},
     {"id":"t05-ecto-s","name":"Scorched Ectoplasm","need":12,"source":"Silithus (Hunting for Ectoplasm)"},
     {"id":"t05-ecto-f","name":"Frozen Ectoplasm","need":12,"source":"Winterspring"},
     {"id":"t05-ecto-st","name":"Stable Ectoplasm","need":12,"source":"Eastern Plaguelands"},
     {"id":"t05-darkiron","name":"Dark Iron Bar","need":3,"source":"Black Forge (Blackrock Depths) or Auction House"},
     {"id":"t05-enchleather","name":"Enchanted Leather","need":20,"source":"Enchanting or Auction House"},
     {"id":"t05-mooncloth","name":"Mooncloth","need":3,"source":"Tailoring or Auction House"},
     {"id":"t05-hide","name":"Cured Rugged Hide","need":4,"source":"Leatherworking or Auction House"},
     {"id":"t05-warbeads","name":"Ogre Warbeads","need":25,"source":"Ogres in Dire Maul and Blackrock Spire"},
     {"id":"t05-darkrune","name":"Dark Rune","need":4,"source":"Scourge in Scholomance / Stratholme or Auction House"},
     {"id":"t05-lbs","name":"Large Brilliant Shard","need":8,"source":"Disenchanting level 56+ rare/epic or Auction House"},
     {"id":"t05-bloodkelp","name":"Bloodkelp","need":20,"source":"Strashaz naga, Alcaz Island (Dustwallow Marsh)"},
     {"id":"t05-bracer","name":"Blackrock Bracer","need":40,"source":"Orcs in Lower and Upper Blackrock Spire"},
     {"id":"t05-flask","name":"Flask of Supreme Power","need":1,"source":"Alchemy or Auction House"},
     {"id":"t05-brazier","name":"Hallowed Brazier","need":1,"source":"Argent Dawn quartermaster at Honored, about 127g (guide figure)"},
   ],
   "steps": [
     S("t1","An Earnest Proposition","Deliana / Mokvar","Hand in Lightforge Bracers, 15 samples and 20g. Receive Soulforge bracers (pick the Retribution version).",gold=20,mats=["t05-samples"],qids=[8908]),
     S("t2","A Supernatural Device","Gadgetzan","Take the container to Mux Manascrambler (52.4, 27.2).",qids=[8922,8923]),
     S("t3","The Ectoplasmic Distiller","Gadgetzan","Bring Delicate Arcanite Converter, 4 Greater Eternal Essence, 10 Stonescale Oil, 25 Volcanic Ash and 40g.",gold=40,mats=["t05-converter","t05-gee","t05-stonescale","t05-ash"],qids=[8921]),
     S("t4","Hunting for Ectoplasm","Silithus, Winterspring, Eastern Plaguelands","Collect 12 Scorched, 12 Frozen and 12 Stable Ectoplasm.",mats=["t05-ecto-s","t05-ecto-f","t05-ecto-st"],note="Goblin Rocket Fuel from Mux's shop (amount/price not stated).",qids=[8924]),
     S("t5","A Portable Power Source","Burning Steppes","Kill Magma Lord Bokk for the Magma Core.",qids=[8925]),
     S("t6","A Shifty Merchant","Darkwhisper Gorge, Winterspring","Buy the Fel Elemental Rod from Vi'el for 40g.",gold=40,qids=[8928]),
     S("t7","Return to Deliana / Mokvar","Gadgetzan -> home city","Bring the Extra-Dimensional Ghost Revealer home.",qids=[8977]),
     S("t8","Just Compensation","Deliana / Mokvar","Hand in Lightforge Belt + Gauntlets. Pick the Retribution box (Soulforge Belt + Gauntlets).",qids=[8933]),
     S("t9","In Search of Anthion","Stratholme Main Gate (26.1, 11.3)","Speak with Anthion Harmon using the Ghost Revealer.",qids=[8929,8930]),
     S("t10","Dead Man's Plea","Stratholme (Undead side)","Kill Baron Rivendare within the time limit and free Ysida Harmon.",group=True,note="Also a Lightforge Legplates and Skullforge Reaver kill.",qids=[8945]),
     S("t11","Proof of Life","Stratholme","Bring Ysida's Locket to Anthion.",qids=[8946]),
     S("t12","Anthion's Strange Request","Stratholme","Bring 3 Dark Iron Bar, 20 Enchanted Leather, 3 Mooncloth, 4 Cured Rugged Hide.",mats=["t05-darkiron","t05-enchleather","t05-mooncloth","t05-hide"],qids=[8947]),
     S("t13","Anthion's Old Friend","Dire Maul library","Take the Incomplete Banner of Provocation to Falrin Treeshaper.",qids=[8948]),
     S("t14","Falrin's Vendetta","Dire Maul","Bring 25 Ogre Warbeads; choose Beads of Ogre Might (Ret) or Beads of Ogre Mojo.",mats=["t05-warbeads"],group=True,qids=[8949]),
     S("t15","The Instigator's Enchantment","Dire Maul","Bring 1 Jeering Spectre's Essence (Dire Maul West), 4 Dark Rune, 8 Large Brilliant Shard.",mats=["t05-darkrune","t05-lbs"],group=True,qids=[8950]),
     S("t16","The Challenge","Ring of Law, Blackrock Depths","Plant the Banner of Provocation, defeat Theldren and gladiators; bring the Top Piece of Lord Valthalak's Amulet to Anthion.",group=True,qids=[9015]),
     S("t17","Anthion's Parting Words","Anthion, then Deliana / Mokvar","Hand in Lightforge Boots, Legplates, Spaulders. Pick the Retribution box.",qids=[8954]),
     S("t18","Bodley's Unfortunate Fate","Blackrock Mountain","Find Bodley near the Blackrock Spire entrance with the Ghost Revealer.",qids=[8960,9032]),
     S("t19","Three Kings of Flame","BRD, UBRS, Burning Steppes","Bring Incendicite of Incendius (BRD), Ember of Emberseer (UBRS), Ash of Asharell (Executor Asharell, level 62 elite, cave in southern Burning Steppes ~74, 66, 5-player group) and a Hallowed Brazier.",group=True,mats=["t05-brazier"],extra=127,note="Hallowed Brazier ~127g at Argent Dawn Honored.",qids=[8961]),
     S("t20","Components of Importance","Bodley","Bring one relic: Druidical Remains (Silithus), Starbreeze Village Relic (Winterspring), Brilliant Sword of Zealotry (Tyr's Hand, EPL) or Soul Ashes of the Banished (Purgation Isle).",qids=[8962,8963,8964,8965]),
     S("t21","The Left Piece of Lord Valthalak's Amulet","One of four dungeons","Summon a boss with the Brazier of Beckoning (Mor Grayhoof LBRS, Isalien DM East, Jarien & Sothos Stratholme, Kormok Scholomance); bring back the Left Piece.",group=True,note="Pick the summon that drops gear you want: Isalien (Libram of Hope), Jarien & Sothos (Legplates of Vigilance), Kormok (Band of the Steadfast Hero, Blade of Necromancy).",qids=[8966,8967,8968,8969]),
     S("t22","I See Alcaz Island In Your Future...","Alcaz Island, Dustwallow Marsh","Bring 20 Bloodkelp.",mats=["t05-bloodkelp"],qids=[8970]),
     S("t23","More Components of Importance","Bodley","Bring a second relic; choose Bloodkelp Elixir of Dodging or of Resistance.",qids=[8985,8986,8987,8988]),
     S("t24","The Right Piece of Lord Valthalak's Amulet","One of four dungeons","Summon a boss again and bring back the Right Piece.",group=True,qids=[8989,8990,8991,8992]),
     S("t25","Final Preparations","Bodley","Bring 40 Blackrock Bracer and 1 Flask of Supreme Power.",mats=["t05-bracer","t05-flask"],qids=[8994]),
     S("t26","Mea Culpa, Lord Valthalak","Upper Blackrock Spire","Summon and kill Lord Valthalak in The Beast's chamber (full group, real tank/healer), use the Amulet on the corpse, return to his spirit.",group=True,note="Drops Draconian Aegis of the Legion (Prot BiS shield).",qids=[8995]),
     S("t27","Return to Bodley","Bodley","Receive the Brazier of Invocation and its User's Manual.",qids=[8996]),
     S("t28","Back to the Beginning","Deliana / Mokvar","Report back.",qids=[8997,8998]),
     S("t29","Saving the Best for Last","Deliana / Mokvar","Hand in Lightforge Helm + Breastplate. Pick the Retribution box (Greathelm + Breastplate). Deliana/Mokvar then sell other spec versions (price unpublished).",qids=[9002]),
   ]},
}

GOLD = {
  "fixed": [
    {"label": "Paladin Charger quest fees (censer 150, Collection of Goods 150, horse feed 50)", "gold": 350, "source": "CC_MOUNT", "questline": "mount"},
    {"label": "20 Enriched Manna Biscuits (~63s each per guide)", "gold": 12.6, "source": "CC_MOUNT", "questline": "mount", "note": "Guide figure; vendor price may vary with reputation discount."},
    {"label": "Tier 0.5 quest gold (20 + 40 Mux + 40 Vi'el)", "gold": 100, "source": "CC_T05", "questline": "tier05", "note": "Guide stage table shows 80g for stage 2 = Mux 40 + Vi'el 40."},
    {"label": "Hallowed Brazier (Argent Dawn Honored)", "gold": 127, "source": "CC_T05", "questline": "tier05", "note": "'About 127g' per guide; reputation discounts may apply."},
  ],
  "variable": [
    "Mount: 40 Runecloth, 6 Arcanite Bar, 10 Arthas' Tears, Azerothian Diamond, Pristine Black Diamond (AH; Arcanite and the Pristine Black Diamond are usually the expensive ones). Stratholme Holy Water is BoP: farm it.",
    "Tier 0.5: Delicate Arcanite Converter, 4 Greater Eternal Essence, 10 Stonescale Oil, 3 Dark Iron Bar, 20 Enchanted Leather, 3 Mooncloth, 4 Cured Rugged Hide, 4 Dark Rune, 8 Large Brilliant Shard, Flask of Supreme Power (often the single most expensive mat), Goblin Rocket Fuel.",
    "BoE gear: Krol'dok Warplate Pauldrons/Gauntlets/Legplates, Boots of Avoidance, Uther's Strength, Skullflame Shield, Iron-Wrought Cuffs, Lightforge Bracers/Belt/Gauntlets, Truesilver Breastplate, Hand of Edward the Odd.",
    "Crafted: Storm Gauntlets, Sageblade, Champion's Legplates, Nightfall, Justice Pauldrons, Steadfast Libram, Arcanite Reaper (crafter tip + mats).",
    "Enchants/consumables: Thorium Shield Spike, Steel Weapon Chain, Absorption, Deflection enchants, Dragonbreath Chili, elixirs.",
  ],
  "notes": "No live Auction House prices were available. Every market price in this tracker is UNKNOWN on purpose: check your server's AH. Other classes pay 1,000g for Journeyman Riding; Paladins get it from the Charger quest."
}


# ---------------------------------------------------------------- ATTUNEMENTS (shown as questlines)
SOURCES.update({
  "CC_ATT": {"title": "ConquestCapped: WoW Forever attunements and keys (updated 2 Dec 2026)", "url": "https://conquestcapped.com/guides/wow-forever/wow-forever-attunements/"},
  "WT_ONY_A": {"title": "Warcraft Tavern: Onyxia's Lair attunement, Alliance (WoW Forever)", "url": "https://www.warcrafttavern.com/forever/guides/onyxias-lair-attunement-alliance/"},
  "METHOD_ONY": {"title": "Method: Onyxia's Lair attunement in WoW Forever", "url": "https://www.method.gg/wow-forever/onyxias-lair-attunement-in-wow-forever-how-to-get-the-drakefire-amulet"},
})
QUESTLINES.update({
 "ony_alliance": {"name": "Onyxia's Lair attunement (Alliance)", "kind": "attunement", "faction": "A", "goldTotal": 0, "linear": True, "keyItem": "drakefire",
   "sources": ["WT_ONY_A", "CC_ATT", "METHOD_ONY"],
   "prereq": "First quest from level 48, last from level 50; the raid itself is level 60 and opens 9 December 2026. Per character: every raider needs their own Drakefire Amulet in their bags. Needs Blackrock Depths twice and one Upper Blackrock Spire run (someone with the Seal of Ascension).",
   "materials": [],
   "steps": [
     S("o1","Dragonkin Menace","Burning Steppes (Morgan's Vigil)","Kill 15 Black Broodlings, 10 Black Dragonspawn, 4 Black Wyrmkin and 1 Black Drake near the cave north of Morgan's Vigil.",qid=4182,npc="Helendis Riverhorn"),
     S("o2","The True Masters","Lakeshire -> Stormwind -> Burning Steppes","Deliver the letter to Magistrate Solomon in Lakeshire, stop in Stormwind, talk to Ragged John in northern Burning Steppes, then report to Marshal Maxwell.",qids=[4224],parts=[4183,4184,4185,4186,4223],npc="Magistrate Solomon, Ragged John, Marshal Maxwell"),
     S("o3","Marshal Windsor","Blackrock Depths (Detention Block)","Find Marshal Windsor in the cell at the far southeast of the Detention Block.",qid=4241,group=True,note="The Prison Cell Key drops from High Interrogator Gerstahn about half the time; Rogues can pick the lock."),
     S("o4","Abandoned Hope","Burning Steppes (Morgan's Vigil)","Return to Marshal Maxwell.",qid=4242,npc="Marshal Maxwell"),
     S("o5","A Crumpled Up Note","Blackrock Depths","Kill mobs in BRD until A Crumpled Up Note drops; bring it to Windsor in his cell.",qid=4264,group=True),
     S("o6","A Shred of Hope","Blackrock Depths","Loot Windsor's lost information from Golem Lord Argelmach and General Angerforge; return to Windsor.",qid=4282,group=True,note="Same bosses as Naglering and Force of Will."),
     S("o7","Jail Break!","Blackrock Depths -> Burning Steppes","Escort Marshal Windsor out of BRD (clear the way first), then turn in to Marshal Maxwell.",qid=4322,group=True,note="The escort is long and fails easily: clear the route before starting."),
     S("o8","Stormwind Rendezvous","Stormwind City","Speak to Squire Rowe, then Marshal Windsor outside the city gates.",qid=6402,npc="Squire Rowe"),
     S("o9","The Great Masquerade","Stormwind City","Protect Reginald Windsor as he walks through Stormwind. Bolvar does most of the fighting; stay alive.",qid=6403),
     S("o10","The Dragon's Eye","Mazthoril, Winterspring","Bring the Fragment of the Dragon's Eye to Haleh at the back of the Mazthoril cave.",qid=6501,npc="Haleh"),
     S("o11","Drakefire Amulet","Upper Blackrock Spire","Kill General Drakkisath, loot Blood of the Black Dragon Champion, return to Haleh for the Drakefire Amulet.",qid=6502,group=True,npc="Haleh"),
   ]},
 "ubrs_seal": {"name": "Seal of Ascension (UBRS key)", "kind": "attunement", "faction": "both", "goldTotal": 0, "linear": True, "keyItem": "seal",
   "sources": ["CC_UBRS", "CC_ATT"],
   "prereq": "Quests start at level 57. One holder opens the UBRS door for the whole group, so you only need it if nobody in your groups has one. You need UBRS for Tier 0.5 (The Beast, Drakkisath, Valthalak) and the Onyxia attunement.",
   "materials": [],
   "steps": [
     S("u1","Loot an Unadorned Seal of Ascension","Lower Blackrock Spire","Drops from most orcs, ogres and trolls in LBRS (best: Bloodaxe Evoker and Smolderthorn Witch Doctor, 35%). Unique; carry it while you talk to Vaelan.",group=True),
     S("u2","Seal of Ascension: the three gemstones","Lower Blackrock Spire (Vaelan, ledge near Hordemar City)","Bring Vaelan the Gemstones of Smolderthorn (War Master Voone, 41%), Spirestone (Highlord Omokk, 32%) and Bloodaxe (Overlord Wyrmthalak, 32%). About five full runs on average.",qid=4742,group=True,npc="Vaelan"),
     S("u3","Seal of Ascension: Emberstrife","Wyrmbog, Dustwallow Marsh (56.6, 87.6)","Bring Emberstrife (level 61 elite) to about 10%, place the Unforged Seal, use the Orb on him, let his Flames hit the seal, loot the Forged Seal, return to Vaelan.",qid=4743,group=True,note="The placed seal lasts 2 minutes: only place it at the 'will is faltering' message."),
   ]},
 "keys": {"name": "Keys and smaller unlocks", "kind": "attunement", "faction": "both", "goldTotal": 0, "linear": False,
   "sources": ["CC_ATT", "CC_KEYS"],
   "prereq": "Independent of each other. Each one saves time on runs you'll do anyway. Ticked automatically when the key is in your bags at an import.",
   "materials": [],
   "steps": [
     S("k1","Crescent Key","Dire Maul East","Chase Pusillin the imp through Dire Maul East and kill him. Opens Dire Maul West and North (Tendris for the Charger, Falrin for Tier 0.5, the tribute run).",group=True),
     S("k2","Key to the City","Stratholme (Live side)","Drops from Magistrate Barthilas. Opens the Service Gate straight to the Undead side.",group=True),
     S("k3","The Key to Scholomance","Chillwind Camp, Western Plaguelands","Finish the Skeleton Key chain (final quest needs level 55). Opens the Scholomance gate; one player per group is enough.",qid=5505),
     S("k4","Legends of Maraudon","Maraudon","Start of the Scepter of Celebras chain: collect the two scepter parts.",qid=7044,group=True),
     S("k5","The Scepter of Celebras","Maraudon","Free Celebras the Redeemed and get the Scepter. Ports you to Earth Song Falls: needed for the solo Maraudon gold farm.",qid=7046,group=True),
     S("k6","Dark Iron Legacy","Blackrock Depths","Startable at 48. Get Ironfel from Fineous Darkvire, take it to Franclorn Forgewright's statue for the Shadowforge Key.",qid=3802,group=True),
   ]},
})
for sid, key in {"k1": "crescent", "k2": "city", "k3": "skeleton", "k5": "celebras", "k6": "shadowforge"}.items():
    next(x for x in QUESTLINES["keys"]["steps"] if x["id"] == sid)["keyItem"] = key
REPS = [{"name": "Argent Dawn", "factionId": 529, "needs": [
    {"standing": "Friendly", "why": "Enriched Manna Biscuits for the Charger"},
    {"standing": "Honored", "why": "Hallowed Brazier for Tier 0.5 (Three Kings of Flame)"}]}]

# ---------------------------------------------------------------- DUNGEON RUNS (for the farming plan)
# One entry per run you'd actually queue for (Dire Maul and Stratholme wings are separate runs).
# Levels: guide range and Group Finder minimum from wowforeverguides.com (checked 6 Dec 2026).
SOURCES.update({
  "FG_LVL": {"title": "WoW Forever Guides: dungeon level ranges (guide range, Group Finder level, door level)", "url": "https://wowforeverguides.com/dungeons/by-level"},
  "CC_KEYS": {"title": "ConquestCapped: WoW Forever attunements and dungeon keys", "url": "https://conquestcapped.com/guides/wow-forever/wow-forever-attunements/"},
  "CC_UBRS": {"title": "ConquestCapped: How to get the UBRS key in WoW Forever", "url": "https://conquestcapped.com/guides/wow-forever/wow-forever-ubrs-key/"},
  "LEP_UBRS": {"title": "Leprestore: WoW Forever UBRS guide (10 players)", "url": "https://leprestore.com/guides/world-of-warcraft-forever/wow-forever-upper-blackrock-spire-guide/"},
  "METHOD_BMH": {"title": "Method: Blackmaw Hold dungeon guide (Azshara, 55-60)", "url": "https://www.method.gg/wow-forever/dungeons/blackmaw-hold"},
  "WT_ATTUNE": {"title": "Warcraft Tavern: keys and attunements (braziers, Crescent Key)", "url": "https://warcrafttavern.com/wow-classic/guides/wow-classic-keys-and-attunements"},
})
KEYS = {
  "crescent": {"name": "Crescent Key", "wowheadId": 18249, "how": "Drops from Pusillin, the imp you chase through Dire Maul East. One holder (or a Rogue) opens the door."},
  "skeleton": {"name": "Skeleton Key", "wowheadId": 13704, "how": "The Key to Scholomance quest chain (Chillwind Camp, Western Plaguelands, for Alliance)."},
  "city": {"name": "Key to the City", "wowheadId": 12382, "how": "Drops from Magistrate Barthilas in Stratholme. Opens the Service Gate; without it you go in the Main Gate and walk through."},
  "celebras": {"name": "Scepter of Celebras", "wowheadId": 17191, "how": "One-time Maraudon quest chain. Ports you to Earth Song Falls; needed for the solo Maraudon farm.", "forFarm": True},
  "shadowforge": {"name": "Shadowforge Key", "wowheadId": 11000, "how": "Quest Dark Iron Legacy (3802), startable at 48: Fineous Darkvire's hammer Ironfel, then Franclorn Forgewright's statue in Blackrock Depths. Opens the Shadowforge doors.", "forFarm": True},
  "drakefire": {"name": "Drakefire Amulet", "wowheadId": 16309, "how": "End of the Onyxia attunement chain. Every raider needs their own in their bags.", "forFarm": True},
  "seal": {"name": "Seal of Ascension", "wowheadId": 12344, "how": "Three gemstones from Lower Blackrock Spire bosses, then the Emberstrife quest. One holder per group opens the door."},
}
def RUN(rid, name, dungeon, levels, finder, *, size=5, key=None, keyOptional=False, where="", notes="", src=None):
    return {"id": rid, "name": name, "dungeon": dungeon, "levels": levels, "finderLevel": finder, "size": size,
            "key": key, "keyOptional": keyOptional, "where": where, "notes": notes, "sources": src or ["FG_LVL"]}
RUNS = [
  RUN("strat-live", "Stratholme: Main Gate (Live)", STRAT, "58-60", 55, where="Eastern Plaguelands"),
  RUN("strat-ud", "Stratholme: Service Gate (Undead)", STRAT, "58-60", 55, key="city", keyOptional=True, where="Eastern Plaguelands",
      notes="Without the Key to the City you enter through the Main Gate and walk through to the Undead side.", src=["FG_LVL", "CC_KEYS"]),
  RUN("scholo", "Scholomance", SCHOLO, "58-60", 57, key="skeleton", where="Western Plaguelands (Caer Darrow)", src=["FG_LVL", "CC_KEYS"]),
  RUN("dm-east", "Dire Maul East", DM, "54-60", 54, where="Feralas"),
  RUN("dm-west", "Dire Maul West", DM, "56-60", 54, key="crescent", where="Feralas", src=["FG_LVL", "CC_KEYS"]),
  RUN("dm-north", "Dire Maul North (tribute)", DM, "56-60", 54, key="crescent", where="Feralas",
      notes="Tribute run: kill the bosses but leave the guards alive, so King Gordok's tribute chest is worth more.", src=["FG_LVL", "CC_KEYS"]),
  RUN("lbrs", "Lower Blackrock Spire", LBRS, "55-60", 53, where="Blackrock Mountain"),
  RUN("ubrs", "Upper Blackrock Spire", UBRS, "59-60", 53, size=10, key="seal", where="Blackrock Mountain",
      notes="Up to 10 players. One person with the Seal of Ascension opens the door.", src=["FG_LVL", "CC_UBRS", "LEP_UBRS"]),
  RUN("brd", "Blackrock Depths", BRD, "52-60", 48, where="Blackrock Mountain"),
  RUN("blackmaw", "Blackmaw Hold", "Blackmaw Hold", "55-60", 55, where="Northern Azshara", notes="Long, non-linear run (Method estimates 50-70 minutes).", src=["FG_LVL", "METHOD_BMH"]),
  RUN("shaper", "The Shaper's Terrace", "The Shaper's Terrace", "58-60", 60, where="Un'Goro Crater", notes="Group Finder lists it from level 60."),
  RUN("kroldok", "Krol'dok Stronghold", KROL, "40-45", 40, where="The Riverglades",
      notes="Far below your level. Blizzard calls it a 5-player dungeon; one source says the client allows 10."),
  RUN("alcaz", "Alcaz Prison", ALCAZ, "48-53", 48, where="Alcaz Island, Dustwallow Marsh", notes="Below your level."),
  RUN("maraudon", "Maraudon", "Maraudon", "46-55", 42, where="Desolace"),
  RUN("st", "Sunken Temple", "Temple of Atal'Hakkar", "50-60", 45, where="Swamp of Sorrows"),
  RUN("rfk", "Razorfen Kraul", "Razorfen Kraul", "29-38", 24, where="The Barrens"),
  RUN("bfd", "Blackfathom Deeps", "Blackfathom Deeps", "24-32", 22, where="Ashenvale"),
]
_RUN_IDS = {r["id"] for r in RUNS}
# Tarnished Undermine Reals: every boss level 55+ in these five dungeons, one per boss per day (ConquestCapped, 27 Nov 2026)
REALS_RUNS = {"brd", "lbrs", "ubrs", "dm-east", "dm-west", "dm-north", "scholo", "strat-live", "strat-ud"}
for r in RUNS:
    r["reals"] = r["id"] in REALS_RUNS
for it in ITEMS:
    if it["name"] in LF_HANDIN: it["handIn"] = {"questline": "tier05", "step": LF_HANDIN[it["name"]]}
# item -> runs. Boss names decide the wing; "classic" = wing taken from the Classic loot table (unverified for Forever).
def runs_for(it):
    g, b = it["source"]["group"], (it["source"].get("boss") or "") + " " + it["source"]["how"]
    if g == STRAT:
        if re.search(r"Timmy|Balnazzar|Willey|Jarien|Main Gate|Active Agent|Aurius|Unforgiven", b): return ["strat-live"]
        if re.search(r"Baron|Ramstein|Service Gate", b): return ["strat-ud"]
        return ["strat-live", "strat-ud"]
    if g == DM:
        if re.search(r"Alzzin|Isalien|East", b): return ["dm-east"]
        if re.search(r"Tendris|Tortheldrin|West", b): return ["dm-west"]
        return ["dm-north"]
    m = {SCHOLO: "scholo", UBRS: "ubrs", LBRS: "lbrs", BRD: "brd", "Blackmaw Hold": "blackmaw", "The Shaper's Terrace": "shaper",
         KROL: "kroldok", ALCAZ: "alcaz", "Maraudon": "maraudon", "Temple of Atal'Hakkar": "st", "Razorfen Kraul": "rfk", "Blackfathom Deeps": "bfd"}
    return [m[g]] if g in m else []
for it in ITEMS:
    r = runs_for(it)
    if r: it["runs"] = r
# questline steps that happen inside a run ("any" = pick one of these runs)
STEP_RUNS = {
  "ma4a": ["dm-west"], "ma6": ["scholo"],
  "t9": ["strat-live"], "t10": ["strat-ud"], "t11": ["strat-live"], "t12": ["strat-live"],
  "t13": ["dm-west"], "t14": ["dm-west"], "t15": ["dm-west"], "t16": ["brd"], "t19": ["brd", "ubrs"],
  "t21": ["lbrs", "dm-east", "strat-live", "scholo"], "t24": ["lbrs", "dm-east", "strat-live", "scholo"], "t26": ["ubrs"],
  "o3": ["brd"], "o5": ["brd"], "o6": ["brd"], "o7": ["brd"], "o11": ["ubrs"], "u1": ["lbrs"], "u2": ["lbrs"],
  "k1": ["dm-east"], "k2": ["strat-live"], "k4": ["maraudon"], "k5": ["maraudon"], "k6": ["brd"],
}
STEP_ANY = {"t21", "t24"}
for ql in QUESTLINES.values():
    for st in ql["steps"]:
        if st["id"] in STEP_RUNS:
            st["runs"] = STEP_RUNS[st["id"]]; st["runsAny"] = st["id"] in STEP_ANY
            assert all(x in _RUN_IDS for x in st["runs"])
# materials that come from inside a run
MAT_RUNS = {"strat-holy-water": ["strat-live", "strat-ud"], "t05-warbeads": ["dm-north", "lbrs", "ubrs"]}
for ql in QUESTLINES.values():
    for m in ql["materials"]:
        if m["id"] in MAT_RUNS: m["runs"] = MAT_RUNS[m["id"]]
RQ_RUNS = {"drakkisath-demise": ["ubrs"], "for-the-horde": ["ubrs"], "active-agent": ["strat-live"], "aurius-reckoning": ["strat-live"],
           "pariahs-instructions": ["maraudon"], "falrins-vendetta": ["dm-west"], "essence-of-eranikus": ["st"], "willix": ["rfk"]}
for q in REWARD_QUESTS:
    if q["id"] in RQ_RUNS: q["runs"] = RQ_RUNS[q["id"]]

# ---------------------------------------------------------------- GOLD FARMS (ConquestCapped, Paladin only)
SOURCES.update({
  "CC_AOEFARM": {"title": "ConquestCapped: WoW Forever Paladin AoE Farming Guide (updated 2 Dec 2026)", "url": "https://conquestcapped.com/guides/wow-forever/paladin-aoe-farming/"},
  "CC_SOLO": {"title": "ConquestCapped: WoW Forever Solo Dungeon Gold Farming at Level 60 (28 Nov 2026)", "url": "https://conquestcapped.com/guides/wow-forever/solo-dungeon-farming/"},
  "CC_MARA": {"title": "ConquestCapped: WoW Forever Maraudon Solo Farm (updated 4 Dec 2026)", "url": "https://conquestcapped.com/guides/wow-forever/maraudon-solo-farm/"},
})
def FARM(fid, name, gph, *, level, kind, levelSoft=False, faction="both", mobs="", gear=None, key=None, run=None, drops="", tips=None, src=None, mats=None):
    return {"id": fid, "name": name, "gph": gph, "level": level, "levelSoft": levelSoft, "kind": kind, "faction": faction, "mobs": mobs, "gear": gear,
            "key": key, "run": run, "drops": drops, "tips": tips or [], "sources": src or [], "materials": mats or []}
KROL_PIECES = ["krol-dok-warplate-helmet", "krol-dok-warplate-chest", "krol-dok-warplate-pauldrons", "krol-dok-warplate-gauntlets", "krol-dok-warplate-legplates"]
FARMS = [
  FARM("sm-aoe", "Scarlet Monastery: Armory and Cathedral courtyard", [45, 70], level=60, levelSoft=True, kind="dungeon", mobs="Scarlet humanoids, about level 33 to 40",
       gear={"type": "set", "profile": "aoe", "set": "avoid", "label": "AoE avoidance set", "note": "Full setup. The Cathedral needs close to perfect gear: mobs there heal and hit harder."},
       drops="BoE items, cloth and coins. Check the weapon crate and the chest; skip the armor crate.",
       tips=["Armory: pull the whole wing and finish the packs in one spot.", "Cathedral: pull the outside courtyard."], src=["CC_AOEFARM"]),
  FARM("stockade", "The Stockade", [60, 70], level=40, kind="dungeon", faction="A", mobs="Defias prisoners, level 22 to 30",
       gear={"type": "items", "items": KROL_PIECES, "need": 4, "label": "Krol'dok set (4 pieces)", "note": "The guide runs it with the Krol'dok set from level 40."},
       drops="Boss weapons, cloth, recipes and craftsman's writs.",
       tips=["The east wing is the hardest pull because prisoners stun; the guide saves Chained Essence of Eranikus for it.", "Vendor after every second run, repair after each batch of 5."], src=["CC_AOEFARM"]),
  FARM("maraudon", "Maraudon bosses (solo)", [20, 45], level=60, levelSoft=True, kind="dungeon", key="celebras", run="maraudon", mobs="Princess Theradras, Rotgrip, Tinkerer Gizlock",
       gear={"type": "none", "label": "Leveling gear with a few dungeon blues is enough"},
       drops="Boss blues (item level 53 to 54) vendor for 1 to 4.5g each. Star Ruby and Ghost Mushroom go to the AH.",
       tips=["About 12 minutes a run.", "Rotgrip stacks a bleed: clear it with Templar's Bulwark or Divine Shield and save the other cooldown for the next boss.", "Log out and reset on dry ground, never in the water (players report being moved to Orgrimmar)."],
       src=["CC_MARA", "CC_SOLO", "CC_AOEFARM"]),
  FARM("dalsons", "Western Plaguelands: Dalson's Tears", [20, 40], level=52, kind="open", mobs="Scarlet and undead mobs, level 50 to 55",
       gear={"type": "none", "label": "No gear requirement stated"}, drops="Runecloth, plus experience (60,000 to 110,000 an hour reported).",
       tips=["Kill the Scarlet Invoker first in every pack.", "Bring mana potions.", "Since the 1 Dec patch, outdoor enemies hit 20% harder."], src=["CC_AOEFARM"], mats=["runecloth"]),
]
FARM_NOTES = {
  "limit": "Dungeons: at most 5 entries per hour. Plan runs of about 10 to 12 minutes.",
  "reset": "Only a party leader outside the instance can reset it. Solo: keep an alt from the same account in your party, log it in after a run, wait for it to become leader, reset from its portrait, log back in at the entrance.",
  "gph": "Gold per hour is what players reported in late November 2026; it moves with your Auction House.",
}

DB = {
  "meta": {"name": "WoW Forever Paladin progression database", "version": "1.4.0", "researched": "2026-12-06",
           "verificationLevels": {"guide": "Stated in a ConquestCapped guide", "verified": "Stated in a guide and cross-checked with a second source", "rec": "Tracker author's recommendation", "unverified": "Listed by a guide without details, or not confirmed for Forever"},
           "caveats": [
             "All item IDs were checked against Wowhead's WoW Forever tooltip data (names match). Item stats in this file are the guides' text; the tracker loads live WoW Forever stats and drop chances from Wowhead.",
             "Drop chances shown in the tracker come from Wowhead's WoW Forever data (player-reported samples). Figures in this file are the guides' own.",
             "Classic-era source hints are marked UNVERIFIED and should not be trusted for Forever until checked.",
             "Priorities are the tracker's recommendation for Ret > AoE > Prot > Mount, not the guides'.",
           ],
           "sources": SOURCES},
  "profiles": PROFILES, "positions": POSITIONS, "slotOfPosition": SLOT_OF_POSITION,
  "items": ITEMS, "questlines": QUESTLINES, "gold": GOLD, "rewardQuests": REWARD_QUESTS, "runs": RUNS, "keys": KEYS, "farms": FARMS, "farmNotes": FARM_NOTES, "reps": REPS,
}

# sanity checks
known = {i["id"] for i in ITEMS}
assert len(known) == len(ITEMS), "duplicate item id"
for pk, p in PROFILES.items():
    for sk, s in p["sets"].items():
        for pos, iid in s["items"].items():
            assert iid in known, (pk, sk, pos, iid)
            it = next(i for i in ITEMS if i["id"] == iid)
            assert it["slot"] in SLOT_OF_POSITION[pos], (iid, it["slot"], pos)
            assert pk in it["profiles"], (pk, iid)

out = os.path.join(os.path.dirname(__file__), "..", "items.json")
with open(out, "w") as f:
    json.dump(DB, f, indent=1, ensure_ascii=False)
print("items:", len(ITEMS), "->", os.path.abspath(out))
