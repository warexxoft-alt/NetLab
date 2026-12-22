"""Custom graph-routing teaching simulator, not a RIP/OSPF implementation."""
import csv,heapq,math
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def edges():return [(r['source'],r['target'],int(r['cost'])) for r in csv.DictReader((R/'datasets/ch10_edges.csv').open()) if int(r['active'])]
def shortest(es,start='R1'):
 graph={n:[] for e in es for n in e[:2]}
 for a,b,c in es:graph[a].append((b,c));graph[b].append((a,c))
 dist={x:math.inf for x in graph};dist[start]=0;prev={};heap=[(0,start)];events=[]
 while heap:
  d,u=heapq.heappop(heap)
  if d!=dist[u]:continue
  events.append(dict(settle=u,cost=d))
  for v,c in graph[u]:
   if d+c<dist[v]:dist[v]=d+c;prev[v]=u;heapq.heappush(heap,(d+c,v))
 target='R4';path=[]
 if dist[target]<math.inf:
  at=target
  while at!=start:path.append(at);at=prev[at]
  path.append(start);path.reverse()
 return dict(distances=dist,path=path,cost=dist[target],events=events)
def distance_vector(es):
 ns=sorted({n for e in es for n in e[:2]});adj={n:{} for n in ns}
 for a,b,c in es:adj[a][b]=c;adj[b][a]=c
 ds={n:{t:0 if n==t else math.inf for t in ns} for n in ns};history=[]
 for round_no in range(len(ns)+1):
  history.append(dict(round=round_no,R1_to_R4=None if math.isinf(ds['R1']['R4']) else ds['R1']['R4']))
  new={n:dict(row) for n,row in ds.items()}
  for n in ns:
   for t in ns:
    for v,c in adj[n].items():new[n][t]=min(new[n][t],c+ds[v][t])
  if new==ds:break
  ds=new
 return dict(history=history,final=ds)
def route_report():
 es=edges();failed=[e for e in es if set(e[:2])!={'R2','R4'}]
 return dict(baseline=shortest(es),after_R2_R4_failure=shortest(failed),distance_vector=distance_vector(es),scope='Static nonnegative undirected costs; synchronous DV; no protocol timers/packets/OSPF adjacency or measured device convergence')
if __name__=='__main__':
 import json
 print(json.dumps(route_report(),indent=2))
