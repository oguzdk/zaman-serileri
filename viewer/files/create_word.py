from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

# --- REPORT GENERATOR ---
doc = Document()
style = doc.styles['Normal']
font = style.font
font.name = 'Arial'
font.size = Pt(11)

doc.add_heading('End-to-End Time Series Analysis and Forecasting', 0)
doc.add_paragraph('Course: ENM316 Statistical Forecasting and Time Series\n')

doc.add_heading('1. Dataset Introduction', level=1)
doc.add_paragraph(
    "The dataset chosen for this analysis is the PJM Hourly Energy Consumption Data (PJM East Region - PJME), "
    "sourced from Kaggle's Hourly Energy Consumption archive. This dataset records the energy usage in Megawatts (MW) for the region."
)
p = doc.add_paragraph(style='List Bullet')
p.add_run('Time Dimension: ').bold = True
p.add_run('The original data is recorded hourly. To improve the robustness of our models and reduce noise from intra-day variations, the dataset was resampled to a Daily frequency by calculating the daily mean energy consumption.')
p = doc.add_paragraph(style='List Bullet')
p.add_run('Number of Observations: ').bold = True
p.add_run('The original dataset contained 145,366 hourly observations spanning from January 1, 2002, to August 3, 2018. After resampling, we operate on 6,059 daily observations.')
p = doc.add_paragraph(style='List Bullet')
p.add_run('Missing Data: ').bold = True
p.add_run('There were 0 missing values in the raw dataset. To ensure completeness after resampling to daily frequency, a linear interpolation approach was implemented, but no missing values were ultimately found.')
p = doc.add_paragraph(style='List Bullet')
p.add_run('Data Range: ').bold = True
p.add_run('The daily average energy consumption varies widely depending on the season, with a minimum observed value of 19,769.04 MW and a maximum of 52,229.83 MW.')

doc.add_heading('2. Descriptive Statistics & Visualization', level=1)
doc.add_paragraph("To understand the central tendency and dispersion of the energy consumption, fundamental statistics were calculated on the daily series:")
doc.add_paragraph("Mean: 32,080.03 MW", style='List Bullet')
doc.add_paragraph("Variance: 21,963,132.47 MW²", style='List Bullet')
doc.add_paragraph("Standard Deviation: 4,686.48 MW", style='List Bullet')
doc.add_paragraph("Coefficient of Variation (CV): 0.1461 (indicating moderate volatility relative to the mean).", style='List Bullet')

doc.add_heading('Time Series Visualization', level=2)
doc.add_picture('charts/daily_energy.png', width=Inches(6.0))
p = doc.add_paragraph('Figure 1: PJM East Region Daily Energy Consumption over time.')
p.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_heading('3. Structural Analysis', level=1)
doc.add_heading('Trend & Seasonality', level=2)
doc.add_paragraph("Observing the time series plot, energy consumption is highly seasonal. Peak consumption occurs twice a year: during summer (due to cooling/air conditioning) and winter (due to heating). The overall trend remains relatively stable over the 16-year period, with no aggressive upward or downward drift.")
doc.add_paragraph("To further analyze this structure, seasonal decomposition was performed (assuming a 365-day additive seasonal period):")
doc.add_picture('charts/decomposition.png', width=Inches(6.0))
p = doc.add_paragraph('Figure 2: Additive Seasonal Decomposition (Observed, Trend, Seasonal, Residual).')
p.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_heading('Stationarity', level=2)
doc.add_paragraph("To mathematically verify if the series is stationary, the Augmented Dickey-Fuller (ADF) Test was applied:")
doc.add_paragraph("ADF Statistic: -8.2622", style='List Bullet')
doc.add_paragraph("p-value: 0.0000", style='List Bullet')
doc.add_paragraph("Critical Values: 1% (-3.431), 5% (-2.862), 10% (-2.567)", style='List Bullet')
doc.add_paragraph("Since the ADF statistic (-8.26) is much lower than the 1% critical value and the p-value is effectively 0, we reject the null hypothesis of a unit root. The series is stationary, meaning its statistical properties do not change heavily over time, making it suitable for forecasting without differencing.")

