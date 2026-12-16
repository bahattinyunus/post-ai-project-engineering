# Lab 01: `Living-Spec & WBS Compiler`

Makine okunabilir bir `Spec-as-Code` YAML dosyasını derleyen, gereksinim kalitesini ve RTM kapsamını doğrulayan, WBS bağımlılıklarını Yönlü Çevrimsiz Graf (DAG) olarak analiz eden CLI aracı.

## Neleri Doğrular?
1. **Anayasa & Şema Kuralları:** Benzersiz kimlikler, geçerli `SHALL/SHOULD/MAY` ve risk seviyeleri, **fiziksel birim (`unit`) zorunluluğu**.
2. **RTM Kapsama Kontrolü:** Her zorunlu (`SHALL`) gereksinimin en az bir iş paketi (`WBS`) tarafından kapsandığını garanti eder.
3. **DAG Çevrim (Cycle) Tespiti:** Kahn algoritması ile kilitlenme (*deadlock*) yaratan döngüsel bağımlılıkları reddeder.
4. **Paralel Dalgalar & Darbe Yarıçapı (*Blast Radius*):** Hangi işlerin paralel yürütülebileceğini ve hangi düğümün gecikmesinin kaç alt işi etkileyeceğini hesaplar.
5. **PERT Kritik Yol:** Üç noktalı tahminlerden beklenen kritik yolu ve Mermaid DAG diyagramını üretir.

## Çalıştırma

```bash
python labs/lab-01-living-spec-compiler/compiler.py labs/lab-01-living-spec-compiler/sample_project_spec.yaml --mermaid
```
