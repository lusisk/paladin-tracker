# WoW Forever Paladin Progression Tracker

A local, no-account tracker for a Retribution / AoE farming / Protection Paladin and the Paladin Charger quest, built from the ConquestCapped WoW Forever guides (December 2026).

## Files

| File | What it is |
|---|---|
| `public/` | The deployable site: `index.html` (the tracker), `items.json`, `downloads/` (addon zip). |
| `vercel.json`, `DEPLOY.md` | Vercel config and deploy steps. |
| `tracker.html` | The app. Open it in any modern browser. The research database is embedded in a separate `<script type="application/json" id="research-db">` block, so it works offline from `file://`. |
| `items.json` | The researched database on its own: 183 items, three gear profiles with the guides' target sets, the Charger chains (Alliance and Forsaken), the Tier 0.5 chain, gold costs and source links. |
| `progress.example.json` | An empty progress file showing the structure of your personal data. |
| `REPORT.md` | The research report and roadmap. |
| `addon/PaladinTrackerExport/` | Small in-game addon (`/pte`) that exports your equipped gear and the real WoW Forever item tooltips for the comparison feature. |
| `build/build_db.py` | Source of `items.json`. Edit this to change research data. |
| `build/tracker.template.html` | App source without data. |
| `build/build.sh` | Rebuilds `items.json` and re-embeds it into `tracker.html`. |

## Launch

**Hosted (recommended for PC + laptop):** deploy to Vercel, see `DEPLOY.md`. The site is `public/` (rebuilt by `./build/build.sh`).

**Local:**

Double-click `tracker.html` (or drag it into Chrome, Firefox, Edge or Safari). No server, install or internet needed. Wowhead and guide links do need internet.

Press `/` anywhere to jump to the quick search.

## Set up once

1. **Data & settings**: pick your faction (hides the other faction's mount chain and flags faction-locked items), enter your gold, and tick Blacksmith if you are one (Warder's pieces are Blacksmith-only).
2. **Gear profiles**: for each profile (Retribution, AoE Farming, Protection) choose what you're wearing per slot, or type it into the free-text box if it isn't in the database.

## Wowhead data (tooltips, stats, drop chances)