doc.add_heading('4. Forecasting Methodology', level=1)
doc.add_paragraph("The dataset was split into a Training set (all data except the last 365 days) and a Test set (the last 365 days, simulating a one-year forecasting horizon). Three distinct approaches were used:")

doc.add_heading('1. Simple Method: Naive Forecasting', level=2)
doc.add_paragraph("The Naive model uses the last observed value from the training set as the constant forecast for the entire test period. This serves as our baseline.")

doc.add_heading('2. Statistical Method: Holt-Winters Exponential Smoothing', level=2)
doc.add_paragraph("Since the data contains clear additive seasonality, Holt-Winters Exponential Smoothing was chosen. The model was configured with both an additive trend and an additive seasonal component (period = 365).")

doc.add_heading('3. Machine Learning: Support Vector Regression (SVR)', level=2)
doc.add_paragraph("A Machine Learning approach was applied using the SVR algorithm, perfectly aligning with the methods taught in the course. SVR is highly effective in capturing non-linear relationships. To prepare the data for SVR:")
doc.add_paragraph("Lag Features: 30 days of historical lag features were extracted.", style='List Bullet')
doc.add_paragraph("Scaling: Features and the target variable were scaled using MinMaxScaler prior to modeling, ensuring the SVM margin calculations were properly optimized.", style='List Bullet')

doc.add_heading('5. Evaluation & Comparison', level=1)
doc.add_paragraph("For each method, three error metrics were computed: MAE (Mean Absolute Error), RMSE (Root Mean Squared Error), and MAPE (Mean Absolute Percentage Error).")

# Add table
table = doc.add_table(rows=4, cols=4)
table.style = 'Table Grid'
hdr_cells = table.rows[0].cells
hdr_cells[0].text = 'Model'
hdr_cells[1].text = 'MAE (MW)'
hdr_cells[2].text = 'RMSE (MW)'
hdr_cells[3].text = 'MAPE (%)'

row1 = table.rows[1].cells
row1[0].text = 'Naive'
row1[1].text = '6376.79'
row1[2].text = '7200.43'
row1[3].text = '22.17%'

row2 = table.rows[2].cells
row2[0].text = 'Holt-Winters Exp. Smoothing'
row2[1].text = '2864.74'
row2[2].text = '3739.80'
row2[3].text = '8.93%'

row3 = table.rows[3].cells
row3[0].text = 'Support Vector Regression (SVR)'
row3[1].text = '1736.23'
row3[2].text = '2228.97'
row3[3].text = '5.57%'

doc.add_heading('Discussion', level=2)
doc.add_paragraph("The Support Vector Regression (SVR) model significantly outperformed both the Naive baseline and the Holt-Winters statistical method across all metrics. The statistical method struggled slightly with the sheer length and complexity of a 365-day seasonal cycle over a 16-year training period, although it captured the overall structure much better than the baseline.")
doc.add_paragraph("The SVR model, aided by 30-day lag features and proper MinMaxScaler scaling, was highly successful in mapping complex, non-linear relationships, resulting in an exceptionally low MAPE of 5.57%.")

doc.add_heading('6. Forecast Visualization', level=1)
doc.add_picture('charts/forecast_comparison.png', width=Inches(6.0))
p = doc.add_paragraph('Figure 3: Overall comparison of Naive, Exponential Smoothing, and SVR models.')
p.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_picture('charts/svr_forecast.png', width=Inches(6.0))
p = doc.add_paragraph('Figure 4: The Support Vector Regression (SVR) Forecast mapped cleanly against the Actual Test values.')
p.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.save('Final_Report.docx')


# --- PRESENTATION GENERATOR ---
pres = Document()
pstyle = pres.styles['Normal']
pfont = pstyle.font
pfont.name = 'Arial'
pfont.size = Pt(14)

pres.add_heading('ENM316 Zaman Serileri Proje Sunumu', 0)

