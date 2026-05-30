# ENM316 Zaman Serileri Proje Sunumu (Slayt Taslağı)

*Bu dosya, PowerPoint sunumunuzu hazırlarken slaytlara kopyala-yapıştır yapabileceğiniz şekilde düzenlenmiştir. "Görsel" kısımlarında belirtilen grafikleri klasörünüzden (charts/) ekleyebilirsiniz. Sunum süreniz 10 dakika olduğu için sade ve öz tutulmuştur.*

---

## Slayt 1: Kapak
**Başlık:** Uçtan Uca Zaman Serisi Analizi ve Enerji Tüketimi Tahminlemesi
**Alt Başlık:** PJM Doğu Bölgesi (PJME) Saatlik Enerji Tüketimi
**Ders:** ENM316 Statistical Forecasting and Time Series
**Hazırlayan:** [Adınız Soyadınız]
**Tarih:** 12 Mayıs 2026

---

## Slayt 2: Projenin Amacı ve Veri Setinin Tanıtımı
**İçerik:**
- **Veri Kaynağı:** Kaggle üzerinden alınan "Hourly Energy Consumption" veri seti (PJM East Region).
- **Zaman Boyutu:** Orijinali saatlik olan veri, modellerin yıllık mevsimselliği daha iyi yakalayabilmesi için **günlük ortalama** değere (Daily Frequency) dönüştürülmüştür.
- **Gözlem Sayısı:** 145.366 saatlik gözlem $\rightarrow$ **6.059 günlük** gözleme indirgenmiştir.
- **Değişim Aralığı:** Minimum tüketim 19.769 MW, maksimum tüketim 52.229 MW'tır.

---

## Slayt 3: Veri Ön İşleme ve Eksik Veriler
**İçerik:**
- Orijinal veri setinde eksik veri (NaN) bulunmamaktaydı.
- Ancak saatlikten günlüğe dönüşüm sırasında oluşabilecek potansiyel boşlukları önlemek amacıyla **Lineer İnterpolasyon (Time-based interpolation)** yöntemi uygulanarak veri setinin bütünlüğü sağlama alınmıştır.
- Veri seti; Eğitim (Train) ve Test olarak ikiye ayrılmış olup, **son 365 gün** test verisi olarak ayrılmıştır.

---

## Slayt 4: Temel İstatistikler ve Görselleştirme
**İçerik:**
- **Ortalama:** 32.080 MW
- **Varyans:** 21.963.132 MW²
- **Standart Sapma:** 4.686 MW
- **Değişim Katsayısı (CV):** 0.1461 (Ortalamaya kıyasla orta düzeyde bir dalgalanma/volatilite olduğunu gösterir).

**Görsel:** 
*Buraya `charts/daily_energy.png` grafiğini ekleyin.*

---

## Slayt 5: Zaman Serisinin Yapısı (Trend ve Mevsimsellik)
**İçerik:**
- **Mevsimsellik (Seasonality):** Kış aylarında ısınma, yaz aylarında soğutma ihtiyaçlarından dolayı yılda iki kez tepe noktasına (peak) ulaşan çok net bir mevsimsel dalgalanma vardır.
- **Trend:** 16 yıllık süreçte enerji tüketiminde agresif bir büyüme veya küçülme yoktur, trend nispeten yataydır.

**Görsel:** 
*Buraya `charts/decomposition.png` (Mevsimsel Ayrıştırma) grafiğini ekleyin.*

---

## Slayt 6: Durağanlık Analizi (Stationarity)
**İçerik:**
- Serinin durağan olup olmadığını istatistiksel olarak kanıtlamak için **Augmented Dickey-Fuller (ADF) Testi** uygulanmıştır.
- **ADF İstatistiği:** -8.2622
- **p-değeri:** 0.0000
- **Sonuç:** p-değeri 0.05'ten (ve %1 kritik değerinden) çok küçük olduğu için $H_0$ (Birim kök vardır) hipotezi reddedilmiştir.
- Serimiz **durağandır (stationary)**, bu da serinin özelliklerinin zamana bağlı olarak değişmediğini ve fark alma (differencing) işlemine gerek olmadığını gösterir.

---

## Slayt 7: Tahminleme Yöntemlerimiz
**İçerik:**
Derste işlenen konulara paralel olarak 3 farklı kategoride model kurulmuştur:
1. **Basit Yöntem (Naive Forecasting):** Eğitim setinin son günündeki değeri, gelecekteki 365 gün için sabit tahmin olarak kabul eder. (Baseline/Referans modelimizdir).
2. **İstatistiksel Yöntem (Holt-Winters):** Üstel düzleştirme (Exponential Smoothing) yöntemi. Verideki 365 günlük Additive (toplamsal) mevsimselliği ve trendi modelledik.
3. **Makine Öğrenmesi (SVR - Support Vector Regression):** Veriye 30 günlük geçmiş (lag) öznitelikleri eklenmiş ve `MinMaxScaler` ile ölçeklendirilerek SVR (rbf kernel) modeli eğitilmiştir.

---

## Slayt 8: Modellerin Karşılaştırılması ve Hata Metrikleri
**İçerik:**

| Model | MAE (MW) | RMSE (MW) | MAPE (%) |
|-------|----------|-----------|----------|
| **Naive** | 6376.79 | 7200.43 | % 22.17 |
| **Holt-Winters Exp. Smoothing** | 2864.74 | 3739.80 | % 8.93 |
| **SVR (Makine Öğrenmesi)** | **1736.23** | **2228.97** | **% 5.57** |

**Yorum:** Naive modeli en yüksek hatayı verirken, İstatistiksel Holt-Winters modeli %8.9'luk bir hata payıyla güçlü bir performans sergiledi. Ancak **SVR modeli**, verideki doğrusal olmayan (non-linear) karmaşık yapıları çok iyi yakalayarak %5.57 MAPE ile en iyi model oldu.

**Görsel:** 
*Buraya `charts/forecast_comparison.png` grafiğini ekleyin.*

---

## Slayt 9: En İyi Model: Support Vector Regression (SVR)
**İçerik:**
- Makine öğrenmesi modeli, klasik istatistiksel modellerin zorlandığı uzun vadeli (365 gün) ve çok faktörlü zaman serilerinde üstünlük kurdu.
- 30 günlük lag (gecikme) değişkenlerinin yaratılması ve `MinMaxScaler` kullanımı modelin başarımını direkt olarak artırdı.

**Görsel:** 
*Buraya `charts/svr_forecast.png` grafiğini ekleyin (Bu görsel SVR'nin gerçek veriye ne kadar oturduğunu çok iyi gösteriyor).*

---

## Slayt 10: Kapanış ve Sorular
**İçerik:**
- **Özet:** PJM veri setinde eksik veri analizi, EDA, ayrıştırma ve istatistiksel testler yapılmış; 3 farklı yöntemle kıyaslama yapılarak en uygun modelin SVR olduğu kanıtlanmıştır.
- Dinlediğiniz için teşekkürler.
- Soru & Cevap.
