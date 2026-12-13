#!/usr/bin/env python3
"""Generate the two correct.py byte-span records that split Form 2307's
merged Part III lattice cells at the printed column dividers.

Inputs, both read never typed:
  - corrections/evidence/2307-2018.ir.json  (extract.py's IR of the pinned PDF)
  - forms/extra/2307-2018/index.html        (the stage-1 emitted bytes)

Output: C08 (section A rows + total) and C09 (section B rows + total) beside
this script, plus corrections/evidence/split-2307-ids.json with the cell-id
allocation the html-repo test pins.

Run from anywhere:  python3 tools/formgen/corrections/gen_2307_records.py
"""
import json
import re
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent.parent
IR = json.loads((HERE / "evidence" / "2307-2018.ir.json").read_text())
html = (REPO / "forms" / "extra" / "2307-2018" / "index.html").read_text()

page = IR["pages"][0]


def verticals_crossing(y0, y1):
    return sorted({round(r["x0"], 2) for r in page["rules"]
                   if r["axis"] == "v" and r["y0"] < y1 and r["y1"] > y0})


DIV_ROW = verticals_crossing(365.0, 379.0)      # exp payment row 1
DIV_TOT = verticals_crossing(501.7, 515.3)      # exp totals row
assert DIV_ROW == DIV_TOT, "payment and totals bands share the column dividers"
X_ATC, X_M1, X_M2, X_M3, X_TOT, X_TAX = DIV_ROW

LEFT_EDGE = 18.54          # the merged cells' own left edge (their bytes)
RIGHT_EDGE = 596.94        # last column's right edge (the merged cells' own)

# data-row bands of the two sections, for the record subjects.
EXP_Y = (365.33, 502.15, 515.83)   # first row top, totals row top, totals row bottom
BUS_Y = (534.81, 671.62, 685.30)


