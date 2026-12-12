# NIST FIPS 204 ML-DSA (q = 8380417) Zero-NOT Boolean Circuits

Eighteen verified, zero-NOT, zero-dead-gate straight-line Boolean circuits over `{AND, XOR, XNOR}` implementing the core modular arithmetic, NTT butterfly, rounding, and decomposition primitives of **NIST FIPS 204 ML-DSA** ($q = 8380417 = 2^{23} - 2^{13} + 1$), designed for **Threshold ML-DSA**, side-channel masking, MPC, FHE, and garbled-circuit post-quantum protocols.

## Summary of Verified Circuits

All 18 circuits operate strictly over `{AND, XOR, XNOR}` with `0` NOT gates and `0` dead gates, pairing a compact `min_and` design with a low-depth `min_ad` design for each of the 9 FIPS 204 primitives:

- **`Power2Round` (FIPS 204 Alg. 35, `d = 13`, `23 -> 10 + 14` bits):**
  - **`21` AND** (`min_and`, `77` gates) / **`AD = 10`**, **`GD = 13`**, **`64` gates** (`min_ad`, `26` AND).
- **`HighBits` & `Decompose` for ML-DSA-65/87 (FIPS 204 Alg. 36/37, `γ₂ = 261888`, zero multipliers):**
  - `mldsa_highbits_65_87` (`23 -> 4` bits): **`35` AND** (`min_and`) / **`AD = 10`**, `GD = 22` (`min_ad`, `81` AND).
  - `mldsa_decompose_65_87` (`23 -> 4 + 19` bits): **`62` AND** (`min_and`) / **`AD = 16`**, `GD = 35` (`min_ad`, `162` AND).
- **`HighBits` & `Decompose` for ML-DSA-44 (FIPS 204 Alg. 36/37, `γ₂ = 95232`):**
  - `mldsa_highbits_44` (`23 -> 6` bits): **`89` AND** (`min_and`) / **`AD = 15`**, `GD = 33` (`min_ad`, `165` AND).
  - `mldsa_decompose_44` (`23 -> 6 + 18` bits): **`118` AND** (`min_and`) / **`AD = 22`**, `GD = 47` (`min_ad`, `241` AND).
- **Modular Arithmetic & NTT Core (`q = 2^23 - 2^13 + 1`):**
  - `mldsa_modadd` / `mldsa_modsub` (`46 -> 23` bits): **`68` / `66` AND** (`min_and`) and **`AD = 7`** (`min_ad`, `GD = 16` / `17`).
  - `mldsa_modmul` (`46 -> 23` bits, Solinas sparse reduction): **`1,225` AND** (`min_and`, 12+11 Karatsuba, `AD = 115`) vs **`AD = 25`**, **`GD = 56`** (`min_ad`, `1,787` AND — a `4.60x` AND-depth reduction within this release).
  - `mldsa_ntt_butterfly` (`69 -> 46` bits, FIPS 204 Alg. 41 Cooley–Tukey): **`1,358` AND** (`min_and`, `AD = 139`) vs **`AD = 32`**, **`GD = 72`** (`min_ad`, `2,220` AND — a `4.34x` AND-depth reduction within this release).

## Complete Circuit Table

All metrics below are computed directly from `circuits/index.json`:

