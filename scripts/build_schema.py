"""Sync schema/fields.json, schema/fields.csv and packs/ from the field registry.

Usage:
  FIELD_REGISTRY_ROOT=<registry checkout> SCRUB_PATTERNS=<pattern file> \
      python3 scripts/build_schema.py <version> <date> [base-ref]

Keeps the public list format, refreshes contracts, adds new fields, removes
internal references from notes, and exports one JSON file per pack. The merge
base is <base-ref>:schema/fields.json (default: main). Running it twice gives
the same output.
"""
import json, os, re, sys, collections

PROD = os.environ.get("FIELD_REGISTRY_ROOT") or sys.exit("FIELD_REGISTRY_ROOT is not set")
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERSION, DATE = sys.argv[1], sys.argv[2]
BASE_REF = sys.argv[3] if len(sys.argv) > 3 else "main"
sys.path.insert(0, PROD)
import forge_core.universal_normalize as U  # noqa: E402  (read-only import)

# ── scrubbing ────────────────────────────────────────────────────────────────
_PATTERNS = os.environ.get("SCRUB_PATTERNS")
if not _PATTERNS or not os.path.isfile(_PATTERNS):
    sys.exit("SCRUB_PATTERNS must name a local pattern file (one regex per line). "
             "Refusing to publish unscrubbed text.")
BANNED = re.compile("|".join(
    ln.strip() for ln in open(_PATTERNS) if ln.strip() and not ln.startswith("#")), re.I)
