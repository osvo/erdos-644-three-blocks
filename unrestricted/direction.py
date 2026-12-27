"""Optional independent real-arithmetic checks for the two cuts in Lemma 6."""
import z3 as z

X, Y, w, h, c, A, B, H, b = z.Reals("X Y w h c A B H b")
x, y = 11 + X, 11 + Y
Z = 6+X+Y-w
s = 31-x-y
box = [w>0, w<Y, Y<=X, 2*X+Y<=3, 3*X<4, z.Implies(X>1, 7*Y>2)]
count = 0


def check(name, assumptions, *claims):
    global count
    S = z.SolverFor("QF_LRA")
    S.add(*assumptions)
    if S.check() != z.sat:
        raise ValueError(name+" has inconsistent hypotheses")
    for claim in claims:
        S.push()
        S.add(z.Not(claim))
        if S.check() != z.unsat:
            raise ValueError((name, str(claim), S.model()))
        count += 1
        S.pop()


for l, i in ((y, x), (x, y)):
    # A and B stand for a1 and b1 in the paper. The direction query is active.
    base = box + [i<=c, c<=36-x-y, h>=0, l+Z+h<=25, l<=12,
                  A>=0, B>=0, A<=31-l-Z, B<=5+Z]
    check("ordinary cut", base, A<14, B<14, l+A+B<=36, i+Z>0, 31+Z>=26)
    check("III", base+[A>=y,B<l+A-16], Z+B<15, i+A<=36-l, 36-l<26,
          l+31-i-Z<25, i+B<20)
    check("II", base+[B>=y,A<l+B-16], l+h+A<26, c+B<=25-w, c+A<21,
          2*l+h+31-B<52, l+c-B<16)

base = box + [X>1, c>=y, c<=36-x-y, h>=0, h<c-x+5]
check("reverse priority query", base, h<8-2*X-Y, h<6, s>=0, x+h+s<26,
      c-s<=5, 2*X+4*Y>3)
common = base + [A>=0, A<=10, B>=0, B<=5+s]
check("priority caps", common, A<14, B<14, x+A+B<36)
valid = common + [B>=y,A<x+B-16]
check("priority general",valid,A<9-Y,c+B<26,2*x+h-B<21,x+c-B<16,
      x+h+A<5+c+A)
check("priority II",valid+[c+A<=21],x+h+A<26)
hard = valid + [c+A>21,H>=0,H<=5,b>=0,A+B+b<=31]
check("priority IV", hard, A>7+X+Y,B>12+Y,A+b+h<26,
      A+H+2*b+h+x<55-2*X-4*Y, 55-2*X-4*Y<52,
      31+c+H+A+2*b<81-2*X-4*Y, 81-2*X-4*Y<78)
print(count, "verified implications on nonempty domains")
