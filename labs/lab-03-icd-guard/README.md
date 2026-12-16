# Lab 03: `Contract-First ICD Guard`

Alt sistem sağlayıcı (*provider*) ve tüketici (*consumer*) beyanlarını kilitli ICD sözleşmesine karşı denetleyen otomatik doğrulama geçidi.

## Neleri Yakalar?
* **Elektriksel:** Konnektör tipi, voltaj min/max toleransı, akım bütçesi, ripple ve **pinout çakışmaları**
* **Veri / Protokol:** Protokol & baud hızı, yayın frekansı, toplam gecikme bütçesi ve **zorunlu payload alan/tip şeması**
* **Mekanik / Termal:** Maksimum kütle, $X \times Y \times Z$ hacim zarfı, montaj deseni ve çalışma sıcaklığı aralığı

## Çalıştırma

```bash
# Geçerli senaryo (Exit Code 0)
python labs/lab-03-icd-guard/icd_guard.py labs/lab-03-icd-guard/sample_icd_contract.yaml labs/lab-03-icd-guard/sample_subsystems_valid.yaml

# İhlalli senaryo (Exit Code 1 — CI'ı kırar)
python labs/lab-03-icd-guard/icd_guard.py labs/lab-03-icd-guard/sample_icd_contract.yaml labs/lab-03-icd-guard/sample_subsystems_broken.yaml
```
