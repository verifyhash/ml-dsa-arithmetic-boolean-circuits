#!/usr/bin/env python3
"""
Standalone, zero-dependency verifier for the NIST FIPS 204 ML-DSA
(q = 8380417 = 2^23 - 2^13 + 1) zero-NOT Boolean circuit suite (18 circuits).

Checks performed for every circuit in circuits/index.json:
  1. Strict SLP parse: basis strictly subset of {AND, XOR, XNOR} (0 NOT gates),
     single assignment per wire, topological order, exact Inputs/Outputs headers.
  2. Exact metric recomputation (total_gates, AND, XOR, XNOR, NOT, gate_depth,
     and_depth, dead_gates) matching circuits/index.json and the filename.
  3. Exact functional verification against NIST FIPS 204 Algorithms 35, 36, 37,
     and 41 (16,698 boundary + random vectors for single-input rounding/decompose
     gadgets; >= 8,228 boundary + random vectors for modular arithmetic & NTT).
  4. Negative mutation control: flipping the last gate must fail verification.
"""
import json
import os
import random
import re

HERE = os.path.dirname(os.path.abspath(__file__))
Q = 8380417


def ref_power2round(r):
    r0 = r & 8191
    if r0 > 4096:
        r0 -= 8192
    r1 = (r - r0) >> 13
    return r1, r0


def ref_decompose(r, gamma2):
    alpha = 2 * gamma2
    r0 = r % alpha
    if r0 > gamma2:
        r0 -= alpha
    if r - r0 == Q - 1:
        return 0, r0 - 1
    return (r - r0) // alpha, r0


