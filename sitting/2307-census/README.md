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

## Related finding (not a sitting matter)

The audit-None verdicts on `p1c143`/`p1c147` (the tax-agent date-of-issue
and date-of-expiry YYYY combs) are not an audit defect. In the official
artwork the only full-height divider inside those date boxes sits between
MM and DD; there is no stroke at all between DD and YYYY, so the claimed
4-slot YYYY comb crops the paper's wider undivided frame and the audit
correctly refuses to corroborate it (`claimed comb owner crops a wider
source U-frame`). Whether the lattice/emission should keep the MM/DD/YYYY
split for these two dates is a reviewer decision; it is reported here only
as evidence.
