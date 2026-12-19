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


def main(path=dp.DEFAULT_PATH):
    os.makedirs(FIG, exist_ok=True)
    df, report = dp.prepare(path)
    print(f"Veri: {report}")

    num = [c for c in ["co2", "city", "highway", "combined", "engine_size", "cylinders"] if c in df.columns]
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

    md = ["# Hipotez testi sonuçları\n", f"Gözlem sayısı: {len(df)}\n"]
    summary = []
    for k, out in hy.run_all(df).items():
        r = out["res"]
        save(pl.distribution_plot(r, 0.05), f"dagilim_{k}.png")
        save(pl.assumption_plot(out["plot_data"]), f"varsayim_{k}.png")
        md += [f"\n## {hy.TEST_NAMES[k]}\n",
               f"**1. Araştırma sorusu:** {out['question']}\n",
               f"**2. Hipotezler:** {out['h0']} ;  {out['h1']}\n",
               f"**3. Yön:** {out['tail_text']}\n",
               f"**4. Test ve gerekçe:** {r['test']} – {out['why']}\n",
               "**5. Varsayımlar:**\n"] + [f"- {a}: {b}" for a, b in out["assumptions"]] + [
               "\n**6. Anlamlılık düzeyi:** α = 0,05 (ayrıca 0,01 ve 0,10)\n",
               f"**7. Test istatistiği:** `{r['formula']}`\n"] + [
               f"- {n} = {v:.6g}" if isinstance(v, float) else f"- {n} = {v}" for n, v in r["details"].items()] + [
               f"\n**{'t' if r['dist']=='t' else 'z'} = {r['stat']:.4f}**\n",
               f"**9. p-değeri:** {r['p']:.6g}\n",
               "**8 & 10. Kritik değerler, ret bölgeleri ve kararlar:**\n",
               "| α | Ret bölgesi | Kritik değer kararı | p-değeri kararı |",
               "|---|---|---|---|"] + [
               f"| {a['α']} | {a['Ret bölgesi']} | {a['Kritik değer kararı']} | {a['p-değeri kararı']} |"
               for a in r["alpha_table"]] + [
               "\n**Kütüphane doğrulaması:**\n",
               "| Yöntem | İstatistik | p |", "|---|---|---|"] + [
               f"| {m} | {s:.6f} | {p:.6g} |" for m, s, p in
               zip(out["verify"]["Yöntem"], out["verify"]["Test istatistiği"], out["verify"]["p-değeri"])] + [
               "\n**11. Yorum:**\n"] + [f"- {line}" for line in out["interpretation"]] + [
               f"\n![dağılım](grafikler/dagilim_{k}.png)\n"]
        row = {"Test": hy.TEST_NAMES[k], "H0": out["h0"], "H1": out["h1"], "Yön": out["tail_text"],
               "İstatistik": round(r["stat"], 4), "p": r["p"]}
        for a in r["alpha_table"]:
            row[f"alpha={a['α']}"] = "Ret" if a["reject"] else "Reddedilemez"
        summary.append(row)
        print(f"{hy.TEST_NAMES[k]}: stat={r['stat']:.4f}, p={r['p']:.4g}, "
              f"kütüphane farkı={out['verify']['fark_stat']:.1e}")

    with open(os.path.join(OUT, "test_sonuclari.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    pd.DataFrame(summary).to_csv(os.path.join(OUT, "ozet.csv"), index=False)
    print(f"Çıktılar: {OUT}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else dp.DEFAULT_PATH)
