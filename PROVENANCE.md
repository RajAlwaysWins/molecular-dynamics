# Provenance

This note records the public sources, access checks, numbering, and reuse terms used for the human A2A molecular-dynamics project. See the project README for measured results.

## Data actually used

GPCRmd trajectory pages currently redirect to account login, so the paired GPCRmd A2A runs could not be acquired without an account. The substitute input is the molecular-dynamics deposit from Maslov et al., *Communications Biology* (2023).

| Item | Identifier |
| --- | --- |
| Paper | [Maslov et al., Commun Biol 6, 362 (2023)](https://doi.org/10.1038/s42003-023-04727-z); PMC [PMC10070357](https://pmc.ncbi.nlm.nih.gov/articles/PMC10070357/) |
| Zenodo record | [10.5281/zenodo.7722845](https://doi.org/10.5281/zenodo.7722845) (concept DOI [10.5281/zenodo.7722844](https://doi.org/10.5281/zenodo.7722844)) |
| MD archive | `MD_similations.zip` (filename spelling as deposited), 247,849,533 bytes, MD5 `09ed2d660dcb22e8da81389cb29122c7` |
| Local checksum | The downloaded archive matches that Zenodo size and MD5 |
| Parallel file listing | [github.com/porekhov/A2a_smFRET](https://github.com/porekhov/A2a_smFRET) |

The Zenodo record is open access under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The same license covers the paper ([Crossref](https://api.crossref.org/works/10.1038/s42003-023-04727-z); [UHasselt deposit](https://documentserver.uhasselt.be/handle/1942/40052)). Cite Maslov et al. and the Zenodo DOI, link the license, and note any modification of the deposited files. The GitHub repository has no separate license file.

The paper’s data-availability statement points to Zenodo for MD structures, topologies, and trajectories. The archive includes those files plus the production settings, final snapshots, and dye parameters.

## GPCRmd candidate trajectories

The original plan was a matched human A2A pair from PDB [5UIG](https://www.rcsb.org/structure/5UIG). Live GPCRmd pages for dynamics 773, 774, and 799 returned HTTP 302 to `/accounts/login/`. The public [GPCRmd dataset list](https://www.gpcrmd.org/dynadb/datasets/) identifies the following systems.

| GPCRmd ID | System |
| --- | --- |
| [773](https://www.gpcrmd.org/dynadb/dynamics/id/773/) | A2A apo, PDB 5UIG |
| [774](https://www.gpcrmd.org/dynadb/dynamics/id/774/) | A2A complex with Cmpd-1, InChIKey `UJHUYWLZLDBDSR-UHFFFAOYSA-N`, PDB 5UIG |
| [799](https://www.gpcrmd.org/dynadb/dynamics/id/799/) | CCR2 apo, PDB [6GPX](https://www.rcsb.org/structure/6GPX) |

[Aranda-García et al., Nat Commun 16, 2025](https://doi.org/10.1038/s41467-025-57034-y) is internally inconsistent. The Fig. 2c,d caption assigns 5UIG / GPCRmd 773 / trajectory 15597 to A2A and 6GPX / GPCRmd 799 / trajectory 15764 to CCR2. The body text then calls the 5UIG apo run GPCRmd 799 / trajectory 15764. The dataset list and the caption both identify 773 as A2A apo and 799 as CCR2 apo. The dataset list identifies the matched 5UIG ligand entry as 774.

5UIG is the 3.5 Å crystal structure of human A2A with an ICL3 BRIL fusion, bound to Cmpd-1 ([Sun et al., PNAS 2017](https://doi.org/10.1073/pnas.1621423114); ligand CCD [8D1](https://www.rcsb.org/ligand/8D1)). GPCRmd second-edition simulations used GPCRdb refined structures with stabilizing mutations reverted, POPC, TIP3P, 0.15 M NaCl, CHARMM36m/CGenFF, ACEMD3, and 3 × 500 ns production ([protocol](https://doi.org/10.1038/s41467-025-57034-y); [pipeline](https://github.com/GPCRmd/simulation_pipeline)).

GPCRmd’s [legal notice (11 Nov 2025)](https://www.gpcrmd.org/legal-notice/) limits the community dataset to personal, academic, and non-commercial use, requires citation of [Rodríguez-Espigares et al., Nat Methods 2020](https://doi.org/10.1038/s41592-020-0884-y), and asks for the acknowledgement “We acknowledge the use of the GPCRmd database (https://www.gpcrmd.org).” The 2020 paper described the repository as CC BY 4.0; the 2025 notice is the current site term. The 2025 Nature Communications article itself is CC BY-NC-ND 4.0.

## Maslov MD systems

Maslov and colleagues ran dye-labeled receptor simulations to interpret smFRET measurements.

Starting models:

- Inactive: [3PWH](https://www.rcsb.org/structure/3PWH), thermostabilized A2A–ZM241385, 3.30 Å ([Doré et al., Structure 2011](https://doi.org/10.1016/j.str.2011.06.014)). Stabilizing mutations were reverted. Residues 3–316 were modeled. ICL3 residues 212–223 were omitted so they would not collide with the dye at position 225. Experimental 3PWH coordinates cover residues 7–305, so 306–316 were modeled from [5G53](https://www.rcsb.org/structure/5G53).
- Active: targeted MD toward 5G53, A2A bound to NECA and mini-Gs, 3.40 Å ([Carpenter et al., Nature 2016](https://doi.org/10.1038/nature18966)). Mini-Gs is the targeting template; production files are receptor plus dyes.

Two swapped dye arrangements were used, matching the paper’s L225C<sup>6.27</sup> / Q310C<sup>8.65</sup> labels. Simulations used Atto647N-maleimide in place of experimental Atto643-maleimide, plus Alexa488-C5-maleimide.

| Labeling | GitHub starting PDB | Production trajectories |
| --- | --- | --- |
| Atto647N on 225, Alexa488 on 310 | `inactive_ATT225_ALX310.pdb`, `active_ATT225_ALX310.pdb` | `inactive_1.xtc`–`inactive_3.xtc`, `active_1.xtc`–`active_3.xtc` |
| Alexa488 on 225, Atto647N on 310 | `inactive_ALX225_ATT310_alt.pdb`, `active_ALX225_ATT310_alt.pdb` | `inactive_1_alt.xtc`–`inactive_3_alt.xtc`, `active_1_alt.xtc`–`active_3_alt.xtc` |

GitHub and the Zenodo archive both contain 12 production XTC files, each described as 1 µs with frames every 1 ns (1000 frames). Zenodo stores them in `MD_similations/ATT225_ALX310/` and `MD_similations/ALX225_ATT310/`. Starting PDBs and GRO files contain residues 3–316 with `ATT`/`ALX` at 225/310 and no ZM241385 or NECA. Residues 212–223 are absent, matching the omitted ICL3 stretch. Because of that gap, each topology splits the receptor into `Protein_chain_A` and `Protein_chain_B`.

Deposited `topol.top` and `inactive_start.gro` files differ from the Methods atom counts:

| Quantity | Paper Methods | Deposited ATT225_ALX310 | Deposited ALX225_ATT310 |
| --- | --- | --- | --- |
| POPC | 203 | 202 | 202 |
| SOL | not stated | 14,913 | 14,905 |
| Na+ / Cl− | 68 / 75 | 68 / 75 | 68 / 75 |
| Atoms | 76,765 / 76,810 | 76,935 | 76,911 |
| Box | 9.02 × 9.02 × 9.20 nm³; 9.01 × 9.01 × 9.19 nm³ | 9.07310 × 9.07310 × 9.30000 nm³ | same box |

The archive force-field directory is `charmm36-mar2019.ff`. The `topol.top` header records `pdb2gmx` from GROMACS 2020.1; the paper reports production with GROMACS 2020.2.

### Ambiguous “six simulations” wording

The Methods first mention six simulations, then describe triplicate 1000 ns production for both conformations. The GitHub README, Zenodo `README.txt`, and both file inventories identify 12 production runs in total, with three per conformation and dye arrangement.

### Simulation conditions (MD only)

Paper Methods:

- Setup: CHARMM-GUI; 203 POPC lipids; 68 Na+ and 75 Cl−; standard pH 7 ionization.
- Variant 1: 76,765 atoms; box 9.02 × 9.02 × 9.20 nm³.
- Variant 2: 76,810 atoms; box 9.01 × 9.01 × 9.19 nm³.
- Engine: GROMACS 2020.2; PLUMED for targeted MD.
- Force field: CHARMM36m for protein, lipids, and ions; CGenFF 3.0.1 via CGenFF web service 1.0.0 for dyes.
- Equilibration: CHARMM-GUI protocol; 1 fs then 2 fs steps.
- Targeted MD to 5G53: 100 ns; 50,000 kJ/mol on protein Cα; Nosé–Hoover 313.3 K; Parrinello–Rahman 1 bar.
- Production: triplicate 1000 ns NVT; Nosé–Hoover 313.3 K; 4 fs step with hydrogen-mass repartitioning and LINCS; 10 ns pre-production equilibration discarded.
- Protein Cα atoms were held by harmonic restraints of 1000 kJ/mol/nm² during production.
- Dyes were coupled to a separate 450 K bath to enhance label sampling.

Deposited production files:

- `production.mdp`: `dt = 0.004`, `nsteps = 250000000` (1000 ns), NVT (`pcoupl` commented out), Nosé–Hoover groups `protein`, `labels`, `sol_memb` at 313.3 / 450 / 313.3 K, `define = -DPOSRES`.
- Topology `POSRES` blocks include `posre_Protein_chain_A.itp` and `posre_Protein_chain_B.itp`, which restrain all heavy atoms at 1000 kJ/mol/nm². Separate `posre_CA_*.itp` files exist and would be selected by `-DPOSRES_CA`, which the deposited production mdp does not set.

The paper describes Cα restraints. The deposited production define selects the heavy-atom restraint files. The exact production restraint mask remains uncertain. The measured backbone distances stay close to the deposited starting geometry. The 450 K dye bath enhances label sampling.

## Numbering and structural landmarks

Use UniProt [P29274](https://www.uniprot.org/uniprotkb/P29274) / `AA2AR_HUMAN` residue numbers. PDB 5UIG, 3PWH, and 5G53, and the Maslov starting PDBs, use that numbering for the landmarks below. Generic numbers follow Ballesteros–Weinstein and the GPCRdb structure-based scheme ([Isberg et al., Trends Pharmacol Sci 2015](https://doi.org/10.1016/j.tips.2014.11.001); [GPCRdb numbering notes](https://docs.gpcrdb.org/generic_numbering.html)).

| Residue | UniProt / PDB | Generic | Role |
| --- | --- | --- | --- |
| R102 | Arg | 3.50×50 | DRY arginine; ionic-lock partner |
| E228 | Glu | 6.30×30 | TM6 ionic-lock partner |
| L225 | Leu in wild type; Cys in the MD models | 6.27×27 | TM6 dye site |
| V229 | Val | 6.31×31 | adjacent TM6 site used in some A2A labels |
| Y288 | Tyr | 7.53×53 | NPxxY tyrosine |
| Q310 | Gln in wild type; Cys in the MD models; Asn in 5G53 | 8.65×65 | helix 8 dye site |

GPCRdb refined 5UIG segments ([gpcrdb.org/structure/refined/5UIG](https://gpcrdb.org/structure/refined/5UIG)):

| Segment | Residues |
| --- | --- |
| TM1 | 1–34 |
| TM2 | 39–69 |
| TM3 | 73–108 |
| TM4 | 117–142 |
| TM5 | 173–213 |
| ICL3 | 214–218 in the refined 5UIG model; Maslov omitted 212–223, and those residues are absent from the deposited coordinates |
| TM6 | 219–259 |
| TM7 | 266–291 |
| H8 | 292–314 |

UniProt transmembrane ranges differ (for example TM6 235–258) and should not be mixed with the GPCRdb table. For class A GPCRmd-style intracellular opening, the 2025 paper used Cα distances at 2×46 and 6×37, which are L48 and L235 in A2A.

5UIG also contains a BRIL insertion between L208 and E219. Any 5UIG-based view needs that fusion removed or mapped before applying the residue numbers above. PDB files are [CC0](https://www.wwpdb.org/about/usage-policies).

## MD reporting standards

Report each production replicate separately, then summarize across replicates. Adjacent frames are correlated, so uncertainty should come from independent replicates or from effective-sample methods such as block averaging, not from treating every frame as independent ([Grossfield et al., LiveCoMS 2019](https://doi.org/10.33011/livecoms.1.1.5067)). Alignment choice and the time window used after discarding equilibration should be stated. For this deposit, also state the production restraints, the omitted ICL3 stretch, the two dye arrangements, and that inactive versus active labels refer to restrained starting poses.

## Access notes

- GPCRmd `/view/` and `/dynadb/dynamics/id/` URLs required login on 29 Dec 2026. Dataset and legal-notice pages remained public.
- The Zenodo record metadata and archive were accessible without authentication. The download matches the published size and MD5.
- GitHub file listing and starting PDBs were readable without authentication.
- The archive README reports a nominal 1 ns per stored frame. Every XTC time field spans 0–99.9 in 0.1 increments, which MDAnalysis interprets as picoseconds. The analysis uses the validated frame order for all windows.
