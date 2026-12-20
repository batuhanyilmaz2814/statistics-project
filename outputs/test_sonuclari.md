# Analiz sonuçları

Gözlem sayısı: 613


## A. Veri ön işleme özeti

Kaynak: Natural Resources Canada – 2026 Fuel Consumption Ratings (https://open.canada.ca/data/en/dataset/98f1a129-f628-4ce4-b24d-6f16bf24dd64/resource/9df1b18d-d036-4783-a61c-99f1f75b3ac5)

| Adım | Satır sayısı |
|---|---|
| Ham satır | 613 |
| Eksik temel ölçüm nedeniyle atılan | 0 |
| Birebir tekrar nedeniyle atılan | 0 |
| Temiz analiz gözlem sayısı (n) | 613 |

Uygulanan adımlar: başlıkların standart adlara eşlenmesi, metin alanlarındaki boşlukların temizlenmesi, sayısal sütunların sayıya çevrilmesi, eksik ölçümlü satırların ve tekrarların atılması, türetilmiş değişkenlerin oluşturulması.


### Türetilmiş değişkenler

**Şanzıman grubu** (Kategorik (ikili) – türetilmiş): Otomatik = 585 (%95.43), Manuel = 28 (%4.57)

**Araç grubu** (Kategorik (nominal) – türetilmiş): SUV = 297 (%48.45), Binek otomobil = 221 (%36.05), Kamyonet (pickup) = 87 (%14.19), Diğer (van, özel amaçlı) = 8 (%1.31)

**Yakıt adı** (Kategorik (nominal) – türetilmiş): Premium benzin = 300 (%48.94), Normal benzin = 294 (%47.96), Dizel = 16 (%2.61), Etanol (E85) = 3 (%0.49)

**Şehir − otoyol farkı** (city_minus_highway): her araç için d = şehir içi − otoyol tüketimi (L/100 km); bağımlı örneklem t-testinde kullanılır.


### Fiziksel tutarlılık kontrolü (CO2 / karma tüketim)

Benzin ve dizelde CO2 (g/km) ≈ 23–27 × karma tüketim (L/100 km) beklenir; oranı [20, 30] aralığı dışında kalan satırlar (E85 hariç):

| Marka | Model | Yakıt | Karma (L/100 km) | CO2 (g/km) | Oran |
|---|---|---|---|---|---|
| Mercedes-Benz | S 580 4MATIC Sedan | Z | 12.0 | 208 | 17.33 |

Bu satır(lar) olası veri giriş hatasıdır (ör. 280 yerine 208 yazılması). Resmi veriyi keyfi olarak değiştirmemek için satır silinmemiş, yalnızca raporlanmıştır.


## B. Betimsel istatistikler ve dağılım yorumları

| İstatistik | CO2 emisyonu (g/km) | Şehir içi tüketim (L/100 km) | Otoyol tüketimi (L/100 km) | Karma tüketim (L/100 km) | Motor hacmi (L) | Silindir sayısı |
|---|---|---|---|---|---|---|
| n | 613 | 613 | 613 | 613 | 613 | 613 |
| Ortalama | 253.101 | 12.022 | 9.286 | 10.792 | 2.984 | 5.400 |
| Medyan | 252.000 | 12.000 | 9.000 | 10.700 | 2.700 | 4.000 |
| Varyans | 4405.768 | 11.921 | 5.137 | 8.162 | 1.508 | 3.355 |
| Std. sapma | 66.376 | 3.453 | 2.267 | 2.857 | 1.228 | 1.832 |
| Minimum | 104.000 | 4.400 | 4.400 | 4.400 | 1.200 | 3.000 |
| Q1 | 203.000 | 9.600 | 7.500 | 8.700 | 2.000 | 4.000 |
| Q3 | 296.000 | 14.300 | 10.700 | 12.600 | 3.500 | 6.000 |
| Maksimum | 460.000 | 23.500 | 16.600 | 19.700 | 6.700 | 12.000 |
| IQR | 93.000 | 4.700 | 3.200 | 3.900 | 1.500 | 2.000 |
| Aykırı değer sayısı | 3 | 3 | 3 | 5 | 29 | 13 |
| Çarpıklık | 0.162 | 0.223 | 0.509 | 0.260 | 1.226 | 1.228 |

### Histogram ve kutu grafiği yorumları


#### CO2 emisyonu (g/km)

![co2](grafikler/hist_box_co2.png)

Ortalama (253.10) ile medyan (252.00) birbirine yakındır; çarpıklık 0.162 olduğundan dağılım **yaklaşık simetrik**. IQR = 93.00; [63.50, 435.50] aralığı dışında **3 aykırı değer** tespit edildi.

Aykırı değerli araçlar:

| make | model | vehicle_class | co2 |
|---|---|---|---|
| Ferrari | Purosangue | Compact | 442 |
| Ford | F-150 Raptor R 4X4 | Pickup truck: Standard | 460 |
| Ford | Mustang GTD | Subcompact | 451 |


#### Şehir içi tüketim (L/100 km)

![city](grafikler/hist_box_city.png)

Ortalama (12.02) ile medyan (12.00) birbirine yakındır; çarpıklık 0.223 olduğundan dağılım **yaklaşık simetrik**. IQR = 4.70; [2.55, 21.35] aralığı dışında **3 aykırı değer** tespit edildi.

Aykırı değerli araçlar:

| make | model | vehicle_class | city |
|---|---|---|---|
| Ferrari | Purosangue | Compact | 22.0 |
| Ford | F-150 Raptor R 4X4 | Pickup truck: Standard | 22.8 |
| Ford | Mustang GTD | Subcompact | 23.5 |


#### Otoyol tüketimi (L/100 km)

![highway](grafikler/hist_box_highway.png)

Ortalama (9.29) ile medyan (9.00) arasında belirgin fark vardır; çarpıklık 0.509 olduğundan dağılım **sağa çarpık (pozitif çarpık)**. IQR = 3.20; [2.70, 15.50] aralığı dışında **3 aykırı değer** tespit edildi.

Aykırı değerli araçlar:

| make | model | vehicle_class | highway |
|---|---|---|---|
| Chevrolet | Silverado 4WD FFV | Pickup truck: Standard | 16.6 |
| Ford | F-150 Raptor R 4X4 | Pickup truck: Standard | 15.9 |
| GMC | Sierra 4WD FFV | Pickup truck: Standard | 16.6 |


#### Karma tüketim (L/100 km)

![combined](grafikler/hist_box_combined.png)

Ortalama (10.79) ile medyan (10.70) birbirine yakındır; çarpıklık 0.260 olduğundan dağılım **yaklaşık simetrik**. IQR = 3.90; [2.85, 18.45] aralığı dışında **5 aykırı değer** tespit edildi.

Aykırı değerli araçlar:

| make | model | vehicle_class | combined |
|---|---|---|---|
| Chevrolet | Silverado 4WD FFV | Pickup truck: Standard | 19.2 |
| Ferrari | Purosangue | Compact | 19.0 |
| Ford | F-150 Raptor R 4X4 | Pickup truck: Standard | 19.7 |
| Ford | Mustang GTD | Subcompact | 19.2 |
| GMC | Sierra 4WD FFV | Pickup truck: Standard | 19.2 |


#### Motor hacmi (L)

![engine_size](grafikler/hist_box_engine_size.png)

Ortalama (2.98) ile medyan (2.70) arasında belirgin fark vardır; çarpıklık 1.226 olduğundan dağılım **belirgin şekilde sağa çarpık**. IQR = 1.50; [-0.25, 5.75] aralığı dışında **29 aykırı değer** tespit edildi.

Aykırı değerli araçlar:

| make | model | vehicle_class | engine_size |
|---|---|---|---|
| Cadillac | CT5-V | Mid-size | 6.2 |
| Cadillac | CT5-V | Mid-size | 6.2 |
| Cadillac | Escalade 4WD | Sport utility vehicle: Standard | 6.2 |
| Cadillac | Escalade-V AWD | Sport utility vehicle: Standard | 6.2 |
| Chevrolet | Corvette | Two-seater | 6.2 |
| Chevrolet | Corvette E-Ray | Two-seater | 6.2 |
| Chevrolet | Silverado 4WD | Pickup truck: Standard | 6.2 |
| Chevrolet | Silverado 4WD Mud Terrain Tire | Pickup truck: Standard | 6.2 |
| Chevrolet | Silverado 4WD ZR2 | Pickup truck: Standard | 6.2 |
| Chevrolet | Suburban 4WD | Sport utility vehicle: Standard | 6.2 |
| Chevrolet | Tahoe 4WD | Sport utility vehicle: Standard | 6.2 |
| Dodge | Durango AWD SRT Hellcat | Sport utility vehicle: Standard | 6.2 |
| Ferrari | 12Cilindri | Two-seater | 6.5 |
| Ferrari | 12Cilindri Spider | Two-seater | 6.5 |
| Ferrari | Purosangue | Compact | 6.5 |
| GMC | Sierra 4WD | Pickup truck: Standard | 6.2 |
| GMC | Sierra 4WD Mud Terrain Tire | Pickup truck: Standard | 6.2 |
| GMC | Sierra 4WD AT4X | Pickup truck: Standard | 6.2 |
| GMC | Yukon 4WD | Sport utility vehicle: Standard | 6.2 |
| GMC | Yukon XL 4WD | Sport utility vehicle: Standard | 6.2 |
| Jeep | Wrangler JL Unlimited 4X4 392 | Sport utility vehicle: Small | 6.4 |
| Mercedes-Benz | Maybach S 680 4MATIC Sedan | Full-size | 6.0 |
| Rolls-Royce | Cullinan | Sport utility vehicle: Standard | 6.7 |
| Rolls-Royce | Black Badge Cullinan | Sport utility vehicle: Standard | 6.7 |
| Rolls-Royce | Ghost | Full-size | 6.7 |
| Rolls-Royce | Black Badge Ghost | Full-size | 6.7 |
| Rolls-Royce | Ghost Extended | Full-size | 6.7 |
| Rolls-Royce | Phantom | Full-size | 6.7 |
| Rolls-Royce | Phantom Extended | Full-size | 6.7 |


#### Silindir sayısı

![cylinders](grafikler/hist_box_cylinders.png)

Ortalama (5.40) ile medyan (4.00) arasında belirgin fark vardır; çarpıklık 1.228 olduğundan dağılım **belirgin şekilde sağa çarpık**. IQR = 2.00; [1.00, 9.00] aralığı dışında **13 aykırı değer** tespit edildi.

Aykırı değerli araçlar:

| make | model | vehicle_class | cylinders |
|---|---|---|---|
| Aston Martin | Vanquish Coupe | Two-seater | 12 |
| Aston Martin | Vanquish Volante | Two-seater | 12 |
| Ferrari | 12Cilindri | Two-seater | 12 |
| Ferrari | 12Cilindri Spider | Two-seater | 12 |
| Ferrari | Purosangue | Compact | 12 |
| Mercedes-Benz | Maybach S 680 4MATIC Sedan | Full-size | 12 |
| Rolls-Royce | Cullinan | Sport utility vehicle: Standard | 12 |
| Rolls-Royce | Black Badge Cullinan | Sport utility vehicle: Standard | 12 |
| Rolls-Royce | Ghost | Full-size | 12 |
| Rolls-Royce | Black Badge Ghost | Full-size | 12 |
| Rolls-Royce | Ghost Extended | Full-size | 12 |
| Rolls-Royce | Phantom | Full-size | 12 |
| Rolls-Royce | Phantom Extended | Full-size | 12 |


### Kategorik değişkenler

**Araç grubu** – en sık kategori: SUV (297, %48.45); 4 farklı kategori.

![class_group](grafikler/kategorik_class_group.png)

**Şanzıman grubu** – en sık kategori: Otomatik (585, %95.43); 2 farklı kategori.

![transmission_group](grafikler/kategorik_transmission_group.png)

**Yakıt adı** – en sık kategori: Premium benzin (300, %48.94); 4 farklı kategori.

![fuel_name](grafikler/kategorik_fuel_name.png)

**Araç sınıfı** – en sık kategori: Sport utility vehicle: Small (157, %25.61); 13 farklı kategori.

![vehicle_class](grafikler/kategorik_vehicle_class.png)


### Kovaryans matrisi yorumu

Kovaryansın işareti doğrusal ilişkinin yönünü gösterir; büyüklüğü değişkenlerin birimine bağlı olduğundan ilişkinin gücü korelasyon katsayısı (r) ile değerlendirilmiştir.

- CO2 emisyonu (g/km) – Şehir içi tüketim (L/100 km): Cov = +223.652, r = +0.976 (pozitif, güçlü doğrusal ilişki)
- CO2 emisyonu (g/km) – Otoyol tüketimi (L/100 km): Cov = +142.833, r = +0.949 (pozitif, güçlü doğrusal ilişki)
- CO2 emisyonu (g/km) – Karma tüketim (L/100 km): Cov = +187.309, r = +0.988 (pozitif, güçlü doğrusal ilişki)
- CO2 emisyonu (g/km) – Motor hacmi (L): Cov = +62.884, r = +0.772 (pozitif, güçlü doğrusal ilişki)
- CO2 emisyonu (g/km) – Silindir sayısı: Cov = +92.901, r = +0.764 (pozitif, güçlü doğrusal ilişki)
- Şehir içi tüketim (L/100 km) – Otoyol tüketimi (L/100 km): Cov = +7.098, r = +0.907 (pozitif, güçlü doğrusal ilişki)
- Şehir içi tüketim (L/100 km) – Karma tüketim (L/100 km): Cov = +9.749, r = +0.988 (pozitif, güçlü doğrusal ilişki)
- Şehir içi tüketim (L/100 km) – Motor hacmi (L): Cov = +3.353, r = +0.791 (pozitif, güçlü doğrusal ilişki)
- Şehir içi tüketim (L/100 km) – Silindir sayısı: Cov = +5.000, r = +0.791 (pozitif, güçlü doğrusal ilişki)
- Otoyol tüketimi (L/100 km) – Karma tüketim (L/100 km): Cov = +6.218, r = +0.960 (pozitif, güçlü doğrusal ilişki)
- Otoyol tüketimi (L/100 km) – Motor hacmi (L): Cov = +1.954, r = +0.702 (pozitif, güçlü doğrusal ilişki)
- Otoyol tüketimi (L/100 km) – Silindir sayısı: Cov = +2.773, r = +0.668 (pozitif, orta doğrusal ilişki)
- Karma tüketim (L/100 km) – Motor hacmi (L): Cov = +2.722, r = +0.776 (pozitif, güçlü doğrusal ilişki)
- Karma tüketim (L/100 km) – Silindir sayısı: Cov = +3.997, r = +0.764 (pozitif, güçlü doğrusal ilişki)
- Motor hacmi (L) – Silindir sayısı: Cov = +2.075, r = +0.923 (pozitif, güçlü doğrusal ilişki)

## C. Hipotez testi sonuçları


### 1) Tek örneklem ortalama t-testi

**1. Araştırma sorusu:** Kanada'da 2026 model araçların ortalama CO2 emisyonu (g/km) 250 değerinden farklı mı?

**2. Hipotezler:** H₀: μ = 250 ;  H₁: μ ≠ 250

**3. Yön:** Çift yönlü

**4. Test ve gerekçe:** Tek örneklem ortalama t-testi – Tek bir nicel değişkenin ortalaması bilinen/iddia edilen bir değerle karşılaştırılıyor ve ana kütle varyansı bilinmiyor → tek örneklem t-testi.

**5. Varsayımlar:**

- Rastgele/bağımsız gözlemler: Her satır farklı bir araç modelidir (tek model yılı, tekrarlar atıldı).
- Normallik: n = 613 ≥ 30; çarpıklık = 0.162 (yaklaşık simetrik). Merkezi Limit Teoremi gereği örneklem ortalamasının dağılımı yaklaşık normaldir.
- Ölçek: Değişken oransal ölçekte nicel bir değişkendir.
- Aykırı değerler: IQR yöntemiyle [63.50, 435.50] aralığı dışında 3 aykırı değer (%0.5), ortalama bunlarla 253.101, bunlar olmadan 252.128. Duyarlılık analizi: aykırı değerler çıkarılarak test tekrarlandığında test istatistiği 1.1568 → 0.8077, p-değeri 0.2478 → 0.4196 olmaktadır. Üç anlamlılık düzeyinde de (0,01 / 0,05 / 0,10) karar DEĞİŞMEMEKTEDİR; sonuç aykırı değerlere karşı dayanıklıdır. Örneklem büyük olduğundan (n ≥ 30) MLT gereği örneklem ortalamasının dağılımı aykırı değerlere rağmen yaklaşık normaldir. Aykırı değerler veri hatası değil gerçek araç konfigürasyonları olduğundan veriden çıkarılmamıştır.

**6. Anlamlılık düzeyi:** α = 0,05 (ayrıca 0,01 ve 0,10)

**7. Test istatistiği:** `t = (x̄ − μ₀) / (s / √n)`

- n = 613
- x̄ = 253.101
- s = 66.376
- μ₀ = 250
- SE = s/√n = 2.6809
- sd (n−1) = 612

**t = 1.1568**

**9. p-değeri:** 0.247824

**8 & 10. Kritik değerler, ret bölgeleri ve kararlar:**

| α | Ret bölgesi | Kritik değer kararı | p-değeri kararı |
|---|---|---|---|
| 0.01 | t < -2.5839  veya  t > 2.5839 | H₀ reddedilemez | p=0.2478 ≥ 0.01 → H₀ reddedilemez |
| 0.05 | t < -1.9638  veya  t > 1.9638 | H₀ reddedilemez | p=0.2478 ≥ 0.05 → H₀ reddedilemez |
| 0.1 | t < -1.6473  veya  t > 1.6473 | H₀ reddedilemez | p=0.2478 ≥ 0.1 → H₀ reddedilemez |

**Kütüphane doğrulaması:**

| Yöntem | İstatistik | p |
|---|---|---|
| Elle kodlanan formül | 1.156754 | 0.247824 |
| scipy.stats.ttest_1samp | 1.156754 | 0.247824 |

**11. Yorum:**

- Örneklemde x̄ = 253.10, μ₀ = 250; test istatistiği 1.1568, p-değeri 0.2478.
- H₀ üç anlamlılık düzeyinde de reddedilememektedir. Verideki fark, rastlantısal örneklem değişkenliğiyle açıklanabilir düzeydedir.
- Sonuç (α = 0,05): 'Kanada'da 2026 model araçların ortalama CO2 emisyonu (g/km) 250 değerinden farklı mı?' sorusu için istatistiksel olarak anlamlı kanıt bulunamamıştır; H₀: μ = 250 reddedilemez (bu, H₀'ın doğru olduğu anlamına gelmez).