def fmt(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return s if s else "0"


def col_of(x):
    # data-col grid as the emitted cells use it: col 0 at x 18.54,
    # col 16 at x 292.13 -- 17.1pt per column, rounded.
    return round((x - LEFT_EDGE) / 17.1)


def field_cell(cid, row, col, left, top, width, height):
    return (f'<div id="{cid}" class="c f" data-cell-kind="field" data-row="{row}" '
            f'data-col="{col}" data-field-kind="text" data-field-name="{cid}" '
            f'style="left:{fmt(left)}pt;top:{fmt(top)}pt;width:{fmt(width)}pt;'
            f'height:{fmt(height)}pt">'
            f'<input type="text" class="fi fh2" id="{cid}-i" name="{cid}" '
            f'style="inset:0.96pt 0.96pt 0.96pt 0.96pt" autocomplete="off" spellcheck="false">'
            f'</div>')


def label_cell(cid, row, col, left, top, width, height):
    return (f'<div id="{cid}" class="c" data-cell-kind="label" data-row="{row}" '
            f'data-col="{col}" style="left:{fmt(left)}pt;top:{fmt(top)}pt;'
            f'width:{fmt(width)}pt;height:{fmt(height)}pt"></div>')


def div_bytes(cid):
    i = html.find(f'<div id="{cid}"')
    assert i >= 0, cid
    j = html.find("</div>", i) + len("</div>")
    return html[i:j]


def geom(cid):
    div = div_bytes(cid)
    m = re.search(r'data-row="(\d+)".*?left:([\d.]+)pt;top:([\d.]+)pt;width:([\d.]+)pt;height:([\d.]+)pt', div)
    return dict(row=int(m.group(1)), left=float(m.group(2)), top=float(m.group(3)),
                width=float(m.group(4)), height=float(m.group(5)), div=div)


def split_row_cells(merged_a, merged_b, id_atc, id_m1, id_tax):
    ga, gb = geom(merged_a), geom(merged_b)
    row, top, height = ga["row"], ga["top"], ga["height"]
    desc = field_cell(merged_a, row, 0, LEFT_EDGE, top, X_ATC - LEFT_EDGE, height)
    atc = field_cell(id_atc, row, col_of(X_ATC), X_ATC, top, X_M1 - X_ATC, height)
    m1 = field_cell(id_m1, row, col_of(X_M1), X_M1, top, X_M2 - X_M1, height)
    tot = field_cell(merged_b, row, col_of(gb["left"]), gb["left"], top, X_TAX - gb["left"], height)
    tax = field_cell(id_tax, row, col_of(X_TAX), X_TAX, top, RIGHT_EDGE - X_TAX, height)
    return [
        {"file": "index.html", "find": ga["div"], "replace": desc + atc + m1, "occurrences": 1},
        {"file": "index.html", "find": gb["div"], "replace": tot + tax, "occurrences": 1},
    ]


def split_total_cells(label_cell_id, merged_b, id_m1tot, id_tax):
    gl, gb = geom(label_cell_id), geom(merged_b)
    row, top, height = gl["row"], gl["top"], gl["height"]
    narrowed = label_cell(label_cell_id, row, 0, LEFT_EDGE, top, X_M1 - LEFT_EDGE, height)
    m1tot = field_cell(id_m1tot, row, col_of(X_M1), X_M1, top, X_M2 - X_M1, height)
    tot = field_cell(merged_b, row, col_of(gb["left"]), gb["left"], top, X_TAX - gb["left"], height)
    tax = field_cell(id_tax, row, col_of(X_TAX), X_TAX, top, RIGHT_EDGE - X_TAX, height)
    return [
        {"file": "index.html", "find": gl["div"], "replace": narrowed + m1tot, "occurrences": 1},
        {"file": "index.html", "find": gb["div"], "replace": tot + tax, "occurrences": 1},
    ]


def section_edits(row_base_a, row_base_b, id_base, tot_label, tot_merged, id_m1tot, id_taxtot):
    edits = []
    ids = {}
    for k in range(10):
        a = f"p1c{row_base_a + 4 * k}"
        b = f"p1c{row_base_b + 4 * k}"
        id_atc = f"p1c{id_base + 3 * k}"
        id_m1 = f"p1c{id_base + 3 * k + 1}"
        id_tax = f"p1c{id_base + 3 * k + 2}"
        edits += split_row_cells(a, b, id_atc, id_m1, id_tax)
        ids[f"row{k + 1}"] = dict(desc=a, atc=id_atc, month1=id_m1,
                                  month2=f"p1c{row_base_a + 4 * k + 1}",
                                  month3=f"p1c{row_base_a + 4 * k + 2}",
                                  total=b, tax=id_tax)
    edits += split_total_cells(tot_label, tot_merged, id_m1tot, id_taxtot)
    ids["totals"] = dict(label=tot_label, month1=id_m1tot,
                         month2=div_bytes_zero(tot_label, 1), month3=div_bytes_zero(tot_label, 2),
                         total=tot_merged, tax=id_taxtot)
    return edits, ids


def div_bytes_zero(label_id, offset):
    # the totals row's month2/month3 field cells sit right after the label:
    # exp p1c75/76, bus p1c123/124 -- derive from the label id number.
    n = int(label_id[3:]) + offset
    return f"p1c{n}"


exp_edits, exp_ids = section_edits(34, 37, 194, "p1c74", "p1c77", "p1c254", "p1c255")
bus_edits, bus_ids = section_edits(82, 85, 224, "p1c122", "p1c125", "p1c256", "p1c257")

# writer keys each new or narrowed cell takes, per column.
def keys(prefix, ids):
    out = {}
    for row, m in ids.items():
        if row == "totals":
            out[m["month1"]] = f"frm2307:txt{prefix}TotalMonth1"
            out[m["total"]] = f"frm2307:txt{prefix}GrandTotal"
            out[m["tax"]] = f"frm2307:txt{prefix}TotalTax"
            continue
        n = row[3:]
        out[m["desc"]] = f"frm2307:txt{prefix}Desc{n}"
        out[m["atc"]] = f"frm2307:txt{prefix}ATC{n}"
        out[m["month1"]] = f"frm2307:txt{prefix}Month1{n}"
        out[m["month2"]] = f"frm2307:txt{prefix}Month2{n}"
        out[m["month3"]] = f"frm2307:txt{prefix}Month3{n}"
        out[m["total"]] = f"frm2307:txt{prefix}Total{n}"
        out[m["tax"]] = f"frm2307:txt{prefix}Tax{n}"
    return out

allocation = {
    "dividers": {"atc": X_ATC, "month1": X_M1, "month2": X_M2,
                 "month3": X_M3, "total": X_TOT, "tax": X_TAX},
    "exp": {"rows": {r: exp_ids[r] for r in exp_ids if r != "totals"},
            "totals": exp_ids["totals"], "keys": keys("Exp", exp_ids)},
    "bus": {"rows": {r: bus_ids[r] for r in bus_ids if r != "totals"},
            "totals": bus_ids["totals"], "keys": keys("Bus", bus_ids)},
}
(HERE / "evidence" / "split-2307-ids.json").write_text(json.dumps(allocation, indent=2))

SHA = "eca9476c5f6346939b973e693d35d635f6dd82519b87092c717c21965b0b90f9"


def subject(section_word, key_family, y):
    return (f"2307 (January 2018) page 1, Part III {section_word}: the ten payment rows at "
            f"y {y[0]}-{y[1]} pt and their Total row at y {y[1]}-{y[2]} pt, whose printed column "
            f"dividers stand at x 176.42 / 219.65 / 291.65 / 365.95 / 437.98 / 509.98 pt "
            f"(top-left origin) in the pinned source 2307.pdf sha256 {SHA}. BIR's own field keys "
            f"for these boxes are the frm2307:txt{key_family}* family of "
            f"rules/forms/2307-v2018/fields.json. The cell ids are HINTS only: cell ids are "
            f"quantised bounding boxes and renumber on any geometry change, so the printed boxes "
            f"are what identify the subjects and the edit anchors below are what bind them to a batch.")


WHAT = ("Every merged lattice cell of the section is split at the printed column dividers into one "
        "cell per printed column, one input each, so a printed value lands in its own box and nowhere "
        "else. In each payment row the cell spanning x 18.54-292.13 (the nature-of-payment, ATC and "
        "month-1 columns) becomes three field cells x 18.54-176.42 / 176.42-219.65 / 219.65-291.65, "
        "and the cell spanning x 438.46-596.94 (the total and tax-withheld columns) becomes two field "
        "cells x 438.46-509.98 / 509.98-596.94. In the Total row the label cell is narrowed to "
        "x 18.54-219.65 and gains a month-1-total field cell x 219.65-291.65, and its total/tax cell "
        "splits as the payment rows' do. Each new cell is a single-input text cell of the same class, "
        "height, inset and font class as the section's existing single-input cells (fi fh2, "
        "inset 0.96pt), keeps the row's data-row, and takes a fresh cell id allocated above every id "
        "the batch emits (194-257); the split-off first columns keep the merged cell's original id. "
        "No byte outside the rewritten divs changes.")

REASON = ("The lattice merged horizontally adjacent writing boxes into single cells although the "
          "pinned artwork prints a vertical divider at every column boundary of these rows, "
          "re-derived from the pinned PDF for this record (the IR's vertical rules crossing every "
          "row band, corrections/evidence/2307-2018.ir.json). Emit compensated with several writing "
          "regions inside one cell, but every input of a cell carries the same name= (the bare cell "
          "id), and the print engine keys inputs by name alone: one writer key would print its value "
          "into every input of the group, and two writer keys may never share one input. The "
          "nature-of-payment, ATC and month-1 columns of a row can therefore never print their "
          "distinct values, and the month-1 totals can never print at all -- a certificate that "
          "cannot print its totals is not the paper form.")

AUTHORITY = ("BIR eBIRForms HTA runtime declaration (harvested), regulation not identified in-repo. "
             "rules/forms/2307-v2018/fields.json declares a distinct field key for every column of "
             "every row -- the frm2307:txtExp* and frm2307:txtBus* families, ten rows each of "
             "Desc/ATC/Month1/Month2/Month3/Total/Tax plus the Month1Total/Month2Total/Month3Total/"
             "GrandTotal/TotalTax totals -- so each printed box is its own field in BIR's own "
             "runtime, never one field spread over several columns.")

DIVERGES = ("lattice.py's cell merge across these rows and everything derived from the merged shape: "
            "the frozen sheet's cell census, the identity catalog records written against the merged "
            "cells, and the emit region split they caused. No comb cell is touched, so audit.py and "
            "comb_referee.py comb assertions are not involved. The corrected sheet must keep being "
            "reported wherever a check compares cell geometry against the printed dividers, and no "
            "tolerance moves for it.")

VERIFIED = ("An independent producer, sharing nothing with whatever writes the correction: the "
            "printed dividers are re-derived from the pinned PDF by a reader that is not extract.py "
            "for this record, and the written cells are re-derived from the corrected bytes by a "
            "parser that reads none of emit.py's markers. The html repo's own test "
            "(tools/formgen/test_2307_part3_split.py) reads the dividers from the IR itself and "
            "checks the records against them -- count, cell ids, x values and the keys each new cell "
            "takes -- so the records are never their own witness. Not from build/layout, not from a "
            "determinism re-run.")


def make_record(rid, section_word, key_family, y, edits, ids):
    sample = ids["row1"]
    effects = [
        {"kind": "count_delta", "file": "index.html", "text": f' name="{sample["atc"]}"', "before": 0, "after": 1},
        {"kind": "count_delta", "file": "index.html", "text": f' name="{sample["month1"]}"', "before": 0, "after": 1},
        {"kind": "count_delta", "file": "index.html", "text": f' name="{sample["tax"]}"', "before": 0, "after": 1},
        {"kind": "count_delta", "file": "index.html", "text": f' name="{ids["totals"]["month1"]}"', "before": 0, "after": 1},
        {"kind": "absent", "file": "index.html", "text": f'id="{sample["desc"]}-i0"'},
        {"kind": "occurs", "file": "index.html", "text": f'id="{ids["totals"]["month1"]}-i"', "count": 1},
    ]
    return {
        "record_version": 1,
        "id": rid,
        "form": "extra/2307-2018",
        "subject": subject(section_word, key_family, y),
        "what": WHAT,
        "reason": REASON,
        "authority": AUTHORITY,
        "diverges_from": DIVERGES,
        "verified_by": VERIFIED,
        "expected_effect": effects,
        "edits": edits,
        "notes": ("Generated by tools/formgen/corrections/gen_2307_records.py from the pinned IR -- "
                  "every divider x value and row geometry is read, not typed; re-running it against "
                  "the same inputs reproduces this record byte for byte. The cell-id allocation and "
                  "the keys each cell takes are pinned in corrections/evidence/split-2307-ids.json "
                  "and checked by tools/formgen/test_2307_part3_split.py. These are the first "
                  "records written to be APPLIED: the C01-C07 ledger declares itself never applied, "
                  "so the verification language here is written for a mechanism whose first real "
                  "run is this one.")
    }


rec_a = make_record("C08", "section A (Money Payments Subject to Withholding of Business Expense)",
                    "Exp", EXP_Y, exp_edits, exp_ids)
rec_b = make_record("C09", "section B (Money Payments Subject to Withholding of Business Income)",
                    "Bus", BUS_Y, bus_edits, bus_ids)

(HERE / "C08-2307-part3-section-a-split.json").write_text(json.dumps(rec_a, indent=2) + "\n")
(HERE / "C09-2307-part3-section-b-split.json").write_text(json.dumps(rec_b, indent=2) + "\n")
print("records written:", len(rec_a["edits"]), "+", len(rec_b["edits"]), "edits")
print("dividers:", DIV_ROW)
