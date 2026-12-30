"""Describe Cα geometry in the twelve Maslov et al. production trajectories."""
import csv
import json
from pathlib import Path

import MDAnalysis as mda
import numpy as np
from MDAnalysis.lib.distances import minimize_vectors

from fetch import ARRANGEMENTS, MD5, RUNS, STATES, topology_path, trajectory_path

SITE = Path(__file__).resolve().parent / "site"
# Interior slices of TM1–TM7, in native A2A numbering. These are analysis masks.
TM = ((10, 32), (43, 64), (79, 102), (117, 135), (177, 204), (224, 254), (267, 287))
TM6_END = (224, 236)
LANDMARKS = (102, 225, 228, 310)
METRICS = {
    "r102_e228": ("R102–E228 Cα distance", "Intracellular TM3–TM6 spacing.", True),
    "c225_c310": ("225–310 Cα distance", "Backbone separation of the two label attachment sites.", False),
    "tm6_rmsd_tm": ("TM6 RMSD · seven-helix fit", "Cα RMSD for residues 224–236 after fitting all seven TM masks.", False),
    "tm6_rmsd_alt": ("TM6 RMSD · core fit", "Same RMSD after fitting TM1–TM4 and TM7.", False),
}
WINDOWS = {"Frames 0–999": (0, 999), "Frames 0–499": (0, 499), "Frames 500–999": (500, 999)}


def mask(resids, intervals):
    result = np.zeros(len(resids), dtype=bool)
    for low, high in intervals:
        result |= (resids >= low) & (resids <= high)
    return result


def whole_backbone(xyz, resids, box):
    """Image each Cα relative to the previous Cα, including the modeled loop gap."""
    steps = np.diff(np.asarray(xyz, dtype=np.float64), axis=0)
    if box is not None and np.all(np.asarray(box)[:3] > 0):
        steps = minimize_vectors(steps, box)
    lengths = np.linalg.norm(steps, axis=1)
    adjacent = np.diff(resids) == 1
    if not np.isfinite(lengths).all() or (lengths[adjacent] > 5).any() or (lengths[~adjacent] > 25).any():
        raise ValueError("Broken Cα trace after periodic imaging")
    return np.vstack((np.zeros(3), np.cumsum(steps, axis=0)))


def aligned(mobile, reference, fit):
    """Least-squares rigid fit with proper rotations, never a reflection."""
    origin = mobile[fit].mean(axis=0)
    target = reference[fit].mean(axis=0)
    left, _, right = np.linalg.svd((mobile[fit] - origin).T @ (reference[fit] - target))
    left[:, -1] *= np.linalg.det(left @ right)
    return (mobile - origin) @ left @ right + target


def measures(xyz, reference, resids):
    tm6 = mask(resids, (TM6_END,))
    full_fit = mask(resids, TM)
    core_fit = mask(resids, (*TM[:4], TM[6]))
    r102, c225, e228, c310 = np.searchsorted(resids, LANDMARKS)
    return (
        np.linalg.norm(xyz[r102] - xyz[e228]),
        np.linalg.norm(xyz[c225] - xyz[c310]),
        rmsd(aligned(xyz, reference, full_fit)[tm6], reference[tm6]),
        rmsd(aligned(xyz, reference, core_fit)[tm6], reference[tm6]),
    )


def rmsd(mobile, reference):
    return np.sqrt(np.mean(np.sum((mobile - reference) ** 2, axis=1)))


def backbone(universe):
    # A protein selection would omit the dyes' modified cysteine residues.
    ca = universe.select_atoms("name CA and resid 3:316")
    expected = np.r_[3:212, 224:317]
    if not np.array_equal(ca.resids, expected):
        raise ValueError("The topology does not match the deposited receptor numbering")
    for resid, names in {102: {"ARG"}, 228: {"GLU"}, 225: {"ATT", "ALX"}, 310: {"ATT", "ALX"}}.items():
        if ca.resnames[np.searchsorted(ca.resids, resid)] not in names:
            raise ValueError(f"Unexpected residue identity at {resid}")
    return ca


def production_clock(header_times, name):
    # MDAnalysis reads the XTC time field as ps. All deposited files encode
    # 0.1 increments, but the archive README specifies 1 ns per saved frame.
    expected = np.arange(1000, dtype=float)
    if len(header_times) != len(expected) or not np.allclose(
        header_times, expected * 0.1, rtol=0, atol=1e-4
    ):
        raise ValueError(f"Unexpected XTC header time grid in {name}")
    return expected


