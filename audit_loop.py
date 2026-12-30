"""Check the periodic-image choice across the missing loop in the real inputs."""
from collections import deque
from zipfile import ZipFile

import MDAnalysis as mda
import numpy as np
from MDAnalysis.lib.mdamath import triclinic_vectors

from analyze import backbone, whole_backbone
from fetch import ARCHIVE, ARRANGEMENTS, RUNS, STATES, topology_path, trajectory_path


def box_bound(dimensions):
    # The least singular value of the cell basis is a lower bound on the
    # length of any nonzero lattice translation.
    cell = triclinic_vectors(dimensions, dtype=np.float64)
    return float(np.linalg.svd(cell, compute_uv=False)[-1])


def deposited_bounds():
    with ZipFile(ARCHIVE) as archive:
        result = {}
        for arrangement, directory in ARRANGEMENTS.items():
            with archive.open(f"MD_similations/{directory}/inactive_start.gro") as stream:
                last_line = deque(stream, maxlen=1)[0]
            lengths = np.array(last_line.split(), dtype=float) * 10
            if len(lengths) != 3 or np.any(lengths <= 0):
                raise ValueError(f"Expected an orthorhombic GRO box in {directory}")
            result[arrangement] = min(lengths)
    return result


def main():
    lengths = deposited_bounds()
    smallest_margin = {label: np.inf for label in ("GRO", "starting PDB", "XTC")}
    largest_gap = 0.0
    counts = dict.fromkeys(smallest_margin, 0)
    n_frames = 0

    for arrangement in ARRANGEMENTS:
        for state in STATES:
            topology = str(topology_path(arrangement, state))
            for run in (None, *RUNS):
                paths = [topology] if run is None else [topology, str(trajectory_path(arrangement, state, run))]
                universe = mda.Universe(*paths)
                atoms = backbone(universe)
                low, high = np.searchsorted(atoms.resids, [211, 224])
                for frame in universe.trajectory:
                    xyz = atoms.positions.astype(np.float64)
                    raw = xyz[high] - xyz[low]
                    gap = np.linalg.norm(raw)
                    largest_gap = max(largest_gap, gap)
                    boxes = {"GRO": lengths[arrangement]}
                    if frame.dimensions is not None and np.all(frame.dimensions[:3] > 0):
                        label = "starting PDB" if run is None else "XTC"
                        boxes[label] = box_bound(frame.dimensions)
                    for label, length in boxes.items():
                        # By the triangle inequality the nearest other image
                        # is at least 'length - gap' away from the first endpoint.
                        margin = length - 2 * gap
                        if margin <= 0:
                            raise ValueError(f"Could not establish a unique image for {paths} at frame {frame.frame}")
                        smallest_margin[label] = min(smallest_margin[label], margin)
                        counts[label] += 1
                    recovered = whole_backbone(xyz, atoms.resids, frame.dimensions)
                    if not np.allclose(recovered[high] - recovered[low], raw, rtol=0, atol=1e-8):
                        raise ValueError(f"Reconstruction disagrees with the shortest image for {paths}")
                    n_frames += run is not None

    print(f"Audited {n_frames:,} trajectory frames and 4 starting structures. Maximum 211–224 Cα gap: {largest_gap:.2f} Å.")
    for label, count in counts.items():
        if count:
            print(f"{label} box: {count:,} coordinates checked, minimum alternative-image margin ≥ {smallest_margin[label]:.2f} Å.")


if __name__ == "__main__":
    main()
