# MTDP — Effacement logique exact de la table de transposition (26/12/2026)

## Théorème

Considérons une table par grappes de 4 entrées de 16 octets, vieillissement de remplacement indépendant (6 bits). L'état logique d'une grappe i est sa grappe physique si stamp[i]=epoch, et la grappe vide canonique autrement. Invariant : pour chaque grappe, cet état logique est exactement celui de la table physiquement remise à zéro, et le compteur de remplacement est identique. Initialisation : stamps=0, epoch=1. Clear : incrémenter epoch et remettre génération=0 ; au débordement (16 bits), remettre seulement tous les stamps à 0 et epoch=1. Le resize réinitialise également les stamps. Probe stale : miss, sans accès à la grappe. Store stale : remettre la grappe à TTCluster{} avant le choix de remplacement, puis marquer stamp=epoch. Toutes les règles originales (clé exacte, bound None, protection profondeur, âge, ordre et égalité de priorités) sont inchangées. Par induction sur la séquence de clear/resize/new_search/probe/store, l'invariant est préservé ; tout search déterministe mono-thread qui observe seulement cette interface retrouve mêmes coups, scores et compteurs de nœuds, indépendamment de collisions Zobrist déjà présentes dans le modèle. Pas une garantie sous accès concurrents non synchronisés, limite de temps, changement de règle TT/horizon. Ne pas utiliser l'âge de remplacement comme époque, car sa sémantique et son rollover sont différents.

Coût : 2 octets par grappe de 64 (3,125 %, 512 KiB pour 16 MiB de données TT), clear O(1) hors rollover, O(C) sur les seuls stamps toutes les 65 535 remises à zéro, store initialise au plus une fois par grappe touchée/époque. Probe a un accès stamp supplémentaire et le prefetch est doublé. Le bénéfice réel doit inclure ce coût. 

## Contrôles

- Modèle abstrait 200 essais×2000 opérations, 64 grappes et 4 slots, epoch volontairement limité à 7 : 25 600 000 comparaisons d'état logique, 2 732 rollovers forcés, zéro divergence. Ce modèle simplifié n'est pas le vrai moteur ; sa politique de remplacement diffère.
- Test natif même trace aléatoire seed 20270165, 1 500 000 opérations, une seule grappe pour provoquer les collisions. 187 076 clears (>2 rollovers uint16), 657 034 probes, 107 824 hits, 562 055 stores ; digest déterministe des observations 7743378928077316135 identique. Premier essai de compilation du témoin échoué (mauvais header de test, ABI incompatible), corrigé par include explicite de tt.hpp du témoin. Aucun échec des tests compilés avec leur propre header.
- Deux binaires entièrement recompilés au même moment à partir du même snapshot source, mêmes flags -O3 -march=x86-64-v3, mêmes poids CURRICULUM, search_tt_cert (mode20 égalité de profondeur), seul diff TT ci-dessous. AMD EPYC 7763, core4, 3 tours croisés alternant ordre des bras. 56 ouvertures existantes (36 holdout, 20 gate), 40 calmes non finales numériques pour bras sélection H4→H8 au seuil 44. C'est un test de coût et de fidélité du nouveau mécanisme sur corpus déjà connu, pas un nouvel échantillon de généralisation du modèle. Tous résultats comparés aux traces de référence antérieures. Temps mural par racine incluant préparation, échanges processus, clear et recherche ; CPU chronométré à l'intérieur de search (exclut clear). Ne pas extrapoler à l'entraînement complet ni à Elo.

| Protocole | Traces appariées | Nœuds identiques | Temps témoin s | Temps époque s | Gain |
|---|---:|---:|---:|---:|---:|
| Complet 56×3 | 1701 | 57 378 345 | 16,763 | 11,303 | 32,57 % |
| Sélectif 40×3 | 2202 | 40 906 428 | 13,341 | 7,485 | 43,90 % |

Gains muraux par tour complet 32,25/32,38/33,07 % ; sélectif 42,26/42,58/46,61 %. Temps CPU interne −9,04 % et −7,90 % respectivement. 3 903 traces identiques (meilleur coup, score, profondeur, nœuds, arrêt). Le premier passage avec ancien binaire témoin donnait −31,47/−44,74 % ; le tableau ci-dessus retient la recompilation contrôlée.

