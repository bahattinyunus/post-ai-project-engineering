# Modül 5: Deterministik Doğrulama Geçitleri ve "AI Slop" Savunması

> **Odak:** Yüksek hızlı yapay zeka üretimini yüksek güvenilirlikli mühendislik kalitesine dönüştürmek; V-Modeli'ni sürekli doğrulama döngüsüne evirmek ve "AI Slop" (yüzeysel, kırılgan, doğrulanmamış üretim) akışını kapıda durdurmak.

---

## 5.1. "AI Slop" Nedir ve Projeleri Nasıl Sessizce Öldürür?

Yapay zeka ajanları ikna edici görünen, derlenen ve yüzeysel olarak "çalışıyor gibi" duran çıktıları saniyeler içinde üretebilir. **AI Slop** şu belirtilerle kendini gösterir:
* **Gereksinim Kopukluğu:** Hiçbir `REQ-XXX` isterine bağlı olmayan gereksiz kod veya eksik kritik kenar durumları.
* **Sahte Testler (Tautological / Mock-Heavy Tests):** Gerçek davranışı değil yalnızca mock nesnesini doğrulayan ya da başarısız olduğunda `skip` edilen testler.
* **Sessiz Hata Yutma:** `try/except: pass` ile kritik donanım/iletişim hatalarının gizlenmesi.
* **Şema / Birim Kayması:** Milisaniye beklenen alana saniye, radyan beklenen alana derece geçilmesi.

**Prensip:** Yapay zeka olasılıksal (*probabilistic*) üretir; doğrulama geçitleri ise **deterministik (*deterministic*)** olmak zorundadır.

---

## 5.2. V-Modeli'nin Sürekli Doğrulama Döngüsüne Evrimi

Klasik Sistem Mühendisliği V-Modeli'nde doğrulama (sağ kol) projenin sonuna bırakılırdı. Post-AI yaklaşımında V-Modeli her commit ve her tasarım revizyonunda **sürekli dönen bir doğrulama motorudur**:

```mermaid
flowchart TB
    subgraph SolKol["Sol Kol: Ayrıştırma (Spec-as-Code)"]
        S1["Sistem İsterleri (REQ-SYS)"] --> S2["Alt Sistem & ICD Sözleşmeleri"]
        S2 --> S3["Atomik Tasarım & Kod / CAD"]
    end
    subgraph SagKol["Sağ Kol: Deterministik Geçitler"]
        V3["Birim Test + Statik Analiz"] --> V2["ICD Guard + SIL Simülasyonu"]
        V2 --> V1["HIL Testi + Zero-Trust Gatekeeper"]
    end
    S3 --> V3
    S1 -. "RTM Doğrulaması" .-> V1
    S2 -. "Sözleşme Doğrulaması" .-> V2
```

---

## 5.3. Çok Katmanlı Doğrulama Geçidi Mimarisi

Her birleştirme (merge) veya sürüm adayı şu 5 katmandan sırayla geçer:

| Katman | Geçit Türü | Yakaladığı Hata Sınıfı | Hız |
| :--- | :--- | :--- | :--- |
| **G1** | Şema & Spec Derleyici | Eksik gereksinim, birim eksikliği, DAG çevrimi | Saniyeler |
| **G2** | Statik Analiz & Linter | Bellek sızıntısı, tip hatası, güvenlik açığı, AI Slop kalıpları | Saniyeler |
| **G3** | `Contract-First ICD Guard` | Pinout çakışması, voltaj/akım aşımı, API şema kayması | Saniyeler |
| **G4** | Birim Test + SIL Simülasyonu | Algoritma mantık hatası, kenar durumları, zamanlama sapması | Dakikalar |
| **G5** | HIL + `Zero-Trust Gatekeeper` | Fiziksel donanım gecikmesi, RTM kapsama boşluğu, HITL onayı | Saatler / Günlük |

---

## 5.4. Risk Bazlı İnsan Onayı (*Risk-Based Human-in-the-Loop — HITL*)

İnsan mühendisin dikkati projedeki **en kıt ve en değerli kaynaktır**. Her 10 satırlık düşük riskli değişikliği insana inceletmek *review yorgunluğu* yaratır ve gerçek kritik hataların gözden kaçmasına yol açar.

Bu yüzden onay politikası risk sınıfına bağlanır:
* **`LOW`:** Otomatik geçitler (G1–G4) yeşilse otonom birleştirme.
* **`MEDIUM`:** Otomatik geçitler + ilgili alt sistem lideri asenkron onayı.
* **`HIGH` / `CRITICAL`:** Otomatik geçitler + SIL/HIL kanıtı + **zorunlu kriptografik/isimli insan mühendis imzası**.

---

## 5.5. Uygulamalı Laboratuvar

👉 [**Lab 04: `Zero-Trust Gatekeeper`**](../labs/lab-04-zero-trust-gate/README.md) ile bir RTM spesifikasyonunu deterministik test/SIL/HIL kanıtlarıyla karşılaştırın; atlanan testleri, kapsanmayan `SHALL` gereksinimlerini ve eksik HITL onaylarını otomatik reddeden kapıyı çalıştırın.
