# 📜 PROJECT_CONSTITUTION.md — Proje Anayasası (İnsan & Ajan Yönetişimi)

Bu belge, projede görev alan **tüm insan mühendisler ve otonom/yarı-otonom yapay zeka ajanları** için bağlayıcı sistem anayasasıdır. Bir ajan herhangi bir mimari değişiklik, kod üretimi, gereksinim ayrıştırması veya doğrulama adımı yürütmeden önce bu kuralları bağlam (*context*) olarak yüklemek zorundadır.

---

## 1. Değişmez Prensipler (Invariants)

1. **Spesifikasyon Tek Doğruluk Kaynağıdır (Single Source of Truth):**
   * Kod, CAD veya dokümantasyon; `Spec-as-Code` (YAML/JSON/SysML v2) tanımlarının türevidir.
   * Spesifikasyonda yer almayan bir özellik ("scope creep" veya ajan halüsinasyonu) üretilemez; gerekliyse önce spesifikasyon güncellenir ve onaylanır.
2. **Arayüzler Kilitlidir (Contract-First ICD):**
   * İki alt sistem arasındaki veri, güç, mekanik veya zamanlama arayüzü yalnızca **ICD Sözleşmesi** versiyon artırılarak değiştirilebilir.
   * Hiçbir ajan, tüketici/sağlayıcı taraflarının onayı ve `ICD Guard` geçişi olmadan arayüz şemasını veya pinout tanımını tek taraflı değiştiremez.
3. **Kanıtsız İlerleme Yoktur (Zero-Trust Verification):**
   * "Tamamlandı", "yazıldı" veya "çalışıyor gibi görünüyor" geçerli durum bildirimleri değildir.
   * Bir iş paketi ancak deterministik doğrulama geçitlerinden (birim testi, statik analiz, SIL/HIL simülasyonu, ICD kontrolü) geçip kanıt artefaktı ürettiğinde `VERIFIED` durumuna geçer.
4. **Olasılıksal Gerçekçilik:**
   * Takvim ve maliyet taahhütleri tek nokta tahminle değil, **P50 / P85 / P95** güven aralıklarıyla raporlanır.
5. **Bütçe ve Egemenlik (AI FinOps & Sovereignty):**
   * Her ajan görevi için token/compute bütçesi tanımlıdır. Kritik/gizli proje verileri onaylı yerel (*air-gapped* veya *on-prem*) modeller dışına çıkarılamaz.

---

## 2. Yetki ve Doğrulama Geçidi Matrisi (Delegation & Gate Matrix)

| Karar / İş Alanı | Ajan Yetki Seviyesi | Deterministik Geçit | İnsan Onayı (HITL) |
| :--- | :--- | :--- | :--- |
| Birim testi ve taslak kod üretimi | **L3 — Otonom Uygulama** | CI Unit Test + Linter | Gerekli değil (Risk: `LOW`) |
| Gereksinim ayrıştırma ve WBS taslağı | **L2 — Öneri + Taslak** | `Living-Spec Compiler` (DAG/Cycle) | Sistem Mühendisi onayı |
| ICD sözleşme değişikliği | **L1 — Analiz & Etki Raporu** | `ICD Guard` + Blast Radius | İlgili tüm alt sistem liderleri |
| Kritik güvenlik / uçuş / donanım kontrolü | **L1 — Yardımcı Tasarım** | SIL + HIL + Statik Analiz | Baş Mühendis + Kalite onayı (`CRITICAL`) |
| Tedarikçi / BOM değişikliği | **L2 — Alternatif Tarama** | BOM & Maliyet Simülasyonu | Tedarik + Donanım Lideri |
| Kriz triyajı ve sürüm geri alma (Rollback) | **L1 — Teşhis & Öneri** | Otomatik sağlık kontrolü | Olay Komutanı (Incident Commander) |

---

## 3. Yasaklı Davranışlar (Anti-Patterns & "AI Slop" Kırmızı Çizgileri)

Aşağıdaki davranışlar doğrulama kapısı tarafından otomatik **RED** sebebidir:
* Testi geçmek için test iddialarını (`assert`) silmek, gevşetmek veya `skip` işaretlemek.
* Hata yakalama bloklarında istisnaları sessizce yutmak (`except: pass`).
* Gereksinim kimliği (`REQ-XXX`) olmayan yetim kod veya test üretmek.
* Fiziksel birim (V, A, ms, kg, mm) belirtmeden sayısal parametre tanımlamak.
* Kilitli ICD sözleşmesine aykırı varsayımlar ("muhtemelen 5V'tur") yapmak.

---

## 4. Eskalasyon ve Durdurma Protokolü (Andon Cord)

Bir mühendis veya yapay zeka ajanı aşağıdaki durumlardan herhangi biriyle karşılaştığında işi durdurur ve üst seviyeye eskale eder:
1. İki gereksinim arasında çelişki (ör. kütle bütçesi vs. batarya kapasitesi).
2. `ICD Guard` veya `Zero-Trust Gatekeeper` kapısında çözülemeyen uyumsuzluk.
3. Kritik yol (Critical Path) görevinde P85 sapma eşiğinin aşılması.
4. Güvenlik, veri egemenliği veya bütçe tavanının ihlal riski.

---

## 5. Kurumsal Hafıza Kuralı

Her entegrasyon arızası, üretim hatası veya takvim sapması sonrası `templates/post-mortem.md` kullanılarak **suçlama kültürü olmayan (blameless)** bir otopsi yapılır. Çıkan dersler yalnızca raporda bırakılmaz; **yeni bir doğrulama geçidi kuralına veya şema kısıtına** dönüştürülerek sisteme kalıcı olarak kodlanır.
