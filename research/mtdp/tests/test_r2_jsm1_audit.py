from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from research.mtdp.r2_jsm1_audit import HEADER, META, RUN, audit_meta, choose_pair


class JSM1AuditTests(unittest.TestCase):
    def write(self, records, trailing=b""):
        d = TemporaryDirectory()
        self.addCleanup(d.cleanup)
        p = Path(d.name)/"test.jsm"
        p.write_bytes(HEADER.pack(b"JSM1",len(records))+
                      b"".join(META.pack(*row) for row in records)+trailing)
        return p

    def test_correct_distinct_ids_and_inconsistency_detection(self):
        p = self.write([(1,4,0),(1,4,0),(1,5,0),(2,5,1)])
        d = audit_meta(p,4)
        self.assertEqual(d["distinct_game_ids"],2)
        self.assertEqual(d["distinct_opening_ids"],2)
        self.assertEqual(d["game_ids_with_multiple_opening_or_seed_labels"],1)
        self.assertEqual(d["seeded"],{0:3,1:1})

    def test_reject_invalid_seeded(self):
        with self.assertRaisesRegex(ValueError,"seeded"):
            audit_meta(self.write([(1,2,2)]),1)

    def test_reject_trailing_bytes_or_wrong_count(self):
        with self.assertRaisesRegex(ValueError,"frame mismatch"):
            audit_meta(self.write([(1,2,0)],b"x"),1)
        with self.assertRaisesRegex(ValueError,"frame mismatch"):
            audit_meta(self.write([(1,2,0)]),2)

    def test_exact_pair_aliases(self):
        stem="source/a"
        data=dict(format="jnnw",record_count=3)
        meta=dict(format="jsm1",record_count=3)
        objs={"a-data":data,"a-meta":meta}
        aliases={RUN+stem+".jnnw.gz":["a-data"],RUN+stem+".jsm.gz":["a-meta"],
                 RUN+stem+".jsm":["a-meta"]}
        self.assertEqual(choose_pair("a",stem,aliases,objs),(data,meta))
        aliases[RUN+stem+".jsm"].append("different-meta")
        with self.assertRaisesRegex(ValueError,"ambiguous"):
            choose_pair("a",stem,aliases,objs)
