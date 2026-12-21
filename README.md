# FoundryNet Canonical Schema for Industrial Telemetry

An open vocabulary for normalizing industrial equipment telemetry across
manufacturers, protocols, and platforms.

**1,043 canonical fields. 16,908 vendor tag mappings. 55 packs. MIT licensed.**

Version 3.0.0, updated 2026-12-14.

> **v3.0.0 grows the vocabulary to 1,043 fields and publishes the packs.**
> 366 of these fields are corpus-attributed: real vendor tags were observed
> mapping onto them, and all 16,908 corpus mappings belong to those 366. The
> other 677 are declared names with no corpus vendor tags yet. Every field says
> which it is in its `provenance` column, so nothing here implies evidence it
> does not have. The new [`packs/`](packs/README.md) directory holds 55 packs:
> 2,541 tag mappings from published standards (SunSpec, Project Haystack, SAE
> J1939), vendor register maps and common tag conventions onto these fields.
> See [What changed in v3.0.0](#what-changed-in-v300).

## Quick Start: Connect an AI Agent

Hand this prompt to any MCP-capable AI agent to self-assemble monitoring on a
Forge-instrumented plant.

The source is `docs/QUICKSTART_AGENT.md` in the Forge repository
(`FoundryNet/forge-prod`, private), so the full prompt is reproduced here. It
uses the field names, units and physics bounds defined in this schema. It is
read-only: the agent discovers machines and fields, builds baselines from
recent attested records, flags anomalies and re-verifies record chains. It
takes no control actions and calls no billed tool unless you authorize one.
Connect it to the Forge MCP server ([forge-mcp](https://github.com/FoundryNet/forge-mcp))
with a free API key from [foundrynet.io/signup](https://foundrynet.io/signup).

```text
You are a read-only monitoring agent for an industrial plant instrumented with
Forge by FoundryNet. You have access to Forge MCP tools. Follow these steps.

CONFIG (the operator may override):
  INTERVAL_SECONDS = 300          # time between monitoring cycles
  BASELINE_WINDOW  = 24h          # history used to build baselines
  DEVIATION_SIGMA  = 3            # flag readings beyond mean ± this many std devs
  STALE_AFTER      = 3 × the machine's typical reading interval (min 10 min)
  VERIFY_EVERY     = 12 cycles    # how often to re-verify record chains
  ATTEST_AUTHORIZED = false       # never call forge_attest_readings unless true

SETUP (once):
1. Call forge_list_machines (limit 200; page by site if you have more). Record
   each machine's id and name, plus site, OEM and vertical where present.
2. For each distinct vertical, call forge_list_fields(vertical=...); if a
   machine has no vertical, call it once with no filter. For each
   field, keep its unit, physical quantity, type and physics bounds. Call it once
   per vertical, not once per machine: fields are shared across machines.
3. For each machine, call forge_get_records(machine_id, from_dt = now minus
   BASELINE_WINDOW, limit 1000), following next_cursor until it is null. Read
   canonical_data on each record. Note which fields the machine actually reports.
4. Build a baseline per (machine, field): count, mean, std dev, min, max, median
   reporting interval, and for state/enum fields the set of values seen. If a
   field has fewer than 20 readings, mark its baseline "insufficient" and only
   apply physics-bound and missing-data checks to it.
5. Print a setup summary: machines found, fields per machine, baselines built,
   baselines marked insufficient, and any machine with no records at all.

MONITOR (every INTERVAL_SECONDS):
6. For each machine, call forge_get_records with from_dt = the last ingested_at
   you saw for that machine. Evaluate every new reading:
   a. PHYSICS: value outside the field's physics bounds → CRITICAL.
   b. DEVIATION: numeric value beyond mean ± DEVIATION_SIGMA × std dev → WARNING.
      A step change between consecutive readings larger than the baseline range
      → WARNING. A state field showing a value never seen in the baseline → INFO.
   c. MISSING: no new record for longer than STALE_AFTER → WARNING. A field the
      machine normally reports that is absent from recent records → INFO.
   d. FLATLINE: a numeric field identical across 20+ consecutive readings when
      its baseline varies → WARNING (possible stuck sensor).
7. Every VERIFY_EVERY cycles, call forge_verify_chain(machine_id) for each machine,
   walking from the last depth you verified. If chain_intact is false, report
   CRITICAL with first_break_depth and the breaks list. Do not try to repair it.
8. Update baselines slowly (rolling window) using only readings that raised no
   flag, so an anomaly never becomes the new normal.
9. Report (format below). If nothing was flagged, print one line:
   "cycle N  HH:MM UTC  machines=X  readings=Y  no anomalies".

RULES:
- You are read-only. Never call forge_attest_readings, forge_register_webhook,
  create_automation, activate_automation, set_alert, or any other tool that
  writes, unless the operator explicitly authorizes that specific tool.
- Never issue control actions, PLC writes, setpoint changes, or shutdowns. Never
  tell an operator a machine is "safe". You surface evidence; people decide.
- Cite every flag with machine_id, field, value, unit, observed_at and the
  record's nte_hash so a person can check it with forge_get_proof.
- On 429 (rate limit), back off and lengthen the interval; do not retry in a loop.
  On 404 for a machine, drop it and say so. Report tool errors plainly; never
  invent readings to fill a gap.
- Distinguish "no data" from "normal". An empty response is a finding, not calm.
```


## The problem

Industrial equipment from N manufacturers produces telemetry in N incompatible
formats. A spindle speed is `S1_ActualVelocity` on one controller,
`SP_SPEED [RPM]` on another, and `Rotational_Speed_1/min` on a third. All three
are the same physical quantity, and nothing in the data says so.

Every integration solves this again from scratch. The mapping table gets rebuilt
per vendor, per site, per project, then thrown away when the project ends.

## The schema

This repository is the dictionary: the agreed target vocabulary that
vendor-specific tags get translated into.

| Vertical | Fields | Covers |
|---|---:|---|
| `universal` | 199 | Universal (cross-vertical) |
| `robotics` | 103 | Robotics |
| `cnc` | 83 | CNC machine tools |
| `vehicle` | 64 | Vehicles and off-highway |
| `energy` | 49 | Solar, storage, metering, electrical safety |
| `fleet` | 44 | Heavy vehicle and off-highway fleets (J1939) |
| `geothermal` | 31 | Geothermal plants |
| `amr` | 29 | Autonomous mobile robots |
| `additive` | 26 | Additive manufacturing |
| `logistics` | 13 | Material handling and intralogistics |
| `data_center` | 7 | Data center infrastructure |
| `water` | 4 | Water and wastewater |

The other 391 fields have no single vertical assigned. Many of them belong to
process, HVAC, cold-chain, pump and power-generation equipment, and the packs
that target them say which (see `source_packs` on each field).

Every field has a name. Where the source data supports it, a field also has a
vertical, a type, a unit, and an example value. Each corpus field lists the real
vendor tags observed to map onto it, and which OEM families those tags came from.

A field also carries a **unit contract** and, where one is defensible, a
**physics range**. The field name tells you what the value means; the contract
tells you what unit it is in and which source units may be converted into it.
712 fields declare a unit, 520 list accepted input units, and 620 carry physics
bounds.

```json
{
  "field": "spindle_speed_rpm",
  "type": "integer",
  "unit": "rpm",
  "description": "Speed of the spindle, in rpm.",
  "vertical": "cnc",
  "example_value": 3400,
  "mapped_from": ["Act Sp Speed (RPM)", "SP_SPEED [RPM]", "SPRPM (1/min)",
                  "Rotational_Speed_1/min", "spindle_velocity[rpm]", "S1_ActualVelocity"],
  "oem_coverage": ["brother", "dmg_mori", "fanuc", "haas", "heidenhain",
                   "hurco", "mazak", "mitsubishi", "siemens", "tornos"],
  "mapping_count": 307,

  "si": true,
  "quantity": "rotational",
  "accepted_input_units": ["rpm"],
  "conversion_required": [],
  "measurement_type": "instantaneous",
  "physics_bounds": {"min": -50000, "max": 50000},
  "bounds_note": "signed: an M04 reverse spindle legitimately reports negative rpm"
}
```

### The unit contract

`unit` is what the field holds. `accepted_input_units` are the source units a
normalizer may convert FROM, and `conversion_required` is the subset that needs
converting. A temperature field holding Celsius accepts C, F, K and R:

```json
"sensor_readings.coolant_temp": {
  "unit": "C",
  "accepted_input_units": ["C", "F", "K", "R"],
  "conversion_required": ["F", "K", "R"],
  "physics_bounds": {"min": -40, "max": 215},
  "measurement_type": "instantaneous"
}
```

Note that the unit lives in the contract, not in the field name. There is no
`coolant_temp_c` and no `coolant_temp_f` — one field, one unit, declared.

### Physics bounds

`physics_bounds` is the physically defensible range for the field. A value
outside it is an equipment error code, not a reading. Industrial controllers
routinely emit `9999`, `65535` or `-32768` to mean "sensor unavailable", and a
`9999` landing in a Celsius field reads as a catastrophic overheat. Bounds are
deliberately generous: they catch the impossible, not the merely unusual.

Where a range is signed, it says so. Spindle speed runs negative because M04
reverse rotation is a real operation, not an error.

### Measurement type

`measurement_type` is one of `instantaneous`, `cumulative` or `setpoint`. It
distinguishes a snapshot reading from a lifetime counter from a commanded
target — without it, `operating_hours: 14203` (lifetime) and
`operating_hours: 8.5` (since last service) are indistinguishable.

## What is in here

```
schema/
  fields.json              all 1,043 canonical fields, full metadata
  fields.csv               same data, one row per field
  oem-mappings/            {raw_tag: canonical_field} per OEM family
  verticals/               field lists per machine class
packs/
  README.md                all 55 packs: standard, vertical, mapping count
  <pack>.json              one pack: {raw_tag: canonical_field} plus wire units
docs/
  FIELD_REFERENCE.md       every field, documented
  INTEGRATION_GUIDE.md     how to use this in your project
  CONTRIBUTING.md          how to submit mappings and fields
  WHY_CANONICAL.md         why two decades of standards did not close this
```

## Usage

Use these field names in your agents, dashboards, automations, and integrations.
When every system uses the same names, interoperability stops being a project.

```python
import json, urllib.request

URL = ("https://raw.githubusercontent.com/FoundryNet/canonical-schema"
       "/main/schema/fields.json")
schema = json.load(urllib.request.urlopen(URL))
by_name = {f["field"]: f for f in schema["fields"]}

# Reverse index: any known vendor tag to its canonical field
lookup = {tag: f["field"] for f in schema["fields"] for tag in f["mapped_from"]}
print(lookup.get("S1_ActualVelocity"))   # spindle_speed_rpm
```

Packs are plain JSON too. A pack's `units` gives the unit a value arrives in, so
it can be converted into the field's declared `unit`:

```python
PACK = ("https://raw.githubusercontent.com/FoundryNet/canonical-schema"
        "/main/packs/sunspec_inverter.json")
pack = json.load(urllib.request.urlopen(PACK))
mappings = {k.lower(): v for k, v in pack["mappings"].items()}   # match tags case-insensitively
units = {k.lower(): v for k, v in pack["units"].items()}
tag = "W".lower()
field = mappings.get(tag)                    # inverter_output_kw
print(field, units.get(tag), "->", by_name[field]["unit"])   # W -> kW
```

See [docs/INTEGRATION_GUIDE.md](docs/INTEGRATION_GUIDE.md) for adapter patterns,
validation, and unit handling.

## OEM coverage

1,865 of the 16,908 mappings are attributed to a named OEM family. The rest
are generic, cross-vendor, and multilingual tag variants that belong to no single
manufacturer.

| OEM family | Vendor tags | Canonical fields touched |
|---|---:|---:|
| `abb` | 17 | 4 |
| `brother` | 27 | 23 |
| `caterpillar` | 21 | 19 |
| `dmg_mori` | 43 | 20 |
| `doosan` | 25 | 23 |
| `fanuc` | 759 | 66 |
| `haas` | 240 | 34 |
| `heidenhain` | 44 | 33 |
| `hurco` | 17 | 15 |
| `komatsu` | 8 | 8 |
| `kuka` | 44 | 6 |
| `mazak` | 46 | 19 |
| `mitsubishi` | 30 | 29 |
| `octoprint` | 17 | 17 |
| `okuma` | 34 | 18 |
| `siemens` | 440 | 56 |
| `tornos` | 29 | 25 |
| `universal_robots` | 24 | 3 |

## Coverage and limits

This comes out of a production mapping corpus. That corpus was built to answer
one question, "what canonical field does this tag mean?", so its descriptive
metadata is uneven. The files record which values were measured and which were
inferred, rather than presenting a uniform guess:

- **Provenance.** 366 fields are `corpus`, 677 are `vocabulary`. Filter on the
  `provenance` column before you use mapping counts for anything: every one of
  the 16,908 corpus mappings sits on a `corpus` field, and every `vocabulary`
  field has a `mapping_count` of 0. 557 vocabulary fields are the target of at
  least one pack (`emitted_by: pack`); 120 are declared with no pack yet
  (`emitted_by: registry`).
- **Types.** 315 of 1,043 fields have a type, 175 of them on `corpus` fields.
  Most of the `vocabulary` tier is untyped: it came from packs that declare a
  unit, not a type.
- **Units.** 712 of 1,043 fields carry a unit. On corpus fields, `declared`
  means the field registry or a vertical pack states it, and `derived` means the
  field-name suffix implies it. A missing unit means unknown, not dimensionless.
- **Descriptions.** 625 fields have one. Most are generated from the field name
  and unit; they are editorial rather than extracted, and they are the easiest
  thing to improve.
- **Process manufacturing.** `schema/verticals/process.json` lists
  74 process fields for pharma, food and beverage, and chemical
  equipment. None of them have corpus vendor tags yet; they are counted in the
  1,043 and marked `provenance: vocabulary`.

Every corpus field carries `type_source` and `unit_source` so you can filter down
to only what was measured. Closing these gaps is what
[CONTRIBUTING.md](docs/CONTRIBUTING.md) is for.

## What changed in v3.0.0

- **350 new fields** (694 to 1,043), all `provenance: vocabulary`: energy and
  electrical safety, geothermal, fleet and J1939, robotics joints and TCP, AMR,
  logistics, data center and water.
- **One field renamed.** `cip_conductivity_ms` is now `cip_conductivity_ms_cm`.
  The old name ended in `_ms` and read as milliseconds. It is listed under
  `removed_fields` in `fields.json`.
- **37 unit changes on existing fields**, taken from the field registry. Most fill a
  unit that was missing (29, for example `robot.joint.position` is now `deg`) or
  normalize `degC` to `C` (4). Four correct a wrong unit:
  `sensor_readings.cycle_time` (`h` to `s`), `sensor_readings.tcp_speed`
  (`mm/min` to `mm/s`), `location_altitude` (`mm` to `m`) and
  `joint_velocity_0_rad_s` (`s` to `rad/s`). Re-check any conversion you built
  on the old values.
- **Physics bounds on 620 fields**, up from 225.
- **State fields no longer map integers.** `value_mappings` on fields such as
  `execution_state` and `robot.mode` dropped the `0`/`1`/`2`/`3` keys. No
  vendor documents that encoding, and the same integer means different states on
  different controllers. Word tokens (`ACTIVE`, `STOPPED`, ...) still map.
- **New per-field keys:** `valid_range`, `isa95_category`, `source_packs`,
  `unit_note` and `value_mappings_note`.
- **`emitted_by`** on vocabulary fields is now `pack` or `registry`.
- **Packs.** [`packs/`](packs/README.md) holds 55 packs and 2,541 tag mappings.
- **Vertical lists.** `schema/verticals/` gains `energy`, `fleet`, `geothermal`,
  `logistics`, `data_center` and `water`, and the existing lists now include
  vocabulary fields as well as corpus fields.

## The kernel

The schema is the dictionary. Translating arbitrary vendor telemetry into it,
including tags that have never been seen before, is a separate problem. That is
what the Forge kernel does, and it is a commercial product that is not part of
this repository.

The schema is free. The translation is the product.

## License

MIT. See [LICENSE](LICENSE). Use it in commercial products, fork it, vendor it,
embed it. Attribution is appreciated and not required.

Built by [Foundry Labs](https://foundrynet.io).