pres.add_heading('Slayt 1: Kapak', level=1)
pres.add_paragraph("Başlık: Uçtan Uca Zaman Serisi Analizi ve Enerji Tüketimi Tahminlemesi")
pres.add_paragraph("Alt Başlık: PJM Doğu Bölgesi (PJME) Saatlik Enerji Tüketimi")
pres.add_paragraph("Ders: ENM316 Statistical Forecasting and Time Series")
pres.add_paragraph("Hazırlayan: [Adınız Soyadınız]")
pres.add_paragraph("Tarih: 12 Mayıs 2026")

pres.add_page_break()
pres.add_heading('Slayt 2: Projenin Amacı ve Veri Setinin Tanıtımı', level=1)
pres.add_paragraph("Veri Kaynağı: Kaggle üzerinden alınan Hourly Energy Consumption veri seti (PJM East Region).", style='List Bullet')
pres.add_paragraph("Zaman Boyutu: Orijinali saatlik olan veri, modellerin yıllık mevsimselliği daha iyi yakalayabilmesi için günlük ortalama değere (Daily Frequency) dönüştürülmüştür.", style='List Bullet')
pres.add_paragraph("Gözlem Sayısı: 145.366 saatlik gözlem -> 6.059 günlük gözleme indirgenmiştir.", style='List Bullet')
pres.add_paragraph("Değişim Aralığı: Minimum tüketim 19.769 MW, maksimum tüketim 52.229 MW.", style='List Bullet')

pres.add_page_break()
pres.add_heading('Slayt 3: Veri Ön İşleme ve Eksik Veriler', level=1)
pres.add_paragraph("Orijinal veri setinde eksik veri (NaN) bulunmamaktaydı.", style='List Bullet')
pres.add_paragraph("Ancak saatlikten günlüğe dönüşüm sırasında oluşabilecek potansiyel boşlukları önlemek amacıyla Lineer İnterpolasyon (Time-based interpolation) yöntemi uygulanarak veri setinin bütünlüğü sağlama alınmıştır.", style='List Bullet')
pres.add_paragraph("Veri seti; Eğitim (Train) ve Test olarak ikiye ayrılmış olup, son 365 gün test verisi olarak ayrılmıştır.", style='List Bullet')

pres.add_page_break()
pres.add_heading('Slayt 4: Temel İstatistikler ve Görselleştirme', level=1)
pres.add_paragraph("Ortalama: 32.080 MW", style='List Bullet')
pres.add_paragraph("Varyans: 21.963.132 MW²", style='List Bullet')
pres.add_paragraph("Standart Sapma: 4.686 MW", style='List Bullet')
pres.add_paragraph("Değişim Katsayısı (CV): 0.1461 (Ortalamaya kıyasla orta düzeyde bir dalgalanma/volatilite olduğunu gösterir).", style='List Bullet')
pres.add_picture('charts/daily_energy.png', width=Inches(6.0))

pres.add_page_break()
pres.add_heading('Slayt 5: Zaman Serisinin Yapısı (Trend ve Mevsimsellik)', level=1)
pres.add_paragraph("Mevsimsellik (Seasonality): Kış aylarında ısınma, yaz aylarında soğutma ihtiyaçlarından dolayı yılda iki kez tepe noktasına (peak) ulaşan çok net bir mevsimsel dalgalanma vardır.", style='List Bullet')
pres.add_paragraph("Trend: 16 yıllık süreçte enerji tüketiminde agresif bir büyüme veya küçülme yoktur, trend nispeten yataydır.", style='List Bullet')
pres.add_picture('charts/decomposition.png', width=Inches(6.0))

pres.add_page_break()
pres.add_heading('Slayt 6: Durağanlık Analizi (Stationarity)', level=1)
pres.add_paragraph("Serinin durağan olup olmadığını istatistiksel olarak kanıtlamak için Augmented Dickey-Fuller (ADF) Testi uygulanmıştır.", style='List Bullet')
pres.add_paragraph("ADF İstatistiği: -8.2622", style='List Bullet')
pres.add_paragraph("p-değeri: 0.0000", style='List Bullet')
pres.add_paragraph("Sonuç: p-değeri 0.05'ten (ve %1 kritik değerinden) çok küçük olduğu için H0 (Birim kök vardır) hipotezi reddedilmiştir.", style='List Bullet')
pres.add_paragraph("Serimiz durağandır (stationary), bu da serinin özelliklerinin zamana bağlı olarak değişmediğini ve fark alma (differencing) işlemine gerek olmadığını gösterir.", style='List Bullet')

