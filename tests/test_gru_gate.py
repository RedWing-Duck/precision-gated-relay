"""Task 4 has no known answer; these are smoke/consistency tests only."""
import numpy as np
import pytest

torch = pytest.importorskip("torch")

from src import gru_gate  # noqa: E402


def test_manual_cell_matches_nn_gru():
    t = gru_gate._torch()
    net = gru_gate.GateNet(t, hidden=8)
    gen = t.Generator().manual_seed(0)
    inputs, _ = gru_gate.make_batch(t, gen, np.full(4, 1.0), seq_len=50)
    with t.no_grad():
        a = net(inputs)
        b, u = net.forward_with_gates(inputs)
    assert float((a - b).abs().max()) < 1e-5
    assert u.shape == (4, 50, 8)


def test_latent_is_stationary_ou():
    t = gru_gate._torch()
    gen = t.Generator().manual_seed(0)
    inputs, x = gru_gate.make_batch(t, gen, np.full(512, 1.0))
    dev = (x - inputs[..., 1]).numpy()
    assert dev.var() == pytest.approx(0.01, rel=0.05)


def test_short_training_runs():
    net, hist = gru_gate.train("B", steps=3, batch=8, verbose=False)
    rows = gru_gate.evaluate(net, pis=np.array([0.1, 10.0]), n_seqs=16)
    assert all(np.isfinite(r["variance"]) and 0 <= r["gate_open"] <= 1 for r in rows)