SENT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9`\"'(])")


def scrub(text):
    if not isinstance(text, str):
        return text
    text = re.sub(r";?\s*see scripts/\S+", "", text)
    text = re.sub(r"\s*\(\d{4}-\d{2}-\d{2}\)", "", text)
    text = re.sub(r"\s*\([^()]*\)", lambda m: "" if BANNED.search(m.group(0)) else m.group(0), text)
    kept = [s for s in SENT.split(text.strip()) if s and not BANNED.search(s)]
    out = " ".join(kept).strip()
    return out or None


# ── packs ────────────────────────────────────────────────────────────────────
def slug(standard):
    s = standard.split("(")[0]
    s = re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")
    return s


PROV_DROP = {"generated_by", "generated_at", "extended_by", "extended_at", "authored_by",
             "registry_field_count", "registry_version", "rationale"}


def clean_prov(prov):
    out = {}
    for k, v in (prov or {}).items():
        if k in PROV_DROP or k.startswith("_"):
            continue
        if isinstance(v, str):
            v = scrub(v)
            if v is None:
                continue
        out[k] = v
    return out


packs, seen = [], set()
for p in U._PACKS:
    pid = slug(p["standard"])
    assert pid not in seen, pid
    seen.add(pid)
    oems = p.get("oems") or ([p["oem"]] if p.get("oem") else [])
    d = {"id": pid, "standard": p["standard"], "vertical": p["vertical"], "oems": oems}
    for k in ("display_name", "protocol", "domain"):
        if p.get(k):
            d[k] = p[k]
    if p.get("source"):
        s = scrub(p["source"])
        if s:
            d["source"] = s
    d["mapping_count"] = len(p["mappings"])
    d["mappings"] = dict(sorted(p["mappings"].items()))
    d["units"] = dict(sorted((p.get("units") or {}).items()))
    for k in ("units_integer_only", "sunspec_sf_map"):
        if p.get(k):
            d[k] = p[k]
    pv = clean_prov(p.get("provenance"))
    if pv:
        d["provenance"] = pv
    packs.append(d)


# canonical -> pack ids that map onto it
target_packs = collections.defaultdict(set)
for d in packs:
    for c in d["mappings"].values():
        target_packs[c].add(d["id"])

# ── fields ───────────────────────────────────────────────────────────────────
import subprocess  # noqa: E402
old = json.loads(subprocess.run(["git", "-C", REPO, "show", f"{BASE_REF}:schema/fields.json"],
                                check=True, capture_output=True, text=True).stdout)
pub = {f["field"]: f for f in old["fields"]}
reg = json.load(open(os.path.join(PROD, "forge_core/canonical_fields.json")))["fields"]

UNIT_KEYS = ("unit", "si", "quantity", "dimension", "accepted_input_units", "conversion_required")
OTHER_KEYS = ("measurement_type", "physics_bounds", "valid_range", "canonical_values",
              "isa95_category", "type", "vertical")
NOTE_KEYS = {"bounds_note": "bounds_note", "unit_note": "unit_note", "units_note": "unit_note",
             "mappings_note": "value_mappings_note"}


def empty(v):
    return v is None or v == [] or v == {} or v == ""


fields, changes = [], collections.Counter()
order = [n for n in pub if n in reg] + sorted(set(reg) - set(pub))
for name in order:
    pr = reg[name]
    base = dict(pub.get(name) or {"field": name, "mapped_from": [], "oem_coverage": [],
                                    "mapping_count": 0, "provenance": "vocabulary"})
    is_new = name not in pub
    if is_new:
        changes["added"] += 1
    # unit block: the registry wins when it declares a unit; else keep a public name-derived unit
    if pr.get("unit") is not None or empty(base.get("unit")):
        if base.get("unit") != pr.get("unit") and not is_new:
            changes["unit_changed"] += 1
            if base.get("provenance") == "corpus":
                base["unit_source"] = "declared"
        for k in UNIT_KEYS:
            if k in pr:
                base[k] = pr[k]
    for k in OTHER_KEYS:
        if not empty(pr.get(k)):
            if k == "type" and base.get("type") not in (None, pr[k]) and base.get("type_source"):
                base["type_source"] = "declared"
            base[k] = pr[k]
    if not empty(pr.get("mappings")):
        base["value_mappings"] = pr["mappings"]
    desc = scrub(pr.get("description"))
    if desc:
        base["description"] = desc
    for src, dst in NOTE_KEYS.items():
        if src in pr:
            t = scrub(pr[src])
            if t:
                base[dst] = t
            else:
                base.pop(dst, None)
    # neutral provenance of the name (replaces internal build tags)
    if base["provenance"] == "vocabulary":
        base["emitted_by"] = "pack" if name in target_packs else "registry"
    sp = sorted(target_packs.get(name, ()))
    if sp:
        base["source_packs"] = sp
    else:
        base.pop("source_packs", None)
    if base.get("provenance") == "corpus":
        if base.get("unit") and base.get("unit_source") in (None, "none"):
            base["unit_source"] = "declared"
        elif not base.get("unit"):
            base["unit_source"] = "none"
    if name == "part_count":
        base["bounds_note"] = ("Lifetime counter, bounded at 1e9: unreachable at one part per second "
                               "for 31 years, while still refusing register garbage such as 2**63.")
    assert base["mapping_count"] == pr["corpus_tags"], name
    fields.append(base)

removed = sorted(set(pub) - set(reg))
missing_targets = sorted(set(target_packs) - set(reg))
corpus_n = sum(1 for f in fields if f["provenance"] == "corpus")

meta = {k: v for k, v in old.items() if k != "fields"}
meta.update({
    "version": VERSION, "generated": DATE, "field_count": len(fields),
    "corpus_attributed_count": corpus_n, "vocabulary_only_count": len(fields) - corpus_n,
    "mapping_count": sum(f["mapping_count"] for f in fields),
    "pack_count": len(packs), "pack_mapping_count": sum(p["mapping_count"] for p in packs),
})
meta["provenance_tiers"] = {
    "corpus": f"{corpus_n} fields with real vendor tags observed mapping onto them. All "
              f"{meta['mapping_count']:,} corpus mappings belong to this tier.",
    "vocabulary": f"{len(fields) - corpus_n} field names with no corpus vendor tags yet. "
                  "`emitted_by: pack` means at least one pack in packs/ maps a tag onto it; "
                  "`registry` means the name is declared but no shipped pack targets it yet.",
}
meta["provenance"]["unit"] = ("declared in the field registry or a shipped pack, else derived from "
                              "the field-name suffix (see unit_source)")
meta["provenance"]["source_packs"] = "the packs in packs/ whose mappings target this field"
meta["withheld_contracts"] = "None."
RENAMED = {"cip_conductivity_ms": "renamed to cip_conductivity_ms_cm (the unit is mS/cm)"}
meta["removed_fields"] = dict(old.get("removed_fields") or {})
meta["removed_fields"].update({r: RENAMED.get(r, "removed") for r in removed})

out = dict(meta)
out["fields"] = fields
json.dump(out, open(os.path.join(REPO, "schema/fields.json"), "w"), indent=2, ensure_ascii=False)
open(os.path.join(REPO, "schema/fields.json"), "a").write("\n")

# ── CSV: same columns as before ──────────────────────────────────────────────
import csv  # noqa: E402
cols = ["field", "provenance", "type", "unit", "si", "quantity", "measurement_type",
        "vertical", "mapping_count", "description"]
with open(os.path.join(REPO, "schema/fields.csv"), "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(cols)
    for f in fields:
        w.writerow(["" if f.get(c) is None else f.get(c) for c in cols])

# ── packs/ ───────────────────────────────────────────────────────────────────
pdir = os.path.join(REPO, "packs")
os.makedirs(pdir, exist_ok=True)
for d in packs:
    with open(os.path.join(pdir, d["id"] + ".json"), "w") as fh:
        json.dump(d, fh, indent=2, ensure_ascii=False)
        fh.write("\n")

json.dump({"removed": removed, "missing_targets": missing_targets, "changes": dict(changes),
           "corpus": corpus_n, "packs": [(p["id"], p["standard"], p["vertical"], p["mapping_count"],
                                          len(p["oems"])) for p in packs]},
          open(os.path.join(os.environ.get("TMPDIR", "/tmp"), "canonical_schema_build_summary.json"), "w"), indent=1)
print("fields", len(fields), "corpus", corpus_n, "changes", dict(changes),
      "removed", removed, "pack targets not in registry", missing_targets)
