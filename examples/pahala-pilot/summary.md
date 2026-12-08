# Pahala WWTP: process knowledge graph summary

Built from `pahala-wwtp-design-build-drawings-2021-07-23.pdf` (3 sheets) by pid-to-kg 0.1.0 on 2026-12-08. The graph has 184 nodes and 270 edges; this summary covers equipment-level flow, instruments and control loops. Query `graph.duckdb` or `graph.json` for pipe-segment and valve detail.

| Equipment | Instruments | Valves & fittings | Pipe segments | Control loops | Off-page links |
|---|---|---|---|---|---|
| 14 | 79 | 14 | 38 | 24 | 6 |

## Sheets

| Page | Drawing | Title | Type |
|---|---|---|---|
| 9 | P-101 | HEADWORKS FACILITY P&ID | pid |
| 10 | P-201 | ANOXIC BASIN | pid |
| 21 | P-401 | IRRIGATION EQUALIZATION TANK P&ID | pid |

## Process flow (equipment to equipment)

Each line reads *upstream → downstream*, with the pipe lines and in-line items between them. Pipes, valves and instruments are collapsed; use `kg_query.py path` for the full route.

- **3W UTILITY WATER** → **FINE SCREEN (inclined screw screen with motor)**: lines 3W; through solenoid valve
- **3W UTILITY WATER** → **OTHER USES**: lines 3W
- **FINE SCREEN (inclined screw screen with motor)** → **BAG OR CONTAINER**
- **RS FROM PAHALA** → **MANUAL BAR RACK CHANNEL**: through FLOW METER (flume / throat section), OVERFLOW WEIR
- **RS FROM PAHALA** → **FINE SCREEN CHANNEL**: through FLOW METER (flume / throat section)
- **MANUAL BAR RACK CHANNEL** → **GRIT REMOVAL TANK**
- **FINE SCREEN CHANNEL** → **GRIT REMOVAL TANK**
- **FINE SCREEN CHANNEL** → **MANUAL BAR RACK CHANNEL**: through OVERFLOW WEIR
- **GRIT REMOVAL TANK** → **TO MBR**
- **HYPOCHLORITE SOLUTION** → **CONTACT BASIN**
- **CONTACT BASIN** → **TANK**
- **TNK-040100** (AX-01 ANOXIC BASIN) → **SUBMERSIBLE PUMP (no tag printed)**
- **TNK-040100** (AX-01 ANOXIC BASIN) → **SUBMERSIBLE PUMP (no tag printed)**

## Equipment

| Tag | Kind | Description | Fed by | Feeds | Status | Sheets |
|---|---|---|---|---|---|---|
| BAG OR CONTAINER | bin | BAG OR CONTAINER | FINE SCREEN (inclined screw screen with motor) |  |  | P-101 |
| CONTACT BASIN | other | CONTACT BASIN | HYPOCHLORITE SOLUTION | TANK |  | P-401 |
| FINE SCREEN (inclined screw screen with motor) | screen | FINE SCREEN (inclined screw screen with motor) | 3W UTILITY WATER | BAG OR CONTAINER |  | P-101 |
| FINE SCREEN CHANNEL | box | FINE SCREEN CHANNEL | RS FROM PAHALA | GRIT REMOVAL TANK, MANUAL BAR RACK CHANNEL |  | P-101 |
| GRIT REMOVAL TANK | separator | GRIT REMOVAL TANK | FINE SCREEN CHANNEL, MANUAL BAR RACK CHANNEL | TO MBR |  | P-101 |
| MANUAL BAR RACK CHANNEL | screen | MANUAL BAR RACK CHANNEL | FINE SCREEN CHANNEL, RS FROM PAHALA | GRIT REMOVAL TANK |  | P-101 |
| MXR-040111 | mixer |  |  |  |  | P-201 |
| SUBMERSIBLE PUMP (no tag printed) | pump | SUBMERSIBLE PUMP (no tag printed) | TNK-040100 |  |  | P-201 |
| SUBMERSIBLE PUMP (no tag printed) | pump | SUBMERSIBLE PUMP (no tag printed) | TNK-040100 |  |  | P-201 |
| TANK | tank | TANK | CONTACT BASIN |  |  | P-401 |
| TNK-040100 | tank | AX-01 ANOXIC BASIN |  | SUBMERSIBLE PUMP (no tag printed) |  | P-201 |
| VCP 100, (vendor control panel) | other | VCP 100, (vendor control panel) |  |  |  | P-101 |
| VENDOR PACKAGE (FINE SCREEN) | package_unit | VENDOR PACKAGE (FINE SCREEN) |  |  |  | P-101 |
| VFD-040121 | other | VFD |  |  |  | P-201 |

