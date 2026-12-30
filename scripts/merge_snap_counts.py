#!/usr/bin/env python3
"""Merge nflverse/PFR player game participation and snap counts into weekly stats.

The PFR snap-count release starts in 2012. A listed player-game row is one
game played; total snaps are offense + defense + special teams snaps.
"""

import csv
import re
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
SNAP_COLUMNS = ("offense_snaps", "defense_snaps", "st_snaps")


def norm(value):
    return re.sub(r"[^a-z0-9]", "", (value or "").lower())


def merge_file(stats_path, snap_path=None):
    with stats_path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        fields = list(reader.fieldnames or [])
        rows = list(reader)
    for field in ("games_played", "snaps_played"):
        if field not in fields:
            fields.append(field)
    for row in rows:
        row["games_played"] = ""
        row["snaps_played"] = ""

    def key(row):
        return (
            str(row.get("game_id", "")).strip(),
            norm(row.get("player_display_name") or row.get("player_name") or row.get("player")),
            (row.get("team") or row.get("recent_team") or "").strip().upper(),
        )

    row_by_key = {}
    player_ids_by_name = {}
    player_ids_by_name_team = {}
    for row in rows:
        if key(row)[0] and key(row)[1]:
            row_by_key.setdefault(key(row), []).append(row)
        player_id = str(row.get("player_id") or row.get("gsis_id") or "").strip()
        player_name = key(row)[1]
        player_team = key(row)[2]
        if player_id and player_name:
            player_ids_by_name.setdefault(player_name, set()).add(player_id)
            player_ids_by_name_team.setdefault((player_name, player_team), set()).add(player_id)

    matched = 0
    snap_rows = []
    if snap_path and snap_path.is_file():
        with snap_path.open(newline="", encoding="utf-8-sig") as handle:
            snap_rows = list(csv.DictReader(handle))
    for snap in snap_rows:
        snap_key = key(snap)
        if not snap_key[0] or not snap_key[1]:
            continue
        targets = row_by_key.get(snap_key, [])
        if not targets:
            identity_ids = player_ids_by_name_team.get((snap_key[1], snap_key[2]), set())
            if len(identity_ids) != 1:
                identity_ids = player_ids_by_name.get(snap_key[1], set())
            player_id = next(iter(identity_ids)) if len(identity_ids) == 1 else ""
            row = {field: "" for field in fields}
            row.update({
                "player_id": player_id,
                "player_name": snap.get("player", ""),
                "player_display_name": snap.get("player", ""),
                "position": snap.get("position", ""),
                "season": snap.get("season", ""),
                "week": snap.get("week", ""),
                "season_type": snap.get("game_type", ""),
                "game_id": snap.get("game_id", ""),
                "team": snap.get("team", ""),
                "opponent_team": snap.get("opponent", ""),
            })
            rows.append(row)
            row_by_key[snap_key] = [row]
            targets = [row]
        snaps = sum(int(float(snap.get(column) or 0)) for column in SNAP_COLUMNS)
        # Snap-count rows are player-game participation records, including
        # the rare listed player with zero snaps, so GP is one for that row.
        for row in targets:
            row["games_played"] = "1"
            row["snaps_played"] = str(snaps)
            matched += 1

    with stats_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    return matched


def main():
    available = []
    for stats_path in sorted(DATA.glob("stats_player_week_*.csv")):
        year = stats_path.stem.rsplit("_", 1)[-1]
        snap_path = DATA / f"snap_counts_{year}.csv"
        count = merge_file(stats_path, snap_path if int(year) >= 2012 else None)
        if snap_path.is_file() and int(year) >= 2012:
            available.append((year, count))
            print(f"Merged {year}: {count} player-game snap rows")
    print("Snap-count coverage: " + (", ".join(year for year, _ in available) or "unavailable"))


if __name__ == "__main__":
    main()
