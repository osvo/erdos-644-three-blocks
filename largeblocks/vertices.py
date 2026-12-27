"""Enumerate the local polytope vertices by exact rational elimination."""
from itertools import combinations
from fractions import Fraction as F
from math import lcm
A=[(1,0,0,0,1),(-1,1,0,0,0),(0,-1,1,0,0),(0,0,-1,0,0),(0,0,0,-1,0),(0,0,0,1,1),(1,1,1,1,2),(2,2,0,1,3),(3,2,1,1,4)]
def solve(L):
 a=[list(map(F,row)) for row in L]
 for i in range(4):
  j=next((j for j in range(i,4) if a[j][i]),None)
  if j is None:return ()
  a[i],a[j]=a[j],a[i];a[i]=[x/a[i][i] for x in a[i]]
  for j in range(4):
   if i!=j:a[j]=[x-a[j][i]*y for x,y in zip(a[j],a[i])]
 return tuple(r[4] for r in a)
def feasible(x):
 return x and all(sum(a*b for a,b in zip(x,r))<=r[4] for r in A)
if not __debug__:
    raise SystemExit("Run with assertions enabled.")
V={p for a in combinations(A,4) if feasible(p:=solve(a))}
assert len(V)==12
for p in sorted(V):
 d=lcm(*(x.denominator for x in p));x,y,z,c=[int(u*d) for u in p]
 q=max(0,2*(x+y+z)-3*d+c)
 U=[min(d-u,F(2*d-u-v-c,2))for u,v in [(x,y),(x,z),(y,z)]]
 L=[max(0,q-v) for u,v in [(x,y),(x,z),(y,z)]]
 assert all(a<=b for a,b in zip(L,U)) and sum(L)<=q<=sum(U) and q+c<=d
 assert sum(U)>q or c==0
 print(d,x,y,z,c,'Q',q,'L',L,'U',[str(a) for a in U])
