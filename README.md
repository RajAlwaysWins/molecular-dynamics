# Measuring two shapes of the human A2A receptor

The A₂A receptor is a protein that relays signals across the cell membrane. Comparing protein shapes is a measurement problem. A distance inside the protein survives any rotation of the whole model, but estimating how far a helix moved between models depends on how the structures are lined up. I wanted to see how much the opening on the inside of the cell differed between two simulated shapes of that receptor. I measured the distance between two backbone atoms, one on either side of the opening, in each saved snapshot.

The opening between helices 3 and 6 was wider in the active-like models for both dye arrangements, with no overlap between the two states’ run means. The starting models already differed by almost as much as the restrained runs did. Changing how the receptor was aligned shifted the apparent TM6 displacement by about 3 Å, much more than changing the analysis window.

[Project page](site/index.html) · [Per-run data](site/replicate_metrics.csv) · [Source and access notes](PROVENANCE.md)

![Side view of the A2A receptor with R102 and E228 at the intracellular opening and dye attachment sites 225 and 310](site/assets/receptor.svg)

## What I compared

The initial plan was a matched human A2A apo and Cmpd-1 comparison from the 5UIG structure. The GPCRmd dataset list identifies the pair as [773 and 774](https://www.gpcrmd.org/dynadb/datasets/). Both entry pages redirected to sign-in during the December 29, 2026 access check. The GPCRmd paper also conflicts with its own Fig. 2 caption about ID 799, which the dataset list identifies as CCR2. The [source notes](PROVENANCE.md#gpcrmd-identifiers-not-used) document the discrepancy.

I used the open Maslov et al. [Zenodo deposit](https://doi.org/10.5281/zenodo.7722845) instead. It contains 12 published trajectories of human A2A with dyes at engineered sites L225C and Q310C. Within each dye arrangement are three inactive-like runs based on PDB 3PWH and three active-like runs steered toward PDB 5G53 before production. Both production models lack orthosteric ligands and G proteins. The modeled receptor lacks residues 212–223. The systems use a POPC membrane, a 313.3 K bath for the receptor and a 450 K bath for the dyes. The [study](https://doi.org/10.1038/s42003-023-04727-z) reports CHARMM36m/CGenFF, GROMACS 2020.2, and 1 µs restrained production runs. The paper specifies Cα restraints at 1,000 kJ mol⁻¹ nm⁻², while the deposited production input selects heavy-atom restraint files at the same force constant. The exact mask used in production remains uncertain.

## Results

Each run contrast is the active-like mean of three run means minus the inactive-like mean of three run means. The analysis gives each run equal weight and compares the states within each dye arrangement without pairing runs by index.

| Measurement (Å) | Atto647N at 225, run contrast | Alexa488 at 225, run contrast | Starting-model contrast, same order |
| --- | ---: | ---: | ---: |
| TM3–TM6 R102–E228 Cα distance | +8.96 | +9.65 | +8.69 / +9.46 |
| Dye attachment 225–310 Cα distance | +3.33 | +4.28 | +3.45 / +4.62 |
| TM6 RMSD with the seven-helix fit | +7.07 | +5.93 | +7.81 / +5.88 |
| TM6 RMSD with the core fit | +10.29 | +8.80 | +11.03 / +8.68 |

The R102–E228 run means ranged from **8.58–8.64 Å** inactive-like and **17.54–17.59 Å** active-like with Atto647N at 225. With Alexa488 at 225, they ranged from **7.965–7.975 Å** and **17.57–17.65 Å**, respectively. The [replicate CSV](site/replicate_metrics.csv) gives every run mean, sample SD, minimum and maximum. The [starting geometry](site/starting_geometry.csv) reports the measurements for the four deposited models. The inactive-like starting models differ by 0.84 Å on this distance, so comparisons retain the dye-arrangement groups.

![Time traces for both distances, split by dye arrangement with separate lines for each run](site/assets/distances.svg)

The R102–E228 contrast changed by at most **0.08 Å** between the two halves, and the 225–310 contrast changed by at most **0.19 Å**. Using the core fit increased the full-run TM6 RMSD contrast by **3.22 Å** and **2.87 Å** in the two arrangements. Across either fit and arrangement, switching between the halves moved the RMSD contrast by at most **0.05 Å**. With TM6 included in the fit, it contributes to the alignment and absorbs some of the difference measured at its intracellular end. [Run means by window](site/replicate_windows.csv) · [Group window means](site/sensitivity.csv)

![Active-like minus inactive-like contrasts across windows and alignment choices](site/assets/sensitivity.svg)

## Coordinate analysis

1. Load each matching membrane-stripped PDB and XTC with MDAnalysis 2.11.0. Verify the 302 expected Cα residues from 3 to 316, including ATT and ALX. Trace the receptor by applying the periodic minimum image to successive Cα displacement vectors when a box is present. Check trace lengths, allowing for the missing loop.
2. Measure straight-line distances for R102–E228 and 225–310 in ångströms. The first measures backbone spacing between TM3 and TM6. The second measures backbone spacing at the labeling sites. Assessing the ionic lock would require side-chain contacts. Assessing FRET would require dye positions and orientations.
3. Use the deposited Atto647N-at-225 inactive-like PDB as the common reference. Fit a proper rigid rotation by least squares on Cα positions, then calculate RMSD for residues 224–236. The seven-helix fit uses inclusive masks 10–32, 43–64, 79–102, 117–135, 177–204, 224–254 and 267–287. The core fit omits TM5 and TM6. These masks are analysis selections in native A2A numbering.
4. Compare all saved frames and the two halves (0–499 and 500–999). All 12 files contain 1,000 frames and the same XTC header increment, which MDAnalysis reads as 0.1 ps. The archive README specifies 1 ns per saved frame from nominal 1 µs runs. The pipeline checks the encoded grid and uses zero-based saved-frame indices for windows and plots. Each line in the trace figure uses 25-frame block means. The tables use every frame in the window.

The comparison describes how strongly the two starting geometries persist under the archived conditions. The measurements cannot establish ligand effects, spontaneous activation or equilibrium populations. The three velocity repeats per group share their starting model and preparation. Frames within runs are correlated. The run ranges and half-run differences are descriptive, and convergence remains untested. The four experimental ligand conditions in the original study belong to the separate smFRET experiment. [Communications Biology MD reporting checklist](https://doi.org/10.1038/s42003-023-04653-0) · [Sampling and uncertainty guidance](https://doi.org/10.33011/livecoms.1.1.5067) · [MDAnalysis 2.11 documentation](https://docs.mdanalysis.org/2.11.0/)

I checked the image choice at the missing loop independently with the raw Cα vector between residues 211 and 224. Across 12,000 trajectory frames and four starting structures its length was at most 12.99 Å. A lattice-length bound put every other image more than 64.7 Å farther away in the deposited membrane-system GRO boxes. The corresponding lower bounds were about 169.8 Å for the four PDB boxes and 167.5 Å for the 8,002 frames with an XTC box. The GRO check also covered frames without XTC box metadata. The reconstructed vector agreed with the raw vector in every case. [Audit script](audit_loop.py)

## Rerun

From the repository root, with [uv](https://docs.astral.sh/uv/) installed:

```sh
cd molecular-dynamics
uv sync --locked --python 3.12
uv run --locked python fetch.py
uv run --locked python -m audit_loop
uv run --locked python -m analyze
uv run --locked python site/build_site.py --strict
uv run --locked python -m pytest -q
```

The fetcher downloads the 247,849,533-byte archive MD_similations.zip from Zenodo and checks its bytes against the published MD5 09ed2d660dcb22e8da81389cb29122c7. This matches the pinned deposit and checks for download corruption. MD5 and the ZIP member CRCs provide no cryptographic authentication. The fetcher stages the verified archive and selected members in unique temporary directories under data/ and replaces each file atomically once its checks pass. An interrupted run can leave a subset of complete files. Rerunning fills the input set from the verified archive. Allow about 500 MB for the archive and extracted inputs, plus the Python environment. If the archive is already available, place it at data/MD_similations.zip and run the same commands. Open [site/index.html](site/index.html) directly. The main result, default tables and responsive figures are in the HTML. Metric switching uses local JavaScript. The packaged figures and tables were produced from the verified archive. Git ignores the downloaded data and Python environment.

## Attribution and reuse

The trajectories are from Maslov et al., *Communications Biology* **6**, 362 (2023), [article DOI](https://doi.org/10.1038/s42003-023-04727-z) and [data DOI](https://doi.org/10.5281/zenodo.7722845). The deposit is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The figures and tables adapt the deposited coordinates by selecting Cα atoms, aligning, measuring and aggregating them. Preserve the source attribution and indicate modifications when reusing material under that license. The referenced [3PWH](https://www.rcsb.org/structure/3PWH) and [5G53](https://www.rcsb.org/structure/5G53) structures come from the [CC0 wwPDB archive](https://www.wwpdb.org/about/usage-policies).
