#!/usr/bin/env python3
"""
Lab 01: Living-Spec & WBS Compiler
Post-AI Project Engineering

Makine okunabilir Spec-as-Code YAML dosyasını doğrular:
  - Gereksinim şeması, fiziksel birim (unit) zorunluluğu ve RTM kapsaması
  - WBS bağımlılık grafında (DAG) çevrim (cycle) tespiti ve topolojik dalgalar
  - Her iş paketi için Darbe Yarıçapı (Blast Radius) ve PERT Kritik Yol hesabı
  - Opsiyonel Mermaid DAG ve JSON çıktı üretimi
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict, deque
from pathlib import Path
from typing import Any

import yaml

VALID_NORMATIVE = {"SHALL", "SHOULD", "MAY"}
VALID_RISK = {"LOW", "MEDIUM", "HIGH", "CRITICAL"}
VALID_VERIFICATION = {"UNIT_TEST", "STATIC_ANALYSIS", "SIL_SIM", "HIL_TEST", "INSPECTION"}


def pert_expected(est: dict[str, float]) -> float:
    o = float(est["optimistic"])
    m = float(est["most_likely"])
    p = float(est["pessimistic"])
    return (o + 4.0 * m + p) / 6.0


def compile_spec(spec: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []

    project = spec.get("project", {})
    subsystems = spec.get("subsystems", [])
    requirements = spec.get("requirements", [])
    work_packages = spec.get("work_packages", [])

    subsystem_ids = {s["id"] for s in subsystems if "id" in s}

    # 1. Gereksinim doğrulama
    req_map: dict[str, dict[str, Any]] = {}
    for req in requirements:
        rid = req.get("id")
        if not rid:
            errors.append("Kimliği (id) olmayan gereksinim tespit edildi.")
            continue
        if rid in req_map:
            errors.append(f"Yinelenen gereksinim kimliği: {rid}")
        req_map[rid] = req

        norm = req.get("normative_level")
        if norm not in VALID_NORMATIVE:
            errors.append(f"{rid}: Geçersiz normative_level '{norm}' (beklenen: {sorted(VALID_NORMATIVE)})")

        risk = req.get("risk_level")
        if risk not in VALID_RISK:
            errors.append(f"{rid}: Geçersiz risk_level '{risk}' (beklenen: {sorted(VALID_RISK)})")

        sub = req.get("subsystem")
        if sub not in subsystem_ids:
            errors.append(f"{rid}: Tanımsız alt sistem referansı '{sub}'")

        ver = req.get("verification", {})
        if ver.get("method") not in VALID_VERIFICATION:
            errors.append(f"{rid}: Geçersiz doğrulama yöntemi '{ver.get('method')}'")

        constraints = req.get("constraints", [])
        if norm == "SHALL" and not constraints:
            warnings.append(f"{rid}: SHALL gereksiniminde sayısal kısıt (constraints) tanımlı değil.")
        for c in constraints:
            if not c.get("unit"):
                errors.append(
                    f"{rid}: '{c.get('metric', '?')}' kısıtında fiziksel birim (unit) eksik (Anayasa ihlali)."
                )

    # 2. İş paketi (WBS) doğrulama
    wp_map: dict[str, dict[str, Any]] = {}
    covered_reqs: set[str] = set()
    for wp in work_packages:
        wid = wp.get("id")
        if not wid:
            errors.append("Kimliği (id) olmayan iş paketi tespit edildi.")
            continue
        if wid in wp_map:
            errors.append(f"Yinelenen iş paketi kimliği: {wid}")
        wp_map[wid] = wp

        if wp.get("subsystem") not in subsystem_ids:
            errors.append(f"{wid}: Tanımsız alt sistem '{wp.get('subsystem')}'")

        est = wp.get("estimate_days", {})
        try:
            o, m, p = float(est["optimistic"]), float(est["most_likely"]), float(est["pessimistic"])
            if not (0 <= o <= m <= p):
                errors.append(f"{wid}: Geçersiz 3-noktalı tahmin sıralaması (O={o}, M={m}, P={p})")
        except (KeyError, TypeError, ValueError):
            errors.append(f"{wid}: Eksik veya geçersiz estimate_days alanı.")

        for rid in wp.get("satisfies_reqs", []):
            if rid not in req_map:
                errors.append(f"{wid}: Tanımsız gereksinim referansı '{rid}'")
            else:
                covered_reqs.add(rid)

    # 3. RTM kapsaması: her SHALL gereksinimi en az bir WBS ile kapsanmalı
    for rid, req in req_map.items():
        if req.get("normative_level") == "SHALL" and rid not in covered_reqs:
            errors.append(f"RTM Boşluğu: Zorunlu (SHALL) gereksinim '{rid}' hiçbir iş paketi tarafından kapsanmıyor.")

    # 4. DAG inşası ve bağımlılık kontrolü
    adj: dict[str, list[str]] = defaultdict(list)
    in_degree: dict[str, int] = {wid: 0 for wid in wp_map}
    for wid, wp in wp_map.items():
        for dep in wp.get("depends_on", []):
            if dep not in wp_map:
                errors.append(f"{wid}: Tanımsız bağımlılık '{dep}'")
                continue
            adj[dep].append(wid)
            in_degree[wid] += 1

    # 5. Kahn algoritması ile topolojik sıralama, dalgalar ve çevrim kontrolü
    waves: list[list[str]] = []
    topo_order: list[str] = []
    q = deque(sorted(wid for wid, deg in in_degree.items() if deg == 0))
    remaining_deg = dict(in_degree)

    while q:
        wave = list(q)
        waves.append(wave)
        q.clear()
        next_wave: list[str] = []
        for u in wave:
            topo_order.append(u)
            for v in adj[u]:
                remaining_deg[v] -= 1
                if remaining_deg[v] == 0:
                    next_wave.append(v)
        for nxt in sorted(next_wave):
            q.append(nxt)

    has_cycle = len(topo_order) != len(wp_map)
    if has_cycle:
        cycle_nodes = sorted(wid for wid, deg in remaining_deg.items() if deg > 0)
        errors.append(f"DAG Çevrimi (Deadlock) tespit edildi! Etkilenen düğümler: {', '.join(cycle_nodes)}")

    # 6. Darbe Yarıçapı (Blast Radius) ve PERT Kritik Yol
    blast_radius: dict[str, int] = {}
    critical_path: list[str] = []
    expected_total_days = 0.0

    if not has_cycle and wp_map:
        for wid in wp_map:
            visited: set[str] = set()
            stack = list(adj[wid])
            while stack:
                cur = stack.pop()
                if cur not in visited:
                    visited.add(cur)
                    stack.extend(adj[cur])
            blast_radius[wid] = len(visited)

        # Forward pass (PERT expected duration)
        ef: dict[str, float] = {}
        pred: dict[str, str | None] = {}
        for wid in topo_order:
            dur = pert_expected(wp_map[wid]["estimate_days"]) if "estimate_days" in wp_map[wid] else 0.0
            deps = [d for d in wp_map[wid].get("depends_on", []) if d in ef]
            if not deps:
                ef[wid] = dur
                pred[wid] = None
            else:
                best_dep = max(deps, key=lambda d: ef[d])
                ef[wid] = ef[best_dep] + dur
                pred[wid] = best_dep

        end_node = max(ef, key=lambda k: ef[k])
        expected_total_days = round(ef[end_node], 2)
        cur: str | None = end_node
        while cur is not None:
            critical_path.append(cur)
            cur = pred[cur]
        critical_path.reverse()

    # 7. Mermaid DAG diyagramı
    mermaid_lines = ["flowchart LR"]
    for wid, wp in wp_map.items():
        br = blast_radius.get(wid, 0)
        label = f"{wid}: {wp.get('title', '')} (BR:{br})"
        mermaid_lines.append(f'    {wid}["{label}"]')
    for u, vs in adj.items():
        for v in vs:
            mermaid_lines.append(f"    {u} --> {v}")

    return {
        "valid": len(errors) == 0,
        "project": project,
        "summary": {
            "subsystems_count": len(subsystems),
            "requirements_count": len(requirements),
            "work_packages_count": len(work_packages),
            "parallel_waves": len(waves),
            "expected_critical_path_days": expected_total_days,
        },
        "errors": errors,
        "warnings": warnings,
        "waves": waves,
        "blast_radius": blast_radius,
        "critical_path": critical_path,
        "mermaid_dag": "\n".join(mermaid_lines),
    }


def print_report(result: dict[str, Any]) -> None:
    proj = result["project"]
    print("=" * 72)
    print(f"LIVING-SPEC & WBS COMPILER :: {proj.get('id', 'N/A')} - {proj.get('name', 'Adsız Proje')}")
    print("=" * 72)

    s = result["summary"]
    print(
        f"Alt Sistem: {s['subsystems_count']} | Gereksinim: {s['requirements_count']} | "
        f"İş Paketi: {s['work_packages_count']} | Paralel Dalga: {s['parallel_waves']}"
    )
    print(f"Beklenen Kritik Yol (PERT): {s['expected_critical_path_days']} gün")
    if result["critical_path"]:
        print(f"Kritik Yol: {' -> '.join(result['critical_path'])}")

    print("\n--- Paralel Yürütme Dalgaları (Topological Waves) ---")
    for idx, wave in enumerate(result["waves"], 1):
        print(f"  Dalga {idx}: {', '.join(wave)}")

    print("\n--- Darbe Yarıçapı (Blast Radius — En Yüksek Riskli Düğümler) ---")
    for wid, br in sorted(result["blast_radius"].items(), key=lambda x: (-x[1], x[0])):
        print(f"  {wid:10s} -> {br} alt düğümü etkiler")

    if result["warnings"]:
        print("\n[UYARILAR]")
        for w in result["warnings"]:
            print(f"  ! {w}")

    if result["errors"]:
        print("\n[DOĞRULAMA HATALARI — DERLEME BAŞARISIZ]")
        for e in result["errors"]:
            print(f"  x {e}")
    else:
        print("\n[OK] Spec-as-Code doğrulaması ve DAG derlemesi başarıyla tamamlandı.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Lab 01: Living-Spec & WBS Compiler")
    parser.add_argument("spec_file", type=Path, help="Spec-as-Code YAML dosya yolu")
    parser.add_argument("--mermaid", action="store_true", help="Mermaid DAG çıktısını yazdır")
    parser.add_argument("--json-out", type=Path, help="Derleme raporunu JSON olarak kaydet")
    args = parser.parse_args(argv)

    with args.spec_file.open("r", encoding="utf-8") as f:
        spec = yaml.safe_load(f)

    result = compile_spec(spec)
    print_report(result)

    if args.mermaid:
        print("\n--- Mermaid DAG ---")
        print(result["mermaid_dag"])

    if args.json_out:
        args.json_out.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\nJSON raporu kaydedildi: {args.json_out}")

    return 0 if result["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