SHA256 traces JSONL : ad734a8e817f1a3d3e6b805d3dda9fd375fd6382ddb22d16282d36b5300686f0. Résultats agrégés : 
```json
{
  "False": {
    "positions": 56,
    "traces": 1701,
    "nodes": 57378345,
    "wall": {
      "totals": [
        16.763377293000644,
        11.303021670000476
      ],
      "savings_pct": 32.57312370628368,
      "round_savings_pct": [
        32.25470215845642,
        32.37529446649483,
        33.07390572903589
      ]
    },
    "search_cpu_ms": {
      "totals": [
        11841.299,
        10771.297
      ],
      "savings_pct": 9.036187668261741,
      "round_savings_pct": [
        8.342600180735593,
        8.96298816158514,
        9.77838238378883
      ]
    }
  },
  "True": {
    "positions": 40,
    "traces": 2202,
    "nodes": 40906428,
    "wall": {
      "totals": [
        13.340544297999372,
        7.484582852999438
      ],
      "savings_pct": 43.8959709153556,
      "round_savings_pct": [
        42.25567856802307,
        42.580834649838984,
        46.608805035930025
      ]
    },
    "search_cpu_ms": {
      "totals": [
        7688.735,
        7080.977
      ],
      "savings_pct": 7.904525256755502,
      "round_savings_pct": [
        4.888476826923426,
        6.632651834083092,
        11.870156187923609
      ]
    }
  }
}
```

Aucun changement production ni poids. Prochaine étape : confirmer sur lot score-blind nouveau et sur PC après pipeline 256k (ne pas interrompre). Mesurer labels complets H4/6/8 et sélection au même regret tronqué, validation de la cible et coût bout-en-bout. Préserver la version actuelle comme témoin ; pas de déploiement Jass sur ce seul test.

