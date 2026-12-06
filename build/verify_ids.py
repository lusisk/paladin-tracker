"""Checks every item ID in items.json against Wowhead's WoW Forever tooltip data.
Run:  python3 build/verify_ids.py      (needs internet)
Prints any item whose Wowhead name doesn't match, so a wrong ID never slips in."""
import json, os, urllib.request, concurrent.futures as cf
here = os.path.dirname(__file__)
db = json.load(open(os.path.join(here, "..", "items.json")))
items = [(i["wowheadId"], i["name"]) for i in db["items"] if i.get("wowheadId")]
def get(x):
    wid, name = x
    try:
        req = urllib.request.Request(f"https://nether.wowhead.com/tooltip/item/{wid}?dataEnv=16&locale=0", headers={"User-Agent": "paladin-tracker-verify"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return wid, name, json.load(r).get("name")
    except Exception as e:
        return wid, name, f"ERROR {e}"
with cf.ThreadPoolExecutor(6) as ex:
    res = list(ex.map(get, items))
bad = [r for r in res if (r[2] or "").lower() != r[1].lower()]
print(f"{len(res)} IDs checked, {len(bad)} problems")
for wid, name, got in bad:
    print(f"  {wid}: database says {name!r}, Wowhead says {got!r}")
raise SystemExit(1 if bad else 0)
