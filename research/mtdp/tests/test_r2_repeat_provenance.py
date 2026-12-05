import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import zlib

from research.mtdp.r2_repeat_provenance import FAMILIES, aggregate, family, map_families, top_bounds


class TestProvenance(unittest.TestCase):
    def test_exact_membership_ties_and_exclusion(self):
        rows = [("a",0),("a",1),("a",3),("a",3),
                ("b",0),("b",1),("c",0),("c",5),("c",5),
                ("d",1),("d",1),("e",0),("e",2),("f",3),("f",4)]
        labels = [FAMILIES[1],FAMILIES[1],FAMILIES[2],FAMILIES[3],FAMILIES[4],None]
        sources = [dict(accepted=sum(i==j for _,j in rows), derived=label is None,
                        snapshot="fixture",path=str(i)) for i,label in enumerate(labels)]
        with TemporaryDirectory() as d:
            paths = [Path(d)/str(i) for i in range(3)]
            for p in paths: p.touch()
            for letter,i in rows:
                key = letter.encode() * 33
                with paths[zlib.crc32(key)%3].open("ab") as stream:
                    stream.write(key + bytes([i]))
            got = aggregate(paths,sources,labels,2,1)
        self.assertEqual(got["histogram"], {1:1,2:4,4:1})
        self.assertEqual((got["above_cutoff"],got["at_cutoff"],got["top_keys"]),(1,4,2))
        self.assertEqual(got["different_files"], dict(above=1,at=3,top_bounds=[1,2]))
        self.assertEqual(got["different_families"], dict(above=1,at=2,top_bounds=[1,2]))
        self.assertEqual(got["both_snapshots"], dict(above=1,at=0,top_bounds=[1,1]))
        self.assertEqual(got["all_cross_snapshot_keys"], 1)

    def test_mandatory_tied_cases(self):
        self.assertEqual(top_bounds(3,8,10,5),[6,8])
        self.assertEqual(top_bounds(3,8,10,0),[3,3])
        self.assertEqual(top_bounds(3,8,10,10),[11,11])

    def test_unknown_alias_fails_closed(self):
        with self.assertRaisesRegex(ValueError,"unclassified"):
            family("2026-11-21","pause/jass-20260922/runs/unknown/e.fen")
        self.assertEqual(family("recovered-2026-06-20","jobs/results/cpx62-0393-corpus-d10/artefacts/p"),
                         FAMILIES[4])

    def test_manifest_aliases_not_counted_as_separate_sources(self):
        snapshot = "2026-11-21"
        source = dict(derived=False, snapshot=snapshot, path="objects/file")
        with TemporaryDirectory() as d:
            base = Path(d)
            root = base / snapshot
            root.mkdir()
            rows = [
                dict(object_path=source["path"], r2_key="inputs/t1bis-adj-g1/v1/data"),
                dict(object_path=source["path"], r2_key="inputs/t1bis-adj-g1/fork/data"),
            ]
            def manifest(rows):
                raw = json.dumps(dict(sources=rows)).encode()
                (root / "manifest.json").write_bytes(raw)
                return {snapshot: hashlib.sha256(raw).hexdigest()}
            with patch("research.mtdp.r2_repeat_provenance.census.MANIFESTS", manifest(rows)):
                self.assertEqual(map_families(base,[source]), [FAMILIES[0]])
            rows.append(dict(object_path=source["path"], r2_key=
                             "pause/jass-20260922/runs/home-0977-l3-pure-turnover1to1-train-v1/data"))
            with patch("research.mtdp.r2_repeat_provenance.census.MANIFESTS", manifest(rows)):
                with self.assertRaisesRegex(ValueError, "ambiguous"):
                    map_families(base,[source])