![dağılım](grafikler/dagilim_t1.png)


### 2) Tek örneklem oran z-testi

**1. Araştırma sorusu:** Araçlar arasında 'şanzıman grubu = Manuel' olanların oranı 0.06 değerinden küçük mü?

**2. Hipotezler:** H₀: p = 0.06 ;  H₁: p < 0.06

**3. Yön:** Tek yönlü (sol kuyruk)

**4. Test ve gerekçe:** Tek örneklem oran z-testi – İkili (var/yok) bir özelliğin örneklem oranı tek bir varsayımsal oranla karşılaştırılıyor → tek örneklem oran z-testi (normal yaklaşım).

**5. Varsayımlar:**

- Bağımsız gözlemler: Her araç modeli bir kez sayılır.
- Normal yaklaşım koşulu: n·p₀ = 36.8, n·(1−p₀) = 576.2 → ikisi de ≥ 10, koşul sağlanıyor.

**6. Anlamlılık düzeyi:** α = 0,05 (ayrıca 0,01 ve 0,10)

**7. Test istatistiği:** `z = (p̂ − p₀) / √(p₀(1−p₀)/n)`

- n = 613
- x (başarı) = 28
- p̂ = 0.045677
- p₀ = 0.06
- SE = √(p₀(1−p₀)/n) = 0.009592
- n·p₀ = 36.78
- n·(1−p₀) = 576.22

