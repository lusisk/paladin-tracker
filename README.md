# WoW Forever Paladin Progression Tracker

A local, no-account tracker for a Retribution / AoE farming / Protection Paladin and the Paladin Charger quest, built from the ConquestCapped WoW Forever guides (December 2026).

## Files

| File | What it is |
|---|---|
| `public/` | The deployable site: `index.html` (the tracker), `items.json`, `downloads/` (addon zip). |
| `build/verify_ids.py` | Checks every item ID in `items.json` against Wowhead's WoW Forever data. |
| `vercel.json`, `DEPLOY.md` | Vercel config and deploy steps. |
| `tracker.html` | The app. Open it in any modern browser. The research database is embedded in a separate `<script type="application/json" id="research-db">` block, so it works offline from `file://`. |
| `items.json` | The researched database on its own: 183 items, three gear profiles with the guides' target sets, the Charger chains (Alliance and Forsaken), the Tier 0.5 chain, gold costs and source links. |
| `progress.example.json` | An empty progress file showing the structure of your personal data. |
| `REPORT.md` | The research report and roadmap. |
| `addon/PaladinTrackerExport/` | Small in-game addon (`/pte`) that exports your equipped gear and the real WoW Forever item tooltips for the comparison feature. |
| `build/build_db.py` | Source of `items.json`. Edit this to change research data. |
| `build/tracker.template.html` | App source without data: styles, page shell, the data engine, then the interface layer. |
| `build/build.sh` | Rebuilds `items.json` and re-embeds it into `tracker.html`. |

## Launch

**Hosted (recommended for PC + laptop):** deploy to Vercel, see `DEPLOY.md`. The site is `public/` (rebuilt by `./build/build.sh`).

**Local:**

Double-click `tracker.html` (or drag it into Chrome, Firefox, Edge or Safari). No server, install or internet needed. Wowhead and guide links do need internet.

Press `/` anywhere to jump to the quick search.

## Set up once

1. **Settings and data**: pick your faction (hides the other faction's mount chain and flags faction-locked items), enter your gold, and tick Blacksmith if you are one (Warder's pieces are Blacksmith-only).
2. **Gear**: for each profile (Retribution, AoE Farming, Protection) click each slot and choose what you're wearing, paste its Wowhead link, or type its name.

## Wowhead data (tooltips, stats, drop chances)

When you're online, the tracker loads real WoW Forever item data from Wowhead (cached in your browser, key `wowf-paladin-whcache-v1`):
- **Hover tooltips** on item names (Wowhead's own tooltip; switch to the built-in one under Settings and data → Hover tooltips).
- **Stats for comparisons** without needing the addon's `/pte items`.
- **Drop chances** (e.g. "22.17% drop") on item cards and in item details.
- **Equip by link**: in Gear, click a slot and paste a Wowhead link (`https://www.wowhead.com/forever/item=11669/...`) or just an item ID. The item and its stats are looked up automatically.

Priority of stat sources: in-game export (`/pte`) > Wowhead > guide text.

## Adding items as the guides grow

**In the tracker** (no code): Items → **Add items**.
- **One item**: paste a Wowhead WoW Forever link or item ID, pick the profiles, role and priority, optionally type the source. Name, slot, stats and drop chance come from Wowhead.
- **Scan a guide page**: open the guide in your browser, press Ctrl+U (view source), Ctrl+A, Ctrl+C, and paste. Every Wowhead item link is found, items already in the tracker are skipped, items that don't exist in WoW Forever yet are flagged, and you add the rest in one go.

Items you add are saved with your progress, so "Copy progress as text" and Export carry them to your other devices. Remove one from its details panel. (The guide site blocks automated requests, which is why the scan works from pasted page source.)

**In the research database** (permanent, for everyone using the repo): add `I(...)` entries in `build/build_db.py`, run `./build/build.sh`, then `python3 build/verify_ids.py` to check every item ID against Wowhead's WoW Forever names.

## Compare upgrades against what you wear

The addon is optional now that Wowhead data loads automatically, but it's still the most exact source for what you're wearing (it includes your enchants and random suffixes).

1. **Install the addon**: copy the `PaladinTrackerExport` folder into the `Interface/AddOns` folder of your WoW Forever installation (the same place your other addons live). It's written for interface 16001 (WoW Forever 1.60.1). If the addon list says "out of date" after a patch, tick "Load out of date AddOns".
2. **Export your gear**: put on your Retribution set, remove buffs, and type `/pte`. A window opens with the export: press Ctrl+A, then Ctrl+C.
3. **Import**: in the tracker go to Settings and data → *Import from WoW*, paste, tick **Retribution** only, click Import. Repeat with your AoE and Prot sets, ticking only that profile each time.
4. **Optional:** `/pte items` exports the in-game tooltips for every database item. Normally not needed, since Wowhead data covers this.

Then in **Gear**, each target and alternative shows a score like `+37.1` (better) or `−4.0` (worse) against what you're wearing in that slot; hover it for the exact stat changes. The card at the top lists the best upgrade for each slot.

**How the score works**: (new item stats - equipped item stats) × weights. Hit, expertise and defense only count up to their caps (Ret: 8% hit, 6.5% expertise; Prot: 8% hit, 6.5% expertise, 440 defense), using the sum of your equipped items plus a "base" (Precision's 3% hit, 300 base + 20 Anticipation defense). Procs, on-use effects and set bonuses are listed but **not** scored, so judge those yourself (Soulforge's 6-piece, Krol'dok's 4-piece, Skullflame, Crest of Retribution).

**The weights are assumptions.** Guides publish only a priority order (Ret: hit to 8% > expertise to 6.5% > spell power > strength = AP > intellect > crit), not numbers. The defaults follow that order; edit them under Settings and data → Comparison weights (JSON), or reset to defaults.

## Daily use

- **Overview** answers "what now": the next items to get, the best instance to run, and your next Charger and Tier 0.5 quest steps (tick them right there). Below that are progress bars, gold, and priority and shared-upgrade lists.
- **Mark items**: the round button on each row means "I have this". The ⋯ menu marks an item as farming or not needed. Every change shows a toast with **Undo**. Acquired status is shared by all setups.
- **Item details**: click any item name. A drawer opens with the item's WoW Forever tooltip, status buttons, how it compares with what you wear in each setup, how to get it, drop chance, notes and partial progress, and other options for the slot. The URL changes too (`#/items?item=naglering`), so the back button and bookmarks work. Esc closes it.
- **Gear**: switch between Retribution, AoE farming and Protection. Click a slot to pick what you wear from a searchable list (sorted by upgrade value), paste a Wowhead link, or type a name. Each guide target shows its upgrade score against what you wear. "Other options" expand per slot and stay open while you work.
- **Items**: search, filter by setup, status, slot (more filters: source, priority, confidence, shared, guide targets, other faction), and sort. **Add items** opens a dialog to add one item from a Wowhead link or scan a guide page.
- **Farming plan**: missing items grouped by source and boss, ranked by value. The top three are marked "Best value".
- **Questlines**: the Charger chain for your faction and the Tier 0.5 chain, with the next step highlighted, materials counters and gold left.
- **Quest check**: one-time quest rewards. Copy the lines into WoW chat, then record each result in its dropdown. Items you can no longer get are marked "Can't get anymore" everywhere.
- **Gold**: fixed fees, market costs to check, and the Pix Xizzix shopping list in Reals.
- **Keyboard**: `/` or Ctrl+K opens search (arrow keys and Enter pick an item), Esc closes the drawer, dialogs and menus, and menus work with arrow keys.

### How percentages work

- **Profile %**: share of slots where you've acquired any guide target item for that slot (any of the profile's sets: Ret BiS/Realistic, AoE Avoidance/Block-value, Prot BiS/Realistic/Def-cap).
- **Questline %**: steps ticked / total steps. Materials have their own %.
- **Overall**: average of Ret, AoE, Prot and Charger.

