# Hipotez testi sonuçları

Gözlem sayısı: 613


## 1) Tek örneklem ortalama t-testi

**1. Araştırma sorusu:** Kanada'da 2026 model araçların ortalama CO2 emisyonu (g/km) 250 değerinden farklı mı?

**2. Hipotezler:** H₀: μ = 250 ;  H₁: μ ≠ 250

**3. Yön:** Çift yönlü

**4. Test ve gerekçe:** Tek örneklem ortalama t-testi – Tek bir nicel değişkenin ortalaması bilinen/iddia edilen bir değerle karşılaştırılıyor ve ana kütle varyansı bilinmiyor → tek örneklem t-testi.

**5. Varsayımlar:**

- Rastgele/bağımsız gözlemler: Her satır farklı bir araç modelidir (tek model yılı, tekrarlar atıldı).
- Normallik: n = 613 ≥ 30; çarpıklık = 0.162 (yaklaşık simetrik). Merkezi Limit Teoremi gereği örneklem ortalamasının dağılımı yaklaşık normaldir.
- Ölçek: Değişken oransal ölçekte nicel bir değişkendir.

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


## 2) Tek örneklem oran z-testi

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


## 3) Bağımsız iki örneklem t-testi

**1. Araştırma sorusu:** SUV ve Binek otomobil gruplarının ortalama CO2 emisyonu (g/km) değerleri arasında SUV daha mı yüksek?

**2. Hipotezler:** H₀: μ₁ = μ₂   (1 = SUV, 2 = Binek otomobil) ;  H₁: μ₁ > μ₂

**3. Yön:** Tek yönlü (sağ kuyruk)

**4. Test ve gerekçe:** Bağımsız iki örneklem ortalama t-testi (Welch) – Birbirinden bağımsız iki grubun (farklı araçlar) nicel bir değişkendeki ortalamaları karşılaştırılıyor → bağımsız iki örneklem t-testi.

**5. Varsayımlar:**

- Bağımsız gruplar: Bir araç yalnızca bir gruptadır; gruplar birbirinden bağımsızdır.
- Normallik: n₁ = 297, n₂ = 221; çarpıklıklar 0.16 / 0.55. İki grup da ≥ 30 olduğundan MLT uygulanabilir.
- Varyans eşitliği (F testi): F = 1.355 (sd 220, 296), p = 0.01503 → varyanslar eşit değil → Welch t-testi.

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


## 4) Bağımlı (eşleştirilmiş) t-testi

**1. Araştırma sorusu:** Aynı araçlarda şehir içi tüketim (L/100 km) ile otoyol tüketimi (L/100 km) arasındaki ortalama fark (d = x − y) 2.5 değerinden büyük mü?

**2. Hipotezler:** H₀: μ_d = 2.5 ;  H₁: μ_d > 2.5

**3. Yön:** Tek yönlü (sağ kuyruk)

**4. Test ve gerekçe:** Bağımlı (eşleştirilmiş) iki örneklem t-testi – İki ölçüm aynı araç üzerinde ve aynı birimle yapılmıştır (eşleştirilmiş veri) → farklar üzerinden bağımlı iki örneklem t-testi.

**5. Varsayımlar:**

- Eşleştirilmiş gözlemler: Her araç için iki ölçüm vardır; çiftler birbirinden bağımsızdır.
- Farkların normalliği: n = 613; farkların çarpıklığı = 0.373 (yaklaşık simetrik). n ≥ 30 olduğundan MLT gereği d̄ yaklaşık normal dağılır.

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


## 5) İki örneklem oran z-testi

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
