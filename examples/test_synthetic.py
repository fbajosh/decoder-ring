"""Run with python3 -m unittest discover -s examples -v."""

import unittest
from synthetic import assemble, decode, example_body, notifications


class Examples(unittest.TestCase):
    def test_field_values_and_ring_epoch(self):
        self.assertEqual(decode(example_body()), [
            ("spot_bpm", 946684800, 72),
            ("spot_bpm", 946685400, 79),
            ("skin_c", 946684800, 33.5),
            ("thermal_bpm", 946684800, 71),
            ("thermal_rri", 946684800, 845),
        ])

    def test_fragment_boundaries(self):
        data = example_body()
        for size in range(1, len(data) + 2):
            with self.subTest(size=size):
                self.assertEqual(assemble(notifications(data, size)), data)

    def test_second_flag_from_independent_hex_vector(self):
        # Ring second 1, BPM 80, alternate suffix.
        packet = bytes.fromhex(
            "0a 00 1f000000 05 01000000 01 01000000 02 01000000 03 00000000 "
            "20 50 21 50 22 50 23 01 25 44 53")
        self.assertEqual(decode(packet), [("spot_bpm", 1, 80)])

    def test_incomplete_or_duplicate_transfer(self):
        p = list(notifications(example_body()))
        for bad in ([], p[1:], p[:-1], p[:2] + p[3:], p[:2] + p[1:], p + p):
            with self.assertRaises(ValueError):
                assemble(bad)

    def test_incomplete_or_ambiguous_records(self):
        data = example_body()
        for bad in (data[:-1], data[:37], data + b"\xff",
                    b"\x0a\x02" + data[2:], data.replace(b"\xa6\x0b", b"\xa6\x0a")):
            with self.assertRaises(ValueError):
                decode(bad)

    def test_empty_transfer(self):
        self.assertEqual(decode(assemble(notifications(b""))), [])


if __name__ == "__main__":
    unittest.main()
