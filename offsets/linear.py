"""An explicit conjunction of small disjunctions of linear inequalities.

Each atomic row is a form and a strictness flag. The constant comes first.
ge(F) means F >= 0. gt(F) means F > 0. Every coefficient is an integer.
"""
NAMES = ("x y z h c a H C A p q i j o "
         "beta zeta v1 b0 omega psi delta E Ex lam").split()
DIM = len(NAMES) + 1


class Form(tuple):
    def __new__(cls, entries):
        values = tuple(entries)
        if len(values) != DIM or any(type(v) is not int for v in values):
            raise ValueError("invalid integer form")
        return super().__new__(cls, values)

    def __add__(self, other):
        if not isinstance(other, Form):
            other = constant(other)
        return Form(a+b for a, b in zip(self, other))

    __radd__ = __add__

    def __neg__(self):
        return Form(-a for a in self)

    def __sub__(self, other):
        return self + (-other)

    def __rsub__(self, other):
        return (-self) + other

    def __mul__(self, scale):
        return Form(a*scale for a in self)

    __rmul__ = __mul__


def constant(n):
    return Form([n] + [0]*len(NAMES))


def variable(i):
    return Form(int(j == i+1) for j in range(DIM))


def ge(form):
    return form, False


def gt(form):
    return form, True


def system():
    (x, y, z, h, c, a, H, C, A, p, q, i, j, o,
     beta, zeta, v1, b0, omega, psi, delta, E, Ex, lam) = map(variable, range(len(NAMES)))
    s, u, v = 68-x-y, 68-y-z, 68-x-z
    g, G = 11+z-x, 11+z-y
    b, d = beta+b0, zeta+v1
    base = {}
    cases = {}

    def need(label, *rows):
        for ix, row in enumerate(rows):
            key = label + str(ix+1)
            if key in base:
                raise ValueError(key)
            base[key] = row

    def either(label, *options):
        if label in cases:
            raise ValueError(label)
        cases[label] = tuple(option if isinstance(option, list) else [option]
                             for option in options)

    need('init', ge(x-y), gt(y-24), ge(79-2*x-y), gt(g), gt(x+y-z-35))
    for name, X, l, r, n, w in [('G', x, y, h, c, a), ('I', y, x, H, C, A)]:
        need(name, ge(n-X), ge(79-X-l-n), gt(l+n-35-r), ge(68-X-z-w),
             ge(68-n-r-w), ge(r), ge(w))
        # If l+z+r <= 55, a trace t of the orientation reply obeys
        # t <= L, t < z+l-24, t < 44+l-2y, and one of two loads fails.
        def above(T):
            return [gt(22-T), gt(211-6*y-3*T), gt(z+l-24-T), gt(44+l-2*y-T)]
        either(name+'dir', gt(l+z+r-55), above(57-l-r), above(46-n))
    either('force', gt(c-2*y+22), gt(3*y-3*h-26))
    need('F', ge(p-x), ge(u+j-p), gt(y+p-35-q), ge(s+i-q), ge(x-s-i),
         ge(x-h-i), ge(v-o), ge(68-p-q-o), ge(q-i), ge(i), ge(j), ge(o))
    either('reservation', ge(g-j), ge(g+h-s-j))
    either('recurrence', gt(p-x-2), gt(q-x+11))
    # Two blocks on BCEGF, then three blocks on BCEF.
    either('pair', gt(j-y+22), [gt(x-z+2*g+j+a+q-i-46), gt(x-z+2*g+j+o+q-i-46)])
    either('split', gt(x+q+j-46), gt(i+2*j+o-35))
    need('cost', ge(2*E-y+22), ge(9*E-18*y+445))
    either('minimum', ge(Ex-E), ge(Ex-2*y+22+x))
    either('allowance', ge(lam-2), ge(lam-2*y+22+x))
    for name, X, l, r, w, reserve, m, n, w0, cost, free in [
            ('GI', x, y, h, a, g, H, C, A, Ex, lam),
            ('IG', y, x, H, A, G, h, c, a, E, 2),
            ('IF', y, x, H, A, G, q, p, o, E, 2)]:
        U = l+w+2*reserve+r-X-24-cost
        opts = [gt(n-m-X+11), gt(n+U-46), gt(22+U-m-w0-free), gt(45-n-w0-free)]
        if name == 'GI':
            opts.append(gt(-lam))
        either(name, *opts)
    need('tail', ge(beta), ge(22-beta), ge(zeta), ge(x-11-zeta), ge(b0), ge(s-b0),
         ge(v1), ge(v-v1), ge(psi), ge(b0-psi), ge(q-i-psi), ge(psi-b0-q+i+s),
         ge(omega), ge(d-omega), ge(o+j-omega), ge(v1+j-omega), ge(o+zeta-omega),
         ge(omega-zeta-j+x-11), ge(omega-v1-o+v), ge(omega-zeta-j+x-11-v1-o+v),
         ge(delta), ge(68-p-q-o-delta), ge(68-b-d-delta),
         ge(90-x-b-d-Ex), gt(y+a+2*g+h+b+zeta-114))
    either('BCEW', gt(d+z-46), gt(beta+v1-x+z-35), gt(y+2*v1-x+2*z+b0-92))
    t = i+j+o
    either('BEFW', gt(q+t-omega-psi-46), gt(psi-i+delta+q-46),
           gt(omega-i+delta+t-46), gt(-i-x+delta+q-d+t-b+33),
           gt(-omega-i-x+delta+2*q+t-b-24), gt(-psi-i-x+delta+q-d+2*t-24),
           gt(omega+psi-2*i+2*delta+q-d+t-b-24))
    return base, cases