pres.add_page_break()
pres.add_heading('Slayt 7: Tahminleme Yöntemlerimiz', level=1)
pres.add_paragraph("Derste işlenen konulara paralel olarak 3 farklı kategoride model kurulmuştur:")
pres.add_paragraph("1. Basit Yöntem (Naive Forecasting): Eğitim setinin son günündeki değeri, gelecekteki 365 gün için sabit tahmin olarak kabul eder. (Baseline/Referans modelimizdir).")
pres.add_paragraph("2. İstatistiksel Yöntem (Holt-Winters): Üstel düzleştirme (Exponential Smoothing) yöntemi. Verideki 365 günlük Additive (toplamsal) mevsimselliği ve trendi modelledik.")
pres.add_paragraph("3. Makine Öğrenmesi (SVR - Support Vector Regression): Veriye 30 günlük geçmiş (lag) öznitelikleri eklenmiş ve MinMaxScaler ile ölçeklendirilerek SVR (rbf kernel) modeli eğitilmiştir.")

pres.add_page_break()
pres.add_heading('Slayt 8: Modellerin Karşılaştırılması ve Hata Metrikleri', level=1)
ptable = pres.add_table(rows=4, cols=4)
ptable.style = 'Table Grid'
phdr_cells = ptable.rows[0].cells
phdr_cells[0].text = 'Model'
phdr_cells[1].text = 'MAE (MW)'
phdr_cells[2].text = 'RMSE (MW)'
phdr_cells[3].text = 'MAPE (%)'

prow1 = ptable.rows[1].cells
prow1[0].text = 'Naive'
prow1[1].text = '6376.79'
prow1[2].text = '7200.43'
prow1[3].text = '% 22.17'

prow2 = ptable.rows[2].cells
prow2[0].text = 'Holt-Winters Exp. Smoothing'
prow2[1].text = '2864.74'
prow2[2].text = '3739.80'
prow2[3].text = '% 8.93'

prow3 = ptable.rows[3].cells
prow3[0].text = 'SVR (Makine Öğrenmesi)'
prow3[1].text = '1736.23'
prow3[2].text = '2228.97'
prow3[3].text = '% 5.57'

pres.add_paragraph("\nYorum: Naive modeli en yüksek hatayı verirken, İstatistiksel Holt-Winters modeli %8.9'luk bir hata payıyla güçlü bir performans sergiledi. Ancak SVR modeli, verideki doğrusal olmayan (non-linear) karmaşık yapıları çok iyi yakalayarak %5.57 MAPE ile en iyi model oldu.")
pres.add_picture('charts/forecast_comparison.png', width=Inches(6.0))

pres.add_page_break()
pres.add_heading('Slayt 9: En İyi Model: Support Vector Regression (SVR)', level=1)
pres.add_paragraph("Makine öğrenmesi modeli, klasik istatistiksel modellerin zorlandığı uzun vadeli (365 gün) ve çok faktörlü zaman serilerinde üstünlük kurdu.", style='List Bullet')
pres.add_paragraph("30 günlük lag (gecikme) değişkenlerinin yaratılması ve MinMaxScaler kullanımı modelin başarımını direkt olarak artırdı.", style='List Bullet')
pres.add_picture('charts/svr_forecast.png', width=Inches(6.0))

pres.add_page_break()
pres.add_heading('Slayt 10: Kapanış ve Sorular', level=1)
pres.add_paragraph("Özet: PJM veri setinde eksik veri analizi, EDA, ayrıştırma ve istatistiksel testler yapılmış; 3 farklı yöntemle kıyaslama yapılarak en uygun modelin SVR olduğu kanıtlanmıştır.", style='List Bullet')
pres.add_paragraph("Dinlediğiniz için teşekkürler.", style='List Bullet')
pres.add_paragraph("Soru & Cevap.", style='List Bullet')

pres.save('Presentation_Slides.docx')
print("Word documents created successfully.")