## Persistence

Progress saves automatically to your browser's `localStorage` on every change (key `wowf-paladin-progress-v1`). It survives closing the browser. It is per browser and per file location: if you move `tracker.html` to a new folder or open it in another browser, export first and import there.

Clearing site data/cookies for local files will erase it, so export a backup now and then.

## Export / import / reset

- **Download backup** (Settings and data): downloads `paladin-progress-YYYY-MM-DD.json`.
- **Restore from backup**: replaces your progress with the file. It never touches the research database. If you accidentally pick `items.json`, it's refused.
- **Reset progress**: asks for confirmation, clears progress only, and offers Undo.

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

`status` is `farming`, `acquired` or `notneeded` (no entry means needed). Items marked from Quest check also carry `unobtainable` (the reason) and `setBy` (the quest that set it, so "Not done yet" can undo it). `game` holds what the addon exported (character sheet and tooltip lines by item ID); `equipped.<profile>.<slot>.gid` is the in-game item ID. `weights` is null for the defaults or your edited weights. `customItems` holds items you added (same fields as database items, ids like `wh-19406`). `rq` holds quest-check results (`state`: empty, `took:<itemId>`, `other` or `lost`) and any quest IDs you pasted (`qid`). Item ids are the slugs in `items.json`. Slot keys: head, neck, shoulders, back, chest, wrists, hands, waist, legs, feet, ring1, ring2, trinket1, trinket2, weapon, offhand, relic.

## Updating the research database

Two ways:

1. **No tools**: edit `items.json` in a text editor, then in the tracker go to Settings and data → **Load updated items.json**. It's stored separately from your progress (key `wowf-paladin-db-override-v1`); **Use the built-in database** undoes it. Keep item `id`s stable or progress for renamed items won't match.
2. **Rebuild**: edit `build/build_db.py` (each item is one `I(...)` call; target sets are in `PROFILES`, quests in `QUESTLINES`, costs in `GOLD`), then run `./build/build.sh`. It validates that every target-set item exists, matches its slot and belongs to that profile, then regenerates `items.json` and `tracker.html`.

Item fields: `id`, `name`, `slot`, `profiles` (`{ret|aoe|prot: role}`; roles bis, realistic, alt, budget, swap, prereq, avoid, bv, defcap, enh), `priority`, `source` (`group`, `type`, `boss`, `how`, `dropType`), `stats`, `why`, `notes`, `faction` (`both`/`A`/`H`), `verification` (`guide`/`verified`/`unverified`/`rec`), `sources` (keys into `meta.sources`), `availableNow`, `cost`, `hit`, `defense`, `blockValue`, `wowheadId`, `link`.

## Known limits

- Item stats come from the guides; Wowhead Forever pages couldn't be read during research.
- No Forever drop rates or AH prices are included unless a guide stated them.
- Priorities are recommendations for the order Ret > AoE > Prot > Charger.
- The guides expect raid loot and Tier 1 to replace most pre-raid items when raids open.
