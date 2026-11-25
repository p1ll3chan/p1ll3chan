"""A cantilever with three lightening holes, solved by plane-stress FEM.

Q4 elements, 2x2 Gauss points, banded Cholesky. The stress field painted on
the beam is the actual von Mises result, not a drawing of one.
"""
import math
from ..svg import CW, LH, row, cells

E, NU, L, H, T, P = 210e9, 0.3, 1.0, 0.2, 0.02, 10e3
NX, NY = 80, 16
HOLES = ((.24, .1), (.52, .1), (.80, .1))
RH = .046
RAMP = "=+*xoO#%@"


def solve():
    a, b = L / NX, H / NY
    k0 = E / (1 - NU * NU)
    D = [[k0, k0 * NU, 0], [k0 * NU, k0, 0], [0, 0, k0 * (1 - NU) / 2]]

    def bmat(xi, et):
        s = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        B = [[0.0] * 8 for _ in range(3)]
        for i, (p, q) in enumerate(s):
            dx, dy = p * (1 + q * et) / 4 * 2 / a, q * (1 + p * xi) / 4 * 2 / b
            B[0][2 * i] = B[2][2 * i + 1] = dx
            B[1][2 * i + 1] = B[2][2 * i] = dy
        return B

    g = 1 / math.sqrt(3)
    ke = [[0.0] * 8 for _ in range(8)]
    for xi in (-g, g):
        for et in (-g, g):
            B = bmat(xi, et)
            DB = [[sum(D[i][m] * B[m][j] for m in range(3)) for j in range(8)] for i in range(3)]
            for i in range(8):
                for j in range(8):
                    ke[i][j] += sum(B[m][i] * DB[m][j] for m in range(3)) * a * b / 4 * T

    node = lambda i, j: i * (NY + 1) + j
    solid = {}
    for i in range(NX):
        for j in range(NY):
            x, y = (i + .5) * a, (j + .5) * b
            if all(math.hypot(x - hx, y - hy) > RH for hx, hy in HOLES):
                n = (node(i, j), node(i + 1, j), node(i + 1, j + 1), node(i, j + 1))
                solid[i, j] = [2 * m + d for m in n for d in (0, 1)]

    ndof, bw = 2 * (NX + 1) * (NY + 1), 2 * (NY + 2) + 2
    K = [[0.0] * bw for _ in range(ndof)]            # K[r][c - r], upper band
    for dofs in solid.values():
        for p in range(8):
            for q in range(8):
                if dofs[q] >= dofs[p]:
                    K[dofs[p]][dofs[q] - dofs[p]] += ke[p][q]
    f = [0.0] * ndof
    for j in range(NY + 1):                           # tip shear, consistent weights
        f[2 * node(NX, j) + 1] = -P / NY * (.5 if j in (0, NY) else 1)
    fixed = {2 * node(0, j) + d for j in range(NY + 1) for d in (0, 1)}
    free = 0
    for r in range(ndof):
        if K[r][0] == 0 or r in fixed:                # clamped, or inside a hole
            free += r not in fixed
            for c in range(1, bw):
                K[r][c] = 0.0
            for c in range(1, min(bw, r + 1)):
                K[r - c][c] = 0.0
            K[r][0], f[r] = 1.0, 0.0
    active = ndof - len(fixed) - free

    for r in range(ndof):                             # banded elimination
        kr = K[r]
        for m in range(1, min(bw, ndof - r)):
            if kr[m]:
                w, kt = kr[m] / kr[0], K[r + m]
                for c in range(m, bw):
                    kt[c - m] -= w * kr[c]
                f[r + m] -= w * f[r]
    u = [0.0] * ndof
    for r in range(ndof - 1, -1, -1):
        s = f[r] - sum(K[r][m] * u[r + m] for m in range(1, min(bw, ndof - r)))
        u[r] = s / K[r][0]

    B0, vm = bmat(0, 0), {}
    for key, dofs in solid.items():
        eps = [sum(B0[m][j] * u[dofs[j]] for j in range(8)) for m in range(3)]
        sx, sy, t = (sum(D[i][m] * eps[m] for m in range(3)) for i in range(3))
        vm[key] = math.sqrt(sx * sx - sx * sy + sy * sy + 3 * t * t)
    tip = -u[2 * node(NX, NY // 2) + 1]
    return solid, u, vm, {"dof": active, "elems": len(solid), "tip": tip, "max": max(vm.values())}


def render(cols=100, rows=19, n=48):
    solid, u, vm, info = solve()
    x0, span = 4, 86                                   # wall columns, beam length in columns
    px = span * CW / L                                 # pixels per metre, true aspect ratio
    amp = 3.7 * LH / info["tip"]                       # exaggerated tip travel, in px
    hi = sorted(vm.values())[int(len(vm) * .97)]
    sub, pts = 4, []
    for (i, j), d in solid.items():
        for p in range(sub):
            for q in range(sub):
                s, t = (p + .5) / sub, (q + .5) / sub
                N = ((1 - s) * (1 - t), s * (1 - t), s * t, (1 - s) * t)
                ux = sum(N[m] * u[d[2 * m]] for m in range(4))
                uy = sum(N[m] * u[d[2 * m + 1]] for m in range(4))
                pts.append(((i + s) / NX * L * px, (H / 2 - (j + t) / NY * H) * px, ux * amp, -uy * amp, vm[i, j] / hi))
    half = H * px / 2 / LH
    frames = []
    for f in range(n):
        a = math.sin(2 * math.pi * f / n)
        acc = {}
        for x, y, dx, dy, s in pts:
            c = x0 + int((x + a * dx) / CW)
            r = int((y + a * dy) / LH + rows / 2)
            e = acc.setdefault((r, c), [0, 0.0])
            e[0] += 1
            e[1] += s
        mag, out = abs(a), []
        tipc, tipr = x0 + span, rows / 2 + a * 3.7
        for r in range(rows):
            ch, cl = [" "] * cols, [None] * cols
            if abs(r + .5 - rows / 2) < half + 1.3:
                for c in range(x0):
                    ch[c], cl[c] = ("/" if c < x0 - 1 else "|"), "d"
            for c in range(x0, cols):
                e = acc.get((r, c))
                if e and e[0] >= 5:
                    v = e[1] / e[0] * mag
                    ch[c] = RAMP[min(8, int(v * 9))]
                    cl[c] = f"h{min(8, int(v * 9))}"
            # load arrow at the tip, longer with load
            k = round(mag * 4)
            if k:
                base = int(tipr)
                for m in range(k):
                    rr = base + m if a > 0 else base - m
                    if rr == r:
                        head = m == k - 1
                        ch[tipc + 3], cl[tipc + 3] = ("v" if a > 0 else "^") if head else "|", "g"
            out.append(row(0, round((r + .78) * LH, 1), cells(ch, cl)))
        frames.append("".join(out))
    return frames, rows * LH, info