## Diff expérimental
```diff
--- a/src/tt.hpp
+++ b/src/tt.hpp
@@ -119,6 +119,7 @@
     // latency that dominates the TT probe.
     void prefetch(ZobristHash key) const noexcept {
         __builtin_prefetch(&cluster_table_[key & mask_], 0, 1);
+        __builtin_prefetch(&stamps_[key & mask_], 0, 1);
     }
 
     // Store an entry. The cluster's four entries are scanned: an empty
@@ -136,6 +137,8 @@
     std::vector<TTCluster> cluster_table_;
     std::size_t            mask_{0};                  // cluster mask
     std::uint8_t           current_gen_{0};
+    std::vector<std::uint16_t> stamps_;
+    std::uint16_t epoch_{1};
 };
 
 }  // namespace jass
--- a/src/tt.cpp
+++ b/src/tt.cpp
@@ -20,10 +20,15 @@
     count = std::bit_floor(count);
     cluster_table_.assign(count, TTCluster{});
     mask_ = count - 1;
+    stamps_.assign(count, 0);
+    epoch_ = 1;
 }
 
 void TranspositionTable::clear() {
-    std::fill(cluster_table_.begin(), cluster_table_.end(), TTCluster{});
+    if (++epoch_ == 0) {
+        std::fill(stamps_.begin(), stamps_.end(), 0);
+        epoch_ = 1;
+    }
     current_gen_ = 0;
 }
 
@@ -32,7 +37,9 @@
 }
 
 bool TranspositionTable::probe(ZobristHash key, TTEntry& out) const noexcept {
-    const TTCluster& c = cluster_table_[key & mask_];
+    const auto index = key & mask_;
+    if (stamps_[index] != epoch_) return false;
+    const TTCluster& c = cluster_table_[index];
     for (const TTEntry& e : c.entries) {
         if (e.bound() != Bound::None && e.key == key) {
             out = e;
@@ -44,7 +51,12 @@
 
 void TranspositionTable::store(ZobristHash key, PackedMove best_move,
                                int score, int depth, Bound bound) noexcept {
-    TTCluster& c = cluster_table_[key & mask_];
+    const auto index = key & mask_;
+    TTCluster& c = cluster_table_[index];
+    if (stamps_[index] != epoch_) {
+        c = TTCluster{};
+        stamps_[index] = epoch_;
+    }
 
     // Find the destination:
     //   1. An empty slot (Bound::None) wins immediately.

```
## Test natif (compiler séparément avec les headers et tt.cpp respectifs)
```cpp
#include "tt.hpp"
#include <iostream>
#include <random>
#include <cstdint>
using namespace jass;
int main(){TranspositionTable t; t.resize_mb(0); std::mt19937_64 g(20270165); uint64_t hash=1469598103934665603ULL; auto mix=[&](uint64_t x){hash=(hash^x)*1099511628211ULL;}; size_t hits=0,probes=0,stores=0,clears=0; for(int i=0;i<1500000;i++){unsigned op=g()%16; auto key=g()%12; if(op<2){t.clear();clears++;}else if(op<3)t.new_search();else if(op<9){PackedMove m{uint8_t(g()%50),uint8_t(g()%50),uint8_t(g()%20),uint8_t(g()%2)};int s=int(g()%2001)-1000;int d=g()%63;t.store(key,m,s,d,Bound(1+g()%3));stores++;}else{TTEntry e;bool hit=t.probe(key,e);probes++;mix(hit);if(hit){hits++;mix(e.key);mix(e.score);mix(e.depth);mix(e.bound_gen);mix(e.best_move.from);mix(e.best_move.to);mix(e.best_move.num_captures);mix(e.best_move.promotes);}}mix(t.current_generation());}std::cout<<hash<<" "<<hits<<" "<<probes<<" "<<stores<<" "<<clears<<"\n";}

```
## Benchmark
Adapter les chemins au checkout expérimental et aux traces privées des rapports mtdp-game-label-holdout. Driver label_snapshot et search_tt_cert des rapports précédents.
```python
import json,subprocess,time,glob,random,statistics
from pathlib import Path
P=Path(__file__).resolve().parent; R=P.parent; BASE=R/'mtdp_recovery/scan_bench/adaptive_verify'; weights=R/'mtdp_recovery/curriculum.pjtw.raw'; paths=[P/'baseline/driver_epoch',P/'driver_epoch']
rows=[]
for cohort in ['labels_game_holdout','labels_game_gate']:
 for f in sorted((BASE/cohort).glob('labels_*.jsonl')):
  for line in f.open():rows.append(dict(json.loads(line),cohort=cohort))
rows.sort(key=lambda r:r['open_id']);assert len(rows)==len(set(r['open_id'] for r in rows))==56
class D:
 def __init__(self, path):
  self.p=subprocess.Popen(['taskset','-c','4',str(path),str(weights)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=open(P/(('baseline' if path.parent.name=='baseline' else 'epoch')+'.fair.err'),'w'),text=True,bufsize=1);assert self.p.stdout.readline().strip()=='READY'
 def send(self,s):self.p.stdin.write(s+'\n');self.p.stdin.flush();return self.p.stdout.readline().strip()
 def run(self,r,select):
  start=time.monotonic();assert self.send(f'OPEN {r["seed"]} {r["open_plies"]}')==r['open_state'];s=r['open_state']
  for mv in r['hist']:s=self.send('MOVE '+mv)
  assert s==r['state'];t=[];nodes=0;search_cpu=0
  def ev(k,d):
   nonlocal nodes,search_cpu
   w=r['arms'][k][str(d)]
   if 'terminal' in w:return None
   v=self.send(f'CHILD {r["moves"][k]} {d-1}').split();ref=w['ref'];assert v[:9]==ref[:9] and v[11]==ref[11],(r['open_id'],k,d,v,ref)
   nodes+=int(v[6]);search_cpu+=float(v[10]);t.append(v[:9]+v[11:]);return -int(v[8])
  ids=list(range(len(r['moves'])))
  if select:
   assert r['group'] in (1,2)
   q=[ev(k,4) for k in ids];assert all(x is not None for x in q);ids=[k for k in ids if max(q)-q[k]<=44]
  for k in ids:ev(k,8)
  return dict(wall=time.monotonic()-start,nodes=nodes,search_cpu_ms=search_cpu,traces=t)
 def close(self):self.send('QUIT');self.p.wait()
D0,D1=[D(p) for p in paths]
try:
 with (P/'bench-fair.jsonl').open('w',buffering=1) as out:
  # two rounds full across all 56; two rounds selective across 40 quiet >12 positions. Crossover order.
  for rnd in range(3):
   for i,r in enumerate(rows):
    for select in [False,True] if r['group'] in (1,2) and all('ref' in a['4'] and 'ref' in a['8'] for a in r['arms']) and all(abs(int(a['8']['ref'][8]))<9000 for a in r['arms']) else [False]:
     a={};order=[0,1] if (i+rnd)%2==0 else [1,0]
     for k in order:a[k]=[D0,D1][k].run(r,select)
     assert a[0]['traces']==a[1]['traces'] and a[0]['nodes']==a[1]['nodes'];out.write(json.dumps(dict(id=r['open_id'],round=rnd,select=select,result=a))+'\n')
   print('ROUND',rnd,flush=True)
finally:D0.close();D1.close()

```
