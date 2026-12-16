#!/usr/bin/env python3
"""
Lab 04: Zero-Trust Gatekeeper
Post-AI Project Engineering

Gereksinim İzlenebilirlik Matrisini (RTM) deterministik doğrulama kanıtlarıyla
(birim test, statik analiz, SIL, HIL) karşılaştırır.
  - Kapsanmamış veya başarısız SHALL gereksinimlerini reddeder
  - "AI Slop" sinyallerini (atlanan testler, 0 assertion, düşük kapsama, kritik statik hata) yakalar
  - HIGH / CRITICAL risk sınıflarında insan mühendis onayını (HITL) zorunlu kılar
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import yaml

HITL_REQUIRED_RISKS = {"HIGH", "CRITICAL"}


def evaluate_gate(rtm: dict[str, Any], evidence: dict[str, Any]) -> dict[str, Any]:
    reasons: list[str] = []
    policy = rtm.get("gate_policy", {})
    min_coverage = float(policy.get("min_coverage_pct", 85.0))
    allow_skipped = bool(policy.get("allow_skipped_tests", False))
    max_critical_static = int(policy.get("max_critical_static_issues", 0))

    # 1. Global Statik Analiz ve AI Slop kontrolleri
    static_info = evidence.get("static_analysis", {})
    crit_issues = int(static_info.get("critical_issues", 0))
    if crit_issues > max_critical_static:
        reasons.append(
            f"[STATIC] {crit_issues} kritik statik analiz hatası tespit edildi (izin verilen: {max_critical_static})."
        )

    cov = float(evidence.get("code_coverage_pct", 0.0))
    if cov < min_coverage:
        reasons.append(f"[COVERAGE] Kod kapsaması %{cov:.1f}, minimum eşik %{min_coverage:.1f} altında.")

    skipped = int(evidence.get("skipped_tests", 0))
    if not allow_skipped and skipped > 0:
        reasons.append(
            f"[AI-SLOP] {skipped} adet atlanmış (skipped) test tespit edildi — Anayasa gereği yasaktır."
        )

    # 2. Gereksinim bazlı RTM & HITL doğrulaması
    ev_by_req = {item["req_id"]: item for item in evidence.get("requirement_results", [])}
    req_statuses: list[dict[str, Any]] = []

    for req in rtm.get("requirements", []):
        rid = req["id"]
        norm = req.get("normative_level", "SHALL")
        risk = req.get("risk_level", "MEDIUM")
        expected_method = req.get("verification_method")
        needs_hitl = bool(req.get("human_approval_required", False)) or (risk in HITL_REQUIRED_RISKS)

        ev = ev_by_req.get(rid)
        req_errors: list[str] = []

        if not ev:
            if norm == "SHALL":
                req_errors.append("Doğrulama kanıtı (evidence) eksik.")
        else:
            if ev.get("status") != "PASSED":
                req_errors.append(f"Test durumu '{ev.get('status')}' (beklenen: PASSED).")
            if expected_method and ev.get("method") != expected_method:
                req_errors.append(
                    f"Doğrulama yöntemi '{ev.get('method')}' != zorunlu '{expected_method}'."
                )
            if int(ev.get("assertions_count", 0)) <= 0:
                req_errors.append("AI-SLOP: 0 assertion içeren sahte/boş doğrulama kanıtı.")

            if needs_hitl:
                signoff = ev.get("human_signoff") or {}
                if not (signoff.get("approved") is True and signoff.get("approver") and signoff.get("timestamp")):
                    req_errors.append(
                        f"HITL Eksik: '{risk}' risk sınıfındaki gereksinim için onaylı insan mühendis imzası zorunlu."
                    )

        for err in req_errors:
            reasons.append(f"[{rid}] {err}")

        req_statuses.append(
            {
                "req_id": rid,
                "normative_level": norm,
                "risk_level": risk,
                "hitl_required": needs_hitl,
                "passed": len(req_errors) == 0,
                "errors": req_errors,
            }
        )

    return {
        "verdict": "APPROVED" if len(reasons) == 0 else "REJECTED",
        "approved": len(reasons) == 0,
        "release_candidate": evidence.get("release_candidate", "unknown"),
        "commit_sha": evidence.get("commit_sha", "unknown"),
        "checked_requirements": len(req_statuses),
        "failure_count": len(reasons),
        "reasons": reasons,
        "requirement_statuses": req_statuses,
    }


def print_report(result: dict[str, Any]) -> None:
    print("=" * 72)
    print(
        f"ZERO-TRUST GATEKEEPER :: {result['release_candidate']} "
        f"(commit: {result['commit_sha']}) -> {result['verdict']}"
    )
    print("=" * 72)

    for rs in result["requirement_statuses"]:
        flag = "PASS" if rs["passed"] else "FAIL"
        hitl = "HITL" if rs["hitl_required"] else "AUTO"
        print(f"  [{flag}] {rs['req_id']:12s} | Risk: {rs['risk_level']:8s} | Mod: {hitl}")

    if result["reasons"]:
        print("\n[GEÇİT RED SEBEPLERİ]")
        for r in result["reasons"]:
            print(f"  x {r}")
    else:
        print("\n[APPROVED] Tüm deterministik kanıtlar, AI Slop savunması ve HITL imzaları doğrulandı.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Lab 04: Zero-Trust Gatekeeper")
    parser.add_argument("rtm_file", type=Path, help="RTM gereksinim YAML dosyası")
    parser.add_argument("evidence_file", type=Path, help="Deterministik doğrulama kanıt JSON dosyası")
    parser.add_argument("--json-out", type=Path, help="Geçit kararını JSON olarak kaydet")
    args = parser.parse_args(argv)

    with args.rtm_file.open("r", encoding="utf-8") as f:
        rtm = yaml.safe_load(f)
    with args.evidence_file.open("r", encoding="utf-8") as f:
        evidence = json.load(f)

    result = evaluate_gate(rtm, evidence)
    print_report(result)

    if args.json_out:
        args.json_out.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")

    return 0 if result["approved"] else 1


if __name__ == "__main__":
    sys.exit(main())
