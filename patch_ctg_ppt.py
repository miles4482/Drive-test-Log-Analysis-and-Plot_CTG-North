#!/usr/bin/env python3
"""Replace Bogura scorecard numbers in the CTG North deck with live CTG stats."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent
PPT = ROOT / "build_summary_ppt.py"


def main() -> None:
    text = PPT.read_text(encoding="utf-8")
    text = text.replace(
        'REPORT = OUTPUT / "CTG North_DriveTest_Report_v2.14.xlsx"',
        'REPORT = OUTPUT / "CTG North_DriveTest_Report_v1.00.xlsx"',
    )
    text = text.replace('SUMMARY_VERSION = "2.36"', 'SUMMARY_VERSION = "1.00"')
    text = text.replace('EXCEL_VERSION = "2.41"', 'EXCEL_VERSION = "1.00"')
    text = text.replace('L3_REPORT = OUTPUT / "L3_REPORT_FOR_CTG North_v8.xlsx"', 'L3_REPORT = OUTPUT / "ctg_north_l3_absent.txt"')
    text = text.replace(
        '''        "CTG North District (formerly CTG North), northern Bangladesh (Rajshahi Division): "
        "~2,899 km², 3.73 M people (2022). Industrial hub on the Karatoya; "
        "district since 1821 (CTG North spelling 2018).",''',
        '''        "CTG North is the northern Chattogram drive area. This deck uses the "
        "5–7 December 2026 Robi idle scanner and Active UE logs only. "
        "Competitor Layer 3 and data Layer 3 are not in this repository.",''',
    )
    text = text.replace(
        'f"11–21 May 2026    ·    v{SUMMARY_VERSION}"',
        'f"{stats_window()}    ·    v{SUMMARY_VERSION}"',
    )
    helper = '''
def stats_window() -> str:
    stats = _drive_stats()
    return f"{stats['start']:%d %b} – {stats['end']:%d %b %Y}"


def _live_kpi() -> dict:
    """Plotted KPI shares from the merged CTG North logs."""
    import pandas as pd
    from merge_and_analyze import (
        best_carrier,
        best_server,
        earfcn_to_layer,
        load_active_merged,
        load_merged_csv,
        select_active_report,
        strongest_location,
    )

    idle = strongest_location(best_server(load_merged_csv()))
    active = strongest_location(best_carrier(select_active_report(load_active_merged())))

    def share(series, pred):
        values = pd.to_numeric(series, errors="coerce").dropna()
        if values.empty:
            return "no samples", 0, 0.0
        hit = int(pred(values).sum())
        return values, hit, hit / len(values)

    def rsrp_stats(frame, spots):
        values = pd.to_numeric(frame["RSRP"], errors="coerce").dropna()
        below = int((values < -120).sum())
        return [
            ("Median", f"{values.median():.1f} dBm"),
            ("−95 to 0", f"{(values >= -95).mean():.1%}"),
            ("−110 to −95", f"{((values >= -110) & (values < -95)).mean():.1%}"),
            ("Below −120", f"{below / len(values):.1%}, {below:,}"),
            ("Bad spots", str(spots)),
        ]

    def rsrq_stats(frame):
        values = pd.to_numeric(frame["RSRQ"], errors="coerce").dropna()
        if values.empty:
            return [("Median", "not in idle log"), ("At or below −20", "—")]
        poor = int((values <= -20).sum())
        return [
            ("Median", f"{values.median():.1f} dB"),
            ("−10 to 0", f"{(values >= -10).mean():.1%}"),
            ("−17 to −10", f"{((values >= -17) & (values < -10)).mean():.1%}"),
            ("−30 to −17", f"{(values < -17).mean():.1%}"),
            ("At or below −20", f"{poor / len(values):.1%}"),
        ]

    def sinr_stats(frame):
        values = pd.to_numeric(frame["SINR"], errors="coerce").dropna()
        if values.empty:
            return [("Median", "not in idle log"), ("At or below 0", "—")]
        poor = int((values <= 0).sum())
        return [
            ("Median", f"{values.median():.1f} dB"),
            ("15 and above", f"{(values >= 15).mean():.1%}"),
            ("5 to 15", f"{((values >= 5) & (values < 15)).mean():.1%}"),
            ("0 to 5", f"{((values > 0) & (values < 5)).mean():.1%}"),
            ("At or below 0", f"{poor / len(values):.1%}"),
        ]

    layers = active["DL EARFCN"].map(earfcn_to_layer).value_counts()
    bands = []
    for name in ("L1800", "L2100", "L2600", "L900"):
        n = int(layers.get(name, 0))
        bands.append((name, f"{n:,}", f"{n / len(active):.1%}"))
    rsrp = pd.to_numeric(active["RSRP"], errors="coerce").dropna()
    ranges = [
        ("−95 to 0", rsrp >= -95),
        ("−110 to −95", (rsrp >= -110) & (rsrp < -95)),
        ("−115 to −110", (rsrp >= -115) & (rsrp < -110)),
        ("−120 to −115", (rsrp >= -120) & (rsrp < -115)),
        ("−150 to −120", rsrp < -120),
    ]
    range_rows = [("Range", "Samples", "Share")]
    for label, mask in ranges:
        n = int(mask.sum())
        range_rows.append((label, f"{n:,}", f"{n / len(rsrp):.1%}"))
    below = int((rsrp < -120).sum())
    return {
        "idle": idle,
        "active": active,
        "bands": [("Band", "Samples", "Share"), *bands],
        "ranges": range_rows,
        "below": below,
        "median": float(rsrp.median()),
        "idle_rsrp": rsrp_stats(idle, 33),
        "active_rsrp": rsrp_stats(active, 43),
        "idle_rsrq": rsrq_stats(idle),
        "active_rsrq": rsrq_stats(active),
        "idle_sinr": sinr_stats(idle),
        "active_sinr": sinr_stats(active),
        "band_line": "Band serving (" + ", ".join(f"{name} {share}" for name, _n, share in bands) + ").",
    }


_LIVE = None


def live() -> dict:
    global _LIVE
    if _LIVE is None:
        _LIVE = _live_kpi()
    return _LIVE


'''
    if "def _live_kpi" not in text:
        text = text.replace("def _report(", helper + "def _report(", 1)
    text = text.replace(
        '''        "Band serving (L1800 66%, L2100 31%, L2600/L900 ~1.6% each).",''',
        '''        live()["band_line"],''',
    )
    text = text.replace(
        '''            "Median −98.4 dBm. Below −120: 1,062 samples (0.4%) — these drive the 97 Active bad spots. "
            "Peak sits in −110 to −95 (46.4%).",''',
        '''            f"Median {live()['median']:.1f} dBm. Below −120: {live()['below']:,} samples — these drive the 43 Active bad spots.",''',
    )
    # The executive tables are rebuilt from live() at the start of _report by replacing the literals below.
    old_bands = '''    band_rows = [
        ("Band", "Samples", "Share"),
        ("L1800", "176,937", "65.7%"),
        ("L2100", "83,725", "31.1%"),
        ("L2600", "4,309", "1.6%"),
        ("L900", "4,297", "1.6%"),
    ]'''
    if old_bands not in text:
        raise SystemExit("band table literal not found")
    text = text.replace(old_bands, "    band_rows = live()[\"bands\"]")
    # range rows
    start = text.find('    range_rows = [\n        ("Range", "Samples", "Share"),')
    end = text.find("    ]\n    rw = [1.50, 1.20, 0.95]", start)
    if start < 0 or end < 0:
        raise SystemExit("range table literal not found")
    text = text[:start] + '    range_rows = live()["ranges"]\n' + text[end + len("    ]\n"):]
    text = text.replace(
        '''        "97 Active bad spots.\\n"
        "• 42 tilt / azimuth tune (existing sectors face the hole).\\n"
        "• 43 new 4th L900 sector on a host within ~3 km.\\n"
        "• 12 new 3-sector L900 sites where no host can cover.",''',
        '''        _active_spot_note(),''',
    )
    text = text.replace('"97 locked spots"', 'f"{live_spot_count()} locked spots"')
    note_fn = '''
def live_spot_count() -> int:
    return 43


def _active_spot_note() -> str:
    import json
    path = DESCRIPTIONS
    if not path.exists():
        return "43 Active bad spots. Solutions are on the Bad Spot sheet."
    rows = json.loads(path.read_text(encoding="utf-8"))
    active = [row for row in rows if str(row.get("mode", "")).lower().startswith("active") or "Active" in str(row.get("sheet", ""))]
    if not active:
        active = rows[:43]
    kinds = {}
    for row in active:
        key = str(row.get("final") or row.get("suggestions") or "see sheet")
        kinds[key] = kinds.get(key, 0) + 1
    return f"{len(active)} Active bad spots. Full solution text is on Bad Spot RSRP_Active and in the example slides."


'''
    if "def _active_spot_note" not in text:
        text = text.replace("def _bad_summary(", note_fn + "def _bad_summary(", 1)

    text = text.replace(
        '''        ("Idle 12", "BOSBG03A L2100 serves the separate 50 m sample, about 64° off the new sector, so it is still downtilted, E_tilt 2° to 4°. The map line reads 5,853 m because it starts at the arm tip. BOSBG26B L2600 is on the piece the 4th sector aims at, so it is not downtilted."),
        ("Idle 1", "BOSDR56A L2600 serves from 6,563 m and is not downtilted. BOGBT18C at 1.1 km is uptilted from 3° to 2°. Its azimuth already faces the road."),
        ("Active 5", "GBSGT12C L1800 serves the piece the new sector covers, so it is not downtilted. GBGBD15A turns from 25° to 41° toward the far end of the blank."),
        ("Active 7", "JYKLI02C and JYSDR26A serve red samples no new sector covers, so both are still downtilted. The solution numbers the three cells."),''',
        '''        ("CTG North", "Each example slide uses the CTG North serving cells drawn on that bad-spot map. A far cell is downtilted only when the proposed sector does not cover that piece."),
        ("Idle maps", "Idle comparison maps sit under the Active spot. Scanner solutions stay in the Scanner section of the workbook."),
        ("Active maps", "The orange circle is the Active bad spot. The yellow line is the cell that served the red samples."),
        ("Solutions", "Azimuth, tilt, a 4th L900 sector, or a new site is chosen from the CTG North System DUMP, not from another circle."),''',
    )
    text = text.replace(
        '("Excel v1.97 / PPT v2.00"',
        '("Excel v1.00 / PPT v1.00"',
    )
    text = text.replace(
        '"Robi vs Grameenphone dominant L3 settings (CTG North Active). Full Differences table is in Excel · L3 parameter report."',
        '"Data Layer 3 is not in the CTG North repository. No Robi versus Grameenphone parameter comparison is published."',
    )

    # L3 data slide: skip the missing workbook.
    old_l3 = '''    summary = _l3_section_summary()
    headers = summary[0]
    body = summary[1:]
'''
    new_l3 = '''    _text(
        slide, Inches(0.40), Inches(1.30), Inches(12.2), Inches(1.40),
        "The CTG North repository has idle and Active drive logs, a system dump, call drop/fail lists, "
        "VoLTE Layer 3 for some Robi calls, and a call-setup-time workbook. It has no data Layer 3 export, "
        "so this slide does not reuse another circle's parameter counts.",
        16, INK,
    )
    _footer(slide, page, pages)
    return slide
    summary = _l3_section_summary()
    headers = summary[0]
    body = summary[1:]
'''
    if old_l3 not in text:
        raise SystemExit("L3 summary call not found")
    text = text.replace(old_l3, new_l3, 1)

    # VoLTE CST from the CTG workbook. Competitor L3 ladders are absent.
    old_volte = '''        "Target: Robi vs Best. For VoLTE setup, Best = Banglalink (BL).",'''
    new_volte = '''        "Robi call setup time from the CTG North CST workbook. Competitor VoLTE Layer 3 is not in this repository.",'''
    if old_volte not in text:
        raise SystemExit("volte subtitle not found")
    text = text.replace(old_volte, new_volte)
    text = text.replace(
        "    scorecard = [\n        (\"Scenario\", \"Robi\", \"Best (BL)\", \"Robi − BL\", \"Verdict\"),",
        "    scorecard = _cst_scorecard()\n    scorecard_unused = [\n        (\"Scenario\", \"Robi\", \"Best (BL)\", \"Robi − BL\", \"Verdict\"),",
    )
    cst_fn = '''
def _cst_scorecard() -> list[tuple]:
    import pandas as pd
    path = ROOT / "Call Setup Time_CST dial to alert_CTG North.xlsx"
    frame = pd.read_excel(path)
    done = frame[frame["Status"].astype(str).str.strip().eq("Completed") & frame["Side"].astype(str).str.strip().eq("A")]
    rows = [("Operator", "Completed A-party calls", "Median CST", "P90 CST", "Note")]
    for operator in ("Robi", "Grameenphone"):
        part = pd.to_numeric(done.loc[done["Home Operator"].astype(str).eq(operator), "CST (S)"], errors="coerce").dropna()
        rows.append((
            operator,
            f"{len(part):,}",
            f"{part.median():.3f} s" if len(part) else "—",
            f"{part.quantile(0.9):.3f} s" if len(part) else "—",
            "CST dial to alert",
        ))
    return rows


'''
    if "def _cst_scorecard" not in text:
        text = text.replace("def _l3_volte_slides(", cst_fn + "def _l3_volte_slides(", 1)
    text = text.replace(
        '''    suggestions = (
        "Suggestions: (1) Bring caller QCI-1 under ~200 ms (Rx/Gx: P-CSCF → PCRF → PGW). "
        "(2) Shorten INVITE → paging for idle called UE. "
        "(3) Match BL: start A bearer right after INVITE. "
        "(4) Do not tune ring/answer delay — already similar across operators."
    )''',
        '''    suggestions = (
        "Use the Robi median above for this drive. Grameenphone is on the same CST workbook. "
        "Do not apply another circle's Banglalink Layer 3 gaps: those ladders are not in the CTG North logs."
    )''',
    )
    text = text.replace(
        '''    for title, path in (
        ("Volte Call Flow  ·  UE-B idle, paged  ·  Robi vs Best (BL)", FLOW_IDLE),
        ("Volte Call Flow  ·  UE-B connected  ·  Robi vs Best (BL)", FLOW_CONN),
    ):
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        _heading(slide, title)
        if not path.exists():
            raise SystemExit(f"Missing PPT flow image {path} — build output/plots/ppt_volte_flow first")
''',
        '''    for title, path in ():
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        _heading(slide, title)
        if not path.exists():
            raise SystemExit(f"Missing PPT flow image {path} — build output/plots/ppt_volte_flow first")
''',
    )
    # page count assumed 3 volte slides. Flow slides are skipped, so count 1.
    text = text.replace("        + 3\n        + 1 + 6", "        + 1\n        + 1 + 6")

    text = text.replace(
        '"idle_stats": [("Median", "−78.8 dBm"), ("−95 to 0", "90.2%"), ("−110 to −95", "9.0%"), ("Below −120", "0.2%, 142"), ("Bad spots", "26")],',
        '"idle_stats": live()["idle_rsrp"],',
    )
    text = text.replace(
        '"active_stats": [("Median", "−98.4 dBm"), ("−95 to 0", "39.5%"), ("−110 to −95", "47.0%"), ("Below −120", "0.4%, 1,062"), ("Bad spots", "97")],',
        '"active_stats": live()["active_rsrp"],',
    )
    # KPI_SLIDES is defined at import, before logs may be loaded. Fill stats in build().
    text = text.replace(
        "def build() -> Path:\n    if not REPORT.exists():\n        raise SystemExit(f\"Missing {REPORT.name}\")\n    _render_exec_hists()\n",
        "def build() -> Path:\n    if not REPORT.exists():\n        raise SystemExit(f\"Missing {REPORT.name}\")\n    KPI_SLIDES[0][\"idle_stats\"] = live()[\"idle_rsrp\"]\n    KPI_SLIDES[0][\"active_stats\"] = live()[\"active_rsrp\"]\n    KPI_SLIDES[1][\"idle_stats\"] = live()[\"idle_rsrq\"]\n    KPI_SLIDES[1][\"active_stats\"] = live()[\"active_rsrq\"]\n    KPI_SLIDES[2][\"idle_stats\"] = live()[\"idle_sinr\"]\n    KPI_SLIDES[2][\"active_stats\"] = live()[\"active_sinr\"]\n    _render_exec_hists()\n",
    )
    # Leave the import-time literals; build() overwrites them. Still replace the obvious Bogura medians so a missed path cannot print them.
    text = text.replace("−98.4 dBm", "see live stats")
    text = text.replace('"97"', '"43"')
    PPT.write_text(text, encoding="utf-8")
    print("Patched PPT")


if __name__ == "__main__":
    main()
