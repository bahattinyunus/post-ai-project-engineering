# Modül 7: Kriz Yönetimi, Kök Neden Analizi ve Bitirme Projesi (Capstone)

> **Odak:** Entegrasyon cehenneminden (*Integration Hell*) çıkış protokolleri, suçlama kültürü olmayan (*blameless*) mühendislik otopsileri ve tüm müfredatı birleştiren uçtan uca Capstone projesi.

---

## 7.1. Entegrasyon Cehenneminden (*Integration Hell*) Çıkış Protokolü

Tüm önlemlere rağmen çok disiplinli sistemlerde entegrasyon krizleri yaşanabilir. Panikle rastgele yama (*hotfix*) üretmek yerine 4 adımlı **Triyaj Protokolü** uygulanır:

1. **Andon Cord (Üretimi Durdur):** Kırık arayüz veya başarısız HIL geçidi tespit edildiğinde ilgili dala yeni özellik birleştirmesi dondurulur.
2. **İzolasyon ve İkili Arama (*Bisect*):** Sorun donanımda mı, ICD sözleşmesinde mi, yoksa alt sistem implementasyonunda mı? `ICD Guard` ve son yeşil sürümle karşılaştırma yapılır.
3. **Darbe Yarıçapı Haritası:** DAG üzerinde yalnızca etkilenen alt sistemler ve gereksinimler etiketlenir; ilgisiz ekiplerin çalışması bloklanmaz.
4. **Deterministik Yeniden Üretim (*Repro First*):** Hiçbir düzeltme, önce hatayı yakalayan yeni bir otomatik test veya geçit kuralı yazılmadan birleştirilmez.

---

## 7.2. *Blameless Post-Mortem* ve Kurumsal Hafıza

Bir kriz atlatıldığında sorulan soru *"Kim hata yaptı?"* (veya *"Hangi ajan halüsinasyon gördü?"*) değildir. Sorulan soru şudur:

> **"Sistemimiz bu hatanın doğrulama geçitlerinden sızmasına nasıl izin verdi?"**

[`templates/post-mortem.md`](../templates/post-mortem.md) şablonu doldurulduğunda, her kök neden mutlaka şu üç kalıcı mekanizmadan birine bağlanır:
1. `spec.schema.yaml` veya `icd-contract.schema.yaml` içine eklenen yeni bir **şema kısıtı**.
2. `ICD Guard` veya `Zero-Trust Gatekeeper` içine eklenen yeni bir **otomatik doğrulama kuralı**.
3. `PROJECT_CONSTITUTION.md` içine eklenen yeni bir **anayasa maddesi**.

Böylece aynı hata sınıfı organizasyonda **bir daha asla** tekrarlanamaz.

---

## 7.3. Bitirme Projesi (Capstone): Uçtan Uca Post-AI Proje Kontrol Kulesi

### Senaryo
Otonom bir sistem seçin (örneğin: **Otonom İHA/İKA Telemetri & Uçuş Kontrol Alt Sistemi** veya **Dağıtık Kritik Ödeme / Enerji Şebekesi Kontrol Sistemi**) ve bu depodaki tüm bileşenleri birleştirerek uçtan uca bir proje kontrol kulesi kurun:

| Adım | Teslimat | Kullanılacak Şablon / Lab |
| :--- | :--- | :--- |
| **1** | Projenize özel anayasa ve insan-ajan yetki matrisi | [`PROJECT_CONSTITUTION.md`](../PROJECT_CONSTITUTION.md) & [`delegation-gate-matrix.yaml`](../templates/delegation-gate-matrix.yaml) |
| **2** | En az 6 gereksinim ve 8 iş paketli `Spec-as-Code` dosyası | [`spec.schema.yaml`](../templates/spec.schema.yaml) + **Lab 01** |
| **3** | Güç, veri ve mekanik sınırları kilitleyen ICD sözleşmesi ve geçit testi | [`icd-contract.schema.yaml`](../templates/icd-contract.schema.yaml) + **Lab 03** |
| **4** | 10.000 iterasyonlu Monte Carlo takvim & AI FinOps maliyet raporu (P50/P85/P95) | **Lab 02** |
| **5** | RTM + test/SIL/HIL kanıtlarını doğrulayan `Zero-Trust Gatekeeper` CI geçidi | **Lab 04** + `.github/workflows/ci.yml` |
| **6** | Simüle edilmiş bir entegrasyon arızası için *Blameless Post-Mortem* | [`templates/post-mortem.md`](../templates/post-mortem.md) |

### Capstone Başarı Kriteri
Tüm 4 laboratuvar aracı tek bir CI hattında deterministik olarak çalışıp yeşil geçtiğinde ve kasıtlı enjekte edilen bir arayüz/gereksinim ihlalini otomatik olarak reddettiğinde kontrol kuleniz hazırdır.
