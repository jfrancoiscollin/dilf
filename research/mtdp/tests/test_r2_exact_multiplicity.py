from pathlib import Path
import tempfile
import unittest
import zlib

from research.mtdp import r2_exact_census as census


def board(bits, side):
    return bits.to_bytes(32, "little") + bytes([side])


class TestR2Multiplicities(unittest.TestCase):
    def write_buckets(self, rows):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        buckets = [Path(d.name) / str(i) for i in range(4)]
        for p in buckets:
            p.touch()
        for key, source in rows:
            with buckets[zlib.crc32(key) % 4].open("ab") as out:
                out.write(key + bytes([source]))
        return buckets

    def test_exact_key_and_source_exclusion(self):
        a, b, c = board(3, 0), board(3, 1), board(8, 0)
        derived_only = board(4, 0)
        buckets = self.write_buckets([(a,0), (a,0), (a,1), (a,2), (b,0), (c,1), (derived_only,2)])
        sources = [dict(accepted=3,derived=False,snapshot="2026-11-21"),
                   dict(accepted=2,derived=False,snapshot="recovered-2026-06-20"),
                   dict(accepted=2,derived=True,snapshot="2026-11-21")]
        out = census.aggregate_multiplicities(buckets, sources)
        self.assertEqual(out["histogram"], {1:2, 3:1})
        self.assertEqual(out["histogram_by_piece_count"], {1:{1:1}, 2:{1:1, 3:1}})
        self.assertEqual((out["accepted"],out["unique"],out["excess"],out["excluded_observations"]), (5,3,2,2))
        self.assertEqual(out["top_one_percent"]["excess_share"], 1.0)
        old = census.aggregate(buckets, sources)
        self.assertEqual((old["accepted"],old["unique"],old["unique_without_three_derived"]), (7,4,3))
        self.assertEqual(census.aggregate_multiplicities(buckets,sources),out)

    def test_top_cutoff_selects_only_required_number_at_tie(self):
        self.assertEqual(census.top_one_percent({1:99,2:2,3:1}),
                         dict(keys=2,excess=3,cutoff_multiplicity=2,keys_at_cutoff=1,excess_share=.75))

    def test_no_repeats_has_no_share(self):
        self.assertIsNone(census.top_one_percent({1:8})["excess_share"])
        self.assertEqual(census.top_one_percent({})["keys"], 0)

    def test_reject_partial_rows(self):
        buckets = self.write_buckets([])
        buckets[0].write_bytes(b"partial")
        with self.assertRaisesRegex(ValueError, "partial bucket row"):
            census.aggregate_multiplicities(buckets, [])

    def test_reject_wrong_source_count(self):
        buckets = self.write_buckets([(board(3,0),0)])
        with self.assertRaisesRegex(ValueError, "source totals"):
            census.aggregate_multiplicities(buckets, [dict(accepted=2,derived=False)])

    def test_reject_unknown_source(self):
        buckets = self.write_buckets([(board(3,0),2)])
        with self.assertRaisesRegex(ValueError, "source index"):
            census.aggregate_multiplicities(buckets, [dict(accepted=0,derived=False)])