def parse_slp(path, n_in, n_out):
    inputs = None
    outputs = None
    gates = []
    defined = set()
    with open(path, "r", encoding="utf-8") as f:
        for lineno, raw in enumerate(f, 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("Inputs:"):
                assert inputs is None, f"{path}:{lineno}: duplicate Inputs"
                inputs = line.split()[1:]
                defined.update(inputs)
                continue
            if line.startswith("Outputs:"):
                assert outputs is None, f"{path}:{lineno}: duplicate Outputs"
                outputs = line.split()[1:]
                continue
            parts = line.split()
            assert len(parts) == 4, f"{path}:{lineno}: bad gate line: {line}"
            op, out, a, b = parts
            assert op in ("AND", "XOR", "XNOR"), f"{path}:{lineno}: forbidden op {op}"
            assert a in defined and b in defined, f"{path}:{lineno}: undefined operand ({a}, {b})"
            assert out not in defined, f"{path}:{lineno}: duplicate assignment to {out}"
            defined.add(out)
            gates.append((op, out, a, b))
    assert inputs == [f"x{i}" for i in range(n_in)], f"{path}: unexpected Inputs header"
    assert outputs == [f"y{i}" for i in range(n_out)], f"{path}: unexpected Outputs header"
    for y in outputs:
        assert y in defined, f"{path}: output {y} never assigned"
    return inputs, outputs, gates


def compute_stats(inputs, outputs, gates):
    depth = {w: 0 for w in inputs}
    adepth = {w: 0 for w in inputs}
    counts = {"AND": 0, "XOR": 0, "XNOR": 0}
    for op, out, a, b in gates:
        counts[op] += 1
        depth[out] = max(depth[a], depth[b]) + 1
        adepth[out] = max(adepth[a], adepth[b]) + (1 if op == "AND" else 0)
    live = set(outputs)
    for _, out, a, b in reversed(gates):
        if out in live:
            live.add(a)
            live.add(b)
    dead = sum(1 for _, out, _, _ in gates if out not in live)
    return {
        "total_gates": len(gates),
        "and": counts["AND"],
        "xor": counts["XOR"],
        "xnor": counts["XNOR"],
        "not": 0,
        "gate_depth": max(depth[y] for y in outputs),
        "and_depth": max(adepth[y] for y in outputs),
        "dead_gates": dead,
    }


def eval_bitsliced(inputs, outputs, gates, vecs):
    n = len(vecs)
    mask = (1 << n) - 1
    vals = {}
    for i, w in enumerate(inputs):
        v = 0
        for k, vec in enumerate(vecs):
            if (vec >> i) & 1:
                v |= 1 << k
        vals[w] = v
    for op, out, a, b in gates:
        va, vb = vals[a], vals[b]
        if op == "AND":
            vals[out] = va & vb
        elif op == "XOR":
            vals[out] = va ^ vb
        elif op == "XNOR":
            vals[out] = (va ^ vb) ^ mask
    return [vals[y] for y in outputs]


def pack_ints(int_list, n_bits):
    out = []
    for i in range(n_bits):
        v = 0
        for k, x in enumerate(int_list):
            if (x >> i) & 1:
                v |= 1 << k
        out.append(v)
    return out


def build_vectors(prim):
    rng = random.Random(20261212)
    crit_1 = {
        0, 1, 2, 4095, 4096, 4097, 8191, 8192, 95231, 95232, 95233, 190463, 190464,
        261887, 261888, 261889, 523775, 523776, Q - 261889, Q - 261888, Q - 261887,
        Q - 95233, Q - 95232, Q - 95231, Q - 2, Q - 1,
    }
    for k in range(45):
        for off in (-2, -1, 0, 1, 2):
            v = k * 190464 + 95232 + off
            if 0 <= v < Q:
                crit_1.add(v)
    for k in range(17):
        for off in (-2, -1, 0, 1, 2):
            v = k * 523776 + 261888 + off
            if 0 <= v < Q:
                crit_1.add(v)

    if prim in ("power2round", "highbits_65_87", "decompose_65_87", "highbits_44", "decompose_44"):
        vecs = sorted(crit_1) + [rng.randrange(Q) for _ in range(16384)]
        if prim == "power2round":
            exps = [r1 | ((r0 & 0x3FFF) << 10) for r1, r0 in (ref_power2round(r) for r in vecs)]
        elif prim == "highbits_65_87":
            exps = [ref_decompose(r, 261888)[0] for r in vecs]
        elif prim == "decompose_65_87":
            exps = [r1 | ((r0 & 0x7FFFF) << 4) for r1, r0 in (ref_decompose(r, 261888) for r in vecs)]
        elif prim == "highbits_44":
            exps = [ref_decompose(r, 95232)[0] for r in vecs]
        else:
            exps = [r1 | ((r0 & 0x3FFFF) << 6) for r1, r0 in (ref_decompose(r, 95232) for r in vecs)]
        return vecs, exps

    edges = [0, 1, 2, 1 << 12, 1 << 13, Q // 2, Q - 2, Q - 1]
    if prim in ("modadd", "modsub", "modmul"):
        vecs = [a | (b << 23) for a in edges for b in edges] + [
            rng.randrange(Q) | (rng.randrange(Q) << 23) for _ in range(8192)
        ]
        if prim == "modadd":
            exps = [((v & 0x7FFFFF) + ((v >> 23) & 0x7FFFFF)) % Q for v in vecs]
        elif prim == "modsub":
            exps = [((v & 0x7FFFFF) - ((v >> 23) & 0x7FFFFF)) % Q for v in vecs]
        else:
            exps = [((v & 0x7FFFFF) * ((v >> 23) & 0x7FFFFF)) % Q for v in vecs]
        return vecs, exps

    if prim == "ntt_butterfly":
        vecs = [a | (b << 23) | (z << 46) for a in (0, 1, Q - 1) for b in (0, 1, Q - 1) for z in (0, 1, 1753, Q - 1)]
        vecs += [rng.randrange(Q) | (rng.randrange(Q) << 23) | (rng.randrange(Q) << 46) for _ in range(8192)]
        exps = [
            (((v & 0x7FFFFF) + ((v >> 23) & 0x7FFFFF) * ((v >> 46) & 0x7FFFFF)) % Q)
            | ((((v & 0x7FFFFF) - ((v >> 23) & 0x7FFFFF) * ((v >> 46) & 0x7FFFFF)) % Q) << 23)
            for v in vecs
        ]
        return vecs, exps

    raise ValueError(prim)


def main():
    idx_path = os.path.join(HERE, "circuits", "index.json")
    with open(idx_path, "r", encoding="utf-8") as f:
        entries = json.load(f)

    fn_re = re.compile(r"_a(\d+)_ad(\d+)_g(\d+)_gd(\d+)\.slp$")
    cache = {}
    for rec in entries:
        rel = rec["file"]
        path = os.path.join(HERE, rel)
        n_in, n_out, prim = rec["inputs"], rec["outputs"], rec["primitive"]

        inputs, outputs, gates = parse_slp(path, n_in, n_out)
        st = compute_stats(inputs, outputs, gates)
        for key in ("total_gates", "and", "xor", "xnor", "not", "gate_depth", "and_depth", "dead_gates"):
            assert st[key] == rec[key], f"{rel}: {key} mismatch ({st[key]} vs index {rec[key]})"
        assert st["not"] == 0 and st["dead_gates"] == 0

        m = fn_re.search(rel)
        assert m, f"{rel}: filename missing stats"
        assert tuple(map(int, m.groups())) == (st["and"], st["and_depth"], st["total_gates"], st["gate_depth"])

        if prim not in cache:
            cache[prim] = build_vectors(prim)
        vecs, exps = cache[prim]

        for start in range(0, len(vecs), 4096):
            sub_v = vecs[start : start + 4096]
            sub_e = exps[start : start + 4096]
            got = eval_bitsliced(inputs, outputs, gates, sub_v)
            assert got == pack_ints(sub_e, n_out), f"{rel}: mismatch in chunk {start}"

        op, out, a, b = gates[-1]
        mut_op = "XNOR" if op == "XOR" else ("XOR" if op == "XNOR" else "XOR")
        mut_gates = gates[:-1] + [(mut_op, out, a, b)]
        mut_got = eval_bitsliced(inputs, outputs, mut_gates, vecs[:16])
        assert mut_got != pack_ints(exps[:16], n_out), f"{rel}: mutation control failed"

        print(
            f"[PASS] {rec['name']:30s} | {n_in:2d}->{n_out:2d}b | "
            f"A={st['and']:4d} AD={st['and_depth']:2d} G={st['total_gates']:5d} GD={st['gate_depth']:3d} | {len(vecs)} vecs + mutation"
        )

    print(f"\nALL {len(entries)} FIPS 204 ML-DSA CIRCUITS VERIFIED 100%.")


if __name__ == "__main__":
    main()
