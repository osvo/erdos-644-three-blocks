"""Optional independent symbolic and Boolean checks. Run without -O."""
import sys, json, itertools, math, hashlib
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError("this optional cross-check requires assertions enabled")
import z3
import linear

V = z3.Reals('x y z h c a H C A p q i j o beta zeta v1 b0 omega psi delta E Ex lam')
x,y,z,h,c,a,H,C,A,p,q,i,j,o,beta,zeta,v1,b0,omega,psi,delta,E,Ex,lam=V
s,u,v=68-x-y,68-y-z,68-x-z
g,G=11+z-x,11+z-y
b,d=beta+b0,zeta+v1
base={}; groups={}
def rows(label, expressions):
    base.update({label+str(k):expr for k,expr in enumerate(expressions,1)})
def options(label, expressions):
    groups[label]=[[e] if not isinstance(e,list) else e for e in expressions]
rows('init',[x>=y,y>24,2*x+y<=79,g>0,g<y-24])
for name,X,l,r,n,w in [('G',x,y,h,c,a),('I',y,x,H,C,A)]:
    rows(name,[n>=X,n<=79-X-l,r<l+n-35,w<=68-X-z,r+n+w<=68,r>=0,w>=0])
    options(name+'dir',[l+z+r>55]+[[T<22,3*T<211-6*y,T<z+l-24,T<44+l-2*y] for T in [57-l-r,46-n]])
options('force',[c>2*y-22,3*(y-h)>26])
rows('F',[p>=x,p<=u+j,q<y+p-35,q-i<=s,i<=x-s,i<=x-h,o<=v,p+q+o<=68,q-i>=0,i>=0,j>=0,o>=0])
options('reservation',[j<=g,j<=g+h-s])
options('recurrence',[p>x+2,q>x-11])
options('pair',[j>y-22,[x-z+2*g+j+a+q-i>46,x-z+2*g+j+o+q-i>46]])
options('split',[x+q+j>46,i+2*j+o>35])
rows('cost',[2*E>=y-22,9*E>=18*y-445])
options('minimum',[Ex>=E,Ex>=2*y-22-x])
options('allowance',[lam>=2,lam>=2*y-22-x])
for label,X,l,r,w,g0,m,n0,a0,cost,allow in [('GI',x,y,h,a,g,H,C,A,Ex,lam),('IG',y,x,H,A,G,h,c,a,E,2),('IF',y,x,H,A,G,q,p,o,E,2)]:
    U=l+w+2*g0+r-X-24-cost
    entries=[n0-m>X-11,n0+U>46,m+a0+allow<22+U,n0+a0+allow<45]
    if label=='GI': entries += [lam<0]
    options(label,entries)
rows('tail',[beta>=0,beta<=22,zeta>=0,zeta<=x-11,b0>=0,b0<=s,v1>=0,v1<=v,
    psi>=0,psi<=b0,psi<=q-i,psi>=b0+q-i-s,
    omega>=0,omega<=zeta+v1,omega<=o+j,omega<=v1+j,omega<=o+zeta,
    omega>=zeta+j-x+11,omega>=v1+o-v,omega>=zeta+j-x+11+v1+o-v,
    delta>=0,delta<=68-p-q-o,delta<=68-b-d,x+b+d+Ex<=90,y+a+2*g+h+b+zeta>114])
options('BCEW',[d+z>46,beta+v1-x+z>35,y+2*v1-x+2*z+b0>92])
t=i+j+o
options('BEFW',[q+t-omega-psi>46,psi-i+delta+q>46,omega-i+delta+t>46,
    -i-x+delta+q-d+t-b+33>0,-omega-i-x+delta+2*q+t-b-24>0,
    -psi-i-x+delta+q-d+2*t-24>0,omega+psi-2*i+2*delta+q-d+t-b-24>0])

def vector(expr):
    kind=expr.decl().kind()
    left,right=expr.children()
    f=left-right if kind in (z3.Z3_OP_GE,z3.Z3_OP_GT) else right-left
    def at(values): return z3.simplify(z3.substitute(f,*zip(V,map(z3.RealVal,values)))).as_long()
    zero=at([0]*24)
    return [zero]+[at([int(k==j) for k in range(24)])-zero for j in range(24)],kind in (z3.Z3_OP_GT,z3.Z3_OP_LT)

actual_base,actual_groups=linear.system()
assert base.keys()==actual_base.keys() and groups.keys()==actual_groups.keys()
allrows=dict(base); rowchoice={}
for label,entries in groups.items():
    assert len(entries)==len(actual_groups[label])
    for k,entry in enumerate(entries,1):
        assert len(entry)==len(actual_groups[label][k-1])
        for j,expr in enumerate(entry,1):
            key=f'{label}.{k}.{j}'
            allrows[key]=expr
            rowchoice[key]=(label,k)
            f,strict=vector(expr)
            af,ast=actual_groups[label][k-1][j-1]
            assert f==list(af) and strict==ast,key
for key,expr in base.items():
    f,strict=vector(expr); af,ast=actual_base[key]
    assert f==list(af) and strict==ast,key