def read_runs():
    source = mda.Universe(str(topology_path("label1", "inactive")))
    ca = backbone(source)
    reference = whole_backbone(ca.positions, ca.resids, source.dimensions)
    records = []
    starts = []
    for arrangement in ARRANGEMENTS:
        for state in STATES:
            topology = topology_path(arrangement, state)
            initial = mda.Universe(str(topology))
            atoms = backbone(initial)
            start = whole_backbone(atoms.positions, atoms.resids, initial.dimensions)
            starts.extend(
                {"arrangement": arrangement, "state": state, "metric": metric, "value": value}
                for metric, value in zip(METRICS, measures(start, reference, atoms.resids), strict=True)
            )
            for run in RUNS:
                path = trajectory_path(arrangement, state, run)
                universe = mda.Universe(str(topology), str(path))
                atoms = backbone(universe)
                times = []
                values = []
                for frame in universe.trajectory:
                    times.append(frame.time)
                    xyz = whole_backbone(atoms.positions, atoms.resids, frame.dimensions)
                    values.append(measures(xyz, reference, atoms.resids))
                frame_indices = production_clock(times, path.name)
                records.append((arrangement, state, run, frame_indices, np.asarray(values)))
                print(f"{arrangement} {state} {run}: {len(frame_indices)} frames, XTC header {times[0]:g} to {times[-1]:g} ps")
    return ca.resids, reference, starts, records


def window_values(times, values, bounds):
    start, end = bounds
    return values[(times >= start) & (times <= end)]


def summarize(records):
    replicates = []
    for arrangement, state, run, times, values in records:
        metrics = {}
        for name, series in zip(METRICS, values.T, strict=True):
            metrics[name] = dict(mean=series.mean(), sd=series.std(ddof=1), min=series.min(), max=series.max())
        replicates.append(dict(run_id=f"{arrangement}-{state}-{run}", state=state,
                               arrangement=arrangement, replicate=run, n_frames=len(times), metrics=metrics))

    sensitivity = []
    summaries = []
    for arrangement in ARRANGEMENTS:
        for state in STATES:
            group = [(times, values) for label, condition, _, times, values in records
                     if (label, condition) == (arrangement, state)]
            for index, metric in enumerate(METRICS):
                alignment = {"tm6_rmsd_tm": "Seven helices", "tm6_rmsd_alt": "TM1–4 and TM7"}.get(metric, "None")
                for window, bounds in WINDOWS.items():
                    means = [window_values(times, values[:, index], bounds).mean() for times, values in group]
                    average = float(np.mean(means))
                    sensitivity.append(dict(metric=metric, window=window, alignment=alignment,
                                            arrangement=arrangement, state=state, mean=average))
                    if bounds == (0, 999):
                        summaries.append(dict(metric=metric, state=state, arrangement=arrangement,
                                              n=len(means), mean_of_means=average,
                                              min_of_means=min(means), max_of_means=max(means)))
    return replicates, summaries, sensitivity


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_results(starts, records):
    replicates, summaries, sensitivity = summarize(records)
    write_csv(SITE / "replicate_metrics.csv", [
        {"run_id": row["run_id"], "state": row["state"], "arrangement": row["arrangement"],
         "replicate": row["replicate"], "n_frames": row["n_frames"], "metric": metric, **stats}
        for row in replicates for metric, stats in row["metrics"].items()
    ])
    write_csv(SITE / "sensitivity.csv", sensitivity)
    write_csv(SITE / "starting_geometry.csv", starts)
    # Retain detailed window-level means as small derived data.
    write_csv(SITE / "replicate_windows.csv", [
        {"arrangement": label, "state": state, "replicate": run, "window": window,
         "metric": metric, "n_frames": len(series), "mean": series.mean()}
        for label, state, run, times, values in records
        for window, bounds in WINDOWS.items()
        for metric, values_column in zip(METRICS, values.T, strict=True)
        for series in [window_values(times, values_column, bounds)]
    ])
    content = json.loads((SITE.parent / "page_copy.json").read_text(encoding="utf-8"))
    content.update(status="ready", replicates=replicates, summaries=summaries,
                   sensitivity=sensitivity, starting_geometry=starts)
    content["source"]["archive_md5"] = MD5
    content["metrics"] = [
        dict(id=metric, label=label, unit="Å", description=description, primary=primary)
        for metric, (label, description, primary) in METRICS.items()
    ]
    deltas = []
    for arrangement in ARRANGEMENTS:
        groups = {row["state"]: row["mean_of_means"] for row in summaries
                  if row["arrangement"] == arrangement and row["metric"] == "r102_e228"}
        deltas.append(groups["active"] - groups["inactive"])
    content["copy"]["finding"] = (
        f"The TM3–TM6 gap averaged {deltas[0]:.2f} Å wider in the active-like runs with "
        f"Atto647N at residue 225 and {deltas[1]:.2f} Å wider with Alexa488 at 225. "
        "The deposited starting models already showed most of that difference."
    )
    (SITE / "results.json").write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    from figures import render

    resids, reference, starts, records = read_runs()
    render(SITE / "assets", resids, reference, records)
    write_results(starts, records)


if __name__ == "__main__":
    main()
