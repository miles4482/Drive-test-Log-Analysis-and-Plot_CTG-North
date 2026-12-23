#!/usr/bin/env python3
"""Prepare CTG North idle CSV, Robi drop/fail list, Layer 3 folders, and WorldPop crop."""
from __future__ import annotations

import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import tifffile

ROOT = Path(__file__).resolve().parent
EXTRACT = ROOT / "extracted"
DATA = ROOT / "data"
IDLE_XLSX = EXTRACT / "CTG North_Idle.xlsx"
IDLE_DIR = EXTRACT / "CTG_North_Idle"
ACTIVE_SRC = EXTRACT / "Data_active_session ID_CTG North" / "1.csv"
ACTIVE_DIR = EXTRACT / "Data_active_session_ID_CTG_North"
CALLS = ROOT / "Call dropped & failed_CTG North.xlsx"
TIFF = Path(r"C:\Users\Docker\AppData\Local\Temp\bgd_ppp_2020_1km.tif")


def prepare_idle() -> None:
    IDLE_DIR.mkdir(parents=True, exist_ok=True)
    frame = pd.read_excel(IDLE_XLSX)
    if "NB RSRQ" not in frame.columns:
        frame["NB RSRQ"] = pd.NA
    if "NB RS SINR" not in frame.columns:
        frame["NB RS SINR"] = pd.NA
    dest = IDLE_DIR / "1.csv"
    frame.to_csv(dest, index=False)
    print(f"Wrote {dest} ({len(frame):,} rows)")


def prepare_active() -> None:
    ACTIVE_DIR.mkdir(parents=True, exist_ok=True)
    dest = ACTIVE_DIR / "1.csv"
    shutil.copy2(ACTIVE_SRC, dest)
    print(f"Copied {dest}")


def prepare_calls() -> None:
    frame = pd.read_excel(CALLS)
    mode_ok = {"SRVCC", "VoLTE"}
    keep = frame[
        frame["Operator A"].astype(str).str.strip().eq("Robi")
        & frame["Call Mode A"].astype(str).str.strip().isin(mode_ok)
        & frame["Call Mode B"].astype(str).str.strip().isin(mode_ok)
        & frame["Call Status"].astype(str).isin(["Dropped", "Failed"])
    ].copy()
    dest_dir = DATA / "volte_rca"
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / "Call dropped & failed_CTG North.xlsx"
    keep.to_excel(dest, index=False)
    print(f"Wrote {dest} ({len(keep)} Robi SRVCC/VoLTE drop/fail rows)")
    print(keep["Call Status"].value_counts().to_string())


def prepare_l3() -> None:
    mapping = {
        DATA / "volte_rca" / "l3_dropped" / "volte dropped calls_layer3": DATA / "volte_rca" / "l3_dropped" / "dropped calls_layer3",
        DATA / "volte_rca" / "l3_failed" / "volte failed calls_layer3": DATA / "volte_rca" / "l3_failed" / "failed calls_layer3",
    }
    for src, dest in mapping.items():
        dest.mkdir(parents=True, exist_ok=True)
        for path in src.glob("*.txt"):
            shutil.copy2(path, dest / path.name)
        print(f"{dest.name}: {len(list(dest.glob('*.txt')))} files")


def prepare_worldpop() -> None:
    image = tifffile.imread(TIFF).astype(np.float32)
    # WorldPop Bangladesh 1 km aggregated grid. Confirm orientation from the file tags if present.
    with tifffile.TiffFile(TIFF) as tif:
        page = tif.pages[0]
        scale = page.tags.get("ModelPixelScaleTag")
        tie = page.tags.get("ModelTiepointTag")
        if scale is None or tie is None:
            raise SystemExit("WorldPop TIFF has no georeference tags")
        sx, sy = float(scale.value[0]), float(scale.value[1])
        x0, y0 = float(tie.value[3]), float(tie.value[4])
    height, width = image.shape
    # Tiepoint is the upper-left corner. Row 0 is north.
    xmin_full, ymax_full = x0, y0
    xmax_full = xmin_full + width * sx
    ymin_full = ymax_full - height * sy
    west, south, east, north = 91.45, 22.22, 92.40, 23.29
    col0 = max(0, int(np.floor((west - xmin_full) / sx)))
    col1 = min(width, int(np.ceil((east - xmin_full) / sx)))
    row0 = max(0, int(np.floor((ymax_full - north) / sy)))
    row1 = min(height, int(np.ceil((ymax_full - south) / sy)))
    crop = image[row0:row1, col0:col1]
    crop = np.where(np.isfinite(crop) & (crop >= 0) & (crop < 1.0e6), crop, 0.0)
    xmin = xmin_full + col0 * sx
    xmax = xmin_full + col1 * sx
    ymax = ymax_full - row0 * sy
    ymin = ymax_full - row1 * sy
    dest = DATA / "ctg_north_worldpop_2020_1km.npz"
    np.savez(dest, pop=crop, xmin=xmin, ymin=ymin, xmax=xmax, ymax=ymax)
    print(f"Wrote {dest} shape {crop.shape} bounds {(xmin, ymin, xmax, ymax)} people {float(crop.sum()):.0f}")


def main() -> None:
    prepare_idle()
    prepare_active()
    prepare_calls()
    prepare_l3()
    prepare_worldpop()


if __name__ == "__main__":
    main()
