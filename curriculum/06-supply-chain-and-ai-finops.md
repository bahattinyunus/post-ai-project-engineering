# Modül 6: Tedarik Zinciri İstihbaratı, `AI FinOps` ve Egemen Altyapılar

> **Odak:** Fiziksel tedarik zinciri risklerini dinamik BOM üzerinden yönetmek, yapay zeka işlem/token bütçesini (`AI FinOps`) mühendislik ekonomisine entegre etmek ve kritik projeler için egemen/*air-gapped* altyapı kurmak.

---

## 6.1. Dinamik Malzeme Listesi (BOM) ve Tek-Kaynak Darboğaz Analizi

Yazılım ajanları 10 dakikada yeni bir kontrol algoritması üretebilir; ancak 26 hafta teslim süresi olan tek-kaynak (*single-source*) bir mikrodenetleyici veya sensör, tüm projeyi fiziksel olarak dondurabilir.

Post-AI proje mühendisliğinde **BOM (Bill of Materials)** statik bir Excel dosyası değil, risk skorlu dinamik bir veri kaynağıdır:
* **Tek-Kaynak Riski (Single-Source Risk):** Alternatif üreticisi veya pin-uyumlu (*drop-in*) muadili olmayan bileşenler kırmızı bayrak alır.
* **Yaşam Döngüsü Durumu:** `Active` / `NRND (Not Recommended for New Designs)` / `EOL (End of Life)` takibi.
* **Tedarik Gecikmesinin Takvime Bağlanması:** Her kritik bileşenin teslim süresi belirsizliği doğrudan **Lab 02 (`Monte-Carlo Schedule Twin`)** içine ayrık risk olayı olarak beslenir.

---

## 6.2. `AI FinOps`: Proje Ekonomisinde Yeni Maliyet Kalemi

Klasik proje maliyeti yalnızca **İnsan-Saat + Donanım/Malzeme (BOM)** toplamıydı. Post-AI projelerde toplam maliyet fonksiyonu üç bileşenden oluşur:

$$C_{\text{toplam}} = C_{\text{insan}} + C_{\text{BOM}} + \underbrace{C_{\text{LLM-token}} + C_{\text{simülasyon-compute}}}_{C_{\text{AI FinOps}}}$$

### Kontrolsüz Ajan Döngülerinin Maliyeti
Sınırsız otonom yeniden deneme (*retry loop*) yapan bir ajan kümesi, bir gece içinde binlerce dolarlık API/GPU tüketimi üretebilir. `AI FinOps` disiplininde şu 4 kural uygulanır:
1. **Model Katmanlama (*Model Tiering*):** Basit sınıflandırma, linter ve özetleme için küçük/yerel modeller; karmaşık mimari akıl yürütme için büyük modeller.
2. **Bağlam Önbellekleme (*Context Caching*):** `PROJECT_CONSTITUTION.md` ve kilitli şemaların her çağrıda sıfırdan işlenmesini önlemek.
3. **Görev Başına Bütçe Tavanı (*Circuit Breaker*):** Bir iş paketi belirli bir token/compute sınırını aşarsa döngü durdurulur ve insana eskale edilir (çünkü problem muhtemelen ajan yetersizliği değil, bozuk spesifikasyondur).
4. **Birim Değer Ölçümü:** Harcanan token başına **geçitten geçen doğrulanmış gereksinim** oranı izlenir.

---

## 6.3. Egemen ve İzole (*Air-Gapped*) Yapay Zeka Altyapıları

Savunma, havacılık, enerji, sağlık ve kritik kamu altyapılarında kaynak kodun, CAD dosyalarının veya ICD sözleşmelerinin genel bulut LLM API'lerine gönderilmesi kabul edilemez.

```mermaid
flowchart LR
    subgraph AirGapped["İzole Proje Ağı (Air-Gapped / On-Prem)"]
        GIT["Yerel Git & Spec-as-Code"] --> CI["Yerel CI & Verification Gates"]
        CI --> LLM["Yerel LLM Sunucusu (vLLM / Ollama)"]
        LLM --> RAG["Kurumsal Hafıza & Şema İndeksi"]
        CI --> HIL["Fiziksel HIL Test Tezgâhı"]
    end
```

**Egemenlik Kontrol Listesi:**
* Veri sınıflandırma politikası (`PUBLIC`, `INTERNAL`, `RESTRICTED`, `SECRET`) `PROJECT_CONSTITUTION.md` içine işlenir.
* `RESTRICTED` ve üstü veri içeren depolar yalnızca yerel/kurum içi modellere yönlendirilir; dış ağ çıkışı (*egress*) güvenlik duvarı seviyesinde engellenir.
* Tüm ajan girdileri ve çıktıları denetim izi (*audit log*) olarak saklanır.

---

## 6.4. Uygulama Egzersizi

**Lab 02** içindeki `sample_schedule.yaml` dosyasına yeni bir tek-kaynak bileşen tedarik riski ve artırılmış AI FinOps token maliyeti ekleyerek P85 takvim ve maliyet zarfının nasıl değiştiğini gözlemleyin.
