#!/usr/bin/env bash
# Regenerates items.json from build_db.py and embeds it into tracker.html.
set -e
cd "$(dirname "$0")/.."
python3 build/build_db.py
python3 - <<'PY'
import json
db = open("items.json").read()
json.loads(db)  # validate
tpl = open("build/tracker.template.html").read()
out = tpl.replace("/*__DB__*/", db.replace("</", "<\\/"))
open("tracker.html", "w").write(out)
print("tracker.html written")
db = json.loads(db)
ids = sorted({i["wowheadId"] for i in db["items"] if i.get("wowheadId")})
open("addon/PaladinTrackerExport/ItemIDs.lua", "w").write("-- Generated from items.json by build/build.sh. Item IDs the tracker can compare.\nPaladinTrackerItemIDs = {\n" + ",\n".join(", ".join(str(x) for x in ids[i:i+12]) for i in range(0, len(ids), 12)) + ",\n}\n")
print("addon item list:", len(ids))
# labels for in-game alerts: what each tracked item is for, e.g. "Ret BiS, Prot alternative"
SPEC = {"ret": "Ret", "aoe": "AoE", "prot": "Prot"}
ROLE = {"bis": "BiS", "realistic": "realistic", "alt": "alternative", "budget": "budget", "swap": "swap", "prereq": "T0.5 hand-in",
        "spare": "spare", "avoid": "avoidance set", "bv": "block-value set", "defcap": "def-cap set", "enh": "enchant"}
def lua_s(x): return '"' + str(x).replace("\\", "\\\\").replace('"', '\\"') + '"'
info = []
for it in db["items"]:
    if not it.get("wowheadId") or it.get("slot") == "Enhancement": continue
    roles = ", ".join(f"{SPEC[p]} {ROLE.get(r, r)}" for p, r in it["profiles"].items() if p in SPEC)
    info.append(f"  [{it['wowheadId']}] = {{ n = {lua_s(it['name'])}, r = {lua_s(roles)}, p = {lua_s(it['priority'])}, f = {lua_s(it.get('faction','both'))} }},")
open("addon/PaladinTrackerExport/ItemInfo.lua", "w").write("-- Generated from items.json by build/build.sh. What each tracked item is for (used by drop alerts).\nPaladinTrackerItemInfo = {\n" + "\n".join(info) + "\n}\n")
print("addon item labels:", len(info))
qids = set()
for q in db.get("rewardQuests", []):
    if q.get("questId"): qids.add(q["questId"])
    if q.get("lossCheck"): qids.add(q["lossCheck"]["questId"])
for ql in db["questlines"].values():
    for st in ql["steps"]:
        if st.get("questId"): qids.add(st["questId"])
        qids.update(st.get("questIds") or []); qids.update(st.get("partIds") or [])
qids = sorted(qids)
open("addon/PaladinTrackerExport/QuestIDs.lua", "w").write("-- Generated from items.json by build/build.sh. Quest IDs /pte checks (reward quests and questline steps).\nPaladinTrackerQuestIDs = {\n" + ",\n".join(", ".join(str(x) for x in qids[i:i+12]) for i in range(0, len(qids), 12)) + ",\n}\n")
print("addon quest list:", len(qids))
import os, shutil, zipfile
os.makedirs("public/downloads", exist_ok=True)
shutil.copyfile("tracker.html", "public/index.html")
shutil.copyfile("items.json", "public/items.json")
with zipfile.ZipFile("public/downloads/PaladinTrackerExport-addon.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk("addon/PaladinTrackerExport"):
        for fn in sorted(files):
            full = os.path.join(root, fn)
            z.write(full, os.path.relpath(full, "addon"))
print("public/ site written (index.html, items.json, downloads/PaladinTrackerExport-addon.zip)")
PY