## Instruments

Location is where the instrument senses the process. Pipe locations read `line (upstream item -> downstream item)`.

| Tag | Variable | Function | Mounted | Senses | Loop |
|---|---|---|---|---|---|
| FAL-040141 | flow | alarm | scada |  | F-040141 |
| FE-040141 | flow | element | field | in-line on line (reducer -> reducer) | F-040141 |
| FE-403 | flow | element | field | in-line on line (TANK -> TO EFFLUENT DISPOSAL REF SHT P-501) | F-403 |
| FI-100.002 | flow | indicator | dcs |  | F-100.002, L-001 |
| FIC-040121 | flow | controller | scada |  | F-040121 |
| FIR-040141 | flow | indicator | scada |  | F-040141 |
| FIR-403 | flow | indicator | scada |  | F-403 |
| FIT-040141 | flow | transmitter | field | in-line on line (reducer -> reducer) | F-040141 |
| FIT-100.002 | flow | transmitter | field | FLOW METER (flume / throat section) | F-100.002 |
| FIT-403 | flow | transmitter | field | in-line on line (TANK -> TO EFFLUENT DISPOSAL REF SHT P-501) | F-403 |
| HS-040111 | hand | hand_switch | local_panel |  | H-040111 |
| HS-040121 | hand | hand_switch | local_panel |  | H-040121 |
| JS-040111 | power | switch | local_panel |  |  |
| LAH (untagged) | level | alarm | dcs |  |  |
| LAH-001 | level | alarm | scada |  | L-001 |
| LAH-040101 | level | alarm | scada |  | L-040101 |
| LAH-040103 | level | alarm | scada |  | L-040103 |
| LAH-100.125 | level | alarm | scada |  |  |
| LAH-100.125#2 | level | alarm | dcs |  |  |
| LAH-402 | level | alarm | scada |  | L-402 |
| LAH-402#2 | level | alarm | dcs |  |  |
| LAL-001 | level | alarm | scada |  | L-001 |
| LAL-040101 | level | alarm | scada |  | L-040101 |
| LAL-040102 | level | alarm | scada |  | L-040102 |
| LCH-001 | level | controller | scada |  | L-001 |
| LCH-001#2 | level | controller | scada |  | L-001#2 |
| LCL-001 | level | controller | scada |  | L-001 |
| LCL-001#2 | level | controller | scada |  | L-001#2 |
| LCL-001#3 | level | controller | scada |  | L-001#3 |
| LDAH (untagged) | differential level | alarm | dcs |  |  |
| LDAH-100.115 | differential level | alarm | scada |  | L-100.115 |
| LDAH-100.124 | differential level | alarm | scada |  | L-100.124 |
| LDAH-100.124#2 | differential level | alarm | dcs |  |  |
| LDI-100.124 | differential level | indicator | scada |  | L-100.124 |
| LE-040101 | level | element | field | TNK-040100 | L-040101 |
| LE-401 | level | element | field | TANK | L-401 |
| LI-001 | level | indicator | scada |  | L-001 |
| LI-100.124A | level | indicator | scada |  | L-100.124 |
| LI-100.124B | level | indicator | scada |  | L-100.124 |
| LI-401 | level | indicator | dcs |  | L-401 |
| LI-402 | level | indicator | field | TANK | L-402 |
| LIR-040101 | level | indicator | scada |  | L-040101 |
| LIT-100.114A | level | transmitter | field | FINE SCREEN CHANNEL | L-100.114 |
| LIT-100.114B | level | transmitter | field | FINE SCREEN CHANNEL | L-100.114 |
| LSH (untagged) | level | switch | field | MANUAL BAR RACK CHANNEL |  |
| LSH-040103 | level | switch | field | TNK-040100 | L-040103 |
| LSH-100.115 | level | switch | field | FINE SCREEN CHANNEL | L-100.115 |
| LSH-402 | level | switch | field | TANK | L-402 |
| LSL-040102 | level | switch | field | TNK-040100 | L-040102 |
| LT-040101 | level | transmitter | field | TNK-040100 | L-040101 |
| MAH-040111 | moisture | alarm | scada |  | M-040111 |
| MAH-040121 | moisture | alarm | scada |  | M-040121 |
| ME-040111 | moisture | element | field | MXR-040111 | M-040111 |
| ME-040121 | moisture | element | field | SUBMERSIBLE PUMP (no tag printed) | M-040121 |
| ME-040122 | moisture | element | field | SUBMERSIBLE PUMP (no tag printed) |  |
| MS-040111 | moisture | switch | plc |  | M-040111 |
| MS-040121 | moisture | switch | plc |  | M-040121 |
| MY-040111 | moisture | relay | plc |  | M-040111 |
| MY-040121 | moisture | relay | plc |  | M-040121 |
| SS-040121 | speed/frequency | switch | local_panel |  | S-040121 |
| TAH-040111 | temperature | alarm | scada |  | T-040111 |
| TAH-040121 | temperature | alarm | scada |  | T-040121 |
| TSH-040111 | temperature | switch | field | MXR-040111 | T-040111 |
| TSH-040121 | temperature | switch | field | SUBMERSIBLE PUMP (no tag printed) | T-040121 |
| TSH-040122 | temperature | switch | field | SUBMERSIBLE PUMP (no tag printed) |  |
| TY-040111 | temperature | relay | local_panel |  | T-040111 |
| TY-040121 | temperature | relay | local_panel |  | T-040121 |
| YA-001 | event/state | alarm | scada |  |  |
| YA-007 | event/state | alarm | scada |  |  |
| YC-040111 | event/state | controller | scada |  | Y-040111 |
| YC-040121 | event/state | controller | scada |  | Y-040121 |
| YI (untagged) | event/state | indicator | scada |  |  |
| YI (untagged) | event/state | indicator | scada |  |  |
| YI-040111A | event/state | indicator | scada |  | Y-040111 |
| YI-040111B | event/state | indicator | scada |  | Y-040111 |
| YI-040121A | event/state | indicator | scada |  | Y-040121 |
| YI-040121B | event/state | indicator | scada |  | Y-040121 |
| ZA-040101 | position | alarm | scada |  |  |
| ZA-040121 | position | alarm | scada |  |  |

