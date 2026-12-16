"""Uçtan uca birim ve entegrasyon testleri (Lab 01 - Lab 04)."""

from __future__ import annotations

import importlib.util
import json
import unittest
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent


def load_module(name: str, rel_path: str) -> Any:
    path = REPO_ROOT / rel_path
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


lab01 = load_module("lab01_compiler", "labs/lab-01-living-spec-compiler/compiler.py")
lab02 = load_module("lab02_simulator", "labs/lab-02-monte-carlo-twin/simulator.py")
lab03 = load_module("lab03_icd_guard", "labs/lab-03-icd-guard/icd_guard.py")
lab04 = load_module("lab04_gatekeeper", "labs/lab-04-zero-trust-gate/gatekeeper.py")


class TestLab01LivingSpecCompiler(unittest.TestCase):
    def test_sample_spec_compiles_valid(self) -> None:
        spec_path = REPO_ROOT / "labs/lab-01-living-spec-compiler/sample_project_spec.yaml"
        spec = yaml.safe_load(spec_path.read_text(encoding="utf-8"))
        res = lab01.compile_spec(spec)
        self.assertTrue(res["valid"], msg=f"Beklenmeyen hatalar: {res['errors']}")
        self.assertEqual(res["blast_radius"]["WBS-100"], 7)
        self.assertEqual(res["blast_radius"]["WBS-400"], 0)
        self.assertEqual(res["critical_path"][0], "WBS-100")
        self.assertEqual(res["critical_path"][-1], "WBS-400")
        self.assertIn("flowchart LR", res["mermaid_dag"])

    def test_detects_cycle_and_missing_unit(self) -> None:
        broken_spec = {
            "project": {"id": "P1", "name": "Bozuk"},
            "subsystems": [{"id": "S1", "name": "Sub"}],
            "requirements": [
                {
                    "id": "REQ-1",
                    "normative_level": "SHALL",
                    "risk_level": "HIGH",
                    "subsystem": "S1",
                    "constraints": [{"metric": "lat", "operator": "<=", "value": 10}],
                    "verification": {"method": "UNIT_TEST"},
                }
            ],
            "work_packages": [
                {
                    "id": "W1",
                    "title": "A",
                    "subsystem": "S1",
                    "satisfies_reqs": ["REQ-1"],
                    "depends_on": ["W2"],
                    "estimate_days": {"optimistic": 1, "most_likely": 2, "pessimistic": 3},
                },
                {
                    "id": "W2",
                    "title": "B",
                    "subsystem": "S1",
                    "satisfies_reqs": [],
                    "depends_on": ["W1"],
                    "estimate_days": {"optimistic": 1, "most_likely": 2, "pessimistic": 3},
                },
            ],
        }
        res = lab01.compile_spec(broken_spec)
        self.assertFalse(res["valid"])
        joined = " ".join(res["errors"])
        self.assertIn("fiziksel birim", joined)
        self.assertIn("DAG Çevrimi", joined)


class TestLab02MonteCarloTwin(unittest.TestCase):
    def test_deterministic_seeded_simulation(self) -> None:
        sched_path = REPO_ROOT / "labs/lab-02-monte-carlo-twin/sample_schedule.yaml"
        sched = yaml.safe_load(sched_path.read_text(encoding="utf-8"))
        r1 = lab02.run_simulation(sched, iterations=2000, seed=123)
        r2 = lab02.run_simulation(sched, iterations=2000, seed=123)
        self.assertEqual(r1["duration_days"], r2["duration_days"])
        self.assertEqual(r1["total_cost_usd"], r2["total_cost_usd"])
        d = r1["duration_days"]
        self.assertLessEqual(d["p10"], d["p50"])
        self.assertLessEqual(d["p50"], d["p85"])
        self.assertLessEqual(d["p85"], d["p95"])
        self.assertGreater(r1["cost_breakdown_mean_usd"]["ai_finops"], 0)
        self.assertEqual(r1["criticality_index_pct"]["WBS-100"], 100.0)


class TestLab03ICDGuard(unittest.TestCase):
    def setUp(self) -> None:
        self.contract = yaml.safe_load(
            (REPO_ROOT / "labs/lab-03-icd-guard/sample_icd_contract.yaml").read_text(encoding="utf-8")
        )

    def test_valid_subsystems_pass(self) -> None:
        subs = yaml.safe_load(
            (REPO_ROOT / "labs/lab-03-icd-guard/sample_subsystems_valid.yaml").read_text(encoding="utf-8")
        )
        res = lab03.validate_icd(self.contract, subs)
        self.assertTrue(res["passed"], msg=f"Beklenmeyen ihlaller: {res['violations']}")
        self.assertGreater(res["checks_passed"], 20)

    def test_broken_subsystems_fail_with_expected_categories(self) -> None:
        subs = yaml.safe_load(
            (REPO_ROOT / "labs/lab-03-icd-guard/sample_subsystems_broken.yaml").read_text(encoding="utf-8")
        )
        res = lab03.validate_icd(self.contract, subs)
        self.assertFalse(res["passed"])
        cats = {v["category"] for v in res["violations"]}
        self.assertTrue({"voltage", "pinout", "schema", "latency", "mass"}.issubset(cats))


class TestLab04ZeroTrustGatekeeper(unittest.TestCase):
    def setUp(self) -> None:
        self.rtm = yaml.safe_load(
            (REPO_ROOT / "labs/lab-04-zero-trust-gate/sample_rtm.yaml").read_text(encoding="utf-8")
        )

    def test_pass_evidence_approved(self) -> None:
        ev = json.loads(
            (REPO_ROOT / "labs/lab-04-zero-trust-gate/sample_evidence_pass.json").read_text(encoding="utf-8")
        )
        res = lab04.evaluate_gate(self.rtm, ev)
        self.assertTrue(res["approved"], msg=f"Beklenmeyen ret: {res['reasons']}")
        self.assertEqual(res["verdict"], "APPROVED")

    def test_slop_and_missing_hitl_rejected(self) -> None:
        ev = json.loads(
            (REPO_ROOT / "labs/lab-04-zero-trust-gate/sample_evidence_fail.json").read_text(encoding="utf-8")
        )
        res = lab04.evaluate_gate(self.rtm, ev)
        self.assertFalse(res["approved"])
        self.assertEqual(res["verdict"], "REJECTED")
        joined = " ".join(res["reasons"])
        self.assertIn("AI-SLOP", joined)
        self.assertIn("HITL Eksik", joined)
        self.assertIn("REQ-COM-001", joined)


if __name__ == "__main__":
    unittest.main()
