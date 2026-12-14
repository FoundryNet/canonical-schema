"""Generate the per-field sections of docs/FIELD_REFERENCE.md from a fields.json.

Usage: gen_reference.py <fields.json> <out.md>   (prints corpus-section body only)
"""
import json, sys, collections

TITLES = {
    "cnc": "CNC machine tools", "robotics": "Robotics", "additive": "Additive manufacturing",
    "vehicle": "Vehicles and off-highway", "amr": "Autonomous mobile robots",
    "universal": "Universal (cross-vertical)", "energy": "Energy", "fleet": "Fleet",
    "geothermal": "Geothermal", "logistics": "Logistics", "data_center": "Data center",
    "water": "Water and wastewater", None: "Unassigned",
}
ORDER = ["cnc", "robotics", "additive", "vehicle", "amr", "universal", "energy", "fleet",
         "geothermal", "logistics", "data_center", "water", None]


def fmt_example(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    return str(v)


def entry(f):
    out = [f"### `{f['field']}`", ""]
    if f.get("description"):
        out += [f["description"], ""]
    t = f"`{f['type']}` ({f.get('type_source')})" if f.get("type") else \
        f"_unspecified_ ({f.get('type_source') or 'unspecified'})"
    u = f"`{f['unit']}` ({f.get('unit_source')})" if f.get("unit") and f.get("unit_source") != "none" else \
        f"_none recorded_ ({f.get('unit_source') or 'none'})"
    ex = f"`{fmt_example(f['example_value'])}`" if f.get("example_value") not in (None, "") \
        else "_none observed_"
    oems = ", ".join(f"`{o}`" for o in f["oem_coverage"]) or "_generic tags only_"
    out += ["| | |", "|---|---|", f"| Type | {t} |", f"| Unit | {u} |",
            f"| Vertical | `{f.get('vertical')}` |", f"| Example | {ex} |",
            f"| Mappings | {f['mapping_count']} ({f.get('confirmed_count')} confirmed) |",
            f"| OEM coverage | {oems} |", ""]
    tags = f["mapped_from"]
    line = "Mapped from: " + ", ".join(f"`{x}`" for x in tags[:10])
    if len(tags) > 10:
        line += f" _(plus {f['mapping_count'] - 10} more)_"
    out += [line, ""]
    return out


def corpus_sections(fields):
    groups = collections.defaultdict(list)
    for f in fields:
        if f["provenance"] == "corpus":
            groups[f.get("vertical")].append(f)
    lines = []
    for v in ORDER:
        if v not in groups:
            continue
        fs = sorted(groups[v], key=lambda f: -f["mapping_count"])
        lines += ["---", "", f"## {TITLES[v]} (`{v}`)", "", f"{len(fs)} fields.", ""]
        for f in fs:
            lines += entry(f)
    assert set(groups) <= set(ORDER), set(groups) - set(ORDER)
    return lines


if __name__ == "__main__":
    d = json.load(open(sys.argv[1]))
    open(sys.argv[2], "w").write("\n".join(corpus_sections(d["fields"])))