print('Independent transcription matches all',len(allrows),'atomic rows, with strictness.')

data=json.loads((ROOT/'certificates.json').read_text())
constants=[]
for k,cert in enumerate(data):
    # Symbolic substitution and simplification, separate from check.py integer loop.
    assert all(type(n) is int and n>0 for n in cert.values())
    vecs=[(vector(allrows[key]),n) for key,n in cert.items()]
    expr=z3.Sum([n*(f[0]+z3.Sum([c*var for c,var in zip(f[1:],V)])) for (f,strict),n in vecs])
    val=z3.simplify(expr)
    assert z3.is_int_value(val) or z3.is_rational_value(val),(k,val)
    cst=val.as_long(); assert cst<0 or (cst==0 and any(st for (_,st),n in vecs))
    constants.append(cst)
print('Symbolically verified',len(data),'contradictions;',constants.count(0),'zero constants.')

# Search for an uncovered combination using Boolean clauses rather than a bitmask DFS.
bs={(label,k):z3.Bool(f'{label}_{k}') for label,es in groups.items() for k in range(1,len(es)+1)}
solver=z3.Solver()
for label,es in groups.items():
    solver.add(z3.PbEq([(bs[label,k],1) for k in range(1,len(es)+1)],1))
for cert in data:
    required={rowchoice[key] for key in cert if key in rowchoice}
    solver.add(z3.Not(z3.And([bs[key] for key in required])))
status=solver.check(); assert status==z3.unsat,status
print('Independent Boolean coverage: UNSAT;',math.prod(map(len,groups.values())),'choices covered.')

# Check every pair of exact-membership types in the final tables, every mask choice.
left=[('CEW',zeta,('12',)),('BCW',beta,('23',)),('BC',y-beta,('1','23')),('EW',v1,('12','13')),('BE',x,('2','13')),('CE',z-zeta,('12','13')),('BW',b0,('1','23')),('B',s-b0,('1','2')),('E',v-v1,('2','3'))]
right=[('EFW',omega,('12',)),('BFW',psi,('13',)),('BEF',i,('23',)),('BE',x-i,('1','23')),('FW',delta,('12','13')),('BF',q-i-psi,('13','23')),('EW',d-omega,('12','3')),('EF',t-i-omega,('12','23')),('BW',b-psi,('2','13')),('B',68-x-q-b+i+psi,('1','2')),('E',68-x-t-d+i+omega,('1','3')),('W',68-b-d-delta,('2','3'))]
weights=sorted({p for w in [(1,0,0),(1,1,0),(1,1,1),(2,1,1)] for p in itertools.permutations(w)})
expected_left=[d+z-46,beta+v1-x+z-35,y+2*v1-x+2*z+b0-92,beta-57,zeta+beta-57,2*beta-46,v1+z-57,y+v1+z+b0-114,2*beta+v1-x+z-92,d+2*beta+z-92]
expected_right=[q+t-omega-psi-46,psi-i+delta+q-46,omega-i+delta+t-46,-i-x+delta+q-d+t-b+33,-omega-i-x+delta+2*q+t-b-24,-psi-i-x+delta+q-d+2*t-24,omega+psi-2*i+2*delta+q-d+t-b-24,q-57,t-57,omega+psi+delta-57]
for name,table,letters in [('BCEW',left,set('BCEW')),('BEFW',right,set('BEFW'))]:
    for T,_,opts in table:
        for S,_,other in table:
            if set(T)|set(S)==letters:
                assert all(set(a)&set(b) for a in opts for b in other),(name,T,S)
    expressions=[]; remaining=list(expected_left if name=='BCEW' else expected_right)
    for w in weights:
        cost=z3.simplify(z3.Sum([size*min(sum(w[int(j)-1] for j in mask) for mask in opts) for _,size,opts in table])-57*sum(w))
        expressions.append(str(cost))
        matches=[k for k,e in enumerate(remaining) if z3.is_true(z3.simplify(cost==e))]
        assert matches,(name,w,cost)
        remaining.pop(matches[0])
    assert not remaining
    print(name,'mask coverage OK. Weight costs:',expressions)

# Prove discarded weight tests nonpositive from local size bounds, avoiding
# the full (inconsistent) system. Check the premise is satisfiable first.
premises=[expr for key,expr in base.items() if key.startswith(('init','G','F','tail')) and key not in ('tail24','tail25')]
premises += [z3.Or([e for entry in groups['reservation'] for e in entry])]
local=z3.Solver(); local.add(*premises); assert local.check()==z3.sat
for e in expected_right[-3:]:
    local.push();local.add(e>0);assert local.check()==z3.unsat,e;local.pop()
local.add(d+z<=46);assert local.check()==z3.sat
for e in expected_left[3:]:
    local.push();local.add(e>0);assert local.check()==z3.unsat,e;local.pop()
print('All ten discarded weight tests are nonpositive under satisfiable local premises.')

print('Z3',z3.get_version_string())
for name in ['offsets.tex','linear.py','check.py','certificates.json']:
    print(name,hashlib.sha256((ROOT/name).read_bytes()).hexdigest())