**z = -1.4932**

**9. p-değeri:** 0.0676894

**8 & 10. Kritik değerler, ret bölgeleri ve kararlar:**

| α | Ret bölgesi | Kritik değer kararı | p-değeri kararı |
|---|---|---|---|
| 0.01 | z < -2.3263 | H₀ reddedilemez | p=0.06769 ≥ 0.01 → H₀ reddedilemez |
| 0.05 | z < -1.6449 | H₀ reddedilemez | p=0.06769 ≥ 0.05 → H₀ reddedilemez |
| 0.1 | z < -1.2816 | H₀ reddedilir | p=0.06769 < 0.1 → H₀ reddedilir |

**Kütüphane doğrulaması:**

| Yöntem | İstatistik | p |
|---|---|---|
| Elle kodlanan formül | -1.493223 | 0.0676894 |
| statsmodels proportions_ztest (prop_var=p₀) | -1.493223 | 0.0676894 |

**11. Yorum:**

- Örneklemde p̂ = 0.0457, p₀ = 0.06; test istatistiği -1.4932, p-değeri 0.06769.
- Karar α'ya bağlıdır: α = 0.1 düzeyinde H₀ reddedilirken α = 0.01, 0.05 düzeyinde reddedilemez. α küçüldükçe ret bölgesi daralır, yani H₀'ı reddetmek için daha güçlü kanıt gerekir (I. tip hata olasılığı azalır, II. tip hata olasılığı artar).
- Sonuç (α = 0,05): 'Araçlar arasında 'şanzıman grubu = Manuel' olanların oranı 0.06 değerinden küçük mü?' sorusu için istatistiksel olarak anlamlı kanıt bulunamamıştır; H₀: p = 0.06 reddedilemez (bu, H₀'ın doğru olduğu anlamına gelmez).

![dağılım](grafikler/dagilim_z1.png)


### 3) Bağımsız iki örneklem t-testi

**1. Araştırma sorusu:** SUV ve Binek otomobil gruplarının ortalama CO2 emisyonu (g/km) değerleri arasında SUV daha mı yüksek?

**2. Hipotezler:** H₀: μ₁ = μ₂   (1 = SUV, 2 = Binek otomobil) ;  H₁: μ₁ > μ₂

**3. Yön:** Tek yönlü (sağ kuyruk)

**4. Test ve gerekçe:** Bağımsız iki örneklem ortalama t-testi (Welch) – Birbirinden bağımsız iki grubun (farklı araçlar) nicel bir değişkendeki ortalamaları karşılaştırılıyor → bağımsız iki örneklem t-testi.

**5. Varsayımlar:**

- Bağımsız gruplar: Bir araç yalnızca bir gruptadır; gruplar birbirinden bağımsızdır.
- Normallik: n₁ = 297, n₂ = 221; çarpıklıklar 0.16 / 0.55. İki grup da ≥ 30 olduğundan MLT uygulanabilir.
- Varyans eşitliği (F testi): F = 1.355 (sd 220, 296), p = 0.01503 → varyanslar eşit değil → Welch t-testi.
- Aykırı değerler: SUV: IQR yöntemiyle [83.50, 415.50] aralığı dışında 1 aykırı değer (%0.3), ortalama bunlarla 253.141, bunlar olmadan 252.578; Binek otomobil: IQR yöntemiyle [39.00, 431.00] aralığı dışında 2 aykırı değer (%0.9), ortalama bunlarla 236.348, bunlar olmadan 234.429. Duyarlılık analizi: aykırı değerler çıkarılarak test tekrarlandığında test istatistiği 2.8253 → 3.1288, p-değeri 0.002472 → 0.0009367 olmaktadır. Üç anlamlılık düzeyinde de (0,01 / 0,05 / 0,10) karar DEĞİŞMEMEKTEDİR; sonuç aykırı değerlere karşı dayanıklıdır. Örneklem büyük olduğundan (n ≥ 30) MLT gereği örneklem ortalamasının dağılımı aykırı değerlere rağmen yaklaşık normaldir. Aykırı değerler veri hatası değil gerçek araç konfigürasyonları olduğundan veriden çıkarılmamıştır.

**6. Anlamlılık düzeyi:** α = 0,05 (ayrıca 0,01 ve 0,10)

**7. Test istatistiği:** `t = (x̄₁ − x̄₂) / √(s₁²/n₁ + s₂²/n₂)  (Welch)`

- n₁ = 297
- n₂ = 221
- x̄₁ = 253.141
- x̄₂ = 236.348
- s₁ = 60.9855
- s₂ = 70.9942
- SE = 5.94381
- sd = 431.284

**t = 2.8253**

**9. p-değeri:** 0.00247154

**8 & 10. Kritik değerler, ret bölgeleri ve kararlar:**

| α | Ret bölgesi | Kritik değer kararı | p-değeri kararı |
|---|---|---|---|
| 0.01 | t > 2.3350 | H₀ reddedilir | p=0.002472 < 0.01 → H₀ reddedilir |
| 0.05 | t > 1.6484 | H₀ reddedilir | p=0.002472 < 0.05 → H₀ reddedilir |
| 0.1 | t > 1.2835 | H₀ reddedilir | p=0.002472 < 0.1 → H₀ reddedilir |

**Kütüphane doğrulaması:**

| Yöntem | İstatistik | p |
|---|---|---|
| Elle kodlanan formül | 2.825291 | 0.00247154 |
| scipy.stats.ttest_ind (equal_var=False) | 2.825291 | 0.00247154 |

**11. Yorum:**

- Örneklemde x̄₁ = 253.14, x̄₂ = 236.35; test istatistiği 2.8253, p-değeri 0.002472.
- H₀ üç anlamlılık düzeyinde de (0,01 / 0,05 / 0,10) reddedilmektedir. Kanıt çok güçlüdür; karar α seçiminden etkilenmez.
- Sonuç (α = 0,05): 'SUV ve Binek otomobil gruplarının ortalama CO2 emisyonu (g/km) değerleri arasında SUV daha mı yüksek?' sorusuna verinin yanıtı EVET yönündedir; H₁: μ₁ > μ₂ hipotezini destekleyen istatistiksel olarak anlamlı kanıt vardır.

![dağılım](grafikler/dagilim_t2.png)


### 4) Bağımlı (eşleştirilmiş) t-testi

**1. Araştırma sorusu:** Aynı araçlarda şehir içi tüketim (L/100 km) ile otoyol tüketimi (L/100 km) arasındaki ortalama fark (d = x − y) 2.5 değerinden büyük mü?

**2. Hipotezler:** H₀: μ_d = 2.5 ;  H₁: μ_d > 2.5

**3. Yön:** Tek yönlü (sağ kuyruk)

**4. Test ve gerekçe:** Bağımlı (eşleştirilmiş) iki örneklem t-testi – İki ölçüm aynı araç üzerinde ve aynı birimle yapılmıştır (eşleştirilmiş veri) → farklar üzerinden bağımlı iki örneklem t-testi.

**5. Varsayımlar:**

- Eşleştirilmiş gözlemler: Her araç için iki ölçüm vardır; çiftler birbirinden bağımsızdır.
- Farkların normalliği: n = 613; farkların çarpıklığı = 0.373 (yaklaşık simetrik). n ≥ 30 olduğundan MLT gereği d̄ yaklaşık normal dağılır.
- Aykırı değerler: IQR yöntemiyle [-0.90, 6.30] aralığı dışında 26 aykırı değer (%4.2), ortalama bunlarla 2.736, bunlar olmadan 2.595. Duyarlılık analizi: aykırı değerler çıkarılarak test tekrarlandığında test istatistiği 3.4573 → 1.5951, p-değeri 0.0002918 → 0.05562 olmaktadır. α = 0.01, 0.05 düzeyinde karar DEĞİŞMEKTEDİR; sonuç aykırı değerlere duyarlıdır ve bu düzeydeki karar dikkatle yorumlanmalıdır. Aykırı değerler gerçek gözlemler olduğundan ana analizde tutulmuştur.

**6. Anlamlılık düzeyi:** α = 0,05 (ayrıca 0,01 ve 0,10)

**7. Test istatistiği:** `t = (d̄ − d₀) / (s_d / √n),  dᵢ = xᵢ − yᵢ`

- n (çift sayısı) = 613
- d̄ = 2.73622
- s_d = 1.69163
- d₀ = 2.5
- SE = s_d/√n = 0.0683245
- sd (n−1) = 612

**t = 3.4573**

**9. p-değeri:** 0.000291771

**8 & 10. Kritik değerler, ret bölgeleri ve kararlar:**

| α | Ret bölgesi | Kritik değer kararı | p-değeri kararı |
|---|---|---|---|
| 0.01 | t > 2.3325 | H₀ reddedilir | p=0.0002918 < 0.01 → H₀ reddedilir |
| 0.05 | t > 1.6473 | H₀ reddedilir | p=0.0002918 < 0.05 → H₀ reddedilir |
| 0.1 | t > 1.2829 | H₀ reddedilir | p=0.0002918 < 0.1 → H₀ reddedilir |

**Kütüphane doğrulaması:**

| Yöntem | İstatistik | p |
|---|---|---|
| Elle kodlanan formül | 3.457258 | 0.000291771 |
| scipy.stats.ttest_rel (x, y + d₀) | 3.457258 | 0.000291771 |

**11. Yorum:**

- Örneklemde d̄ = 2.736, d₀ = 2.5; test istatistiği 3.4573, p-değeri 0.0002918.
- H₀ üç anlamlılık düzeyinde de (0,01 / 0,05 / 0,10) reddedilmektedir. Kanıt çok güçlüdür; karar α seçiminden etkilenmez.
- Sonuç (α = 0,05): 'Aynı araçlarda şehir içi tüketim (L/100 km) ile otoyol tüketimi (L/100 km) arasındaki ortalama fark (d = x − y) 2.5 değerinden büyük mü?' sorusuna verinin yanıtı EVET yönündedir; H₁: μ_d > 2.5 hipotezini destekleyen istatistiksel olarak anlamlı kanıt vardır.

![dağılım](grafikler/dagilim_tp.png)


### 5) İki örneklem oran z-testi

**1. Araştırma sorusu:** 'yakıt tipi = Premium benzin (Z)' olan araçların oranı Binek otomobil ile SUV grupları arasında farklı mı?

**2. Hipotezler:** H₀: p₁ = p₂   (1 = Binek otomobil, 2 = SUV) ;  H₁: p₁ ≠ p₂

**3. Yön:** Çift yönlü

**4. Test ve gerekçe:** İki örneklem oran z-testi – İki bağımsız grupta ikili bir özelliğin oranları karşılaştırılıyor → iki örneklem oran z-testi (havuzlanmış oran).

**5. Varsayımlar:**

- Bağımsız gruplar: Bir araç yalnızca bir gruptadır.
- Normal yaklaşım koşulu: n₁p̂, n₁(1−p̂), n₂p̂, n₂(1−p̂) = 122.4, 98.6, 164.6, 132.4 → hepsi ≥ 5, koşul sağlanıyor.

**6. Anlamlılık düzeyi:** α = 0,05 (ayrıca 0,01 ve 0,10)

**7. Test istatistiği:** `z = (p̂₁ − p̂₂) / √(p̂(1−p̂)(1/n₁ + 1/n₂))`

- n₁ = 221
- x₁ = 159
- p̂₁ = 0.719457
- n₂ = 297
- x₂ = 128
- p̂₂ = 0.430976
- p̂ (havuzlanmış) = 0.554054
- SE = 0.0441578

**z = 6.5329**

**9. p-değeri:** 6.44895e-11

**8 & 10. Kritik değerler, ret bölgeleri ve kararlar:**

| α | Ret bölgesi | Kritik değer kararı | p-değeri kararı |
|---|---|---|---|
| 0.01 | z < -2.5758  veya  z > 2.5758 | H₀ reddedilir | p=6.449e-11 < 0.01 → H₀ reddedilir |
| 0.05 | z < -1.9600  veya  z > 1.9600 | H₀ reddedilir | p=6.449e-11 < 0.05 → H₀ reddedilir |
| 0.1 | z < -1.6449  veya  z > 1.6449 | H₀ reddedilir | p=6.449e-11 < 0.1 → H₀ reddedilir |

**Kütüphane doğrulaması:**

| Yöntem | İstatistik | p |
|---|---|---|
| Elle kodlanan formül | 6.532943 | 6.44895e-11 |
| statsmodels proportions_ztest (havuzlanmış) | 6.532943 | 6.44896e-11 |

**11. Yorum:**

- Örneklemde p̂₁ = 0.7195, p̂₂ = 0.4310; test istatistiği 6.5329, p-değeri 6.449e-11.
- H₀ üç anlamlılık düzeyinde de (0,01 / 0,05 / 0,10) reddedilmektedir. Kanıt çok güçlüdür; karar α seçiminden etkilenmez.
- Sonuç (α = 0,05): ''yakıt tipi = Premium benzin (Z)' olan araçların oranı Binek otomobil ile SUV grupları arasında farklı mı?' sorusuna verinin yanıtı EVET yönündedir; H₁: p₁ ≠ p₂ hipotezini destekleyen istatistiksel olarak anlamlı kanıt vardır.

![dağılım](grafikler/dagilim_z2.png)
