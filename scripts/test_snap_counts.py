import csv
import tempfile
import unittest
from pathlib import Path

from merge_snap_counts import merge_file


class SnapCountMergeTests(unittest.TestCase):
    def test_merges_participation_without_inventing_box_score_rows(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            stats = root / "stats.csv"
            snaps = root / "snaps.csv"
            stats.write_text(
                "player_id,player_display_name,position,season,week,season_type,game_id,team,passing_yards\n"
                "p1,Test Player,QB,2024,1,REG,2024_01_A_B,A,25\n",
                encoding="utf-8",
            )
            snaps.write_text(
                "game_id,season,game_type,week,player,position,team,opponent,offense_snaps,defense_snaps,st_snaps\n"
                "2024_01_A_B,2024,REG,1,Test Player,QB,A,B,50,0,3\n"
                "2024_02_A_B,2024,REG,2,Test Player,QB,A,B,0,0,4\n",
                encoding="utf-8",
            )

            self.assertEqual(merge_file(stats, snaps), 2)
            with stats.open(newline="", encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))

            self.assertEqual(len(rows), 2)
            self.assertEqual((rows[0]["games_played"], rows[0]["snaps_played"]), ("1", "53"))
            self.assertEqual(rows[1]["player_display_name"], "Test Player")
            self.assertEqual(rows[1]["player_id"], "p1")
            self.assertEqual((rows[1]["games_played"], rows[1]["snaps_played"]), ("1", "4"))
            self.assertEqual(rows[1]["passing_yards"], "")

    def test_unavailable_source_adds_blank_columns_only(self):
        with tempfile.TemporaryDirectory() as folder:
            stats = Path(folder) / "stats.csv"
            stats.write_text("player_display_name,week\nTest Player,1\n", encoding="utf-8")
            self.assertEqual(merge_file(stats), 0)
            with stats.open(newline="", encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(rows[0]["games_played"], "")
            self.assertEqual(rows[0]["snaps_played"], "")


if __name__ == "__main__":
    unittest.main()