| Circuit | I/O Bits | Profile | `#AND` | `AD` | Total Gates | `#XOR` | `#XNOR` | `#NOT` | `GD` | Verification |
| --- | :---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `mldsa_power2round_min_and` | `23 -> 24` | `min_and` | **`21`** | **`14`** | `77` | `50` | `6` | `0` | `35` | 16698 vecs |
| `mldsa_power2round_min_ad` | `23 -> 24` | `min_ad` | **`26`** | **`10`** | `64` | `32` | `6` | `0` | `13` | 16698 vecs |
| `mldsa_highbits_65_87_min_and` | `23 -> 4` | `min_and` | **`35`** | **`31`** | `136` | `65` | `36` | `0` | `96` | 16698 vecs |
| `mldsa_highbits_65_87_min_ad` | `23 -> 4` | `min_ad` | **`81`** | **`10`** | `177` | `75` | `21` | `0` | `22` | 16698 vecs |
| `mldsa_decompose_65_87_min_and` | `23 -> 23` | `min_and` | **`62`** | **`50`** | `274` | `135` | `77` | `0` | `153` | 16698 vecs |
| `mldsa_decompose_65_87_min_ad` | `23 -> 23` | `min_ad` | **`162`** | **`16`** | `356` | `173` | `21` | `0` | `35` | 16698 vecs |
| `mldsa_highbits_44_min_and` | `23 -> 6` | `min_and` | **`89`** | **`34`** | `370` | `206` | `75` | `0` | `108` | 16698 vecs |
| `mldsa_highbits_44_min_ad` | `23 -> 6` | `min_ad` | **`165`** | **`15`** | `445` | `198` | `82` | `0` | `33` | 16698 vecs |
| `mldsa_decompose_44_min_and` | `23 -> 24` | `min_and` | **`118`** | **`51`** | `517` | `324` | `75` | `0` | `157` | 16698 vecs |
| `mldsa_decompose_44_min_ad` | `23 -> 24` | `min_ad` | **`241`** | **`22`** | `650` | `306` | `103` | `0` | `47` | 16698 vecs |
| `mldsa_modadd_min_and` | `46 -> 23` | `min_and` | **`68`** | **`25`** | `262` | `156` | `38` | `0` | `74` | 8256 vecs |
| `mldsa_modadd_min_ad` | `46 -> 23` | `min_ad` | **`207`** | **`7`** | `471` | `229` | `35` | `0` | `16` | 8256 vecs |
| `mldsa_modsub_min_and` | `46 -> 23` | `min_and` | **`66`** | **`24`** | `275` | `168` | `41` | `0` | `71` | 8256 vecs |
| `mldsa_modsub_min_ad` | `46 -> 23` | `min_ad` | **`203`** | **`7`** | `513` | `235` | `75` | `0` | `17` | 8256 vecs |
| `mldsa_modmul_min_and` | `46 -> 23` | `min_and` | **`1,225`** | **`115`** | `3,892` | `2,427` | `240` | `0` | `353` | 8256 vecs |
| `mldsa_modmul_min_ad` | `46 -> 23` | `min_ad` | **`1,787`** | **`25`** | `5,962` | `3,612` | `563` | `0` | `56` | 8256 vecs |
| `mldsa_ntt_butterfly_min_and` | `69 -> 46` | `min_and` | **`1,358`** | **`139`** | `4,462` | `2,718` | `386` | `0` | `426` | 8228 vecs |
| `mldsa_ntt_butterfly_min_ad` | `69 -> 46` | `min_ad` | **`2,220`** | **`32`** | `6,925` | `4,045` | `660` | `0` | `72` | 8228 vecs |

> **Bit-ordering convention:** Unsigned integers are encoded LSB-first (bit `0` is LSB). Signed outputs `r0` are encoded in two's complement LSB-first (`14` bits for `Power2Round` in `[-4095, 4096]`, `19` bits for `Decompose` ML-DSA-65/87 in `[-261888, 261888]`, `18` bits for `Decompose` ML-DSA-44 in `[-95232, 95232]`):
> - `mldsa_power2round`: `r[0..22]` -> `r1[0..9] || r0[0..13]`
> - `mldsa_decompose_65_87`: `r[0..22]` -> `r1[0..3] || r0[0..18]`
> - `mldsa_decompose_44`: `r[0..22]` -> `r1[0..5] || r0[0..17]`
> - `mldsa_modadd`, `mldsa_modsub`, `mldsa_modmul`: `a[0..22] || b[0..22]` -> `c[0..22]`
> - `mldsa_ntt_butterfly`: `a[0..22] || b[0..22] || zeta[0..22]` -> `(a + zeta*b)[0..22] || (a - zeta*b)[0..22]`

## Algebraic Constructions

> **Scope and attribution note:** The circuits below instantiate well-known arithmetic techniques—Solinas/generalized-Mersenne modular reduction (Solinas 1999), invariant-integer multiply-shift division (Granlund–Montgomery 1994), Karatsuba multiplication (1962), Wallace carry-save trees (1964), Sklansky parallel-prefix adders (1960), and canonical signed-digit / NAF constant folding (Reitwiesner 1960)—as concrete, self-contained zero-NOT straight-line Boolean netlists over `{AND, XOR, XNOR}`. Prior Boolean/masked Dilithium `Power2Round` and `Decompose` gadgets include Coron et al. (TCHES 2023 / ePrint 2023/896). Our contribution is the concrete verified 18-circuit netlist suite and `(AND, AD, Gates, GD)` trade-off frontier.

