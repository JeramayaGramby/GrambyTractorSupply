import random
import string
import unittest
from datetime import datetime, timedelta
from qrgenerator import generate_pallet_qr, generate_item_qr

# ── Lookup tables (from qrgenerator.py docstring) ──────────────────────────────

BRAND_CODES = ["MW", "DW", "RY", "MK", "BO", "RD", "CM", "KB", "PC", "MT",
               "SK", "BD", "EG", "GW", "HQ", "ST", "EC"]

TOOL_CODES  = ["DR", "IM", "HD", "CS", "RS", "MS", "TS", "GR", "SD", "RT",
               "PL", "JS", "NG", "SG", "AC", "PW", "CH", "LB", "HT", "ST",
               "HG", "RO", "OT", "SV", "FT", "SB", "LM", "AG", "JK"]

# ── Helpers ─────────────────────────────────────────────────────────────────────

def random_pallet_id() -> str:
    """Non-empty alphanumeric pallet ID."""
    length = random.randint(4, 12)
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=length))

def random_item_count() -> int:
    """Integer in [1, 999]."""
    return random.randint(1, 999)

def random_item_number() -> int:
    """Integer in [1, 999]."""
    return random.randint(1, 999)

def random_intake_date_str() -> str:
    """Valid date string in the format %Y_%m_%d_%H_%M_%S."""
    base = datetime(2020, 1, 1)
    offset = timedelta(days=random.randint(0, 2000),
                       hours=random.randint(0, 23),
                       minutes=random.randint(0, 59),
                       seconds=random.randint(0, 59))
    return (base + offset).strftime("%Y_%m_%d_%H_%M_%S")

def random_intake_date_obj() -> datetime:
    """Valid datetime object."""
    base = datetime(2020, 1, 1)
    offset = timedelta(days=random.randint(0, 2000),
                       hours=random.randint(0, 23),
                       minutes=random.randint(0, 59),
                       seconds=random.randint(0, 59))
    return base + offset

def random_tool_code() -> str:
    """Valid 4-character tool code: 2-char brand + 2-char tool."""
    return random.choice(BRAND_CODES) + random.choice(TOOL_CODES)


# ── Test cases ──────────────────────────────────────────────────────────────────

class TestGeneratePalletQR(unittest.TestCase):

    def _assert_success(self, result, pallet_id, item_count, intake_date):
        """Re-usable assertions for a valid pallet QR result."""
        self.assertIsNotNone(result["payload"],
                             "payload should not be None on success")
        self.assertIsNotNone(result["file"],
                             "file should not be None on success")
        self.assertIn(f"P:{pallet_id}",  result["payload"])
        self.assertIn(f"C:{item_count}", result["payload"])
        self.assertIn(f"D:{intake_date}", result["payload"])
        self.assertTrue(result["payload"].startswith("PL|"))

    # -- valid inputs (string date) --

    def test_valid_string_date_random(self):
        for _ in range(10):
            pid   = random_pallet_id()
            count = random_item_count()
            date  = random_intake_date_str()
            with self.subTest(pallet_id=pid, item_count=count, intake_date=date):
                result = generate_pallet_qr(pid, count, date)
                self._assert_success(result, pid, count, date)

    def test_valid_datetime_object_random(self):
        for _ in range(10):
            pid   = random_pallet_id()
            count = random_item_count()
            date  = random_intake_date_obj()
            with self.subTest(pallet_id=pid, item_count=count, intake_date=date):
                result = generate_pallet_qr(pid, count, date)
                self.assertIsNotNone(result["payload"])
                self.assertIsNotNone(result["file"])
                self.assertTrue(result["payload"].startswith("PL|"))

    # -- boundary: item_count = 1 and item_count = 999 --

    def test_item_count_boundary(self):
        for boundary in (1, 999):
            pid  = random_pallet_id()
            date = random_intake_date_str()
            with self.subTest(item_count=boundary):
                result = generate_pallet_qr(pid, boundary, date)
                self._assert_success(result, pid, boundary, date)

    # -- invalid: empty pallet_id --

    def test_empty_pallet_id_returns_none(self):
        result = generate_pallet_qr("", random_item_count(), random_intake_date_str())
        self.assertIsNone(result["payload"])
        self.assertIsNone(result["file"])

    # -- invalid: item_count out of range --

    def test_item_count_zero_returns_none(self):
        result = generate_pallet_qr(random_pallet_id(), 0, random_intake_date_str())
        self.assertIsNone(result["payload"])
        self.assertIsNone(result["file"])

    def test_item_count_over_limit_returns_none(self):
        result = generate_pallet_qr(random_pallet_id(), 1000, random_intake_date_str())
        self.assertIsNone(result["payload"])
        self.assertIsNone(result["file"])

    # -- invalid: bad date string format --

    def test_invalid_date_format_returns_none(self):
        bad_dates = ["2024-01-01", "01/01/2024", "not-a-date", ""]
        for bad in bad_dates:
            with self.subTest(intake_date=bad):
                result = generate_pallet_qr(random_pallet_id(), random_item_count(), bad)
                self.assertIsNone(result["payload"])
                self.assertIsNone(result["file"])