When you're online, the tracker loads real WoW Forever item data from Wowhead (cached in your browser, key `wowf-paladin-whcache-v1`):
- **Hover tooltips** on item names (Wowhead's own tooltip; switch to the built-in one under Data & settings → Hover tooltips).
- **Stats for comparisons** without needing the addon's `/pte items`.
- **Drop chances** (e.g. "22.17% drop") on item cards and in item details.
- **Equip by link**: in Gear profiles, paste a Wowhead link (`https://www.wowhead.com/forever/item=11669/...`) or just an item ID into a slot's text box. The item and its stats are looked up automatically.

Priority of stat sources: in-game export (`/pte`) > Wowhead > guide text.

## Compare upgrades against what you wear

The addon is optional now that Wowhead data loads automatically, but it's still the most exact source for what you're wearing (it includes your enchants and random suffixes).

1. **Install the addon**: copy the `PaladinTrackerExport` folder into the `Interface/AddOns` folder of your WoW Forever installation (the same place your other addons live). It's written for interface 16001 (WoW Forever 1.60.1). If the addon list says "out of date" after a patch, tick "Load out of date AddOns".
2. **Export your gear**: put on your Retribution set, remove buffs, and type `/pte`. A window opens with the export: press Ctrl+A, then Ctrl+C.
3. **Import**: in the tracker go to Data & settings → *Import from WoW*, paste, tick **Retribution** only, click Import. Repeat with your AoE and Prot sets, ticking only that profile each time.
4. **Optional:** `/pte items` exports the in-game tooltips for every database item. Normally not needed, since Wowhead data covers this.

Then in **Gear profiles**, each target and alternative shows a badge like `▲ 37.1` (better) or `▼ 4.0` (worse) against what you're wearing in that slot; hover it for the exact stat changes. The card at the top lists the best upgrade for each slot.

**How the score works**: (new item stats - equipped item stats) × weights. Hit, expertise and defense only count up to their caps (Ret: 8% hit, 6.5% expertise; Prot: 8% hit, 6.5% expertise, 440 defense), using the sum of your equipped items plus a "base" (Precision's 3% hit, 300 base + 20 Anticipation defense). Procs, on-use effects and set bonuses are listed but **not** scored, so judge those yourself (Soulforge's 6-piece, Krol'dok's 4-piece, Skullflame, Crest of Retribution).

**The weights are assumptions.** Guides publish only a priority order (Ret: hit to 8% > expertise to 6.5% > spell power > strength = AP > intellect > crit), not numbers. The defaults follow that order; edit them under Data & settings → Comparison weights (JSON), or reset to defaults.

## Daily use

- **Mark items**: every item has three buttons: `✓ Have` (acquired), `⏳ Farming` (actively working on it), `✕ Skip` (no longer needed). Click again to undo. Acquired status is shared: get Libram of Law once and it counts for Ret and Prot.
- **Equip**: in Gear profiles, picking an item from a slot's list equips it in that profile only and marks it acquired. Other profiles keep their own equipment.
- **Item details**: click any item name for stats, how to get it, drop type, whether it's obtainable now, verification level, Wowhead and guide links, other options for that slot, a partial-progress field ("40/75 Reals", "3 Strat runs") and personal notes.
- **Item database**: filter by spec, slot, source, status, priority, verification, shared items, guide targets only, or hide other-faction items.
- **Farming planner**: outstanding items grouped by source, then by boss, ranked by a combined value score (priority × which profiles benefit). The top three are starred. Filter by dungeons, questline, quests, Pix Xizzix, professions, world/AH, PvP or reputation. It updates as you mark items.
- **Questlines**: the Charger chain for your faction and the Tier 0.5 chain. Tick steps as you complete them; track each material separately with − / + / type a number / ✓ to fill. Steps show NPCs, locations, gold, group requirements, needed materials and warnings (including unverified bits like the Scholomance seal order).
- **Quest check**: for one-time quest rewards (Mark of Fordring, Blackhand's Breadth, Mark of the Chosen and others), checks whether your character already did the quest. Copy line 1 into WoW chat and press Enter, then each following line. Chat prints DONE or not done per quest. Record the result with the buttons (not done / done and have item X / done, took another reward / done, item thrown away). Items you can no longer get are marked **Unobtainable** everywhere, and alternatives stay visible in Gear profiles. For quests without a known ID, paste the number from the Wowhead Forever quest URL into the ID box and it's added to the script.
- **Dashboard**: overall %, per-profile %, Charger and Tier 0.5 %, target items acquired vs remaining, the next objective, top outstanding and shared upgrades, top farming targets, and fixed gold still to pay vs your gold.
- **Gold**: fixed fees from the guides, what's variable (unknown market prices), and the Pix Xizzix shopping list in Reals.

### How percentages work

- **Profile %**: share of slots where you've acquired any guide target item for that slot (any of the profile's sets: Ret BiS/Realistic, AoE Avoidance/Block-value, Prot BiS/Realistic/Def-cap).
- **Questline %**: steps ticked / total steps. Materials have their own %.
- **Overall**: average of Ret, AoE, Prot and Charger.

## Persistence

Progress saves automatically to your browser's `localStorage` on every change (key `wowf-paladin-progress-v1`). It survives closing the browser. It is per browser and per file location: if you move `tracker.html` to a new folder or open it in another browser, export first and import there.

Clearing site data/cookies for local files will erase it, so export a backup now and then.

## Export / import / reset

- **Export progress JSON** (Data & settings): downloads `paladin-progress-YYYY-MM-DD.json`.
- **Import progress JSON**: replaces your progress with the file. It never touches the research database. If you accidentally pick `items.json`, it's refused.
- **Reset progress…**: two confirmations, then clears progress only.

## Progress file format

```json
{
  "schema": "wowf-paladin-progress",
  "version": 1,
  "updatedAt": "2026-12-06T12:00:00.000Z",
  "settings": { "faction": "A", "gold": 450, "blacksmith": false },
  "items": { "libram-of-law": { "status": "acquired", "note": "", "progress": "" } },
  "equipped": {
    "ret":  { "trinket1": { "itemId": "heart-of-wyrmthalak" }, "head": { "custom": "Helm of Might" } },
    "aoe":  {},
    "prot": {}
  },
  "quests": { "mount_alliance": { "steps": { "ma1": true }, "mats": { "runecloth": 12 } } },
  "rq": { "in-dreams": { "state": "took:mark-of-fordring" }, "work-well-done": { "qid": 90123 } },
  "game": { "character": { "name": "...", "hit": 3, "defense": 309 }, "items": { "12640": { "name": "Lionheart Helm", "lines": ["..."] } }, "importedAt": "..." },
  "weights": null,
  "notes": ""
}
```

`status` is `farming`, `acquired` or `notneeded` (no entry means needed). Items marked from Quest check also carry `unobtainable` (the reason) and `setBy` (the quest that set it, so "Not done yet" can undo it). `game` holds what the addon exported (character sheet and tooltip lines by item ID); `equipped.<profile>.<slot>.gid` is the in-game item ID. `weights` is null for the defaults or your edited weights. `rq` holds quest-check results (`state`: empty, `took:<itemId>`, `other` or `lost`) and any quest IDs you pasted (`qid`). Item ids are the slugs in `items.json`. Slot keys: head, neck, shoulders, back, chest, wrists, hands, waist, legs, feet, ring1, ring2, trinket1, trinket2, weapon, offhand, relic.

## Updating the research database

Two ways:

1. **No tools**: edit `items.json` in a text editor, then in the tracker go to Data & settings → **Load updated items.json**. It's stored separately from your progress (key `wowf-paladin-db-override-v1`); **Revert to embedded** undoes it. Keep item `id`s stable or progress for renamed items won't match.
2. **Rebuild**: edit `build/build_db.py` (each item is one `I(...)` call; target sets are in `PROFILES`, quests in `QUESTLINES`, costs in `GOLD`), then run `./build/build.sh`. It validates that every target-set item exists, matches its slot and belongs to that profile, then regenerates `items.json` and `tracker.html`.

Item fields: `id`, `name`, `slot`, `profiles` (`{ret|aoe|prot: role}`; roles bis, realistic, alt, budget, swap, prereq, avoid, bv, defcap, enh), `priority`, `source` (`group`, `type`, `boss`, `how`, `dropType`), `stats`, `why`, `notes`, `faction` (`both`/`A`/`H`), `verification` (`guide`/`verified`/`unverified`/`rec`), `sources` (keys into `meta.sources`), `availableNow`, `cost`, `hit`, `defense`, `blockValue`, `wowheadId`, `link`.

## Known limits

- Item stats come from the guides; Wowhead Forever pages couldn't be read during research.
- No Forever drop rates or AH prices are included unless a guide stated them.
- Priorities are recommendations for the order Ret > AoE > Prot > Charger.
- The guides expect raid loot and Tier 1 to replace most pre-raid items when raids open.
