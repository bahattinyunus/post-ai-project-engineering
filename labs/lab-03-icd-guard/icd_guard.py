#!/usr/bin/env python3
"""
Lab 03: Contract-First ICD Guard
Post-AI Project Engineering

Kilitli ICD sözleşmesi (elektriksel/güç, pinout, veri/API şeması, gecikme, mekanik zarf)
ile alt sistemlerin (provider & consumer) beyanlarını otomatik denetler.
Herhangi bir uyumsuzlukta CI hattını kırmak için çıkış kodu 1 döndürür.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import yaml


def _norm_pinout(pinout: dict[Any, str]) -> dict[str, str]:
    return {str(k): str(v) for k, v in pinout.items()}


def validate_icd(contract: dict[str, Any], subsystems: dict[str, Any]) -> dict[str, Any]:
    violations: list[dict[str, str]] = []
    checks_passed = 0

    decl_elec = {i["id"]: i for i in subsystems.get("electrical_declarations", [])}
    decl_data = {i["id"]: i for i in subsystems.get("data_declarations", [])}
    decl_mech = {i["id"]: i for i in subsystems.get("mechanical_declarations", [])}

    def fail(iface_id: str, category: str, message: str) -> None:
        violations.append({"interface": iface_id, "category": category, "message": message})

    # 1. Elektriksel & Pinout Kontrolleri
    for spec in contract.get("electrical_interfaces", []):
        iid = spec["id"]
        decl = decl_elec.get(iid)
        if not decl:
            fail(iid, "electrical", "Alt sistem elektriksel beyanı bulunamadı.")
            continue

        prov = decl.get("provider_impl", {})
        cons = decl.get("consumer_impl", {})

        # Konnektör uyumu
        for role, impl in [("Sağlayıcı", prov), ("Tüketici", cons)]:
            if impl.get("connector") != spec["connector"]:
                fail(
                    iid,
                    "connector",
                    f"{role} konnektörü '{impl.get('connector')}', sözleşme '{spec['connector']}' ile uyumsuz.",
                )
            else:
                checks_passed += 1

        # Voltaj aralığı
        v_out = float(prov.get("voltage_out_v", -1))
        if not (spec["voltage_min_v"] <= v_out <= spec["voltage_max_v"]):
            fail(
                iid,
                "voltage",
                f"Sağlayıcı çıkış voltajı {v_out}V, sözleşme aralığı [{spec['voltage_min_v']}V, {spec['voltage_max_v']}V] dışında.",
            )
        else:
            checks_passed += 1

        # Akım bütçesi
        i_cap = float(prov.get("max_current_a", 0))
        i_draw = float(cons.get("peak_current_a", 0))
        if i_draw > spec["max_current_a"]:
            fail(iid, "current", f"Tüketici tepe akımı ({i_draw}A) sözleşme sınırını ({spec['max_current_a']}A) aşıyor.")
        elif i_draw > i_cap:
            fail(iid, "current", f"Tüketici tepe akımı ({i_draw}A) sağlayıcı kapasitesini ({i_cap}A) aşıyor.")
        else:
            checks_passed += 1

        # Ripple
        ripple = float(prov.get("ripple_mv", 0))
        if ripple > float(spec["ripple_max_mv"]):
            fail(iid, "ripple", f"Voltaj dalgalanması ({ripple} mV) üst sınırı ({spec['ripple_max_mv']} mV) aşıyor.")
        else:
            checks_passed += 1

        # Pinout birebir eşleşmesi
        expected_pins = _norm_pinout(spec["pinout"])
        for role, impl in [("Sağlayıcı", prov), ("Tüketici", cons)]:
            got_pins = _norm_pinout(impl.get("pinout", {}))
            if got_pins != expected_pins:
                fail(
                    iid,
                    "pinout",
                    f"{role} pinout uyumsuzluğu! Beklenen: {expected_pins} | Beyan: {got_pins}",
                )
            else:
                checks_passed += 1

    # 2. Veri / Protokol / API Şema Kontrolleri
    for spec in contract.get("data_interfaces", []):
        iid = spec["id"]
        decl = decl_data.get(iid)
        if not decl:
            fail(iid, "data", "Alt sistem veri arayüzü beyanı bulunamadı.")
            continue

        prov = decl.get("provider_impl", {})
        cons = decl.get("consumer_impl", {})

        for role, impl in [("Sağlayıcı", prov), ("Tüketici", cons)]:
            if impl.get("protocol") != spec["protocol"]:
                fail(iid, "protocol", f"{role} protokolü '{impl.get('protocol')}' != '{spec['protocol']}'.")
            else:
                checks_passed += 1
            if int(impl.get("baud_rate_bps", 0)) != int(spec["baud_rate_bps"]):
                fail(
                    iid,
                    "baud_rate",
                    f"{role} baud hızı {impl.get('baud_rate_bps')} != {spec['baud_rate_bps']}.",
                )
            else:
                checks_passed += 1

        rate = float(prov.get("publish_rate_hz", 0))
        if rate < float(spec["rate_hz_min"]):
            fail(iid, "rate", f"Yayın frekansı ({rate} Hz) minimum sınırın ({spec['rate_hz_min']} Hz) altında.")
        else:
            checks_passed += 1

        latency = float(prov.get("measured_latency_ms", 0)) + float(cons.get("parse_latency_ms", 0))
        if latency > float(spec["max_latency_ms"]):
            fail(
                iid,
                "latency",
                f"Toplam gecikme ({latency:.1f} ms) sözleşme üst sınırını ({spec['max_latency_ms']} ms) aşıyor.",
            )
        else:
            checks_passed += 1

        required_fields = {f["name"]: f["type"] for f in spec["payload_schema"]["required_fields"]}
        for role, impl in [("Sağlayıcı", prov), ("Tüketici", cons)]:
            got_fields = {f["name"]: f["type"] for f in impl.get("fields", [])}
            for fname, ftype in required_fields.items():
                if fname not in got_fields:
                    fail(iid, "schema", f"{role} payload şemasında zorunlu alan '{fname}' eksik.")
                elif got_fields[fname] != ftype:
                    fail(
                        iid,
                        "schema",
                        f"{role} alanında tip uyuşmazlığı: '{fname}' beklenen='{ftype}', beyan='{got_fields[fname]}'.",
                    )
                else:
                    checks_passed += 1

    # 3. Mekanik & Termal Zarf Kontrolleri
    for spec in contract.get("mechanical_interfaces", []):
        iid = spec["id"]
        decl = decl_mech.get(iid)
        if not decl:
            fail(iid, "mechanical", "Alt sistem mekanik beyanı bulunamadı.")
            continue

        cons = decl.get("consumer_impl", {})
        mass = float(cons.get("mass_g", 0))
        if mass > float(spec["max_mass_g"]):
            fail(iid, "mass", f"Kütle ({mass} g) sözleşme üst sınırını ({spec['max_mass_g']} g) aşıyor.")
        else:
            checks_passed += 1

        env_spec = spec["envelope_mm"]
        env_got = cons.get("dimensions_mm", {})
        for axis, limit_key in [("x", "x_max"), ("y", "y_max"), ("z", "z_max")]:
            val = float(env_got.get(axis, 0))
            lim = float(env_spec[limit_key])
            if val > lim:
                fail(iid, "envelope", f"{axis.upper()} boyutu ({val} mm) zarf sınırını ({lim} mm) aşıyor.")
            else:
                checks_passed += 1

        if cons.get("mounting_pattern") != spec["mounting_pattern"]:
            fail(
                iid,
                "mounting",
                f"Montaj deseni '{cons.get('mounting_pattern')}' != '{spec['mounting_pattern']}'.",
            )
        else:
            checks_passed += 1

        t_spec = spec["operating_temp_c"]
        t_got = cons.get("operating_temp_c", {})
        if float(t_got.get("min", 999)) > float(t_spec["min"]) or float(t_got.get("max", -999)) < float(t_spec["max"]):
            fail(
                iid,
                "thermal",
                f"Çalışma sıcaklığı {t_got} sözleşme aralığını [{t_spec['min']}, {t_spec['max']}]°C kapsamıyor.",
            )
        else:
            checks_passed += 1

    return {
        "passed": len(violations) == 0,
        "contract_id": contract.get("contract", {}).get("id", "UNKNOWN"),
        "checks_passed": checks_passed,
        "violations_count": len(violations),
        "violations": violations,
    }


def print_report(result: dict[str, Any]) -> None:
    print("=" * 72)
    print(f"CONTRACT-FIRST ICD GUARD :: Sözleşme {result['contract_id']}")
    print("=" * 72)
    print(f"Başarılı Kontrol: {result['checks_passed']} | İhlal Sayısı: {result['violations_count']}")

    if result["violations"]:
        print("\n[ICD SÖZLEŞME İHLALLERİ — MERGE REDDEDİLDİ]")
        for v in result["violations"]:
            print(f"  x [{v['interface']}] ({v['category']}) {v['message']}")
    else:
        print("\n[PASS] Tüm elektriksel, pinout, veri şeması, gecikme ve mekanik sözleşmeler doğrulandı.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Lab 03: Contract-First ICD Guard")
    parser.add_argument("contract_file", type=Path, help="Kilitli ICD sözleşme YAML dosyası")
    parser.add_argument("subsystems_file", type=Path, help="Alt sistem beyan YAML dosyası")
    parser.add_argument("--json-out", type=Path, help="Sonucu JSON olarak kaydet")
    args = parser.parse_args(argv)

    with args.contract_file.open("r", encoding="utf-8") as f:
        contract = yaml.safe_load(f)
    with args.subsystems_file.open("r", encoding="utf-8") as f:
        subsystems = yaml.safe_load(f)

    result = validate_icd(contract, subsystems)
    print_report(result)

    if args.json_out:
        args.json_out.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")

    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
