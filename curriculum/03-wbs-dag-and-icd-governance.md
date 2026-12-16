# Modül 3: Otonom WBS, Bağımlılık Grafları ve Arayüz Yönetimi (ICD)

> **Odak:** Projeyi birbirinden bağımsız paralel iş paketlerine bölmek, yönlü çevrimsiz graflarla (DAG) darbe yarıçapını ölçmek ve alt sistem arayüzlerini sözleşme-öncelikli (*Contract-First*) kilitlemek.

---

## 3.1. PBS ve WBS Ayrımı

Karmaşık sistemlerde sık yapılan hata, **Ürün Kırılım Yapısı (PBS — Product Breakdown Structure)** ile **İş Kırılım Yapısı'nı (WBS — Work Breakdown Structure)** birbirine karıştırmaktır:
* **PBS (Ne üretiyoruz?):** Fiziksel ve dijital bileşen ağacı (Aviyonik kartı, Güç dağıtım ünitesi, GCS yazılımı, Test düzeneği).
* **WBS (Bunu üretmek ve doğrulamak için hangi iş paketleri gerekli?):** Her biri net bir çıktı (*deliverable*), bağımlılık listesi ve çıkış doğrulama geçidine (*exit gate*) sahip atomik iş paketleri.

Post-AI projede bir WBS iş paketi, **tek bir insan veya tek bir ajan kümesinin başka ekiplerle senkron toplantı yapmadan tamamlayabileceği kadar izole** olmalıdır.

---

## 3.2. Yönlü Çevrimsiz Graflar (DAG) ve Darbe Yarıçapı (*Blast Radius*)

Proje planı bir tablo değil, bir **Yönlü Çevrimsiz Graf (DAG)** olarak modellenir:
* **Düğümler (Nodes):** İş paketleri (`WBS-100`, `WBS-201`, ...).
* **Kenarlar (Edges):** Bağımlılıklar (`A -> B`, yani B başlamadan A'nın doğrulama geçidinden geçmesi gerekir).
* **Çevrim (Cycle) Yasaktır:** `A -> B -> C -> A` şeklinde bir çevrim, projede yapısal kilitlenme (*deadlock*) olduğunu gösterir ve derleyici tarafından anında reddedilmelidir.

### Darbe Yarıçapı (*Blast Radius*) Nedir?
Bir iş paketindeki gecikmenin veya mimari değişikliğin graf boyunca **doğrudan ve dolaylı olarak kaç alt düğümü etkilediğini** ölçen metriktir:

$$\text{BlastRadius}(u) = |\text{Descendants}(u)|$$

Yüksek darbe yarıçapına sahip düğümler (genellikle ICD kilitleme ve temel güç/veri omurgası görevleri) **en yüksek öncelikli risk noktalarıdır** ve projede ilk kilitlenmesi gereken işlerdir.

```mermaid
flowchart LR
    W100["WBS-100: ICD Kilitleme (Blast Radius: 5)"] --> W201["WBS-201: Güç Kartı"]
    W100 --> W202["WBS-202: Aviyonik Yazılımı"]
    W100 --> W203["WBS-203: GCS Arayüzü"]
    W201 --> W301["WBS-301: Donanım Entegrasyon"]
    W202 --> W301
    W202 --> W302["WBS-302: SIL Simülasyonu"]
    W203 --> W302
    W301 --> W400["WBS-400: HIL & Uçuş Onayı"]
    W302 --> W400
```

---

## 3.3. Arayüz Kontrol Dokümanları (ICD) ve *Contract-First* Geliştirme

Alt sistemler farklı hızlarda gelişir:
* Bulut/GCS yazılımı günde 20 kez güncellenebilir.
* Gömülü yazılım haftada birkaç kez derlenir.
* PCB/mekanik donanım revizyonu 4–8 hafta sürer.

Bu hız farkı (*impedance mismatch*), arayüzler kilitlenmezse **Entegrasyon Cehennemi** doğurur. *Contract-First* yaklaşımı şu 4 boyutu makine okunabilir ICD sözleşmesiyle kilitler (bkz. [`templates/icd-contract.schema.yaml`](../templates/icd-contract.schema.yaml)):
1. **Elektriksel / Güç:** Nominal voltaj, min/max tolerans, maksimum akım, ripple ve konnektör pinout eşlemesi.
2. **Veri / Protokol / API:** Protokol, baud hızı, minimum yayın frekansı, maksimum gecikme ve zorunlu alan şeması.
3. **Mekanik / Termal:** Maksimum kütle, 3B hacim zarfı ($X \times Y \times Z$), montaj delik deseni ve çalışma sıcaklığı.
4. **Zamanlama / Durum Makinesi:** Açılış sırası (*boot sequence*), watchdog zaman aşımı ve hata kurtarma modları.

---

## 3.4. Uygulamalı Laboratuvar

👉 [**Lab 03: `Contract-First ICD Guard`**](../labs/lab-03-icd-guard/README.md) ile alt sistem sağlayıcı ve tüketici bildirimlerindeki pinout çakışmalarını, voltaj uyumsuzluklarını, eksik şema alanlarını ve gecikme bütçesi aşımlarını CI/CD içinde otomatik yakalayın.
