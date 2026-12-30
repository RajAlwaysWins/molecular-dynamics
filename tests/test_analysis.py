import csv
import json
from pathlib import Path

import numpy as np
import pytest

from analyze import METRICS, aligned, production_clock, rmsd, whole_backbone


def test_rigid_fit_recovers_pose_without_reflection():
    reference = np.array([[0., 0., 0.], [1., 0., 0.], [0., 2., 0.], [0., 0., 3.]])
    rotation = np.array([[0., -1., 0.], [1., 0., 0.], [0., 0., 1.]])
    fit = np.ones(len(reference), dtype=bool)
    mobile = reference @ rotation + [10., -8., 3.]
    assert rmsd(aligned(mobile, reference, fit), reference) == pytest.approx(0, abs=1e-12)
    assert rmsd(aligned(reference * [-1., 1., 1.], reference, fit), reference) > 0.5


def test_backbone_images_wrapped_chain_and_rejects_impossible_steps():
    coords = np.array([[18., 2., 2.], [1.8, 2., 2.], [5.6, 2., 2.]], dtype=np.float32)
    box = np.array([20., 20., 20., 90., 90., 90.], dtype=np.float32)
    resids = np.arange(3, 6)
    imaged = whole_backbone(coords, resids, box)
    np.testing.assert_allclose(imaged[:, 0], [0., 3.8, 7.6], atol=1e-6)
    with pytest.raises(ValueError, match="Broken Cα trace"):
        whole_backbone(coords, resids, None)


def test_archive_grid_is_validated_but_windows_use_saved_indices():
    grid = np.arange(1000) * 0.1
    np.testing.assert_array_equal(production_clock(grid, "test.xtc"), np.arange(1000))
    with pytest.raises(ValueError, match="Unexpected XTC"):
        production_clock(grid[:-1], "test.xtc")
    with pytest.raises(ValueError, match="Unexpected XTC"):
        production_clock(grid * 10, "test.xtc")


def test_published_results_keep_all_runs_and_window_counts():
    site = Path(__file__).resolve().parents[1] / "site"
    data = json.loads((site / "results.json").read_text(encoding="utf-8"))
    runs = data["replicates"]
    assert len({run["run_id"] for run in runs}) == len(runs) == 12
    for run in runs:
        assert set(run["metrics"]) == set(METRICS)
        assert run["n_frames"] == 1000
    with (site / "replicate_windows.csv").open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 12 * 3 * len(METRICS)
    for row in rows:
        assert int(row["n_frames"]) == (1000 if row["window"] == "Frames 0–999" else 500)
    distances = [row for row in data["summaries"] if row["metric"] == "r102_e228"]
    assert max(row["max_of_means"] for row in distances if row["state"] == "inactive") < min(
        row["min_of_means"] for row in distances if row["state"] == "active"
    )
    for asset in data["assets"].values():
        assert asset["alt"] and (site / asset["src"]).is_file()
    assert all((site / item["href"]).is_file() for item in data["downloads"])
