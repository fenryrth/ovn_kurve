import unittest

from ovn_script import (
    OvnSektion,
    calculate_ramp_rate,
    hours_to_minutes,
    is_valid_filename,
    parse_float,
    serialize_schedule,
)


class OvnScriptTests(unittest.TestCase):
    def test_heating_ramp_rate_is_whole_number(self):
        self.assertEqual(calculate_ramp_rate(20, 150, 2), 65)

    def test_cooling_ramp_rate_is_positive(self):
        self.assertEqual(calculate_ramp_rate(600, 500, 1), 100)

    def test_ramp_rate_rounds_to_nearest_whole_number(self):
        self.assertEqual(calculate_ramp_rate(20, 151, 2), 66)

    def test_ramp_time_must_be_positive(self):
        with self.assertRaises(ValueError):
            calculate_ramp_rate(20, 150, 0)

    def test_hours_are_converted_to_whole_minutes(self):
        self.assertEqual(hours_to_minutes(1.5), 90)
        self.assertEqual(hours_to_minutes(1.333), 80)

    def test_danish_decimal_comma_is_accepted(self):
        self.assertEqual(parse_float("2,5"), 2.5)

    def test_schedule_contains_only_whole_numbers(self):
        schedule = [
            OvnSektion(65, 150, 60, "Test"),
            OvnSektion(100, 80, 30, "Test"),
        ]
        self.assertEqual(serialize_schedule(schedule), "65\n150\n60\n100\n80\n30\n")

    def test_filename_must_not_have_extension_or_path(self):
        self.assertTrue(is_valid_filename("min_ovnstyring"))
        self.assertFalse(is_valid_filename("min_ovnstyring.txt"))
        self.assertFalse(is_valid_filename("kurver/min_ovnstyring"))
        self.assertFalse(is_valid_filename(""))


if __name__ == "__main__":
    unittest.main()
