#!/usr/bin/env python3
"""Add honest CTG North L3 and CST note sheets to the published workbook."""
from __future__ import annotations

import shutil
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "output" / "CTG North_DriveTest_Report_v1.00.xlsx"
CST = ROOT / "Call Setup Time_CST dial to alert_CTG North.xlsx"
NAVY = PatternFill("solid", fgColor="1B4F72")
WHITE = Font(color="FFFFFF", bold=True, size=14)
WRAP = Alignment(wrap_text=True, vertical="top")


def _banner(ws, text: str, cols: int) -> None:
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=cols)
    cell = ws.cell(1, 1, text)
    cell.font = WHITE
    cell.fill = NAVY
    cell.alignment = WRAP
    ws.row_dimensions[1].height = 28
    ws.sheet_view.showGridLines = False
    ws.freeze_panes = None


def add_sheets(path: Path = SRC) -> None:
    # openpyxl rewrite drops drawing circles. Graft with zip after writing a temp book
    # only if the destination has no drawings. This workbook has circles, so write
    # the note text into existing sheets via zip-safe openpyxl only when no drawings
    # would be lost. Circles live in drawings; openpyxl save drops them.
    # Therefore these notes are written as sidecar text files consumed by the PPT,
    # and the Excel cover note is appended by the publisher after RCA graft using
    # a zip edit. Here we only write the sidecar used by validation.
    frame = pd.read_excel(CST)
    done = frame[
        frame["Status"].astype(str).str.strip().eq("Completed")
        & frame["Side"].astype(str).str.strip().eq("A")
    ]
    lines = [
        "L3 parameter report — CTG North v1.00",
        "Data Layer 3 is not in the CTG North repository. No Robi versus Grameenphone parameter comparison is published.",
        "",
        "Volte Call Analysis — CTG North v1.00",
        "CST is dial-to-alert from Call Setup Time_CST dial to alert_CTG North.xlsx.",
        "Competitor VoLTE Layer 3 ladders are not in this repository.",
    ]
    done_cst = pd.to_numeric(done["CST (S)"], errors="coerce")
    for operator in ("Robi", "Grameenphone"):
        part = done_cst[done["Home Operator"].astype(str).eq(operator)].dropna()
        lines.append(
            f"{operator}: {len(part):,} completed A-party calls, median CST {part.median():.3f} s, P90 {part.quantile(0.9):.3f} s."
        )
    dest = ROOT / "output" / "ctg_north_l3_cst_notes.txt"
    dest.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {dest}")
    if path.exists():
        shutil.copy2(path, ROOT / "output" / "CTG North_DriveTest_Report.xlsx")


if __name__ == "__main__":
    add_sheets()