## Control loops

| Loop | Type | Sensor(s) | Controller(s) | Final element(s) | Description |
|---|---|---|---|---|---|
| F-040121 | control |  | FIC-040121 | VFD-040121 | Control loop F-040121 (flow). Controlled by FIC-040121 (scada). Acts on VFD-040121. |
| F-040141 | monitoring | FIT-040141, FE-040141 |  |  | Monitoring loop F-040141 (flow). Sensed by FIT-040141, FE-040141 (in-line on line (reducer -> reducer)). |
| F-100.002 | monitoring | FIT-100.002 |  |  | Monitoring loop F-100.002 (flow). Sensed by FIT-100.002 (FLOW METER (flume / throat section)). |
| F-403 | monitoring | FE-403, FIT-403 |  |  | Monitoring loop F-403 (flow). Sensed by FE-403, FIT-403 (in-line on line (TANK -> TO EFFLUENT DISPOSAL REF SHT P-501)). |
| H-040111 | manual |  |  | MXR-040111 | Manual loop H-040111 (hand). Acts on MXR-040111. |
| H-040121 | manual |  |  | VFD-040121 | Manual loop H-040121 (hand). Acts on VFD-040121. |
| L-001 | control | FI-100.002 | LCH-001, LCL-001 |  | Control loop L-001 (level). Sensed by FI-100.002. Controlled by LCH-001, LCL-001 (scada). |
| L-001#2 | control |  | LCH-001#2, LCL-001#2 |  | Control loop L-001#2 (level). Controlled by LCH-001#2, LCL-001#2 (scada). |
| L-001#3 | control |  | LCL-001#3 |  | Control loop L-001#3 (level). Controlled by LCL-001#3 (scada). |
| L-040101 | monitoring | LT-040101, LE-040101 |  |  | Monitoring loop L-040101 (level). Sensed by LT-040101, LE-040101 (TNK-040100). |
| L-040102 | monitoring | LSL-040102 |  |  | Monitoring loop L-040102 (level). Sensed by LSL-040102 (TNK-040100). |
| L-040103 | monitoring | LSH-040103 |  |  | Monitoring loop L-040103 (level). Sensed by LSH-040103 (TNK-040100). |
| L-100.114 | control | LIT-100.114A, LIT-100.114B |  | VCP 100, (vendor control panel) | Control loop L-100.114 (level). Sensed by LIT-100.114A, LIT-100.114B (FINE SCREEN CHANNEL). Acts on VCP 100, (vendor control panel). |
| L-100.115 | interlock | LSH-100.115 |  | VCP 100, (vendor control panel) | Interlock loop L-100.115 (level). Sensed by LSH-100.115 (FINE SCREEN CHANNEL). Acts on VCP 100, (vendor control panel). |
| L-100.124 | monitoring |  |  |  | Monitoring loop L-100.124 (level). |
| L-401 | monitoring | LE-401 |  |  | Monitoring loop L-401 (level). Sensed by LE-401 (TANK). |
| L-402 | monitoring | LI-402, LSH-402 |  |  | Monitoring loop L-402 (level). Sensed by LI-402, LSH-402 (TANK). |
| M-040111 | monitoring | MS-040111, ME-040111 |  |  | Monitoring loop M-040111 (moisture). Sensed by MS-040111, ME-040111 (MXR-040111). |
| M-040121 | monitoring | MS-040121, ME-040121 |  |  | Monitoring loop M-040121 (moisture). Sensed by MS-040121, ME-040121 (SUBMERSIBLE PUMP (no tag printed)). |
| S-040121 | interlock | SS-040121 |  | VFD-040121 | Interlock loop S-040121 (speed/frequency). Sensed by SS-040121. Acts on VFD-040121. |
| T-040111 | monitoring | TSH-040111 |  |  | Monitoring loop T-040111 (temperature). Sensed by TSH-040111 (MXR-040111). |
| T-040121 | monitoring | TSH-040121 |  |  | Monitoring loop T-040121 (temperature). Sensed by TSH-040121 (SUBMERSIBLE PUMP (no tag printed)). |
| Y-040111 | control |  | YC-040111 |  | Control loop Y-040111 (event/state). Controlled by YC-040111 (scada). |
| Y-040121 | control |  | YC-040121 |  | Control loop Y-040121 (event/state). Controlled by YC-040121 (scada). |

## Off-page connections

| Sheet | Connector | Direction | Other drawing | Linked to |
|---|---|---|---|---|
| P-201 | A EQUIPMENT GAL PS INFLUENT REF SHT P208 | in | P-208 | unmatched |
| P-201 | A SCREENED INFLT FROM HEADWORKS REF SHT P101 | in | P-101 | unmatched |
| P-201 | A pH ADJUSTMENT REF SHT P207 | in | P-207 | unmatched |
| P-201 | b RECYCLE TO PA-01 REF SHT P202 | out | P-202 | unmatched |
| P-401 | FROM PERMEATE COLLECTION REF SHT P-204 | in | P-204 | unmatched |
| P-401 | TO EFFLUENT DISPOSAL REF SHT P-501 | out | P-501 | unmatched |

## Data quality

0 errors, 26 warnings and 12 informational items; see `qa_report.md`. Every node carries `confidence` and the sheet region it was read from (`provenance`). This graph was machine-extracted from drawings and must be verified by a qualified engineer before use in design, operations or safety work.
