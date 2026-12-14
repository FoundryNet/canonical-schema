"""Write docs/FIELD_REFERENCE.md, schema/verticals/*.json and packs/README.md for v3.0.0."""
import json, os, sys, collections, subprocess

sys.path.insert(0, os.path.dirname(__file__))
from gen_reference import corpus_sections  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(REPO, "schema/fields.json")))
F = d["fields"]
corpus = [f for f in F if f["provenance"] == "corpus"]
vocab = [f for f in F if f["provenance"] == "vocabulary"]
with_unit = [f for f in vocab if f.get("unit")]
by_emit = collections.Counter(f["emitted_by"] for f in vocab)

# ── FIELD_REFERENCE.md ───────────────────────────────────────────────────────
head = f"""# Field Reference

All {len(F):,} canonical fields.

The per-field entries below cover the **{len(corpus)} corpus-attributed fields**: the
ones with real vendor tags behind them. The remaining **{len(vocab)} vocabulary fields**
are listed at the end. They are declared names with a unit contract, but no vendor
tags from the corpus map onto them yet, so there is nothing to document per field
beyond a name and a unit. Their full contracts are in `schema/fields.json`.

Each entry gives the field's type and unit with their provenance, a generated
description, how many corpus mappings resolve to it, which OEM families
contributed tags, and a sample of the real vendor tags observed.

Values for `type_source` and `unit_source`:

| Value | Meaning |
|---|---|
| `observed` | Type read from real sample values in the corpus |
| `inferred_from_unit` | Numeric because the field carries a physical unit |
| `inferred_from_name` | Type implied by a name suffix such as `_count` or `_state` |
| `unspecified` | No basis to state a type, so the field is left blank |
| `declared` | Type or unit stated explicitly in the field registry or a vertical pack |
| `derived` | Unit taken from the field-name suffix |
"""

units = collections.defaultdict(list)
for f in vocab:
    units[f.get("unit") or None].append(f["field"])
tail = ["---", "", "## Vocabulary tier: declared but unmapped", "",
        f"{len(vocab)} canonical names with no vendor tag mappings in the corpus yet. They are",
        "`provenance: vocabulary` in `fields.json` and carry `mapping_count: 0`. Vendor tags",
        "for these are the most useful contribution right now.", "",
        f"{len(with_unit)} of them declare a unit; the rest declare none. "
        f"{by_emit['pack']} are the target of at least one",
        f"pack in [`packs/`](../packs/README.md) (`emitted_by: pack`); the other {by_emit['registry']} are declared",
        "in the registry with no shipped pack targeting them yet (`emitted_by: registry`).", "",
        "### Removed in v3.0.0", "",
        "`cip_conductivity_ms` is renamed to `cip_conductivity_ms_cm`. The old name ended in",
        "`_ms` and read as milliseconds, typing a conductivity as a duration. The unit is mS/cm.", "",
        "### Contracts withheld", "", "None.", "", "### By declared unit", ""]
for u in sorted(units, key=lambda x: (x is None, x or "")):
    label = f"**{u}**" if u else "**(no unit declared)**"
    names = sorted(units[u])
    tail += [f"{label} ({len(names)})", "", ", ".join(f"`{n}`" for n in names), ""]

doc = head + "\n" + "\n".join(corpus_sections(F)) + "\n" + "\n".join(tail)
open(os.path.join(REPO, "docs/FIELD_REFERENCE.md"), "w").write(doc.rstrip() + "\n")

# ── schema/verticals/*.json ──────────────────────────────────────────────────
DESC = {
    "energy": "Solar, storage, metering and site energy. Inverters, batteries, meters, electrical safety.",
    "fleet": "Heavy vehicle and off-highway fleets over J1939. Engine, drivetrain, hydraulics, payload.",
    "geothermal": "Geothermal plants. Wellheads, downhole, ESPs, turbines, condensers, injection.",
    "logistics": "Material handling and intralogistics. Conveyors, sortation, storage and retrieval.",
    "data_center": "Data center infrastructure. Compute, cooling and power distribution.",
    "water": "Water and wastewater treatment. Sample points, dosing, flow and quality.",
}
vdir = os.path.join(REPO, "schema/verticals")
byv = collections.defaultdict(list)
for f in F:
    if f.get("vertical"):
        byv[f["vertical"]].append(f["field"])
