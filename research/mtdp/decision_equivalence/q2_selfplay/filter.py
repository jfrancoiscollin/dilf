"""Lineage and structural exclusion pass; no reference scores are loaded."""
from collections import Counter, defaultdict
from pathlib import Path
import gzip, hashlib, json, sys

from research.mtdp.r2_exact_census import MANIFESTS, pilot
from research.mtdp.decision_equivalence.fmjd_fen import canonical_fen

P=range(24,91,6)
HISTORICAL="5cb424740ca8b3c1629b81a7add1b71420f9842cc8d321e82ef7ec926932fcb7"
SUPPLEMENT="3d3a5dd6326b6815541b402b451c6273917252dc9955a9cefe88b8341b7ce1f8"
UNION="9db87b4e41804e95e0a376a6bef465d93b448f50698a53da237cc9bfd1f29f2a"

def digest(data):
    return hashlib.sha256(data).hexdigest()

def canon(obj):
    return json.dumps(obj,separators=(",",":"),sort_keys=True)

def auth(path,sha):
    b=path.read_bytes()
    if digest(b)!=sha: raise ValueError(f"unverified {path}")
    return b

def historical(cache,supp):
    d=json.loads(auth(cache,HISTORICAL))
    if not d["known_four_reserved_sources_accounted_for"]: raise ValueError("reserved events not covered")
    aux=[json.loads(line)["fen"] for line in auth(supp,SUPPLEMENT).splitlines()]
    all_fens={canonical_fen(f) for f in d["confirmed_fens"]} | {canonical_fen(f) for f in aux}
    if len(all_fens)!=455582 or digest("\n".join(sorted(all_fens)).encode())!=UNION:
        raise ValueError("historical union drift")
    return {pilot.fen_key(f) for f in all_fens},set(d["fingerprints"])

def r2_overlap(base, keys):
    hits=set()
    counts={}
    for group, mh in MANIFESTS.items():
        root=base/group
        d=json.loads(auth(root/"manifest.json",mh))
        counts[group]=dict(files=0,rows=0)
        for o in d["objects"]:
            fmt=o["format"]
            if fmt not in pilot.POSITION_TYPES:continue
            p=pilot._path(root,o["path"])
            if p.stat().st_size!=o["stored_bytes"] or pilot._digest_file(p)!=o["stored_sha256"]:
                raise ValueError("source mismatch")
            n=o["record_count"]
            if fmt=="jnnw":
                # Header and framing match frozen pilot; first 33 bytes are
                # exactly its board key. Score/WDL bytes are not interpreted.
                h=hashlib.sha256()
                with gzip.open(p,"rb") as f:
                    header=f.read(8)
                    if header!=pilot.HEADER.pack(b"JNNW",n):raise ValueError("unexpected header")
                    h.update(header)
                    rem=n
                    while rem:
                        size=min(rem,65536)*pilot.RECORD.size
                        buf=f.read(size)
                        if len(buf)!=size:raise ValueError("truncated source")
                        h.update(buf)
                        for i in range(0,size,pilot.RECORD.size):
                            k=buf[i:i+33]
                            if k in keys:hits.add(k)
                        rem-=size//pilot.RECORD.size
                    if f.read(1):raise ValueError("trailing data")
                if 8+n*pilot.RECORD.size!=o["uncompressed_bytes"] or h.hexdigest()!=o["uncompressed_sha256"]:
                    raise ValueError("uncompressed data check")
            else:
                def check(key,wdl,err):
                    if err:raise ValueError(err)
                    if key in keys:hits.add(key)
                if pilot._scan_fen(p,o,n,check)!=n: raise ValueError("FEN traversal")
            counts[group]["files"]+=1
            counts[group]["rows"]+=n
        print(group,counts[group],flush=True)
    if sum(x["files"] for x in counts.values())!=96 or sum(x["rows"] for x in counts.values())!=30160183:
        raise ValueError("R2 inventory")
    return hits,counts

