"""
run_all.py
----------
Arayüz olmadan tüm analizi çalıştırır ve rapor için çıktıları outputs/ klasörüne kaydeder:
  - betimsel_istatistikler.csv, kovaryans_matrisi.csv
  - grafikler (histogram+boxplot, kategorik, her test için dağılım grafiği)
  - test_sonuclari.md (11 adımın tamamı, her test için)
  - ozet.csv

Kullanım:  python run_all.py [csv_yolu]
"""

import os
import sys

import matplotlib.pyplot as plt
import pandas as pd

import data_prep as dp
import hypotheses as hy
import plots as pl
import stats_core as sc

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
FIG = os.path.join(OUT, "grafikler")


def save(fig, name):
    fig.savefig(os.path.join(FIG, name), dpi=150, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------
# DÜZELTME (PROJE_ANALIZI.md, Kritik Madde 3 / Yönerge Bölüm 4):
# Önceki sürümde test_sonuclari.md yalnızca hipotez testlerini içeriyordu;
# veri ön işleme özeti, betimsel istatistik / grafik yorumları ve
# Mercedes-Benz S 580 CO2 tutarsızlık bulgusu bu dosyada yer almıyordu
# (bunlar sadece Streamlit arayüzünde vardı). Aşağıdaki iki fonksiyon bu
# bölümleri Markdown satırları olarak üretir; main() bunları hipotez
# testlerinden önce rapora ekler.
# ---------------------------------------------------------------------------
def _md_table(header, rows):
    """Basit Markdown tablo üreticisi.
    pandas.DataFrame.to_markdown() ek 'tabulate' paketine ihtiyaç duyduğu için
    kullanılmadı; tablo satırları '|' ile elle birleştirilir."""
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return lines


def preprocessing_md(df, report):
    """A bölümü: Veri ön işleme özeti (ham/temiz satır sayıları, türetilmiş
    değişkenler ve fiziksel CO2 tutarlılık kontrolü sonuçları)."""
    md = ["\n## A. Veri ön işleme özeti\n",
          f"Kaynak: Natural Resources Canada – 2026 Fuel Consumption Ratings ({dp.DATA_URL})\n"]
    # dp.prepare() fonksiyonunun döndürdüğü 'report' sözlüğündeki sayaçlar tabloya dökülür
    md += _md_table(["Adım", "Satır sayısı"], [
        ("Ham satır", report["ham_satir"]),
        ("Eksik temel ölçüm nedeniyle atılan", report["eksik_atilan"]),
        ("Birebir tekrar nedeniyle atılan", report["tekrar_atilan"]),
        ("Temiz analiz gözlem sayısı (n)", report["temiz_satir"]),
    ])
    md += ["\nUygulanan adımlar: başlıkların standart adlara eşlenmesi, metin alanlarındaki boşlukların "
           "temizlenmesi, sayısal sütunların sayıya çevrilmesi, eksik ölçümlü satırların ve tekrarların "
           "atılması, türetilmiş değişkenlerin oluşturulması.\n",
           "\n### Türetilmiş değişkenler\n"]
    # Türetilmiş kategorik değişkenlerin frekans ve yüzdeleri (value_counts yalnızca sayma işlemidir)
    for c in ["transmission_group", "class_group", "fuel_name"]:
        counts = df[c].value_counts()
        md.append(f"**{dp.VARIABLES[c][0]}** ({dp.VARIABLES[c][1]}): "
                  + ", ".join(f"{k} = {v} (%{100 * v / len(df):.2f})" for k, v in counts.items()) + "\n")
    md.append("**Şehir − otoyol farkı** (city_minus_highway): her araç için d = şehir içi − otoyol "
              "tüketimi (L/100 km); bağımlı örneklem t-testinde kullanılır.\n")

    # Fiziksel tutarlılık kontrolü: CO2 (g/km) / karma tüketim (L/100 km) oranı benzin/dizelde ≈ 23–27
    md.append("\n### Fiziksel tutarlılık kontrolü (CO2 / karma tüketim)\n")
    bad = report.get("tutarsiz_co2", [])
    if bad:
        md.append("Benzin ve dizelde CO2 (g/km) ≈ 23–27 × karma tüketim (L/100 km) beklenir; oranı [20, 30] "
                  "aralığı dışında kalan satırlar (E85 hariç):\n")
        md += _md_table(["Marka", "Model", "Yakıt", "Karma (L/100 km)", "CO2 (g/km)", "Oran"],
                        [(r.get("make", ""), r.get("model", ""), r["fuel_type"], r["combined"], r["co2"],
                          f"{r['co2'] / r['combined']:.2f}") for r in bad])
        md.append("\nBu satır(lar) olası veri giriş hatasıdır (ör. 280 yerine 208 yazılması). Resmi veriyi keyfi "
                  "olarak değiştirmemek için satır silinmemiş, yalnızca raporlanmıştır.\n")
    else:
        md.append("Tüm satırlar beklenen oran aralığındadır; tutarsızlık bulunmadı.\n")
    return md


def descriptive_md(df, num, lab, cov):
    """B bölümü: Her nicel değişken için betimsel istatistik tablosu, histogram /
    kutu grafiği yorumu (simetri-çarpıklık, aykırı değerler) ve aykırı değerli
    araçların listesi; kategorik değişkenler ve kovaryans yorumu.
    Tüm sayılar stats_core (sc) içindeki elle yazılmış fonksiyonlardan gelir."""
    md = ["\n## B. Betimsel istatistikler ve dağılım yorumları\n"]
    stats = {c: sc.describe(df[c]) for c in num}  # elle kodlanan betimsel istatistikler
    keys = ["n", "Ortalama", "Medyan", "Varyans", "Std. sapma", "Minimum", "Q1", "Q3", "Maksimum",
            "IQR", "Aykırı değer sayısı", "Çarpıklık"]
    md += _md_table(["İstatistik"] + [lab(c) for c in num],
                    [[k] + [f"{stats[c][k]:.3f}" if isinstance(stats[c][k], float) else stats[c][k]
                            for c in num] for k in keys])

    md.append("\n### Histogram ve kutu grafiği yorumları\n")
    for c in num:
        d = stats[c]
        o = sc.outliers_iqr(df[c])
        # Ortalama–medyan yakınlığı: fark std. sapmanın %10'undan küçükse "yakın" kabul edilir
        # (app.py'deki arayüz yorumuyla aynı kural kullanıldı, iki çıktı tutarlı olsun diye).
        close = abs(d["Ortalama"] - d["Medyan"]) < 0.1 * d["Std. sapma"]
        md.append(f"\n#### {lab(c)}\n")
        md.append(f"![{c}](grafikler/hist_box_{c}.png)\n")
        md.append(f"Ortalama ({d['Ortalama']:.2f}) ile medyan ({d['Medyan']:.2f}) "
                  f"{'birbirine yakındır' if close else 'arasında belirgin fark vardır'}; çarpıklık "
                  f"{d['Çarpıklık']:.3f} olduğundan dağılım **{sc.skew_comment(d['Çarpıklık'])}**. "
                  f"IQR = {d['IQR']:.2f}; [{o['alt_sinir']:.2f}, {o['ust_sinir']:.2f}] aralığı dışında "
                  f"**{len(o['aykiri_degerler'])} aykırı değer** tespit edildi.\n")
        if o["aykiri_degerler"]:
            # Aykırı değerli araçlar: IQR sınırları dışındaki satırlar pandas maskesiyle seçilir
            mask = (df[c] < o["alt_sinir"]) | (df[c] > o["ust_sinir"])
            cols = [x for x in ["make", "model", "vehicle_class", c] if x in df.columns]
            md.append("Aykırı değerli araçlar:\n")
            # DÜZELTME (Küçük Madde 8): Tablo başlıkları ham İngilizce sütun adları (make | model |
            # vehicle_class | co2) yerine data_prep.VARIABLES'taki Türkçe etiketlerle yazılır
            # (Marka | Model | Araç sınıfı | CO2 emisyonu (g/km) ...).
            md += _md_table([lab(x) for x in cols], df.loc[mask, cols].values.tolist())
            md.append("")

    md.append("\n### Kategorik değişkenler\n")
    for c in ["class_group", "transmission_group", "fuel_name", "vehicle_class"]:
        counts = df[c].value_counts()
        md.append(f"**{lab(c)}** – en sık kategori: {counts.index[0]} ({counts.iloc[0]}, "
                  f"%{100 * counts.iloc[0] / len(df):.2f}); {len(counts)} farklı kategori.\n")
        md.append(f"![{c}](grafikler/kategorik_{c}.png)\n")

    # Kovaryans yorumu: işaret ilişkinin yönünü verir; büyüklük birime bağlı olduğundan
    # gücü karşılaştırmak için sc.correlation() ile korelasyon katsayısı da yazılır.
    md.append("\n### Kovaryans matrisi yorumu\n")
    md.append("Kovaryansın işareti doğrusal ilişkinin yönünü gösterir; büyüklüğü değişkenlerin birimine "
              "bağlı olduğundan ilişkinin gücü korelasyon katsayısı (r) ile değerlendirilmiştir.\n")
    for i, a in enumerate(num):
        for b in num[i + 1:]:
            r = sc.correlation(df[a], df[b])
            md.append(f"- {lab(a)} – {lab(b)}: Cov = {cov.loc[lab(a), lab(b)]:+.3f}, r = {r:+.3f} "
                      f"({'pozitif' if r > 0 else 'negatif'}, "
                      f"{'güçlü' if abs(r) >= 0.7 else 'orta' if abs(r) >= 0.4 else 'zayıf'} doğrusal ilişki)")
    return md


def main(path=dp.DEFAULT_PATH):
    os.makedirs(FIG, exist_ok=True)
    df, report = dp.prepare(path)
    print(f"Veri: {report}")

    # DÜZELTME (Orta Madde 3): Test 4'ün ana değişkeni city_minus_highway listeye eklendi.
    # Böylece betimsel_istatistikler.csv, kovaryans_matrisi.csv, B bölümündeki tablo/yorumlar
    # ve hist_box_city_minus_highway.png grafiği bu fark serisi (26 aykırı değer) için de üretilir.
    num = [c for c in ["co2", "city", "highway", "combined", "engine_size", "cylinders",
                       "city_minus_highway"] if c in df.columns]
    lab = lambda c: dp.VARIABLES[c][0]
    desc = pd.DataFrame({lab(c): sc.describe(df[c]) for c in num})
    desc.to_csv(os.path.join(OUT, "betimsel_istatistikler.csv"))
    cov = pd.DataFrame([[sc.covariance(df[a], df[b]) for b in num] for a in num],
                       index=[lab(c) for c in num], columns=[lab(c) for c in num])
    cov.to_csv(os.path.join(OUT, "kovaryans_matrisi.csv"))
    for c in num:
        save(pl.hist_box(df[c], lab(c)), f"hist_box_{c}.png")
    for c in ["class_group", "transmission_group", "fuel_name", "vehicle_class"]:
        save(pl.cat_bar(df[c].value_counts(), f"{lab(c)} – frekans dağılımı"), f"kategorik_{c}.png")

    # DÜZELTME (Kritik Madde 3): Rapor artık A (ön işleme) ve B (betimsel istatistik ve
    # dağılım yorumları) bölümleriyle başlıyor, hipotez testleri C bölümü olarak geliyor.
    md = ["# Analiz sonuçları\n", f"Gözlem sayısı: {len(df)}\n"]
    md += preprocessing_md(df, report)
    md += descriptive_md(df, num, lab, cov)
    md.append("\n## C. Hipotez testi sonuçları\n")
    summary = []
    # Test sonuçları bir değişkende saklanır; aynı sonuçlar D bölümündeki karşılaştırmalı
    # α analizinde tekrar hesaplanmadan kullanılır.
    results = hy.run_all(df)
    for k, out in results.items():
        r = out["res"]
        save(pl.distribution_plot(r, 0.05), f"dagilim_{k}.png")
        save(pl.assumption_plot(out["plot_data"]), f"varsayim_{k}.png")
        # Testler artık "C. Hipotez testi sonuçları" bölümünün alt başlığı olduğu için ## yerine ### kullanıldı
        # YENİ (açıklayıcı anlatım): Araştırma sorusu alıntı bloğu (>) içinde öne çıkarılır; ardından
        # testte kullanılan değişkenlerin anlamları tablosu, hipotezlerin günlük dille anlatımı ve
        # test yönünün açıklaması gelir (önceden soru ve hipotezler tek satırdı).
        md += [f"\n### {hy.TEST_NAMES[k]}\n",
               f"**1. Araştırma sorusu**\n\n> **{out['question']}**\n",
               "**Bu testte kullanılan değişkenler ve anlamları:**\n"] + _md_table(
               ["Değişken", "Anlamı", "Türü", "Testteki rolü"],
               [list(row.values()) for row in out["variables"]]) + [
               "\n**2. Hipotezler**\n",
               f"- **H₀ (sıfır hipotezi):** `{out['h0']}` – günlük dille: *{out['h0_text']}.*",
               f"- **H₁ (alternatif hipotez):** `{out['h1']}` – günlük dille: *{out['h1_text']}.*\n",
               f"**3. Yön:** {out['tail_text']}. {hy.TAIL_EXPLAIN[r['tail']]}\n",
               f"**4. Test ve gerekçe:** {r['test']} – {out['why']}\n",
               "**5. Varsayımlar:**\n"] + [f"- {a}: {b}" for a, b in out["assumptions"]] + [
               # DÜZELTME (Orta Madde 4): varsayim_{k}.png diske kaydediliyor ama rapora hiç
               # eklenmiyordu (Test 3'ün iki gruplu kutu grafiği, Test 4'ün fark histogramı,
               # Test 5'in oran grafiği raporda görünmüyordu). Varsayımların hemen altına gömüldü.
               f"\n![varsayım](grafikler/varsayim_{k}.png)\n",
               "\n**6. Anlamlılık düzeyi:** α = 0,05 (ayrıca 0,01 ve 0,10). α, H₀ doğruyken onu yanlışlıkla "
               "reddetme olasılığıdır (I. tip hata).\n",
               f"**7. Test istatistiği:** `{r['formula']}`\n",
               # YENİ: Formüldeki semboller artık "- n = 613" listesi yerine anlamlarıyla birlikte tabloda
               "**Formüldeki semboller ve anlamları:**\n"] + _md_table(
               ["Sembol", "Anlamı", "Değer"], [list(row.values()) for row in out["symbols"]]) + [
               f"\n**{'t' if r['dist']=='t' else 'z'} = {r['stat']:.4f}**\n",
               # DÜZELTME (PROJE_ANALIZI.md, Küçük Madde 8): Önceden 9. adım (p-değeri) 8. adımdan önce
               # yazılıyor, 8 ve 10 tek tabloda birleşiyor ve "Kritik değer(ler)" sütunu eksik kalıyordu.
               # Adımlar artık yönergedeki sırayla (8 → 9 → 10) ayrı ayrı yazılır:
               #   8: her α için kritik değer(ler) ve ret bölgesi (alpha_table'daki "Kritik değer(ler)" eklendi),
               "**8. Kritik değerler ve ret bölgeleri:**\n",
               "| α | Kritik değer(ler) | Ret bölgesi |",
               "|---|---|---|"] + [
               f"| {a['α']} | {a['Kritik değer(ler)']} | {a['Ret bölgesi']} |"
               for a in r["alpha_table"]] + [
               #   9: p-değeri; ham {:.6g} yerine arayüzle aynı biçimi veren sc.fmt_p() kullanıldı,
               f"\n**9. p-değeri:** {sc.fmt_p(r['p'])}\n",
               # Teorik dağılım grafiği (ret bölgesi + test istatistiği + p alanı), arayüzde olduğu gibi
               # 8 ve 9. adımların hemen ardından gösterilir (önceden raporun en sonundaydı).
               f"\n![dağılım](grafikler/dagilim_{k}.png)\n",
               #  10: iki yöntemle (kritik değer ve p-değeri) verilen kararlar.
               "**10. Kararlar (kritik değer ve p-değeri yöntemleri):**\n",
               "| α | Kritik değer kararı | p-değeri kararı |",
               "|---|---|---|"] + [
               f"| {a['α']} | {a['Kritik değer kararı']} | {a['p-değeri kararı']} |"
               for a in r["alpha_table"]] + [
               "\n**Kütüphane doğrulaması:**\n",
               "| Yöntem | İstatistik | p |", "|---|---|---|"] + [
               # Not: Doğrulama tablosunda bilerek 6 anlamlı basamak (.6g) korunur; amaç elle hesap ile
               # kütüphane sonucunun basamak basamak aynı olduğunu göstermektir (fmt_p daha az basamak verir).
               f"| {m} | {s:.6f} | {p:.6g} |" for m, s, p in
               zip(out["verify"]["Yöntem"], out["verify"]["Test istatistiği"], out["verify"]["p-değeri"])] + [
               # YENİ (açıklayıcı anlatım): 11. adım önce soruyu tekrarlar ve EVET / HAYIR yanıtını
               # kalın bir alıntı bloğunda verir (hy.conclusion); ayrıntılı yorum maddeleri bunun altındadır.
               "\n**11. Sonuç ve yorum**\n",
               f"> **Soru:** {out['question']}  ",
               f"> **Yanıt: {out['conclusion']['headline']}**  ",
               f"> {out['conclusion']['text']}  ",
               f"> **Sayısal özet:** {out['conclusion']['effect']}\n",
               "**Ayrıntılı yorum:**\n"] + [f"- {line}" for line in out["interpretation"]]
        row = {"Test": hy.TEST_NAMES[k], "H0": out["h0"], "H1": out["h1"], "Yön": out["tail_text"],
               "İstatistik": round(r["stat"], 4), "p": r["p"]}
        for a in r["alpha_table"]:
            row[f"alpha={a['α']}"] = "Ret" if a["reject"] else "Reddedilemez"
        summary.append(row)
        print(f"{hy.TEST_NAMES[k]}: stat={r['stat']:.4f}, p={r['p']:.4g}, "
              f"kütüphane farkı={out['verify']['fark_stat']:.1e}")

    # DÜZELTME (Orta Madde 5 / Yönerge Bölüm 7): Özet tablo daha önce yalnızca ozet.csv'ye
    # yazılıyordu; 5 testi α = 0,01 / 0,05 / 0,10 düzeylerinde bir arada karşılaştıran bir
    # bölüm raporda yoktu. hy.alpha_comparison() ortak fonksiyonu (app.py 4. sayfası da aynı
    # fonksiyonu kullanır) özet tabloyu ve karşılaştırmalı yorumu üretir; burada Markdown'a dökülür.
    cmp_rows, cmp_lines = hy.alpha_comparison(results)
    md.append("\n## D. Karşılaştırmalı analiz: α = 0,01 / 0,05 / 0,10\n")
    md += _md_table(list(cmp_rows[0].keys()), [list(r.values()) for r in cmp_rows])
    md.append("")
    md += [f"- {line}" for line in cmp_lines]

    with open(os.path.join(OUT, "test_sonuclari.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    pd.DataFrame(summary).to_csv(os.path.join(OUT, "ozet.csv"), index=False)
    print(f"Çıktılar: {OUT}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else dp.DEFAULT_PATH)
