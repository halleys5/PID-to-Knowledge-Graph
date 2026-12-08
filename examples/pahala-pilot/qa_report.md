# QA report: Pahala WWTP

Generated 2026-12-08T22:51:50+00:00 by pid-to-kg 0.1.0.

**0 errors, 26 warnings, 12 info.**

Errors must be fixed in the page extraction files before the graph is trusted. Warnings are things to re-check on the drawing (the *Re-check* column names the tiles). Info items are for the record.

| Severity | Code | Count |
|---|---|---|
| warning | `duplicate_tag` | 6 |
| warning | `equipment_not_connected` | 1 |
| warning | `loop_no_final_element` | 5 |
| warning | `name_conflict` | 6 |
| warning | `possible_missed_tags` | 2 |
| warning | `unmatched_off_page` | 6 |
| info | `inferred_flow_direction` | 1 |
| info | `loop_no_sensor` | 5 |
| info | `loop_no_signals` | 3 |
| info | `low_confidence` | 3 |

## Details

| Severity | Page | Code | Item | Message | Re-check |
|---|---|---|---|---|---|
| warning |  | `loop_no_final_element` | LOOP:L-001 | control loop L-001 has a controller but no final element |  |
| warning |  | `loop_no_final_element` | LOOP:L-001#2 | control loop L-001#2 has a controller but no final element |  |
| warning |  | `loop_no_final_element` | LOOP:L-001#3 | control loop L-001#3 has a controller but no final element |  |
| warning |  | `loop_no_final_element` | LOOP:Y-040111 | control loop Y-040111 has a controller but no final element |  |
| warning |  | `loop_no_final_element` | LOOP:Y-040121 | control loop Y-040121 has a controller but no final element |  |
| warning | 9 | `duplicate_tag` | LAH-100.125#2 | tag 'LAH-100.125' is used by more than one item on this sheet; the copy 'LAH-100.125-panel' was kept separate as 'LAH-100.125#2' | r1c2 |
| warning | 9 | `duplicate_tag` | LDAH-100.124#2 | tag 'LDAH-100.124' is used by more than one item on this sheet; the copy 'LDAH-100.124-panel' was kept separate as 'LDAH-100.124#2' | r1c2 |
| warning | 9 | `equipment_not_connected` | P09.PKG1 | equipment VENDOR PACKAGE (FINE SCREEN) has no process connections | r2c2, r3c2 |
| warning | 9 | `name_conflict` | LCH-001 | 'LCH-001' is described as 'FLOW METER VAULT' on SHEET:P-101 and as 'HI LEVEL SP' on SHEET:P-401 | r1c1 |
| warning | 9 | `name_conflict` | LAH-001 | 'LAH-001' is described as 'HIGH INFLUENT FLOW' on SHEET:P-101 and as 'TANK LEVEL HI' on SHEET:P-401 | r1c1 |
| warning | 9 | `name_conflict` | LCL-001 | 'LCL-001' is described as 'INFLUENT FLOW TOTAL YSTDAY' on SHEET:P-101 and as 'LO LEVEL SP' on SHEET:P-401 | r1c1 |
| warning | 9 | `name_conflict` | LAL-001 | 'LAL-001' is described as 'INFLUENT TOTAL TODAY' on SHEET:P-101 and as 'TANK LEVEL LOW' on SHEET:P-401 | r1c1 |
| warning | 9 | `name_conflict` | YA-001 | 'YA-001' is described as 'INFLUENT FLOW TOTAL' on SHEET:P-101 and as 'XMTR FAULT' on SHEET:P-401 | r1c1 |
| warning | 9 | `name_conflict` | LI-001 | 'LI-001' is described as 'INFLUENT FLOW RATE' on SHEET:P-101 and as 'TANK LEVEL' on SHEET:P-401 | r1c1 |
| warning | 9 | `possible_missed_tags` |  | 1 tags found by text_layer are not in the graph: FIT-120V |  |
| warning | 10 | `possible_missed_tags` |  | 2 tags found by text_layer are not in the graph: P-200, SUITE-201 |  |
| warning | 10 | `unmatched_off_page` | P10.OPC_b | off-page connector 'b RECYCLE TO PA-01 REF SHT P202' (to P-202) has no matching connector or item | r2c4 |
| warning | 10 | `unmatched_off_page` | P10.OPC_A1 | off-page connector 'A EQUIPMENT GAL PS INFLUENT REF SHT P208' (from P-208) has no matching connector or item | r2c1, r3c1 |
| warning | 10 | `unmatched_off_page` | P10.OPC_A2 | off-page connector 'A SCREENED INFLT FROM HEADWORKS REF SHT P101' (from P-101) has no matching connector or item | r2c1, r3c1 |
| warning | 10 | `unmatched_off_page` | P10.OPC_A3 | off-page connector 'A pH ADJUSTMENT REF SHT P207' (from P-207) has no matching connector or item | r2c1, r3c1 |
| warning | 21 | `duplicate_tag` | LCH-001#2 | tag 'LCH-001' is used by more than one item on this sheet; the copy 'LCH-001-b' was kept separate as 'LCH-001#2' | r1c2 |
| warning | 21 | `duplicate_tag` | LCL-001#2 | tag 'LCL-001' is used by more than one item on this sheet; the copy 'LCL-001-b' was kept separate as 'LCL-001#2' | r1c2 |
| warning | 21 | `duplicate_tag` | LCL-001#3 | tag 'LCL-001' is used by more than one item on this sheet; the copy 'LCL-001-c' was kept separate as 'LCL-001#3' | r1c2 |
| warning | 21 | `duplicate_tag` | LAH-402#2 | tag 'LAH-402' is used by more than one item on this sheet; the copy 'LAH-402-panel' was kept separate as 'LAH-402#2' | r1c2 |
| warning | 21 | `unmatched_off_page` | P21.OPC2 | off-page connector 'TO EFFLUENT DISPOSAL REF SHT P-501' (to P-501) has no matching connector or item | r3c4 |
| warning | 21 | `unmatched_off_page` | P21.OPC1 | off-page connector 'FROM PERMEATE COLLECTION REF SHT P-204' (from P-204) has no matching connector or item | r3c1 |
| info |  | `inferred_flow_direction` |  | 12 flow edges have inferred (not drawn) direction |  |
| info |  | `loop_no_sensor` | LOOP:F-040121 | control loop F-040121 has a controller but no sensor |  |
| info |  | `loop_no_sensor` | LOOP:L-001#2 | control loop L-001#2 has a controller but no sensor |  |
| info |  | `loop_no_sensor` | LOOP:L-001#3 | control loop L-001#3 has a controller but no sensor |  |
| info |  | `loop_no_sensor` | LOOP:Y-040111 | control loop Y-040111 has a controller but no sensor |  |
| info |  | `loop_no_sensor` | LOOP:Y-040121 | control loop Y-040121 has a controller but no sensor |  |
| info | 10 | `low_confidence` | P10.V1 | other was read with confidence 0.50 | r2c2, r2c3 |
| info | 10 | `low_confidence` | P10.V2 | plug valve was read with confidence 0.50 | r2c3 |
| info | 10 | `low_confidence` | P10.V3 | other was read with confidence 0.50 | r2c4 |
| info | 21 | `loop_no_signals` | LCH-001#2 | controller LCH-001#2 has no signal lines; loop L-001#2 built from tag numbers only | r1c2 |
| info | 21 | `loop_no_signals` | LCL-001#2 | controller LCL-001#2 has no signal lines; loop L-001#2 built from tag numbers only | r1c2 |
| info | 21 | `loop_no_signals` | LCL-001#3 | controller LCL-001#3 has no signal lines; loop L-001#3 built from tag numbers only | r1c2 |
