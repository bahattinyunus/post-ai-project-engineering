# 🔬 Blameless Engineering Post-Mortem (Kök Neden ve Sistem Otopsisi)

> **Kural:** Bu rapor kişileri veya ajanları suçlamak için değil, **sistemdeki eksik doğrulama geçidini, belirsiz spesifikasyonu veya kırık arayüz sözleşmesini** kalıcı olarak düzeltmek için yazılır.

---

## 1. Olay Özeti (Executive Summary)

| Alan | Değer |
| :--- | :--- |
| **Olay Kimliği** | `PM-YYYY-NNN` |
| **Tarih / Saat** | `YYYY-MM-DD HH:MM UTC` |
| **Şiddet Seviyesi** | `SEV-1 (Kritik)` / `SEV-2 (Yüksek)` / `SEV-3 (Orta)` |
| **Etkilenen Alt Sistemler** | `SUB-...`, `ICD-...` |
| **Etkilenen Gereksinimler** | `REQ-...` |
| **Takvim / Maliyet Etkisi** | P85 sapması: `+X gün` / Maliyet: `$Y` |
| **Olay Komutanı** | `Ad Soyad` |

**Tek Paragraflık Özet:**
> Olayın ne olduğunu, nasıl tespit edildiğini ve nasıl kontrol altına alındığını 3-4 cümleyle özetleyin.

---

## 2. Kronolojik Zaman Çizelgesi (Timeline)

| Zaman (UTC) | Aktör (İnsan / Ajan / CI) | Olay / Gözlem |
| :--- | :--- | :--- |
| `T+00:00` | `ci-pipeline` | Entegrasyon testinde `ICD-TELEM-001` zaman aşımı tespit edildi. |
| `T+00:15` | `on-call-engineer` | Andon Cord çekildi, ilgili dal (branch) donduruldu. |
| `T+00:45` | `diagnostic-agent` | Paket boyutunun şema dışı büyüdüğü loglardan doğrulandı. |
| `T+01:30` | `SUB-AVIONICS` | Sözleşmeye uyumlu düzeltme ve yeni ICD testi birleştirildi. |

---

## 3. Kök Neden Analizi (5-Whys & Sistem Perspektifi)

1. **Neden?** (Semptom)
2. **Neden?** (Doğrudan teknik sebep)
3. **Neden?** (Hangi süreç veya arayüz izin verdi?)
4. **Neden?** (Hangi doğrulama geçidi bunu yakalayamadı?)
5. **Neden?** (Temel mimari / spesifikasyon / anayasa boşluğu)

### Darbe Yarıçapı (Blast Radius) Analizi
* **Doğrudan Etkilenen Düğümler (DAG):** `WBS-...`
* **Dolaylı Etkilenen Arayüzler:** `ICD-...`
* **AI Slop / Halüsinasyon Katkısı Var mı?** Evet / Hayır (Varsa hangi bağlam eksikliği sebep oldu?)

---

## 4. Doğrulama Geçidi Boşluk Analizi (Gate Gap Analysis)

| Geçit Katmanı | Mevcut Durum | Neden Kaçırdı? | Yeni Kural / Otomasyon |
| :--- | :--- | :--- | :--- |
| `Spec-as-Code` Şeması | Eksik kısıt | Maksimum payload boyutu yoktu | `max_payload_bytes` alanı zorunlu kılındı |
| `ICD Guard` | Çalışmadı | Tüketici manifestosu güncel değildi | CI'da zorunlu manifest hash kontrolü |
| `Zero-Trust Gatekeeper` | Geçti | Mock test gerçek gecikmeyi ölçmedi | HIL zamanlama kanıtı zorunlu hale getirildi |

---

## 5. Kalıcı Düzeltici Aksiyonlar (Kurumsal Hafıza)

Her aksiyon ya bir **otomatik geçide**, ya bir **şema kısıtına**, ya da **`PROJECT_CONSTITUTION.md`** maddesine bağlanmalıdır. "Daha dikkatli olunacak" geçerli bir aksiyon değildir.

| ID | Aksiyon | Sahip | Hedef Tarih | Doğrulama Kanıtı |
| :--- | :--- | :--- | :--- | :--- |
| `ACT-01` | `icd_guard.py`'ye payload üst sınır kontrolü ekle | `@ent-lead` | `YYYY-MM-DD` | PR #... + Unit Test |
| `ACT-02` | `PROJECT_CONSTITUTION.md` Bölüm 3'ü güncelle | `@sys-lead` | `YYYY-MM-DD` | Commit hash |
