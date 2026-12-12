# 2307 census sitting panels (candidate entries - nothing here is a ledger entry)

Six regions of form 2307 (Jan 2018) page 1 block the stage-1 comb census.
Each panel PNG carries: the region on the official sheet (page locator,
full-width context, 7x zoom), the live inputs of the corrected frozen sheet
marked in green, the four-way counts (lattice / audit / emitted / referee),
and the candidate registry entry the owner's sitting would approve or reject.
No entry is written to `tools/formgen/review_registry.py` or anywhere the
ledger reads; entries are written only after the owner's yes, in a later PR.

## Resolution candidates (four-way agreed, ledger active_unresolved)

- `p1c13` 3 slots, `p1c19` 4 slots, `p1c25` 3 slots, `p1c31` 4 slots.
  On paper these digit groups sit in undivided boxes whose only internal
  strokes are short partial-height ticks at the baseline, so one continuous
  source topology carries every anchor; lattice, audit, emission and the
  referee nevertheless agree on the compartment count in all four.

## Transition candidates (retained_unresolved, pre-split merged cells)

- `p1c74`: the merged Part III totals cell (label + month-1 total box).
  The correction split it: `p1c74` is now label-only, `p1c254` carries the
  live month-1 total input. Proposed: `active_composite` over partition
  cells `[p1c74, p1c254]`.
- `p1c77`: the merged total/tax cell. The correction split it: `p1c77`
  carries the total input, `p1c255` the live tax input; the referee measures
  2 compartments, matching the split. Proposed: `active_composite` over
  partition cells `[p1c77, p1c255]`.

## Panel 7: p1c143 / p1c147 - the tax-agent date boxes

`p1c143-147-panel.png` - the two tax-agent date boxes (row 56), official
sheet zoom against our corrected frozen sheet at the same region, with the
corrected construction marked (the two abutting stroked rects in blue, the
independently drawn MM/DD divider in red, the baseline ticks in green).
Counts: lattice 4, audit refuses (`published-offender`: `claimed comb owner
crops a wider source U-frame`), emitted 4, referee 4 measured with every
anchor matched at the owner's own edges; the MM/DD combs are
complete-non-offenders. One question for the owner: **the date box has
three parts, month, day and year, as drawn here? (yes/no)** -
recommendation and default YES. Nothing here is a ledger entry.

## Related finding (not a sitting matter) - corrected 2026-12-12

The audit-None verdicts on `p1c143`/`p1c147` (the tax-agent date-of-issue
and date-of-expiry YYYY combs) are not an audit defect. Corrected extraction
of the official artwork: each tax-agent date box is drawn as two abutting
white-filled black-stroked rectangles, one covering MM+DD (x317.15-369.58 /
x487.37-540.01) and one covering YYYY (x369.59-422.02 / x540.0-592.64), so
there IS full-height ink exactly at the DD/YYYY boundary (the abutting rect
edges); the only independently drawn full-height line inside the box is the
MM/DD divider (x343.37 / x513.68). (An earlier version of this note claimed
there was no stroke at all between DD and YYYY; that was wrong - the scan
had looked at line items only, not rect-edge strokes.) The lattice's
MM/DD/YYYY split therefore follows real full-height ink. Ruling (c) of
2026-12-12: the MM/DD/YYYY split stays; the withdrawal of the alternative
MM+DDYYYY re-combing is recorded here. The audit's `claimed comb owner
crops a wider source U-frame` verdict stands on the corrected extraction as
the machinery's reading of the abutment geometry.
