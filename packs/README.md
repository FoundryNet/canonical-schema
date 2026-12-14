# Packs

55 packs, 2,541 tag mappings, 20 verticals.

A pack maps the tag names one standard, vendor or tag convention uses onto canonical
fields in [`schema/fields.json`](../schema/fields.json). Every mapping target is a
field in that file.

## Format

Each file is one pack:

| Key | Meaning |
|---|---|
| `id` | File name, derived from `standard` |
| `standard` | The standard, vendor map or convention the tag names come from |
| `vertical` | The equipment class the pack is written for |
| `oems` | OEM identifiers the pack answers for. `*` means any device: the tag names are distinctive enough to match without an OEM |
| `mappings` | `{raw_tag: canonical_field}` |
| `units` | `{raw_tag: unit}`: the unit the value arrives in on the wire, before conversion to the field's unit |
| `mapping_count` | Number of entries in `mappings` |
| `source`, `provenance` | Where the tag names come from (present on some packs) |
| `sunspec_sf_map` | SunSpec point to scale-factor point (SunSpec packs only) |
| `units_integer_only` | Tags whose `units` entry holds only for integer (raw count) values; a non-integral value has already been scaled upstream |
| `display_name`, `protocol`, `domain` | Descriptive metadata (present on some packs) |

Tag matching in a normalizer is expected to be case-insensitive. Where two packs
both name a tag, the pack scoped to the reading's OEM takes precedence over a `*` pack.

## All packs