def main(folder,base,supp):
    source=folder/"games.jsonl"
    raw=[json.loads(x) for x in source.read_text().splitlines()]
    old,trajectories=historical(folder/"historical-cache.json",supp)
    sets=defaultdict(set)
    fam=defaultdict(set)
    all_trajectories={r["trajectory_sha256"] for r in raw}
    if len(raw)!=256 or len({r["id"] for r in raw})!=256 or len(all_trajectories)!=256:
        raise ValueError("corpus IDs")
    boards={}
    for r in raw:
        k=[pilot.fen_key(f) for f in r["fens"]]
        boards[r["id"]]=k
        sets[r["partition"]].update(k)
        fam[r["partition"]].add(r["opening_family_sha256"])
    if not fam["reference"].isdisjoint(fam["test"]):raise ValueError("opening leak")
    overlaps=sets["reference"] & sets["test"]
    potential={boards[r["id"]][i] for r in raw for i in P if i<len(r["moves"])}
    hits,inventory=r2_overlap(base,potential)
    stats=defaultdict(Counter)
    keep=defaultdict(set)
    kept_games=defaultdict(set)
    kept_openings=defaultdict(set)
    kept_families=defaultdict(set)
    ledger=[]
    kept=[]
    for r in raw:
        part=r["partition"]
        stats[part]["generated_games"]+=1
        duplicate=r["trajectory_sha256"] in trajectories
        stats[part]["historical_trajectory_collisions"]+=duplicate
        for ply in P:
            if ply>=len(r["moves"]):continue
            stats[part]["candidate_positions"]+=1
            k=boards[r["id"]][ply]
            row=dict(game_id=r["id"], partition=part,opening_id=r["opening_id"],
                     opening_family_sha256=r["opening_family_sha256"],ply=ply,fen=r["fens"][ply])
            reason=next((cause for flag,cause in (
                (duplicate,"historical_trajectory"),(k in old,"historical_fen"),
                (k in hits,"r2_fen"),(k in overlaps,"cross_partition_fen"),
                (k in keep[part],"duplicate_within_partition")) if flag),"kept")
            stats[part][reason]+=1
            ledger.append({**row,"disposition":reason})
            if reason=="kept":
                kept.append(row)
                keep[part].add(k)
                kept_games[part].add(r["id"])
                kept_openings[part].add(r["opening_id"])
                kept_families[part].add(r["opening_family_sha256"])
    if not keep["reference"].isdisjoint(sets["test"]) or not keep["test"].isdisjoint(sets["reference"]):
        raise ValueError("partition leak")
    for p in ("reference","test"):
        stats[p].update(games_with_retained_positions=len(kept_games[p]),
                        paired_openings_with_retained_positions=len(kept_openings[p]),
                        opening_families_with_retained_positions=len(kept_families[p]))
    def write(name,rows):
        p=folder/name
        p.write_text("".join(canon(row)+"\n" for row in rows))
        return digest(p.read_bytes())
    hashes={n:digest((folder/n).read_bytes()) for n in ("games.jsonl","PROTOCOL.md","generate.py","filter.py")}
    hashes["targets.jsonl"]=write("targets.jsonl",kept)
    hashes["exclusions.jsonl"]=write("exclusions.jsonl",ledger)
    receipt=dict(schema="mtdp.q2.synthetic_pre_score_cohort.v1",games=256,
                 trajectory_plies=sum(len(r["moves"]) for r in raw),
                 endings=Counter(r["stop"] for r in raw), partitions=stats,frozen_targets=len(kept),
                 historical_fen_count=len(old),known_reserved_events=["fFgE7oED","P1RUlfJc","s7ahYqL4","D9PF2OSW"],
                 complete_historical_exclusion_registry=False,
                 historical_cache_sha256=HISTORICAL,historical_supplement_sha256=SUPPLEMENT,
                 historical_union_sha256=UNION, historical_trajectory_count=len(trajectories),
                 r2_manifest_sha256=MANIFESTS,r2_rows_checked=inventory,r2_candidate_keys_overlapping=len(hits),
                 reference_scores_computed=False, corpus_scope="new synthetic games; not human validation",
                 file_sha256=hashes)
    (folder/"receipt.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n")
    print(json.dumps(receipt,sort_keys=True))

if __name__=="__main__":
    main(*(Path(x) for x in sys.argv[1:]))
