# BLM2011 İstatistik ve Olasılık Hesapları – Proje

**Konu:** 2026 Fuel Consumption Ratings veri seti üzerinde hipotez testleri
**Veri kaynağı:** Natural Resources Canada – Kanada Açık Hükümet Portalı
https://open.canada.ca/data/en/dataset/98f1a129-f628-4ce4-b24d-6f16bf24dd64/resource/9df1b18d-d036-4783-a61c-99f1f75b3ac5

## Kurulum

Python 3.10 veya üstü gerekir.

```bash
pip install -r requirements.txt
```

## Veri dosyası

Yukarıdaki linkten **my2026-fuel-consumption-ratings.csv** dosyasını indirin ve şu konuma koyun:

```
blm2011_proje/data/my2026-fuel-consumption-ratings.csv
```

(Paketteki `data/` klasöründe dosya zaten bulunmaktadır.)

İsterseniz dosyayı arayüzün sol panelindeki "CSV yükle" alanından da yükleyebilirsiniz.

## Arayüzü çalıştırma

```bash
streamlit run app.py
```

Tarayıcıda `http://localhost:8501` adresi açılır. Sol panelde dört bölüm bulunur:

| Bölüm | İçerik |
|---|---|
| 1. Veri seti | Kaynak, gözlem sayısı, değişkenler ve türleri, ön işleme adımları, ilk satırlar |
| 2. Betimsel istatistikler | Ortalama, medyan, varyans, std, min/max, Q1–Q3, IQR, kovaryans matrisi, aykırı değerler; histogram ve kutu grafikleri; kategorik değişkenler için çubuk grafikler |
| 3. Hipotez testleri | 5 testten biri seçilir; 11 adımın tamamı (soru, H₀/H₁, yön, test gerekçesi, varsayımlar, α, test istatistiği, kritik değer ve ret bölgesi, p-değeri, iki yöntemle karar, yorum), teorik dağılım grafiği ve kütüphaneyle doğrulama |
| 4. Özet tablo | 5 testin α = 0,01 / 0,05 / 0,10 için kararları |

"Test parametreleri" bölümünden H₀ değeri, test yönü, gruplar ve kategoriler değiştirilebilir.
Varsayılan değerler rapordaki araştırma sorularıdır.

## Rapor çıktılarını üretme (arayüzsüz)

```bash
python run_all.py
```

Bu komut `outputs/` klasörüne şunları kaydeder:
- `betimsel_istatistikler.csv`, `kovaryans_matrisi.csv`
- `grafikler/`: histogram + boxplot, kategorik grafikler, varsayım grafikleri, her test için dağılım grafiği
- `test_sonuclari.md`: her test için 11 adımın tamamı
- `ozet.csv`

## Varsayılan araştırma soruları

| # | Test | H₀ | H₁ | Yön |
|---|---|---|---|---|
| 1 | Tek örneklem t | μ(CO2) = 250 g/km | μ ≠ 250 | Çift |
| 2 | Tek örneklem oran z | p(manuel şanzıman) = 0,06 | p < 0,06 | Tek (sol) |
| 3 | Bağımsız iki örneklem t | μ(CO2, SUV) = μ(CO2, binek) | μ(SUV) > μ(binek) | Tek (sağ) |
| 4 | Bağımlı (eşleştirilmiş) t | μ(şehir − otoyol) = 2,5 L/100 km | > 2,5 | Tek (sağ) |
| 5 | İki örneklem oran z | p(premium yakıt, binek) = p(premium yakıt, SUV) | ≠ | Çift |

## Dosya yapısı

| Dosya | Görev |
|---|---|
| `stats_core.py` | Tüm formüller elle kodlanmıştır: betimsel istatistikler ve 5 testin istatistikleri, kritik değerler, p-değerleri. scipy yalnızca dağılım tablosu (CDF/PPF) yerine kullanılır. |
| `data_prep.py` | CSV okuma, sütun eşleme, ön işleme, türetilmiş değişkenler |
| `hypotheses.py` | Araştırma soruları, hipotezler, varsayım kontrolleri, kütüphane doğrulaması (scipy / statsmodels), otomatik yorumlar |
| `plots.py` | Histogram, boxplot, kategorik grafikler, ret bölgeli teorik dağılım grafikleri |
| `app.py` | Streamlit arayüzü |
| `run_all.py` | Tüm çıktıları dosyaya kaydeden komut satırı betiği |

## Yöntem notları

- **Çeyrekler:** Doğrusal interpolasyon kullanılır, konum h = (n−1)·p. Bu yöntem numpy ve pandas varsayılanıyla aynıdır. Derste farklı bir yöntem (ör. (n+1)·p) gösterildiyse `stats_core.quantile` fonksiyonu değiştirilebilir.
- **Tek oran z-testi:** Standart hata H₀ altındaki p₀ ile hesaplanır. statsmodels'te bunun karşılığı `prop_var=p₀` parametresidir.
- **İki oran z-testi:** Havuzlanmış oran kullanılır.
- **Bağımsız t-testi:** Varyans eşitliği F testiyle sınanır. p ≥ 0,05 ise havuzlanmış, değilse Welch t-testi uygulanır. Arayüzden elle de seçilebilir.
- **Eşleştirilmiş t-testi:** d = şehir içi − otoyol. Doğrulama `scipy.stats.ttest_rel(x, y + d₀)` ile yapılır.
- Formülle ve kütüphaneyle hesaplanan değerler arasındaki fark ~1e-15 düzeyindedir (yuvarlama hatası).
- p-değeri 1e-16'dan küçük olduğunda "< 1e-16" olarak gösterilir. Bu, kayan nokta hassasiyetinin sınırıdır.
