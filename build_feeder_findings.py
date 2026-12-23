#!/usr/bin/env python3
"""Write CTG North idle feeder-swap findings and one map per site."""
from __future__ import annotations

import json
from pathlib import Path

from merge_and_analyze import (
    OUTPUT_DIR,
    PLOTS_DIR,
    best_server,
    feeder_web_payload,
    find_feeder_swaps,
    load_merged_csv,
    plot_feeder_swap_map,
)

ROOT = Path(__file__).resolve().parent


def main() -> None:
    idle = best_server(load_merged_csv())
    swaps = find_feeder_swaps(idle)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    dest = OUTPUT_DIR / "feeder_swaps.json"
    dest.write_text(json.dumps(swaps, ensure_ascii=False, indent=2), encoding="utf-8")
    feeder_dir = PLOTS_DIR / "feeder"
    feeder_dir.mkdir(parents=True, exist_ok=True)
    for index, swap in enumerate(swaps, start=1):
        site = str(swap.get("site") or index)
        plot_feeder_swap_map(idle, swap, feeder_dir / f"{site}.png")
        print(f"feeder map {index}/{len(swaps)} {site}", flush=True)
    payload = feeder_web_payload(swaps)
    (ROOT / "web" / "feeder_swaps.js").write_text(
        "const FEEDER_SWAPS = " + json.dumps(payload, ensure_ascii=False) + ";\n",
        encoding="utf-8",
    )
    print(f"Wrote {dest} ({len(swaps)} sites)", flush=True)


if __name__ == "__main__":
    main()