| Pack | Standard | Vertical | Mappings |
|---|---|---|---:|
| [`prusa_mk3s_mk4`](prusa_mk3s_mk4.json) | Prusa MK3S/MK4 (Marlin, PrusaLink, OctoPrint) | `additive` | 44 |
| [`mobile_industrial_robots`](mobile_industrial_robots.json) | Mobile Industrial Robots (MiR REST API v2) | `amr` | 20 |
| [`warehouse_amr`](warehouse_amr.json) | Warehouse AMR (Locus, Fetch/Zebra, 6 River, OTTO, Vecna) | `amr` | 125 |
| [`chemical_process`](chemical_process.json) | chemical_process | `chemical` | 28 |
| [`fanuc_cnc_macro`](fanuc_cnc_macro.json) | fanuc_cnc_macro | `cnc` | 7 |
| [`fanuc_focas`](fanuc_focas.json) | fanuc_focas | `cnc` | 3 |
| [`haas_ngc`](haas_ngc.json) | haas_ngc | `cnc` | 8 |
| [`coldchain_vendor`](coldchain_vendor.json) | coldchain_vendor | `cold_chain` | 8 |
| [`danfoss_akcc`](danfoss_akcc.json) | danfoss_akcc | `cold_chain` | 35 |
| [`vibration_common`](vibration_common.json) | vibration_common | `condition_monitoring` | 12 |
| [`common_server`](common_server.json) | common_server | `data_center` | 18 |
| [`dc_vendor`](dc_vendor.json) | dc_vendor | `data_center` | 12 |
| [`gpu_compute`](gpu_compute.json) | gpu_compute | `data_center` | 18 |
| [`integrator_data_center`](integrator_data_center.json) | integrator_data_center | `data_center` | 7 |
| [`energy_safety_vocabulary`](energy_safety_vocabulary.json) | energy_safety_vocabulary | `energy` | 81 |
| [`fronius_sunspec`](fronius_sunspec.json) | fronius_sunspec | `energy` | 58 |
| [`integrator_site_energy`](integrator_site_energy.json) | integrator_site_energy | `energy` | 8 |
| [`power_generation`](power_generation.json) | power_generation | `energy` | 6 |
| [`schneider_ion`](schneider_ion.json) | schneider_ion | `energy` | 54 |
| [`solaredge_inverter`](solaredge_inverter.json) | solaredge_inverter | `energy` | 31 |
| [`solaredge_meter`](solaredge_meter.json) | solaredge_meter | `energy` | 29 |
| [`sungrow_modbus`](sungrow_modbus.json) | sungrow_modbus | `energy` | 30 |
| [`sunspec_inverter`](sunspec_inverter.json) | sunspec_inverter | `energy` | 62 |
| [`sunspec_inverter_1ph`](sunspec_inverter_1ph.json) | sunspec_inverter_1ph | `energy` | 56 |
| [`sunspec_meter`](sunspec_meter.json) | sunspec_meter | `energy` | 33 |
| [`sunspec_meter_1ph`](sunspec_meter_1ph.json) | sunspec_meter_1ph | `energy` | 26 |
| [`sunspec_storage`](sunspec_storage.json) | sunspec_storage | `energy` | 21 |
| [`tesla_modbus`](tesla_modbus.json) | tesla_modbus | `energy` | 51 |
| [`victron_gx`](victron_gx.json) | victron_gx | `energy` | 32 |
| [`weather_mqtt`](weather_mqtt.json) | weather_mqtt | `energy` | 25 |
| [`sae_j1939_heavy_vehicle_aemp_off_highway`](sae_j1939_heavy_vehicle_aemp_off_highway.json) | SAE J1939 heavy vehicle / AEMP off-highway (CAN bus) | `fleet` | 661 |
| [`food_beverage_process`](food_beverage_process.json) | food_beverage_process | `food_beverage` | 23 |
| [`generic_geothermal_scada`](generic_geothermal_scada.json) | generic_geothermal_scada | `geothermal` | 169 |
| [`haystack_airside`](haystack_airside.json) | haystack_airside | `hvac` | 30 |
| [`haystack_chiller`](haystack_chiller.json) | haystack_chiller | `hvac` | 22 |
| [`conveyor_drive_common`](conveyor_drive_common.json) | conveyor_drive_common | `logistics` | 18 |
| [`conveyor_sortation`](conveyor_sortation.json) | Conveyor / sortation (Modula, AutoStore, generic MHE) | `logistics` | 33 |
| [`material_handling`](material_handling.json) | material_handling | `logistics` | 1 |
| [`j1939_cat_mining`](j1939_cat_mining.json) | j1939_cat_mining | `mining` | 39 |
| [`j1939_hitachi_mining`](j1939_hitachi_mining.json) | j1939_hitachi_mining | `mining` | 13 |
| [`j1939_komatsu_mining`](j1939_komatsu_mining.json) | j1939_komatsu_mining | `mining` | 13 |
| [`j1939_liebherr_mining`](j1939_liebherr_mining.json) | j1939_liebherr_mining | `mining` | 16 |
| [`pharma_process`](pharma_process.json) | pharma_process | `pharma` | 26 |
| [`pump_iso10816`](pump_iso10816.json) | pump_iso10816 | `pump` | 46 |
| [`abb_industrial_robot`](abb_industrial_robot.json) | ABB industrial robot (RAPID / IRC5, OmniCore) | `robotics` | 49 |
| [`abb_robot`](abb_robot.json) | abb_robot | `robotics` | 1 |
| [`fanuc_robot_sysvar`](fanuc_robot_sysvar.json) | fanuc_robot_sysvar | `robotics` | 1 |
| [`kuka_industrial_robot`](kuka_industrial_robot.json) | KUKA industrial robot (KRL / KUKA.RobotSensorInterface) | `robotics` | 91 |
| [`kuka_robot`](kuka_robot.json) | kuka_robot | `robotics` | 1 |
| [`universal_robots_cobot`](universal_robots_cobot.json) | Universal Robots cobot (RTDE / primary interface) | `robotics` | 65 |
| [`solar_vendor`](solar_vendor.json) | solar_vendor | `solar` | 23 |
| [`sunspec`](sunspec.json) | sunspec | `solar` | 29 |
| [`schneider_modbus`](schneider_modbus.json) | schneider_modbus | `ups` | 24 |
| [`ups_vendor`](ups_vendor.json) | ups_vendor | `ups` | 11 |
| [`generic_water_scada`](generic_water_scada.json) | generic_water_scada | `water` | 188 |

Total: 2,541 mappings.
