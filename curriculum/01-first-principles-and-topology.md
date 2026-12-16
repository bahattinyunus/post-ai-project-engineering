# Modül 1: İlk Prensipler, Sistem Teorisi ve Evrilmiş Conway Yasası

> **Odak:** Karmaşık mühendislik projelerinin doğası, entropi, Brooks Yasası'nın ajan çağındaki yeni formu ve insan-ajan hibrit organizasyonel topoloji.

---

## 1.1. Post-AI Denkleminde Darboğazın Yer Değiştirmesi

Klasik proje mühendisliğinde üretim hızı ($v_{\text{üretim}}$) insan kapasitesiyle sınırlıydı. Bu yüzden doğrulama ve entegrasyon kapasitesi ($v_{\text{doğrulama}}$) çoğu zaman üretim hızına yetişebiliyordu. Yapay zeka ajanları bu oranı dramatik biçimde tersine çevirdi:

$$v_{\text{üretim}} \gg v_{\text{doğrulama}}$$

Bu dengesizliğin doğrudan sonucu **sistem entropisinin hızlanmasıdır**. Doğrulanmamış her 1.000 satır kod, kontrol edilmemiş her CAD revizyonu veya belirsiz her ister; projede görünmez bir kuyruk (*Work-in-Progress / WIP*) ve entegrasyon borcu oluşturur.

```mermaid
flowchart LR
    A["İnsan Niyeti (Intent)"] --> B["Spec-as-Code & Kısıtlar"]
    B --> C["İnsan + Ajan Üretim Kümeleri"]
    C --> D{"Deterministik Doğrulama Geçidi"}
    D -- "PASS" --> E["Entegre Sistem Gerçeği"]
    D -- "FAIL (Entropi Engellendi)" --> C
```

---

## 1.2. Brooks Yasası'nın Ajan Çağındaki Yeni Formu

Frederick P. Brooks Jr., 1975'te bir yazılım projesine insan eklemenin iletişim kanallarını $O(n^2)$ büyüttüğünü gösterdi:

$$K = \frac{n(n-1)}{2}$$

Yapay zeka çağında soru şuna evrildi: **Bir projeye daha fazla otonom ajan eklemek ne zaman hızlandırır, ne zaman kaosu büyütür?**

| Koşul | Çoklu Ajan Etkisi | Sistem Sonucu |
| :--- | :--- | :--- |
| **Arayüzler (ICD) kilitli + modüller ayrışık** | Doğrusal ölçeklenme ($\sim O(n)$) | Paralel alt sistem üretimi, yüksek hız |
| **İsterler belirsiz + paylaşılan durum yüksek** | Üstel çakışma ($\sim O(n^2)$) | Birleştirme (merge) krizleri, birbiriyle çelişen halüsinasyonlar |
| **Doğrulama geçidi yavaş veya manuel** | Kuyruk patlaması | İnceleme (*review*) felci, gizli hata birikimi |

**Kural:** Ajan sayısını artırmadan önce **arayüz sınırlarını kilitle** ve **doğrulama geçidini otomatikleştir**. Aksi hâlde yalnızca daha hızlı kaos üretirsin.

---

## 1.3. Geri Besleme Döngüleri (Feedback Loops) ve Gecikme Maliyeti

Bir mühendislik hatasının tespit edilme gecikmesi arttıkça düzeltme maliyeti katlanarak büyür:
* **Spesifikasyon aşamasında (Spec-as-Code):** 1x maliyet (YAML satırı düzenlenir).
* **Birim / ICD geçidinde (CI):** 5x maliyet (kod veya şema anında reddedilir).
* **Entegrasyon / HIL tezgâhında:** 50x maliyet (donanım + yazılım birlikte ayıklanır).
* **Sahada / üretimde:** 500x+ maliyet (geri çağırma, görev kaybı, itibar krizi).

Post-AI proje mühendisinin birincil görevi, **tüm kritik geri besleme döngülerini sola kaydırmak (*shift-left*)** ve saniyeler içinde çalışan otomatik geçitlere dönüştürmektir.

---

## 1.4. Evrilmiş Conway Yasası ve *Delegation & Gate Matrix*

Melvin Conway'in yasası şöyle der: *"Sistem tasarlayan organizasyonlar, kendi iletişim yapılarının kopyası olan tasarımlar üretmeye mahkûmdur."*

Artık organizasyon yalnızca insanlardan oluşmuyor; **insan mühendisler + özelleşmiş ajan kümeleri + otomatik geçitler** tek bir sosyo-teknik topoloji oluşturuyor. Klasik **RACI** (Responsible, Accountable, Consulted, Informed) matrisi bu hibrit yapıda yetersiz kalır; çünkü bir ajan *Accountable* (nihai sorumlu) olamaz.

Bunun yerine **Delegation & Gate Matrix** kullanılır (bkz. [`templates/delegation-gate-matrix.yaml`](../templates/delegation-gate-matrix.yaml)):
* **L0 (Yalnızca İnsan):** Stratejik güvenlik, hukuki/etik sorumluluk ve egemenlik kararları.
* **L1 (Ajan Analiz & Öneri):** ICD değişiklikleri, emniyet-kritik tasarımlar, kök neden teşhisi.
* **L2 (Ajan Taslak + İnsan Onayı):** Gereksinim ayrıştırma, WBS güncelleme, BOM alternatif analizi.
* **L3 (Ajan Otonom + Deterministik Geçit):** Standart birim testleri, kod üretimi, dokümantasyon senkronizasyonu.

---

## 1.5. Uygulama Çıktısı ve Kontrol Listesi

Bu modülü tamamladığınızda projeniz için şunları oluşturun:
1. [`PROJECT_CONSTITUTION.md`](../PROJECT_CONSTITUTION.md) dosyasını projenizin alanına göre uyarlayın.
2. [`templates/delegation-gate-matrix.yaml`](../templates/delegation-gate-matrix.yaml) üzerinden her alt sistem için otonomi seviyesini (`L0`–`L3`), insan sorumlusunu ve deterministik geçidi tanımlayın.
3. Alt sistemler arası paylaşılan durumları (*shared state*) listeleyin ve arayüz sınırlarını çizin.
