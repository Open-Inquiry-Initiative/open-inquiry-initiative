# FORMALIS-002 — PARALLAX

## RH inventory reconciliation

Both analyses start from GaussianFoundations.Main.riemann. The published totals count different units. The net difference of three modules hides seven distinct file assignments.

| Comparison | Export graph | Fedorov | Intersection | Union | Symmetric difference |
|---|---:|---:|---:|---:|---:|
| Project modules | 530 | 533 | 528 | 535 | 7 |
| Expanded project names versus published sample only | 18,355 | 200 | 190 | 18,365 | 18,175 |
| Complete project declarations | unavailable as individual reachability | 18,309 reported | unknown | unknown | unknown |

The second row measures sample coverage. Its 18,165 export-only names cannot be treated as absent from the full kernel inventory. All 200 sample names occur among the reachable export groups before assigning source files. The selection favors prominent declarations.

**Counting units.** Replaying the compressed graph yields 109,505 reachable groups and 17,595 project groups. The latter include 14,299 theorem, 2,923 definition, 371 inductive and two opaque groups. Those inductives carry 760 additional names. Expanding every alias gives 18,355 candidate names, 46 above the kernel count. Group reachability does not establish use of every alias.

**Decomposing 714.** Fedorov reports 14,494 theorems, 3,008 definitions, 371 inductive types, 389 constructors, 45 recursors and two opaque declarations. The arithmetic difference is 195 + 85 + 389 + 45 = 714. This accounts for category totals only. An export group can bundle a recursor even when the kernel traversal never references it. The full name-level split between traversal and ownership remains unresolved.

**Classification.** Of 200 unique named project records extracted recursively from the statistics, 187 match primary project labels, three match aliases and ten match reachable primary labels outside the project classifier. All ten have instance-style names. Fourteen of the 190 matches carry different module assignments. The release classifier resolves private prefixes or the longest source prefix. The kernel analysis uses the defining module. The two export-only modules are ForMathlib.Complements and ForMathlib.DiracLemmas, accounting for five attributed groups. Four of the five kernel-only modules appear in the named sample. See delta.json for all names and both set directions.

**Revision test.** [Release provenance](https://github.com/leenathomas01/gln-proof-forensics/blob/2197738d7377afa1798d3891383e9978c20e5431/PROVENANCE.txt) associates source indexing with 9924a353b78b2920c20fdf585ae0e302d6206451 and the MIT export with 2e2c0bfdd88ec0fd0bc137d3b503558aeb2d7474. Fedorov uses the latter. GitHub root tree comparisons found identical GaussianModel, ForMathlib and Results subtrees, respectively 7fe6d2f0ea2f58cb9737f88adafa0d2bd4c95ca9, 7562f69a8360ca3b80ae0b5907046bf451b55d55 and eb17e9bcae7f85ada40bbe85467ac9c98c56f408. No change in these sources explains the discrepancy. Both cite Lean 4.34.1 and Mathlib d13f23b723b8a846827a245b89c10fc7d3f11612.

## Semantic checks

- [#137](https://github.com/constantterm/gln/issues/137) and [#155](https://github.com/constantterm/gln/issues/155). At lines 924–925 choice cannot recover a singular matrix. In blk, when m is below n, diagonal blocks h and identity give an invertible matrix. PsiJ uses j equal to zero or n minus m minus one in the inspected unequal-rank branch. Line 981 splits by rank and swaps arguments as needed. The earlier finite matrix controls test both regimes. No demonstrated failure on this path. The #155 author withdrew section 3 and corrected the uniqueness concern. Lines 7982, 8321 and 22785 confirm the referenced definitions and conjunction. The remaining identification of rec' with the intended correspondence still needs an explicit bridge. All four auxiliary names queried in the discussion are comparator targets.
- [#234](https://github.com/constantterm/gln/issues/234). The older ZeroCountLeDegree asks for InL (-D) z. Under the issue's interpretation this bounds z even away from positive support, conflicting with a pole. Genus/Main.lean line 33 instead takes ZeroCountLeDegreeOnZeros, whose valuation bound explicitly requires positive D V. Orders (1,-1) with D=(1,0) separate the predicates in a finite model. A stronger demand D=(2,0) fails even the restricted test. This distinguishes premises without proving global vacuity or satisfiability in Lean.
- [#236](https://github.com/constantterm/gln/issues/236). Neither directory label occurs in the challenge, comparator names or direct Results.All imports. No comparator name matches even the broader case-insensitive abc, zilber or pink tokens. The synthetic renamed control illustrates why this does not exclude indirect consequences. A separate source proof or bridge needs separate evidence.
- Exceptional factors. ObeysRiemann requires HasProd outside a finite set for real part above one. IsCompleted uses an unrestricted product above two. Theorem52 links root data cofinitely, not everywhere. Changing a single factor can change the value or introduce a zero while preserving the tail. The integer control tests exactly this distinction. A proof of equality would need the finite correction, nonvanishing conditions where division is used and a link between the witnesses. No contradiction follows from the finite control.

## Deterministic replay

Use Node 24.24.0 on a little-endian CPU with ample free RAM. Work in a scratch directory. Save the [v0.1.0 data archive](https://github.com/leenathomas01/gln-proof-forensics/releases/download/v0.1.0/gln-dependency-graph.tar) as graph.tar and the [statistics](https://raw.githubusercontent.com/dmitrii-f-q27/gln-rh-kernel-slice/85545cf1159427508ee779dd97caa937cacfbdc6/rh-slice/rh_slice_stats.json) as rh_slice_stats.json.data. Both SHA-256 pins are enforced. The program reads four exact data streams without extracting or executing archive tools. The guard samples free RAM at 30%, above the 25% reserve. Allow at least 2 GiB free beyond the reserve for buffers. The script writes its outputs to the current directory.

    node --expose-gc --max-old-space-size=300 reconcile.cjs
    node controls.cjs

For controls use the parent source ledger for challenge_Challenge.lean, challenge_comparator.json and All.lean. From the [pinned FunctionFields tree](https://github.com/constantterm/gln/tree/2e2c0bfdd88ec0fd0bc137d3b503558aeb2d7474/AnabelianGeometry/Foundations/FunctionFields) save Genus/Statement.lean, Genus/Main.lean and ZeroBound/RestrictedStatement.lean as Genus-Statement.lean, Genus-Main.lean and restricted.lean. Read only as text.

groups.tsv preserves group ID, kind, original source path, primary name and aliases. names.txt sorts unique labels after stripping only a leading root namespace marker. Module paths lose the .lean suffix and use dots. No case folding or suffix deletion. sample.tsv preserves the second sample and defining module. classification.tsv adds export attribution and match class. sample-delta.json includes all sample comparison sets. Five output hashes matched on repeat runs. Original graph and statistics are retained separately. No full second DAG was present in the pinned tree or its release listing. No upstream tools, proof export or cloud runs were used. No formal verification or refutation is claimed.
