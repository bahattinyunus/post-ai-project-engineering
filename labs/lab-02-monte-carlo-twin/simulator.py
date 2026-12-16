#!/usr/bin/env python3
"""
Lab 02: Monte-Carlo Schedule Twin
Post-AI Project Engineering

DAG iş kırılımı, 3-noktalı PERT tahminleri, ayrık tedarik/entegrasyon riskleri
ve AI FinOps (token/simülasyon compute) maliyetlerini birleştirerek
N iterasyonlu olasılıksal takvim ve maliyet dijital ikizi üretir.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
from collections import defaultdict, deque
from pathlib import Path
from typing import Any

import yaml


def sample_pert(rng: random.Random, o: float, m: float, p: float, lam: float = 4.0) -> float:
    """Beta-PERT dağılımından süre örnekler."""
    if p <= o:
        return float(o)
    alpha = 1.0 + lam * (m - o) / (p - o)
    beta = 1.0 + lam * (p - m) / (p - o)
    return o + rng.betavariate(alpha, beta) * (p - o)


def percentile(sorted_vals: list[float], pct: float) -> float:
    if not sorted_vals:
        return 0.0
    k = (len(sorted_vals) - 1) * (pct / 100.0)
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return sorted_vals[int(k)]
    return sorted_vals[f] * (c - k) + sorted_vals[c] * (k - f)


def topological_sort(tasks: dict[str, dict[str, Any]]) -> list[str]:
    adj: dict[str, list[str]] = defaultdict(list)
    in_deg: dict[str, int] = {tid: 0 for tid in tasks}
    for tid, t in tasks.items():
        for dep in t.get("depends_on", []):
            adj[dep].append(tid)
            in_deg[tid] += 1

    q = deque(sorted(tid for tid, d in in_deg.items() if d == 0))
    order: list[str] = []
    while q:
        u = q.popleft()
        order.append(u)
        for v in adj[u]:
            in_deg[v] -= 1
            if in_deg[v] == 0:
                q.append(v)

    if len(order) != len(tasks):
        raise ValueError("Takvim grafında çevrim (cycle) tespit edildi; simülasyon çalıştırılamaz.")
    return order


def run_simulation(
    schedule: dict[str, Any], iterations: int = 10000, seed: int | None = 42
) -> dict[str, Any]:
    rng = random.Random(seed)
    tasks_list = schedule.get("tasks", [])
    tasks = {t["id"]: t for t in tasks_list}
    risks = schedule.get("risks", [])

    topo = topological_sort(tasks)
    succ: dict[str, list[str]] = defaultdict(list)
    for tid, t in tasks.items():
        for dep in t.get("depends_on", []):
            succ[dep].append(tid)

    durations_total: list[float] = []
    costs_total: list[float] = []
    costs_human: list[float] = []
    costs_bom: list[float] = []
    costs_ai: list[float] = []
    critical_hits: dict[str, int] = {tid: 0 for tid in tasks}
    risk_hits: dict[str, int] = {r["id"]: 0 for r in risks}

    for _ in range(iterations):
        # 1. Her görev için süre örnekle
        dur: dict[str, float] = {}
        iter_human = 0.0
        iter_bom = 0.0
        iter_ai = 0.0

        for tid, t in tasks.items():
            d = sample_pert(rng, float(t["optimistic"]), float(t["most_likely"]), float(t["pessimistic"]))
            dur[tid] = d
            iter_human += d * float(t.get("human_daily_cost_usd", 0.0))
            iter_bom += float(t.get("bom_cost_usd", 0.0))
            # AI compute maliyeti süre uzadıkça yeniden denemelerle hafif ölçeklenir
            base_ai = float(t.get("ai_compute_cost_usd", 0.0))
            scale = d / max(float(t["most_likely"]), 0.1)
            iter_ai += base_ai * max(0.8, scale)

        # 2. Ayrık risk olaylarını simüle et
        risk_cost = 0.0
        for r in risks:
            if rng.random() < float(r["probability"]):
                risk_hits[r["id"]] += 1
                target = r["affected_task"]
                if target in dur:
                    dur[target] += float(r.get("delay_days", 0.0))
                risk_cost += float(r.get("cost_impact_usd", 0.0))

        # 3. Forward pass (ES, EF)
        es: dict[str, float] = {}
        ef: dict[str, float] = {}
        for tid in topo:
            deps = tasks[tid].get("depends_on", [])
            es[tid] = max((ef[d] for d in deps), default=0.0)
            ef[tid] = es[tid] + dur[tid]

        proj_dur = max(ef.values(), default=0.0)

        # 4. Backward pass (LS, LF) -> Kritiklik indeksi
        lf: dict[str, float] = {}
        ls: dict[str, float] = {}
        for tid in reversed(topo):
            children = succ[tid]
            lf[tid] = min((ls[c] for c in children), default=proj_dur)
            ls[tid] = lf[tid] - dur[tid]
            if abs(ls[tid] - es[tid]) < 1e-6:
                critical_hits[tid] += 1

        durations_total.append(proj_dur)
        costs_human.append(iter_human)
        costs_bom.append(iter_bom + risk_cost)
        costs_ai.append(iter_ai)
        costs_total.append(iter_human + iter_bom + risk_cost + iter_ai)

    durations_total.sort()
    costs_total.sort()

    def stats(vals: list[float]) -> dict[str, float]:
        return {
            "mean": round(sum(vals) / len(vals), 2),
            "p10": round(percentile(vals, 10), 2),
            "p50": round(percentile(vals, 50), 2),
            "p85": round(percentile(vals, 85), 2),
            "p95": round(percentile(vals, 95), 2),
            "min": round(vals[0], 2),
            "max": round(vals[-1], 2),
        }

    criticality = {
        tid: round(100.0 * critical_hits[tid] / iterations, 1)
        for tid in sorted(tasks, key=lambda x: -critical_hits[x])
    }
    risk_freq = {
        r["id"]: round(100.0 * risk_hits[r["id"]] / iterations, 1) for r in risks
    }

    return {
        "project": schedule.get("project", {}),
        "iterations": iterations,
        "seed": seed,
        "duration_days": stats(durations_total),
        "total_cost_usd": stats(costs_total),
        "cost_breakdown_mean_usd": {
            "human": round(sum(costs_human) / iterations, 2),
            "bom_and_risk": round(sum(costs_bom) / iterations, 2),
            "ai_finops": round(sum(costs_ai) / iterations, 2),
        },
        "criticality_index_pct": criticality,
        "risk_trigger_pct": risk_freq,
        "_samples_duration": durations_total,
    }


def render_histogram(samples: list[float], bins: int = 12, width: int = 36) -> str:
    lo, hi = samples[0], samples[-1]
    if hi <= lo:
        return f"  [{lo:.1f}] " + "#" * width
    step = (hi - lo) / bins
    counts = [0] * bins
    for v in samples:
        idx = min(bins - 1, int((v - lo) / step))
        counts[idx] += 1
    max_c = max(counts) or 1
    lines = []
    for i, c in enumerate(counts):
        a = lo + i * step
        b = a + step
        bar = "#" * int(round(width * c / max_c))
        pct = 100.0 * c / len(samples)
        lines.append(f"  {a:5.1f} - {b:5.1f} gün | {bar:<{width}} ({pct:4.1f}%)")
    return "\n".join(lines)


def print_report(result: dict[str, Any]) -> None:
    proj = result["project"]
    d = result["duration_days"]
    c = result["total_cost_usd"]
    cb = result["cost_breakdown_mean_usd"]

    print("=" * 72)
    print(f"MONTE-CARLO SCHEDULE TWIN :: {proj.get('name', 'Proje')} (N={result['iterations']:,})")
    print("=" * 72)
    print("\n--- Takvim Olasılık Dağılımı (İş Günü) ---")
    print(f"  P50 (Medyan) : {d['p50']:6.1f} gün")
    print(f"  P85 (Taahhüt): {d['p85']:6.1f} gün  <-- Mühendislik Taahhüt Eşiği")
    print(f"  P95 (Güvenli): {d['p95']:6.1f} gün")
    print(f"  Ortalama     : {d['mean']:6.1f} gün  (Min: {d['min']:.1f} / Max: {d['max']:.1f})")

    print("\n--- Dağılım Histogramı ---")
    print(render_histogram(result["_samples_duration"]))

    print("\n--- Proje Ekonomisi & AI FinOps (USD) ---")
    print(f"  P50 Toplam Maliyet : ${c['p50']:,.2f}")
    print(f"  P85 Toplam Maliyet : ${c['p85']:,.2f}")
    print(f"  P95 Toplam Maliyet : ${c['p95']:,.2f}")
    print(
        f"  Ortalama Dağılım   : İnsan=${cb['human']:,.2f} | "
        f"BOM+Risk=${cb['bom_and_risk']:,.2f} | AI FinOps=${cb['ai_finops']:,.2f}"
    )

    print("\n--- Görev Kritiklik İndeksi (Criticality Index) ---")
    for tid, pct in result["criticality_index_pct"].items():
        marker = " <-- ANA DARBOĞAZ" if pct >= 50.0 else ""
        print(f"  {tid:10s}: %{pct:5.1f}{marker}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Lab 02: Monte-Carlo Schedule Twin")
    parser.add_argument("schedule_file", type=Path, help="Takvim & risk YAML dosyası")
    parser.add_argument("--iterations", type=int, default=10000, help="Simülasyon iterasyon sayısı")
    parser.add_argument("--seed", type=int, default=42, help="Tekrarlanabilirlik için rastgelelik tohumu")
    parser.add_argument("--json-out", type=Path, help="Sonucu JSON olarak kaydet")
    args = parser.parse_args(argv)

    with args.schedule_file.open("r", encoding="utf-8") as f:
        schedule = yaml.safe_load(f)

    result = run_simulation(schedule, iterations=args.iterations, seed=args.seed)
    print_report(result)

    if args.json_out:
        export = {k: v for k, v in result.items() if not k.startswith("_")}
        args.json_out.write_text(json.dumps(export, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\nJSON raporu kaydedildi: {args.json_out}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
