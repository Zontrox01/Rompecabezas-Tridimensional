"""Buscador de soluciones (para verificar los niveles y para las ayudas)."""
from modelo import *

def resolver(piezas, dims, limite=None, usables=None):
    celdas = [(x, y, z) for x in range(dims[0]) for y in range(dims[1]) for z in range(dims[2])]
    cs = set(celdas)
    orden = sorted(celdas, key=lambda p: (p[2], p[1], p[0]))
    ids = sorted(usables or piezas)
    cand = []; nb = []
    idx = {q: i for i, q in enumerate(orden)}
    for q in orden:
        ext = frozenset(d for d in DIRS if vecino(q, d) not in cs)
        cand.append([(p, ri) for p in ids for ri in range(24) if piezas[p].lisas(ri) == ext])
        nb.append([(d, idx[vecino(q, d)]) for d in DIRS if vecino(q, d) in cs and idx[vecino(q, d)] < idx[q]])
    sols = []; cur = [None] * len(orden); usadas = set()
    def rec(k):
        if limite and len(sols) >= limite:
            return
        if k == len(orden):
            sols.append(list(cur)); return
        for p, ri in cand[k]:
            if p in usadas:
                continue
            o = piezas[p].orientada(ri); ok = True
            for d, j in nb[k]:
                pj, rj = cur[j]
                if not compatibles(o[d], piezas[pj].orientada(rj)[(-d[0], -d[1], -d[2])]):
                    ok = False; break
            if not ok:
                continue
            cur[k] = (p, ri); usadas.add(p); rec(k + 1); usadas.discard(p)
    rec(0)
    return [{orden[i]: s[i] for i in range(len(orden))} for s in sols]

def simetrias(dims):
    celdas = [(x, y, z) for x in range(dims[0]) for y in range(dims[1]) for z in range(dims[2])]
    cs = set(celdas); n = 0
    c = [(d - 1) / 2 for d in dims]
    for R in ROTS:
        img = set()
        for p in celdas:
            v = tuple(2 * p[k] - 2 * c[k] for k in range(3)); w = aplicar(R, v)
            img.add(tuple(round((w[k] + 2 * c[k]) / 2) for k in range(3)))
        if img == cs: n += 1
    return n