for v, names in sorted(byv.items()):
    path = os.path.join(vdir, f"{v}.json")
    cur = json.load(open(path)) if os.path.exists(path) else {"vertical": v, "description": DESC[v]}
    cur["field_count"] = len(names)
    cur["fields"] = sorted(names)
    json.dump(cur, open(path, "w"), indent=2, ensure_ascii=False)
    open(path, "a").write("\n")

# process.json is a declared list, not a `vertical` value: apply the rename only.
pp = os.path.join(vdir, "process.json")
proc = json.load(open(pp))
proc["fields"] = sorted("cip_conductivity_ms_cm" if n == "cip_conductivity_ms" else n
                        for n in proc["fields"])
names = {f["field"] for f in F}
assert all(n in names for n in proc["fields"]), [n for n in proc["fields"] if n not in names]
proc["field_count"] = len(proc["fields"])
proc["note"] = ("These canonical names are declared but have no vendor tag mappings in the corpus "
                "yet. They are counted in fields.json as `provenance: vocabulary`. Contributions of "
                "real vendor tags are welcome.")
json.dump(proc, open(pp, "w"), indent=2, ensure_ascii=False)
open(pp, "a").write("\n")

# ── packs/README.md ──────────────────────────────────────────────────────────
packs = [json.load(open(os.path.join(REPO, "packs", n))) for n in sorted(os.listdir(os.path.join(REPO, "packs")))
         if n.endswith(".json")]
packs.sort(key=lambda p: (p["vertical"], p["id"]))
total = sum(p["mapping_count"] for p in packs)
lines = [f"# Packs", "",
         f"{len(packs)} packs, {total:,} tag mappings, {len({p['vertical'] for p in packs})} verticals.", "",
         "A pack maps the tag names one standard, vendor or tag convention uses onto canonical",
         "fields in [`schema/fields.json`](../schema/fields.json). Every mapping target is a",
         "field in that file.", "",
         "## Format", "", "Each file is one pack:", "",
         "| Key | Meaning |", "|---|---|",
         "| `id` | File name, derived from `standard` |",
         "| `standard` | The standard, vendor map or convention the tag names come from |",
         "| `vertical` | The equipment class the pack is written for |",
         "| `oems` | OEM identifiers the pack answers for. `*` means any device: the tag names are distinctive enough to match without an OEM |",
         "| `mappings` | `{raw_tag: canonical_field}` |",
         "| `units` | `{raw_tag: unit}`: the unit the value arrives in on the wire, before conversion to the field's unit |",
         "| `mapping_count` | Number of entries in `mappings` |",
         "| `source`, `provenance` | Where the tag names come from (present on some packs) |",
         "| `sunspec_sf_map` | SunSpec point to scale-factor point (SunSpec packs only) |",
         "| `units_integer_only` | Tags whose `units` entry holds only for integer (raw count) values; a non-integral value has already been scaled upstream |",
         "| `display_name`, `protocol`, `domain` | Descriptive metadata (present on some packs) |",
         "",
         "Tag matching in a normalizer is expected to be case-insensitive. Where two packs",
         "both name a tag, the pack scoped to the reading's OEM takes precedence over a `*` pack.",
         "", "## All packs", "",
         "| Pack | Standard | Vertical | Mappings |", "|---|---|---|---:|"]
for p in packs:
    lines.append(f"| [`{p['id']}`]({p['id']}.json) | {p['standard']} | `{p['vertical']}` | {p['mapping_count']} |")
lines += ["", f"Total: {total:,} mappings."]
open(os.path.join(REPO, "packs/README.md"), "w").write("\n".join(lines) + "\n")
print("doc lines", doc.count("\n"), "verticals", {v: len(n) for v, n in byv.items()}, "process", proc["field_count"],
      "packs", len(packs), total)
