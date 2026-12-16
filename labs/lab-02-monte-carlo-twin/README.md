# Lab 02: `Monte-Carlo Schedule Twin`

Görev belirsizliklerini (Beta-PERT dağılımı), ayrık tedarik/entegrasyon risklerini ve `AI FinOps` maliyetlerini birleştirerek projenin olasılıksal takvim ve bütçe dijital ikizini çıkaran Python simülasyon motoru.

## Ne Üretir?
* **P50 / P85 / P95 Teslim Süresi** ve ASCII olasılık dağılım histogramı
* **Görev Kritiklik İndeksi (*Criticality Index*):** Her görevin simülasyonların yüzde kaçında kritik yola düştüğü
* **Proje Ekonomisi & AI FinOps Kırılımı:** İnsan + BOM/Risk + LLM/Simülasyon Compute maliyet dağılımı

## Çalıştırma

```bash
python labs/lab-02-monte-carlo-twin/simulator.py labs/lab-02-monte-carlo-twin/sample_schedule.yaml --iterations 10000 --seed 42
```
