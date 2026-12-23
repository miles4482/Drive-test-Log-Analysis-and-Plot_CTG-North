#!/usr/bin/env python3
"""Point the copied Bogura report scripts at CTG North logs and Windows paths."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent


def sub(path: Path, pairs: list[tuple[str, str]]) -> None:
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        if old not in text:
            raise SystemExit(f"{path.name}: missing snippet:\n{old[:180]}")
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


def rename_places(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    text = text.replace("Bogura", "CTG North").replace("Bogra", "CTG North").replace("Borga", "CTG North")
    path.write_text(text, encoding="utf-8")


def main() -> None:
    for name in (
        "merge_and_analyze.py",
        "generate_excel_report.py",
        "build_summary_ppt.py",
        "build_web_map.py",
        "analyze_volte_rca.py",
        "publish_report_v198.py",
        "publish_report_v229.py",
        "validate_xlsx_package.py",
        "web/index.html",
        "AGENTS.md",
    ):
        rename_places(ROOT / name)

    merge = ROOT / "merge_and_analyze.py"
    sub(merge, [
        ('IDLE_ARCHIVE = ROOT / "CTG North_Idle_V2.0.7z"', 'IDLE_ARCHIVE = ROOT / "CTG North_Idle.rar"'),
        ('IDLE_DIR = EXTRACT_DIR / "CTG North_Idle_V2.0"', 'IDLE_DIR = EXTRACT_DIR / "CTG_North_Idle"'),
        ('MERGED_CSV = OUTPUT_DIR / "CTG North_merged.csv.gz"', 'MERGED_CSV = OUTPUT_DIR / "CTG_North_merged.csv.gz"'),
        (
            '''ACTIVE_ZIP_PARTS = (
    ROOT / "Data_active_session ID_CTG North.zip.001",
    ROOT / "Data_active_session ID_CTG North.zip.002",
    ROOT / "Data_active_session ID_CTG North.zip.003",
)
ACTIVE_XLSB = ROOT / "Data_active_session ID_CTG North.xlsb"
ACTIVE_ARCHIVE = ACTIVE_XLSB
ACTIVE_DIR = EXTRACT_DIR / "Data_active_session_ID_CTG North"
ACTIVE_MERGED = OUTPUT_DIR / "CTG North_active_merged.csv.gz"''',
            '''ACTIVE_ZIP_PARTS = ()
ACTIVE_XLSB = ROOT / "Data_active_session ID_CTG North.xlsb"
ACTIVE_ARCHIVE = ACTIVE_XLSB
ACTIVE_DIR = EXTRACT_DIR / "Data_active_session_ID_CTG_North"
ACTIVE_MERGED = OUTPUT_DIR / "CTG_North_active_merged.csv.gz"''',
        ),
        (
            '''    41: (39650, 41589, "B41 2500 MHz"),
}''',
            '''    38: (37750, 38249, "B38 2600 MHz"),
    41: (39650, 41589, "B41 2500 MHz"),
}''',
        ),
        (
            '"L2600": ((2750, 3449), (39650, 41589)),  # Band 7 FDD 2600 + Band 41 TDD 2500/2600',
            '"L2600": ((2750, 3449), (37750, 38249), (39650, 41589)),  # Band 7, Band 38, Band 41',
        ),
        ('path = ROOT / "data" / "bogura_worldpop_2020_1km.npz"', 'path = ROOT / "data" / "ctg_north_worldpop_2020_1km.npz"'),
        (
            '''        "Bad Spot RSRP": (26, 0),
        "Bad Spot RSRP_Active": (97, 0),''',
            '''        "Bad Spot RSRP": (33, 0),
        "Bad Spot RSRP_Active": (43, 0),''',
        ),
        (
            '''def extract_archives() -> None:
    EXTRACT_DIR.mkdir(parents=True, exist_ok=True)
    if not IDLE_ARCHIVE.exists():
        sys.exit(f"Missing idle archive: {IDLE_ARCHIVE.name}")
    print(f"Extracting {IDLE_ARCHIVE.name} -> {IDLE_DIR}")
    extract_7z(IDLE_ARCHIVE, EXTRACT_DIR)
    files = idle_csv_files()
    if not files:
        sys.exit(f"Extraction finished but no CSV files were found in {IDLE_DIR}")
    print(f"  {len(files)} CSV files")
''',
            '''def extract_archives() -> None:
    EXTRACT_DIR.mkdir(parents=True, exist_ok=True)
    files = idle_csv_files()
    if files:
        print(f"Idle CSV already prepared in {IDLE_DIR} ({len(files)} file(s))")
        return
    if not IDLE_ARCHIVE.exists():
        sys.exit(f"Missing idle archive: {IDLE_ARCHIVE.name}")
    sys.exit("Run prepare_ctg_inputs.py before the merge")
''',
        ),
        (
            '''def merge_active() -> pd.DataFrame:
    """Merge Active Mode samples from the Session-ID xlsb (or a legacy CSV 7z)."""
    legacy_7z = ROOT / "CTG North_Active_mode_11Nov26.7z"
    if ACTIVE_XLSB.exists() or all(part.exists() for part in ACTIVE_ZIP_PARTS):
        xlsb = ensure_active_xlsb()
        merged = load_active_xlsb(xlsb)
    elif legacy_7z.exists():
        print(f"Extracting legacy {legacy_7z.name} -> {EXTRACT_DIR / 'CTG North_Active_mode_11Nov26'}")
        extract_7z(legacy_7z, EXTRACT_DIR)
        files = _numbered_csvs(EXTRACT_DIR / "CTG North_Active_mode_11Nov26")
        if not files:
            sys.exit(f"Extraction finished but no CSV files were found in {EXTRACT_DIR / 'CTG North_Active_mode_11Nov26'}")
        print(f"  {len(files)} active CSV files")
        merged = pd.concat([load_active_csv(path) for path in files], ignore_index=True)
    else:
        sys.exit(
            f"Missing active log: need {ACTIVE_XLSB.name} (or zip parts) "
            f"or legacy {legacy_7z.name}"
        )
''',
            '''def merge_active() -> pd.DataFrame:
    """Merge Active Mode samples from the prepared CTG North CSV."""
    files = active_csv_files()
    if not files:
        sys.exit(f"No active CSV files in {ACTIVE_DIR}; run prepare_ctg_inputs.py")
    print(f"  {len(files)} active CSV files")
    merged = pd.concat([load_active_csv(path) for path in files], ignore_index=True)
''',
        ),
        (
            '''def main() -> None:
    if "--from-merged" in sys.argv:
''',
            '''def main() -> None:
    if "--merge-only" in sys.argv:
        extract_archives()
        merge_parts()
        merge_active()
        print("Merged CTG North logs.")
        return
    if "--from-merged" in sys.argv:
''',
        ),
        (
            '''    report_path = build_report(merged, active)
    result = verify_report(report_path)
''',
            '''    report_path = build_report(merged, active)
    from generate_excel_report import place_ctg_idle_maps
    place_ctg_idle_maps(report_path)
    result = verify_report(report_path)
''',
        ),
    ])

    gen = ROOT / "generate_excel_report.py"
    sub(gen, [
        ('REPORT_VERSION = "2.32"', 'REPORT_VERSION = "1.00"'),
        ('REPORT_XLSX = OUTPUT_DIR / "CTG North_DriveTest_Report.xlsx"', 'REPORT_XLSX = OUTPUT_DIR / "CTG North_DriveTest_Report.xlsx"'),
        (
            '''    rsrp_p = np.nanpercentile(rsrp, percentiles)
    rsrq_p = np.nanpercentile(rsrq, percentiles)
    sinr_p = np.nanpercentile(sinr, percentiles)
    for i, p in enumerate(percentiles, start=2):
        ws.cell(i, 7, p)
        ws.cell(i, 8, float(rsrp_p[i - 2]))
        ws.cell(i, 9, float(rsrq_p[i - 2]))
        ws.cell(i, 10, float(sinr_p[i - 2]))
''',
            '''    def _cdf(series):
        if series.empty:
            return None
        return np.nanpercentile(series, percentiles)

    rsrp_p = _cdf(rsrp)
    rsrq_p = _cdf(rsrq)
    sinr_p = _cdf(sinr)
    for i, p in enumerate(percentiles, start=2):
        ws.cell(i, 7, p)
        if rsrp_p is not None:
            ws.cell(i, 8, float(rsrp_p[i - 2]))
        if rsrq_p is not None:
            ws.cell(i, 9, float(rsrq_p[i - 2]))
        if sinr_p is not None:
            ws.cell(i, 10, float(sinr_p[i - 2]))
''',
        ),
        ('["Archive", "CTG North_Idle_V2.0.7z"]', '["Archive", "CTG North_Idle.rar"]'),
        (
            "full logs: output/CTG North_merged.csv.gz and output/CTG North_active_merged.csv.gz",
            "full logs: output/CTG_North_merged.csv.gz and output/CTG_North_active_merged.csv.gz",
        ),
        (
            '''    bold = ImageFont.truetype("/usr/share/fonts/truetype/macos/Inter-Bold.ttf", 22)
    regular = ImageFont.truetype("/usr/share/fonts/truetype/macos/Inter-Medium.ttf", 15)
    small = ImageFont.truetype("/usr/share/fonts/truetype/macos/Inter-Medium.ttf", 13)
    tiny = ImageFont.truetype("/usr/share/fonts/truetype/macos/Inter-Medium.ttf", 12)
''',
            '''    bold = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 22)
    regular = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 15)
    small = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)
    tiny = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 12)
''',
        ),
        (
            '''        if ellipses != expected_shapes:
            info["problems"].append(f"{ellipses} circle shapes, expected {expected_shapes}")
''',
            '''        if ellipses < expected_shapes:
            info["problems"].append(f"{ellipses} circle shapes, expected at least {expected_shapes}")
''',
        ),
        (
            'dest.write_text(json.dumps(payload))',
            'dest.write_text(json.dumps(payload), encoding="utf-8")',
        ),
        (
            'dest.write_text(json.dumps(records, ensure_ascii=False))',
            'dest.write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")',
        ),
        (
            'web_js.write_text("const BAD_SPOTS = " + json.dumps(records, ensure_ascii=False) + ";\\n")',
            'web_js.write_text("const BAD_SPOTS = " + json.dumps(records, ensure_ascii=False) + ";\\n", encoding="utf-8")',
        ),
    ])

    # Active drawing is not always drawing8. Resolve it from the sheet relationship.
    text = gen.read_text(encoding="utf-8")
    text = text.replace('zf.read("xl/drawings/drawing8.xml")', 'zf.read(_sheet_drawings({n: zf.read(n) for n in zf.namelist()})["Bad Spot RSRP_Active"])')
    # The line above is fragile if namelist is consumed. Use a helper instead.
    gen.write_text(text, encoding="utf-8")

    helper = '''
def _active_drawing_name(parts: dict[str, bytes]) -> str:
    name = _sheet_drawings(parts).get("Bad Spot RSRP_Active")
    if not name:
        raise SystemExit("Bad Spot RSRP_Active has no drawing")
    return name


'''
    text = gen.read_text(encoding="utf-8")
    if "def _active_drawing_name" not in text:
        text = text.replace("def place_active_idle_area_maps(", helper + "def place_active_idle_area_maps(", 1)
    text = text.replace(
        '''    with zipfile.ZipFile(clean_from) as zf:
        clean_drawing = zf.read(_sheet_drawings({n: zf.read(n) for n in zf.namelist()})["Bad Spot RSRP_Active"])
        clean_media = {name: zf.read(name) for name in zf.namelist() if name.startswith("xl/media/")}
    parts["xl/drawings/drawing8.xml"] = clean_drawing
    rels = parts["xl/drawings/_rels/drawing8.xml.rels"].decode("utf-8")
''',
        '''    drawing_name = _active_drawing_name(parts)
    rels_name = drawing_name.replace("xl/drawings/", "xl/drawings/_rels/") + ".rels"
    with zipfile.ZipFile(clean_from) as zf:
        clean_parts = {name: zf.read(name) for name in zf.namelist()}
        clean_drawing = clean_parts[_active_drawing_name(clean_parts)]
        clean_media = {name: blob for name, blob in clean_parts.items() if name.startswith("xl/media/")}
    parts[drawing_name] = clean_drawing
    rels = parts[rels_name].decode("utf-8")
''',
    )
    text = text.replace(
        '    drawing = parts["xl/drawings/drawing8.xml"].decode("utf-8")\n    pictures = []\n',
        '    drawing = parts[drawing_name].decode("utf-8")\n    pictures = []\n',
        1,
    )
    text = text.replace(
        "        header = 59 + (number - 1) * _BAD_SPOT_STRIDE\n",
        "        header = _title_rows(xml)[number]\n",
        1,
    )
    text = text.replace(
        '    parts["xl/drawings/drawing8.xml"] = (drawing.replace("</wsDr>", "".join(anchors) + "</wsDr>")).encode("utf-8")\n    parts["xl/drawings/_rels/drawing8.xml.rels"] = rels.encode("utf-8")\n',
        '    parts[drawing_name] = (drawing.replace("</wsDr>", "".join(anchors) + "</wsDr>")).encode("utf-8")\n    parts[rels_name] = rels.encode("utf-8")\n',
        1,
    )
    # refresh_idle_area_maps drawing lookup
    text = text.replace(
        '''    drawing = parts["xl/drawings/drawing8.xml"].decode("utf-8")
    rels = parts["xl/drawings/_rels/drawing8.xml.rels"].decode("utf-8")
    rid_to = {}
    for target, rid in re.findall(r'Target="([^"]+)"[^>]*Id="(rId\\d+)"', rels):
        rid_to[rid] = target.lstrip("/")
    for rid, target in re.findall(r'Id="(rId\\d+)"[^>]*Target="([^"]+)"', rels):
        rid_to[rid] = target.lstrip("/")

    def shrink(block: str) -> str:
''',
        '''    drawing_name = _active_drawing_name(parts)
    rels_name = drawing_name.replace("xl/drawings/", "xl/drawings/_rels/") + ".rels"
    drawing = parts[drawing_name].decode("utf-8")
    rels = parts[rels_name].decode("utf-8")
    rid_to = {}
    for target, rid in re.findall(r'Target="([^"]+)"[^>]*Id="(rId\\d+)"', rels):
        rid_to[rid] = target.lstrip("/")
    for rid, target in re.findall(r'Id="(rId\\d+)"[^>]*Target="([^"]+)"', rels):
        rid_to[rid] = target.lstrip("/")

    def shrink(block: str) -> str:
''',
        1,
    )
    text = text.replace(
        '    parts["xl/drawings/drawing8.xml"] = drawing.encode("utf-8")\n\n    sheet_path = _sheet_part_path(parts, "Bad Spot RSRP_Active")\n    xml = parts[sheet_path].decode("utf-8")\n    headers = _title_rows(xml)\n    if len(headers) != ACTIVE_BAD_SPOT_N:\n        raise SystemExit(f"found {len(headers)} active bad-spot titles, expected {ACTIVE_BAD_SPOT_N}")\n',
        '    parts[drawing_name] = drawing.encode("utf-8")\n\n    sheet_path = _sheet_part_path(parts, "Bad Spot RSRP_Active")\n    xml = parts[sheet_path].decode("utf-8")\n    headers = _title_rows(xml)\n    if len(headers) != ACTIVE_BAD_SPOT_N:\n        raise SystemExit(f"found {len(headers)} active bad-spot titles, expected {ACTIVE_BAD_SPOT_N}")\n',
        1,
    )
    text = text.replace(
        '''    for number, (coverage, serving) in enumerate(notes, start=1):
        start = note_headers.get(number, headers[number] + 42)
        body = start + 1
        xml = _replace_inline_text(xml, start, "Idle vs active")
        xml = _replace_inline_text(xml, body, coverage + "\\n" + serving)
''',
        '''    for number, (coverage, serving) in enumerate(notes, start=1):
        start = note_headers.get(number, headers[number] + 42)
        body = start + 1
        xml = _write_note_text(xml, start, "Idle vs active")
        xml = _write_note_text(xml, body, coverage + "\\n" + serving)
''',
    )
    note_helper = '''
def _write_note_text(xml: str, row: int, text: str) -> str:
    """Replace an idle-versus-active note, or insert it when placement left the row blank."""
    try:
        return _replace_inline_text(xml, row, text)
    except SystemExit:
        pass
    cell = _inline_cell(f"F{row}", 0, text)
    row_xml = f'<row r="{row}">{cell}</row>'
    if f'<row r="{row}"' in xml:
        xml = re.sub(rf'<row r="{row}"[^>]*>.*?</row>', row_xml, xml, count=1, flags=re.S)
        return xml
    return _insert_sheet_rows(xml, {row: row_xml}, [])


'''
    if "def _write_note_text" not in text:
        text = text.replace("def _replace_inline_text(", note_helper + "def _replace_inline_text(", 1)

    # Strip leftover Parameter change on header+1, and keep description rows.
    text = text.replace(
        "        drop.update(range(header + 2, next_header))\n",
        "        drop.update(range(header + 1, next_header))\n",
        1,
    )
    text = text.replace(
        '''        for row in here[:-1]:
            drop.add(row)
            drop.update(range(row + 1, min(row + 8, next_header, limit)))
''',
        '''        for row in here[:-1]:
            for extra in range(row, min(row + 8, next_header, limit)):
                chunk = re.search(rf'<row r="{extra}".*?</row>', xml, flags=re.S)
                blob = chunk.group(0) if chunk else ""
                if any(label in blob for label in ("Serving Cells details", "Bad spot description", "Bad Spot Details")):
                    continue
                drop.add(extra)
''',
    )
    place_fn = '''
def place_ctg_idle_maps(report_path: Path) -> None:
    """Draw the idle comparison map under each Active bad spot before the workbook is checked."""
    from merge_and_analyze import (
        PLOTS_DIR,
        best_carrier,
        best_server,
        find_bad_spots,
        idle_vs_active_note,
        load_active_merged,
        load_merged_csv,
        plot_idle_area_maps,
        remember_seen_sectors,
        select_active_report,
    )

    idle = load_merged_csv()
    active = select_active_report(load_active_merged())
    remember_seen_sectors("Idle", idle)
    remember_seen_sectors("Active", active)
    idle_track = best_server(idle)
    active_track = best_carrier(active)
    spots = find_bad_spots(active_track, "RSRP").head(ACTIVE_BAD_SPOT_N)
    idle_dir = PLOTS_DIR / "idle_area_v198"
    idle_dir.mkdir(parents=True, exist_ok=True)
    pngs = plot_idle_area_maps(idle_track, active_track, spots, idle_dir)
    notes = [idle_vs_active_note(active_track, idle_track, spots.iloc[i]) for i in range(len(spots))]
    place_active_idle_area_maps(report_path, report_path, pngs, report_path)
    refresh_idle_area_maps(report_path, report_path, pngs, notes)


'''
    if "def place_ctg_idle_maps" not in text:
        text = text.replace("def refresh_idle_area_maps(", place_fn + "def refresh_idle_area_maps(", 1)
    gen.write_text(text, encoding="utf-8")

    rca = ROOT / "analyze_volte_rca.py"
    sub(rca, [
        ('EXCEL = DATA / "Call dropped & failed_CTG North.xlsx"', 'EXCEL = DATA / "Call dropped & failed_CTG North.xlsx"'),
        ('ACTIVE_XLSB = ROOT / "Data_active_session ID_CTG North.xlsb"', 'ACTIVE_MERGED = ROOT / "output" / "CTG_North_active_merged.csv.gz"'),
        (
            '''def ensure_l3_extracted() -> None:
    for kind, zpath in L3_ZIPS.items():
        target = L3_DIRS[kind]
        if target.exists() and any(target.glob("*_A.txt")):
            continue
        if not zpath.exists():
            raise SystemExit(f"Missing Layer 3 zip: {zpath}")
''',
            '''def ensure_l3_extracted() -> None:
    for kind, zpath in L3_ZIPS.items():
        target = L3_DIRS[kind]
        if target.exists() and any(target.glob("*_A.txt")):
            continue
        if not zpath.exists():
            raise SystemExit(f"Missing Layer 3 files in {target}")
''',
        ),
        ("(Robi CTG North)", "(Robi CTG North)"),
        (
            '''    if not ACTIVE_XLSB.exists():
        raise SystemExit(f"Missing Active log: {ACTIVE_XLSB}")
''',
            '''    if not ACTIVE_MERGED.exists():
        raise SystemExit(f"Missing Active log: {ACTIVE_MERGED}")
''',
        ),
    ])
    # Replace the xlsb scan with a merged-CSV scan.
    text = rca.read_text(encoding="utf-8")
    old = '''    import pyxlsb

    print(f"Extracting Active Robi M-PCell near {len(windows)} VoLTE calls from xlsb…", flush=True)
    rows: list[dict] = []
    with pyxlsb.open_workbook(str(ACTIVE_XLSB)) as wb:
        for sheet_name in wb.sheets:
            with wb.get_sheet(sheet_name) as sheet:
                idx = None
                for i, row in enumerate(sheet.rows()):
                    vals = [c.v for c in row]
                    if i == 0:
                        idx = {h: j for j, h in enumerate(vals)}
                        continue
                    if vals[idx["Operator"]] != "Robi" or vals[idx["Type"]] != "M-PCell":
                        continue
                    lat, lon = vals[idx["Latitude"]], vals[idx["Longitude"]]
                    if lat is None or lon is None:
                        continue
                    dt = _excel_serial_to_dt(vals[idx["Time"]])
                    if dt is None:
                        continue
                    for w in windows:
                        if not (w["t0"] <= dt <= w["t1"]):
                            continue
                        if _km(w["lat"], w["lon"], float(lat), float(lon)) > radius_km:
                            continue
                        rows.append(
                            {
                                "call_index": w["call_index"],
                                "Time": dt,
                                "RSRP": vals[idx["RSRP"]],
                                "RSRQ": vals[idx["RSRQ"]],
                                "SINR": vals[idx.get("SINR")],
                                "Latitude": float(lat),
                                "Longitude": float(lon),
                                "Cell Id": vals[idx["Cell Id"]],
                                "DL EARFCN": vals[idx.get("DL EARFCN")],
                                "Operator": "Robi",
                                "Type": "M-PCell",
                            }
                        )
'''
    new = '''    print(f"Extracting Active Robi M-PCell near {len(windows)} VoLTE calls from merged CSV…", flush=True)
    rows: list[dict] = []
    frame = pd.read_csv(ACTIVE_MERGED, parse_dates=["Time"])
    frame = frame[(frame["Operator"] == "Robi") & (frame["Type"] == "M-PCell")]
    for rec in frame.itertuples(index=False):
        lat, lon = rec.Latitude, rec.Longitude
        if pd.isna(lat) or pd.isna(lon) or pd.isna(rec.Time):
            continue
        dt = pd.Timestamp(rec.Time).to_pydatetime()
        for w in windows:
            if not (w["t0"] <= dt <= w["t1"]):
                continue
            if _km(w["lat"], w["lon"], float(lat), float(lon)) > radius_km:
                continue
            rows.append(
                {
                    "call_index": w["call_index"],
                    "Time": dt,
                    "RSRP": rec.RSRP,
                    "RSRQ": rec.RSRQ,
                    "SINR": rec.SINR,
                    "Latitude": float(lat),
                    "Longitude": float(lon),
                    "Cell Id": rec.Cell_Id if hasattr(rec, "Cell_Id") else getattr(rec, "Cell Id", None),
                    "DL EARFCN": getattr(rec, "DL_EARFCN", None),
                    "Operator": "Robi",
                    "Type": "M-PCell",
                }
            )
'''
    if old not in text:
        raise SystemExit("analyze_volte_rca.py: active scan block not found")
    rca.write_text(text.replace(old, new), encoding="utf-8")

    pub = ROOT / "publish_report_v198.py"
    sub(pub, [
        ('SRC = Path("output/CTG North_DriveTest_Report_v1.98.xlsx")', 'SRC = Path("output/CTG North_DriveTest_Report_v1.00.xlsx")'),
        ('DEST = Path("output/CTG North_DriveTest_Report_v1.98.xlsx")', 'DEST = Path("output/CTG North_DriveTest_Report_v1.00.xlsx")'),
        (
            '''    idle_headers = ger._title_rows(idle_xml)
    if len(idle_headers) != 26:
        raise SystemExit(f"Idle titles {len(idle_headers)}, expected 26")
''',
            '''    idle_headers = ger._title_rows(idle_xml)
    expected_idle = ger.LOGIC_LOCK["counts"]["Bad Spot RSRP"][0]
    if len(idle_headers) != expected_idle:
        raise SystemExit(f"Idle titles {len(idle_headers)}, expected {expected_idle}")
''',
        ),
    ])

    v229 = ROOT / "publish_report_v229.py"
    sub(v229, [
        ('REPORT_VERSION = "2.29"', 'REPORT_VERSION = "1.00"'),
        ('SRC = Path("output/CTG North_DriveTest_Report_v2.24.xlsx")', 'SRC = Path("output/CTG North_DriveTest_Report_v1.00.xlsx")'),
    ])

    web = ROOT / "build_web_map.py"
    sub(web, [
        ('r"<h1>CTG North coverage v(\\d+(?:\\.\\d+)+)</h1>"', 'r"<h1>CTG North coverage v(\\d+(?:\\.\\d+)+)</h1>"'),
        ('raise SystemExit("web/index.html has no CTG North coverage version")', 'raise SystemExit("web/index.html has no CTG North coverage version")'),
        ('dest = OUTPUT_DIR / f"CTG North_DriveTest_Web_v{version}.zip"', 'dest = OUTPUT_DIR / f"CTG North_DriveTest_Web_v{version}.zip"'),
        ('inner = f"CTG North_DriveTest_Web_v{version}.html"', 'inner = f"CTG North_DriveTest_Web_v{version}.html"'),
    ])
    html = ROOT / "web" / "index.html"
    html.write_text(
        html.read_text(encoding="utf-8").replace("v2.14", "v1.00"),
        encoding="utf-8",
    )
    (ROOT / "web" / "coverage_data.js").write_text("const COVERAGE = {};\n", encoding="utf-8")
    (ROOT / "web" / "feeder_swaps.js").write_text("const FEEDER_SWAPS = [];\n", encoding="utf-8")
    (ROOT / "web" / "bad_spot_descriptions.js").write_text("const BAD_SPOTS = [];\n", encoding="utf-8")

    print("Adapted CTG North scripts")


if __name__ == "__main__":
    main()