class TestGenerateItemQR(unittest.TestCase):

    def _assert_success(self, result, tool_code, pallet_id, item_number):
        """Re-usable assertions for a valid item QR result."""
        self.assertIsNotNone(result["item_id"],  "item_id should not be None on success")
        self.assertIsNotNone(result["payload"],  "payload should not be None on success")
        self.assertIsNotNone(result["file"],     "file should not be None on success")
        self.assertIn(f"T:{tool_code}",            result["payload"])
        self.assertIn(f"P:{pallet_id}",            result["payload"])
        self.assertIn(f"I:{item_number:03d}",      result["payload"])
        self.assertTrue(result["payload"].startswith("IT|"))
        expected_item_id = f"{pallet_id}-{item_number:03d}"
        self.assertEqual(result["item_id"], expected_item_id)

    # -- valid inputs --

    def test_valid_inputs_random(self):
        for _ in range(10):
            tc  = random_tool_code()
            pid = random_pallet_id()
            num = random_item_number()
            with self.subTest(tool_code=tc, pallet_id=pid, item_number=num):
                result = generate_item_qr(tc, pid, num)
                self._assert_success(result, tc, pid, num)

    # -- boundary: item_number = 1 and item_number = 999 --

    def test_item_number_boundary(self):
        for boundary in (1, 999):
            tc  = random_tool_code()
            pid = random_pallet_id()
            with self.subTest(item_number=boundary):
                result = generate_item_qr(tc, pid, boundary)
                self._assert_success(result, tc, pid, boundary)

    # -- invalid: item_number out of range --

    def test_item_number_zero_returns_none(self):
        result = generate_item_qr(random_tool_code(), random_pallet_id(), 0)
        self.assertIsNone(result["item_id"])
        self.assertIsNone(result["payload"])
        self.assertIsNone(result["file"])

    def test_item_number_over_limit_returns_none(self):
        result = generate_item_qr(random_tool_code(), random_pallet_id(), 1000)
        self.assertIsNone(result["item_id"])
        self.assertIsNone(result["payload"])
        self.assertIsNone(result["file"])

    # -- invalid: empty pallet_id --

    def test_empty_pallet_id_returns_none(self):
        result = generate_item_qr(random_tool_code(), "", random_item_number())
        self.assertIsNone(result["item_id"])
        self.assertIsNone(result["payload"])
        self.assertIsNone(result["file"])

    # -- invalid: tool_code wrong length --

    def test_tool_code_wrong_length_returns_none(self):
        bad_codes = ["M", "MW", "MWD", "MWDRA", ""]
        for bad in bad_codes:
            with self.subTest(tool_code=bad):
                result = generate_item_qr(bad, random_pallet_id(), random_item_number())
                self.assertIsNone(result["item_id"])
                self.assertIsNone(result["payload"])
                self.assertIsNone(result["file"])

    # -- invalid: non-string tool_code --

    def test_tool_code_non_string_returns_none(self):
        bad_codes = [1234, None, ["MW", "DR"], 3.14]
        for bad in bad_codes:
            with self.subTest(tool_code=bad):
                result = generate_item_qr(bad, random_pallet_id(), random_item_number())
                self.assertIsNone(result["item_id"])
                self.assertIsNone(result["payload"])
                self.assertIsNone(result["file"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
