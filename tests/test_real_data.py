"""Task 5 pipeline tests on synthetic EuRoC-format files (no network access needed)."""
import numpy as np
import pandas as pd
import pytest

from src import real_data


def _write_sequence(root, realistic, seconds=40.0, rng=None):
    rng = rng or np.random.default_rng(0)
    imu_dir = root / "mav0/imu0"
    gt_dir = root / "mav0/state_groundtruth_estimate0"
    imu_dir.mkdir(parents=True)
    gt_dir.mkdir(parents=True)
    fs = 200.0
    n = int(seconds * fs)
    t_ns = (np.arange(n) / fs * 1e9).astype(np.int64)
    t = np.arange(n) / fs
    if realistic:  # smooth handheld-like motion with small sensor noise
        w = np.array([0.7, 1.1, 0.5])
        pos = 0.3 * np.sin(w * t[:, None])
        v = 0.3 * w * np.cos(w * t[:, None])
        acc = -0.3 * w**2 * np.sin(w * t[:, None]) + [0, 0, 9.81] + 0.005 * rng.standard_normal((n, 3))
        gyro = 0.2 * np.sin(0.8 * t[:, None] + [0, 1, 2]) + 0.002 * rng.standard_normal((n, 3))
        quat = np.tile([1.0, 0, 0, 0], (n, 1))
    else:  # the kind of "dataset" the vetting must reject
        v = rng.uniform(-3, 3, (n, 3))
        pos = rng.uniform(-3, 3, (n, 3))
        acc = rng.uniform(-3, 3, (n, 3))
        gyro = rng.uniform(-3, 3, (n, 3))
        quat = np.tile([1.0, 0, 0, 0], (n, 1))
    pd.DataFrame(np.column_stack([t_ns, gyro, acc]),
                 columns=["#timestamp [ns]", "w_x", "w_y", "w_z", "a_x", "a_y", "a_z"]).astype(
        {"#timestamp [ns]": np.int64}).to_csv(imu_dir / "data.csv", index=False)
    pd.DataFrame(np.column_stack([t_ns, pos, quat, v]),
                 columns=["#timestamp", "p_x", "p_y", "p_z", "q_w", "q_x", "q_y", "q_z", "v_x", "v_y", "v_z"]
                 ).astype({"#timestamp": np.int64}).to_csv(gt_dir / "data.csv", index=False)


def test_vetting_passes_realistic(tmp_path):
    _write_sequence(tmp_path, realistic=True)
    seq = real_data.load_sequence(tmp_path)
    checks = real_data.vet(seq, provenance="synthetic test fixture")
    assert all(c["passed"] for c in checks), checks


def test_vetting_rejects_random_numbers(tmp_path):
    _write_sequence(tmp_path, realistic=False)
    seq = real_data.load_sequence(tmp_path)
    checks = {c["name"]: c["passed"] for c in real_data.vet(seq, provenance="")}
    assert not checks["temporal continuity"]
    assert not checks["non-uniform distributions"]
    assert not checks["provenance"]
    with pytest.raises(real_data.VettingError):
        real_data.main([str(tmp_path)])


def test_stationary_imu_noise_needs_stationary_flag(tmp_path):
    # A still recording: IMU columns are white noise, so the IMU continuity part must be waived.
    _write_sequence(tmp_path, realistic=True)
    seq = real_data.load_sequence(tmp_path)
    rng = np.random.default_rng(2)
    seq["acc"] = np.array([0, 0, 9.81]) + 0.02 * rng.standard_normal(seq["acc"].shape)
    seq["gyro"] = 0.002 * rng.standard_normal(seq["gyro"].shape)
    checks = {c["name"]: c["passed"] for c in real_data.vet(seq, "fixture")}
    assert not checks["temporal continuity"]
    checks = {c["name"]: c["passed"] for c in real_data.vet(seq, "fixture", stationary=True)}
    assert all(checks.values())


def test_pipeline_runs(tmp_path):
    _write_sequence(tmp_path, realistic=True)
    prep = real_data.prepare(real_data.load_sequence(tmp_path))
    noise = real_data.estimate_process_noise(prep)
    res = real_data.run_filters(prep, noise, sigma_m=np.array([1.0, 0.01]), scales=(1.0, 10.0), n_rep=1)
    for name in ("A", "B"):
        assert np.all(np.isfinite(res[name]["rms"]))
    # With precise fixes the error is small for both filters.
    assert res["B"]["rms"][1, 0] < 0.02
