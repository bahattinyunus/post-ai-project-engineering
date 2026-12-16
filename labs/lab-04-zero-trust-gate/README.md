# Lab 04: `Zero-Trust Gatekeeper`

Gereksinim İzlenebilirlik Matrisini (RTM) deterministik doğrulama kanıtlarıyla (birim test, statik analiz, SIL, HIL) karşılaştıran ve **AI Slop** ile eksik insan onaylarını (HITL) otomatik reddeden doğrulama kapısı.

## Neleri Denetler?
* **RTM Kapsama:** Tüm `SHALL` gereksinimlerinin zorunlu doğrulama yöntemiyle (`HIL_TEST`, `SIL_SIM`, `UNIT_TEST`) geçmiş olması.
* **AI Slop Savunması:** Atlanan testler (`skipped_tests > 0`), 0 assertion içeren sahte testler, düşük kod kapsaması ve kritik statik analiz hataları.
* **Risk Bazlı HITL:** `HIGH` ve `CRITICAL` riskli gereksinimler için onaylı insan mühendis imzası zorunluluğu.

## Çalıştırma

```bash
# Onaylanan sürüm adayı (Exit Code 0)
python labs/lab-04-zero-trust-gate/gatekeeper.py labs/lab-04-zero-trust-gate/sample_rtm.yaml labs/lab-04-zero-trust-gate/sample_evidence_pass.json

# AI Slop + eksik HITL içeren sürüm adayı (Exit Code 1 — RED)
python labs/lab-04-zero-trust-gate/gatekeeper.py labs/lab-04-zero-trust-gate/sample_rtm.yaml labs/lab-04-zero-trust-gate/sample_evidence_fail.json
```