1. **Exact `Power2Round` (`d = 13`, verified across all `8,380,417` elements of `Z_q`):**
   - `carry = r[12] & OR(r[0..11])`, `r1 = r[13..22] + carry` (10-bit incrementer), and `r0 = (carry << 13) | r[0..12]` (14-bit two's complement, reusing `r[0..12]` with `0` extra gates).
2. **Zero-Multiplier `Decompose` for ML-DSA-65/87 (`γ₂ = 261888`, `2γ₂ = 1023 · 2^9`, verified across all `8,380,417` inputs):**
   - Because `2γ₂ = (2^10 - 1) · 2^9`, setting `u = (r + 261887) >> 9` reduces division by `2γ₂` to exact `q1 = (u + (u >> 10) + 1) >> 10` (zero multipliers!).
   - Wraparound `q1 == 16 -> r1 = 0` happens automatically via `r1 = q1[0..3]`, and since `-523776 ≡ +512 (mod 2^19)`, the 19-bit signed low part is simply `r0 = (r[0..18] + (q1 << 9) - q1[4]) mod 2^19` (`62` AND `min_and` / `AD = 16` `min_ad`).
3. **Exact Constant-Multiplier `Decompose` for ML-DSA-44 (`γ₂ = 95232`, `2γ₂ = 93 · 2^11`, verified across all `8,380,417` inputs):**
   - Setting `u = (r + 95231) >> 11` gives exact `q1 = (2819 * u) >> 18` (`C = 0`, `2819 = 2^11 + 2^9 + 2^8 + 2^2 - 1`, NAF weight `5`), wraparound `wrap = q1[5] & q1[3] & q1[2]`, zero-AND wraparound mask `r1 = q1 ^ (wrap * 44)`, and since `-190464 ≡ +71680 = (32 + 2 + 1) << 11 (mod 2^18)`, `r0 = (r[0..17] + (q1 << 16) + (q1 << 12) + (q1 << 11) - wrap) mod 2^18`.
4. **Solinas Sparse Modular Reduction (`q = 2^23 - 2^13 + 1`, zero Barrett/Montgomery multipliers):**
   - Exploits `2^23 ≡ 2^13 - 1`, `2^33 ≡ 2^13 - 2^10 - 1`, and `2^43 ≡ -2^20 + 2^13 - 2^10 - 1 (mod q)` — folding a full 46-bit product with only `62` signed bit placements.
   - `min_and` pairs 12+11 Karatsuba multiplication (`434` partial-product ANDs vs `529`) with Solinas Wallace folding (`1,225` AND).
   - `min_ad` folds all upper partial products (`i + j >= 23`) directly via Solinas signed terms at `AD = 1` into one Wallace tree + one carry-save fold + Sklansky adder + parallel multi-multiple subtraction (`AD = 25`, `GD = 56`).

## Verification

Run the standalone, zero-dependency verifier:

```bash
python3 verify_mldsa.py
sha256sum -c SHA256SUMS
```

## References

- NIST, *Module-Lattice-Based Digital Signature Standard (ML-DSA)*, FIPS PUB 204 (August 2024).
- L. Ducas, E. Kiltz, T. Lepoint, V. Lyubashevsky, P. Schwabe, G. Seiler, D. Stehlé, *CRYSTALS-Dilithium: A Lattice-Based Digital Signature Scheme*, IACR TCHES 2018.
- J.-S. Coron, F. Gérard, M. Trannoy, R. Zeitoun, *Improved Gadgets for the High-Order Masking of Dilithium*, IACR TCHES 2023(4) / IACR ePrint 2023/896.
- J. A. Solinas, *Generalized Mersenne Numbers*, Technical Report CORR 99-39, University of Waterloo (1999).
- T. Granlund, P. L. Montgomery, *Division by Invariant Integers using Multiplication*, ACM SIGPLAN PLDI 1994.
- A. Karatsuba, Y. Ofman, *Multiplication of Multidigit Numbers on Automata*, Soviet Physics Doklady 7 (1962); C. S. Wallace, *A Suggestion for a Fast Multiplier*, IEEE Trans. EC 1964; J. Sklansky, *Conditional-Sum Addition Logic*, IRE Trans. EC 1960; G. W. Reitwiesner, *Binary Arithmetic*, Advances in Computers 1 (1960).

## License

MIT License — see [LICENSE](LICENSE).
