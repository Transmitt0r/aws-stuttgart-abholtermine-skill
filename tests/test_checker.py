import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "aws-stuttgart-abholtermine"
CHECKER = SKILL / "scripts" / "check_pickup.py"
FIXTURE = SKILL / "fixtures" / "pickups.ics"


class CheckerContractTests(unittest.TestCase):
    def run_checker(self, *args):
        return subprocess.run(
            [sys.executable, str(CHECKER), *args],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_restabfall_hit_emits_only_structured_facts(self):
        result = self.run_checker(
            "--feed-file", str(FIXTURE), "--date", "2027-01-02", "--waste-type", "Restabfall"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {
            "pickup_date": "2027-01-02",
            "waste_type": "Restabfall",
        })
        self.assertEqual(set(json.loads(result.stdout)), {"pickup_date", "waste_type"})

    def test_bioabfall_hit(self):
        result = self.run_checker(
            "--feed-file", str(FIXTURE), "--date", "2027-01-02", "--waste-type", "Bioabfall"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {
            "pickup_date": "2027-01-02",
            "waste_type": "Bioabfall",
        })

    def test_no_matching_waste_or_date_is_quiet(self):
        result = self.run_checker(
            "--feed-file", str(FIXTURE), "--date", "2027-01-02", "--waste-type", "Gelber Sack"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_label_prefix_requires_a_boundary(self):
        result = self.run_checker(
            "--feed-file", str(FIXTURE), "--date", "2027-01-03", "--waste-type", "Restabfall"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_unreadable_feed_is_a_nonzero_error_not_a_no_match(self):
        result = self.run_checker(
            "--feed-file", str(SKILL / "fixtures" / "missing.ics"),
            "--date", "2027-01-02", "--waste-type", "Restabfall",
        )
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("iCal-Datei konnte nicht gelesen werden", result.stderr)


if __name__ == "__main__":
    unittest.main()
