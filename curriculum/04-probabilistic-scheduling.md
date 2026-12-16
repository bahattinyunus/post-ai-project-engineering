# Modül 4: Olasılıksal Planlama ve Monte Carlo Takvim İkizleri

> **Odak:** "Proje ne zaman biter?" sorusuna kırılgan bir tek tarih yerine, telemetri ve risklerle beslenen olasılık dağılımıyla (**P50 / P85 / P95**) yanıt vermek.

---

## 4.1. Deterministik Gantt Şemaları Neden Yalan Söyler?

Klasik Gantt şeması her görev için tek bir süre alır ve bunları toplar. Oysa gerçek mühendislik görevlerinin süre dağılımı simetrik değildir; **sağa çarpıktır (*right-skewed*)**:
* Bir görev planlanandan en fazla %10–20 daha erken bitebilir (alt sınır vardır).
* Ancak bir entegrasyon hatası, PCB revizyonu veya tedarik gecikmesi görevi %200–400 uzatabilir (üst sınır ucu açıktır).

Ayrıca **Birleşme Yanlılığı (Merge Bias)** nedeniyle paralel iki yolun her birinin zamanında bitme olasılığı %50 ise, ikisinin birden zamanında bitme olasılığı yalnızca $0.5 \times 0.5 = \%25$'tir. 5 paralel dalda bu oran $\%3.1$'e düşer.

---

## 4.2. CPM, CCPM ve Üç Noktalı Tahmin (PERT / Üçgen Dağılım)

* **CPM (Critical Path Method):** DAG üzerindeki en uzun yolu (sıfır bolluk — *zero slack*) bulur.
* **CCPM (Critical Chain Project Management — Goldratt):** Kaynak kısıtlarını dikkate alır ve görev içi gizli tamponlar yerine proje sonuna görünür **Proje Tamponu (Project Buffer)** ve besleme dallarına **Besleme Tamponu (Feeding Buffer)** koyar.
* **Üç Noktalı Tahmin:** Her görev için tek süre yerine üç parametre tanımlanır:
  * $O$: İyimser süre (*Optimistic*)
  * $M$: En olası süre (*Most Likely*)
  * $P$: Kötümser süre (*Pessimistic*)

PERT beklenen süresi ve standart sapması:

$$\mu = \frac{O + 4M + P}{6}, \qquad \sigma = \frac{P - O}{6}$$

---

## 4.3. Monte Carlo Takvim İkizi Nasıl Çalışır?

Monte Carlo simülasyonu, proje DAG'ını $N = 10{,}000$ kez çalıştırır:
1. Her iterasyonda her iş paketinin süresi $(O, M, P)$ dağılımından (ör. üçgen veya Beta-PERT dağılımı) rastgele örneklenir.
2. Ayrık risk olayları (ör. *"FPGA tedarik gecikmesi: %25 olasılıkla +14 gün"*) Bernoulli deneyiyle simüle edilir.
3. DAG üzerinde topolojik sırayla en erken başlangıç/bitiş zamanları ve toplam proje süresi hesaplanır.
4. Her iterasyonda hangi görevlerin kritik yola düştüğü kaydedilir → **Kritiklik İndeksi (Criticality Index)**.

### Güven Aralıklarının Yorumlanması
* **P50 (Medyan):** Yazı-tura tahmini. Ekip içi hedef olarak kullanılabilir ama müşteriye/yönetime taahhüt edilmez.
* **P85:** Mühendislik taahhüdü için standart güvenli eşik.
* **P95:** Emniyet-kritik, regülasyonlu veya yüksek cezalı sözleşmeler için üst güven sınırı.

```mermaid
flowchart LR
    A["DAG + 3-Noktalı Tahminler"] --> D["Monte Carlo Motoru (N=10.000)"]
    B["Ayrık Riskler (Tedarik / HIL)"] --> D
    C["AI FinOps + İnsan Maliyeti"] --> D
    D --> E["P50 / P85 / P95 Takvim Dağılımı"]
    D --> F["Kritiklik İndeksi (% Görev Duyarlılığı)"]
    D --> G["Olasılıksal Maliyet Zarfları"]
```

---

## 4.4. Telemetri Beslemeli Canlı İkiz

Post-AI proje mühendisliğinde bu simülasyon projenin başında bir kez çalıştırılıp unutulmaz; her hafta (veya her CI koşusunda) gerçek telemetriyle güncellenir:
* Tamamlanan iş paketleri **gerçekleşen süreyle** sabitlenir.
* CI test başarısızlık oranı yüksek alt sistemlerin kötümser ($P$) çarpanı otomatik artırılır.
* Tedarikçi API/BOM güncellemeleri risk olasılıklarını canlı günceller.

---

## 4.5. Uygulamalı Laboratuvar

👉 [**Lab 02: `Monte-Carlo Schedule Twin`**](../labs/lab-02-monte-carlo-twin/README.md) çalıştırarak 10.000 iterasyonlu takvim + AI FinOps maliyet simülasyonu üretin, ASCII histogramı ve görev kritiklik indekslerini inceleyin.
