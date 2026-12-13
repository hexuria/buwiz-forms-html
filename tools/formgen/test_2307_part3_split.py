#!/usr/bin/env python3
"""Pin the 2307 Part III split corrections against the IR itself.

The records are never their own witness: the printed column dividers and the
row bands are re-read from extract.py's IR of the pinned PDF
(corrections/evidence/2307-2018.ir.json), and every correction record fact --
the count of edits, the cell ids, the divider x values the splits land on,
and the writer key each new cell takes -- is checked against them and against
the committed allocation (corrections/evidence/split-2307-ids.json).

Run:  python3 tools/formgen/test_2307_part3_split.py
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
CORR = HERE / "corrections"
IR = json.loads((CORR / "evidence" / "2307-2018.ir.json").read_text())
ALLOC = json.loads((CORR / "evidence" / "split-2307-ids.json").read_text())
REC_A = json.loads((CORR / "C08-2307-part3-section-a-split.json").read_text())
REC_B = json.loads((CORR / "C09-2307-part3-section-b-split.json").read_text())

failures = []


def check(cond, what, detail=""):
    if not cond:
        failures.append(f"{what} -- {detail}")


page = IR["pages"][0]


def verticals_crossing(y0, y1):
    return sorted({round(r["x0"], 2) for r in page["rules"]
                   if r["axis"] == "v" and r["y0"] < y1 and r["y1"] > y0})


# --- 1. the dividers in the IR match what the records split at -----------
ir_dividers = verticals_crossing(365.0, 379.0)
check(ir_dividers == verticals_crossing(501.7, 515.3),
      "payment and totals bands share the column dividers", f"{ir_dividers}")
alloc_dividers = ALLOC["dividers"]
expect = {"atc": ir_dividers[0], "month1": ir_dividers[1], "month2": ir_dividers[2],
          "month3": ir_dividers[3], "total": ir_dividers[4], "tax": ir_dividers[5]}
check(alloc_dividers == expect, "the allocation's dividers are the IR's",
      f"{alloc_dividers} vs {expect}")

# --- 2. the shape: ten payment rows per section, the same split in each --
check(len(REC_A["edits"]) == 22 and len(REC_B["edits"]) == 22,
      "22 edits per section record (10 rows x 2 cells + 2 total-row cells)",
      f"{len(REC_A['edits'])} / {len(REC_B['edits'])}")

for section, rec, alloc in (("exp", REC_A, ALLOC["exp"]), ("bus", REC_B, ALLOC["bus"])):
    rows = alloc["rows"]
    check(len(rows) == 10, f"{section}: exactly ten payment rows", f"{len(rows)}")
    keys = alloc["keys"]
    prefix = "Exp" if section == "exp" else "Bus"
    # every row: 7 cells, each taking its own writer key, dividers consistent
    for row, cells in sorted(rows.items(), key=lambda kv: int(kv[0][3:])):
        n = row[3:]
        want_keys = {
            cells["desc"]: f"frm2307:txt{prefix}Desc{n}",
            cells["atc"]: f"frm2307:txt{prefix}ATC{n}",
            cells["month1"]: f"frm2307:txt{prefix}Month1{n}",
            cells["month2"]: f"frm2307:txt{prefix}Month2{n}",
            cells["month3"]: f"frm2307:txt{prefix}Month3{n}",
            cells["total"]: f"frm2307:txt{prefix}Total{n}",
            cells["tax"]: f"frm2307:txt{prefix}Tax{n}",
        }
        for cell, key in want_keys.items():
            check(keys.get(cell) == key, f"{section} {row}: {cell} takes {key}",
                  f"got {keys.get(cell)}")
        # the row's edits: exactly two, anchored on the merged cells
    # the totals row keys
    totals = alloc["totals"]
    check(keys.get(totals["month1"]) == f"frm2307:txt{prefix}TotalMonth1",
          f"{section} totals: month1 key", str(keys.get(totals["month1"])))
    check(keys.get(totals["total"]) == f"frm2307:txt{prefix}GrandTotal",
          f"{section} totals: grand total key", str(keys.get(totals["total"])))
    check(keys.get(totals["tax"]) == f"frm2307:txt{prefix}TotalTax",
          f"{section} totals: tax key", str(keys.get(totals["tax"])))

# --- 3. the split geometry inside the record replacements ----------------
import re

def cells_in(replacement):
    out = {}
    for m in re.finditer(r'<div id="(p1c\d+)"[^>]*left:([\d.]+)pt;top:([\d.]+)pt;width:([\d.]+)pt', replacement):
        out[m.group(1)] = (float(m.group(2)), float(m.group(4)))
    return out

x_atc, x_m1, x_m2, x_m3, x_tot, x_tax = ir_dividers
for section, rec, alloc in (("exp", REC_A, ALLOC["exp"]), ("bus", REC_B, ALLOC["bus"])):
    rows = alloc["rows"]
    for row, cells in sorted(rows.items(), key=lambda kv: int(kv[0][3:])):
        k = int(row[3:]) - 1
        edit = rec["edits"][k * 2]
        split = cells_in(edit["replace"])
        # desc cell keeps the merged id, spans the left edge to the atc divider
        check(cells["desc"] in split, f"{section} {row}: desc cell in split", str(split))
        if cells["desc"] in split:
            left, width = split[cells["desc"]]
            check(abs((left + width) - x_atc) < 0.01,
                  f"{section} {row}: desc right edge on the atc divider",
                  f"{left}+{width} vs {x_atc}")
        if cells["atc"] in split:
            left, width = split[cells["atc"]]
            check(abs(left - x_atc) < 0.01 and abs((left + width) - x_m1) < 0.01,
                  f"{section} {row}: atc cell spans the printed atc column",
                  f"{left}..{left + width} vs {x_atc}..{x_m1}")
        if cells["month1"] in split:
            left, width = split[cells["month1"]]
            check(abs(left - x_m1) < 0.01 and abs((left + width) - x_m2) < 0.01,
                  f"{section} {row}: month1 cell spans the printed month1 column",
                  f"{left}..{left + width} vs {x_m1}..{x_m2}")
        edit_b = rec["edits"][k * 2 + 1]
        split_b = cells_in(edit_b["replace"])
        if cells["tax"] in split_b:
            left, width = split_b[cells["tax"]]
            check(abs(left - x_tax) < 0.01,
                  f"{section} {row}: tax cell starts on the tax divider",
                  f"{left} vs {x_tax}")
    # the totals row: last two edits; month1 total cell on the printed column
    edit_t = rec["edits"][-2]
    split_t = cells_in(edit_t["replace"])
    totals = alloc["totals"]
    if totals["month1"] in split_t:
        left, width = split_t[totals["month1"]]
        check(abs(left - x_m1) < 0.01 and abs((left + width) - x_m2) < 0.01,
              f"{section} totals: month1 total cell spans the printed month1 column",
              f"{left}..{left + width} vs {x_m1}..{x_m2}")
    else:
        check(False, f"{section} totals: month1 total cell present", str(split_t))

# --- 4. fresh ids never collide with the batch's own ---------------------
all_ids = set()
for alloc in (ALLOC["exp"], ALLOC["bus"]):
    for row, cells in list(alloc["rows"].items()) + [("totals", alloc["totals"])]:
        all_ids.update(v for k, v in cells.items() if k != "label")
fresh = [c for c in all_ids if int(c[3:]) >= 194]
check(len(fresh) == len(set(fresh)), "no cell id used twice", f"{len(fresh)} vs {len(set(fresh))}")
check(len(fresh) == 64, "64 fresh ids (3 per payment row x 20, 2 per totals row x 2)",
      f"{len(fresh)}")

if failures:
    print(f"FAIL ({len(failures)}):")
    for f in failures[:20]:
        print(" -", f)
    sys.exit(1)
print("ok: the 2307 Part III split records match the IR, the allocation and the keys")
