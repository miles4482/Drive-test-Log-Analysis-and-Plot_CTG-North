# CTG North Drive-Test Report v1.00

Robi drive test, 5–7 December 2026. Idle scanner and Active Mode M-PCell.

## Inputs

- `CTG North_Idle.rar`
- `Data_active_session ID_CTG North.rar`
- `Call dropped & failed_CTG North.xlsx`
- `Call Setup Time_CST dial to alert_CTG North.xlsx`
- `System DUMP.xlsb`
- `volte dropped calls_layer3.rar`
- `volte failed calls_layer3.rar`

## Rules used in this report

- Draw Robi only.
- Poor is RSRP below −120 dBm, RSRQ at or below −20 dB, and SINR at or below 0 dB.
- A bad spot is a consecutive poor stretch of 100 to 500 m.
- Idle RSRP: 14 poor stretches and 3 discrete areas.
- Active RSRP: 14 poor stretches.
- Drop and failed calls: Operator Robi, Call Mode A and Call Mode B each SRVCC or VoLTE, status Dropped or Failed. That filter keeps 10 dropped calls and 2 failed calls.
- Data Layer 3 is not in this repository.

## Build

```text
python prepare_ctg_inputs.py
python merge_and_analyze.py --merge-only
python generate_excel_report.py
python publish_report_v198.py
python publish_report_v229.py
python build_feeder_findings.py
python build_web_map.py
python build_summary_ppt.py
python validate_xlsx_package.py "output/CTG North_DriveTest_Report_v1.00.xlsx"
```

## Outputs

- `output/CTG North_DriveTest_Report_v1.00.xlsx`
- `output/CTG North_DriveTest_Summary_v1.00.pptx`
- `output/CTG North_DriveTest_Web_v1.00.zip`
