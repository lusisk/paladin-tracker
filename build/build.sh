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
