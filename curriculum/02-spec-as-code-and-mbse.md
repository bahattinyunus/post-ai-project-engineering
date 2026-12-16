# Modül 2: `Spec-as-Code` ve AI-Destekli MBSE

> **Odak:** Belirsiz insan niyetini sıfır-halüsinasyonlu, makine okunabilir mühendislik spesifikasyonlarına ve canlı izlenebilirlik matrislerine (RTM) dönüştürmek.

---

## 2.1. Neden Statik PDF/Word İsterleri Teknik Borçtur?

Geleneksel gereksinim dokümanları şu üç ölümcül zayıflığı taşır:
1. **Dilsel Belirsizlik:** *"Sistem hızlı tepki vermelidir"* ifadesi bir insan için 500 ms, bir uçuş kontrolcüsü için 2 ms, bir LLM ajanı içinse tamamen rastgele bir varsayım demektir.
2. **Kopuk İzlenebilirlik:** Doküman versiyonu `v2.4_final_SON.docx` olduğunda hangi kodun veya testin hangi gereksinimi doğruladığı kaybolur.
3. **Otomasyon İmkânsızlığı:** Bir CI/CD hattı Word belgesindeki bir cümleyi okuyup sayısal tolerans ihlalini deterministik olarak reddedemez.

**`Spec-as-Code`**, gereksinimleri kod gibi versiyonlanan (Git), şema ile doğrulanan (YAML/JSON/SysML v2) ve doğrudan test/doğrulama geçitlerine bağlanan birinci sınıf mühendislik artefaktlarına dönüştürür.

---

## 2.2. İyi Bir Makine Okunabilir Gereksinimin Anatomisi

[`templates/spec.schema.yaml`](../templates/spec.schema.yaml) standardına göre her gereksinim şu 6 zorunlu bileşeni içerir:

1. **Benzersiz Kimlik (`id`):** `REQ-SYS-001` gibi değişmez referans.
2. **Normatif Seviye (`normative_level`):** `SHALL` (zorunlu), `SHOULD` (önerilen), `MAY` (opsiyonel).
3. **Risk Sınıfı (`risk_level`):** `LOW`, `MEDIUM`, `HIGH`, `CRITICAL` — doğrulama derinliğini ve insan onayını belirler.
4. **Ölçülebilir Kısıtlar (`constraints`):** Metrik, operatör (`<=`, `>=`, `==`), sayısal değer ve **zorunlu fiziksel birim** (`ms`, `Hz`, `V`, `g`).
5. **Doğrulama Yöntemi (`verification`):** `UNIT_TEST`, `STATIC_ANALYSIS`, `SIL_SIM`, `HIL_TEST`, `INSPECTION`.
6. **Arayüz ve Üst/Alt Bağlantı (`parent_id`, `icd_refs`):** Gereksinim ayrıştırma ağacı ve ICD bağlantısı.

---

## 2.3. Model Tabanlı Sistem Mühendisliği (MBSE) ve SysML v2

Klasik MBSE araçları (SysML v1) ağır, kapalı formatlı ve çizim odaklıydı. **SysML v2** ise metin tabanlı (*textual notation*) ve API-öncelikli bir mimari sunar. Bu, yapay zeka ajanlarının sistem modelini doğrudan okuyup üretebilmesi için devrim niteliğindedir:

```sysml
requirement def TelemetryLatencyReq {
    doc /* Uçuş telemetrisi uçtan uca en fazla 40 ms gecikme ile iletilmelidir. */
    attribute maxLatency : DurationValue = 40 [ms];
    attribute minRate : FrequencyValue = 50 [Hz];
}
```

Aynı modelin YAML temsili CI/CD geçitleri ve Python araçlarıyla (ör. **Lab 01**) anında derlenebilir.

---

## 2.4. Gereksinim Ayrıştırma ve Otomatik RTM (İzlenebilirlik Matrisi)

```mermaid
flowchart TD
    R0["REQ-SYS-001: 40 ms Uçtan Uca Telemetri"] --> R1["REQ-AV-010: Sensör Okuma <= 10 ms"]
    R0 --> R2["REQ-COM-020: RF/CAN İletim <= 20 ms"]
    R0 --> R3["REQ-GCS-030: Paket Çözümleme <= 10 ms"]
    R1 --> W1["WBS-201: IMU Sürücüsü"]
    R2 --> W2["WBS-202: CAN-FD Protokol Yığını"]
    R3 --> W3["WBS-203: GCS Telemetri İşleyici"]
    W1 --> T1["HIL-TEST-010"]
    W2 --> T2["ICD-GUARD-020"]
    W3 --> T3["UNIT-TEST-030"]
```

**Altın Kural (Bütçe Toplamı):** Alt gereksinimlerin gecikme, kütle veya güç bütçelerinin toplamı ($10 + 20 + 10 = 40\text{ ms}$), üst gereksinimin bütçesini asla aşamaz.

---

## 2.5. Ajanlar İçin Bağlam Mühendisliği (Context Engineering)

Bir yapay zeka ajanından güvenilir çıktı almanın yolu uzun "prompt" yazmak değil, **yapılandırılmış bağlam** vermektir:
1. **`PROJECT_CONSTITUTION.md`:** Değişmez kurallar ve yasaklı davranışlar.
2. **`spec.yaml`:** Yalnızca ilgili alt sistemin gereksinimleri ve sayısal kısıtları.
3. **`icd-contract.yaml`:** Değiştirilemez arayüz sözleşmeleri.
4. **Doğrulama Komutu:** Ajanın kendi çıktısını test edeceği deterministik komut.

---

## 2.6. Uygulamalı Laboratuvar

👉 [**Lab 01: `Living-Spec & WBS Compiler`**](../labs/lab-01-living-spec-compiler/README.md) çalıştırarak bir `Spec-as-Code` dosyasının nasıl doğrulandığını, izlenebilirlik boşluklarının nasıl yakalandığını ve WBS/DAG grafına nasıl derlendiğini deneyimleyin.
