"""
plots.py
--------
Histogram, kutu grafiği, kategorik çubuk grafikleri ve her hipotez testi için
ret bölgeleri + test istatistiği + p-değeri alanını gösteren teorik dağılım grafiği.
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats as sps

import stats_core as sc

RED, BLUE, GREY, DARK = "#d64545", "#2f6fdb", "#9aa3ad", "#1f2933"


def hist_box(values, title):
    v = np.asarray(values, dtype=float)
    v = v[~np.isnan(v)]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 3.6), gridspec_kw={"width_ratios": [1.6, 1]})
    ax1.hist(v, bins="auto", color=BLUE, alpha=0.75, edgecolor="white")
    # DÜZELTME (PROJE_ANALIZI.md, Küçük Madde 9): Ortalama ve medyan çizgileri önceden numpy'nin
    # hazır fonksiyonlarıyla (v.mean(), np.median(v)) hesaplanıyordu. "Tüm istatistikler elle
    # yazılmış modülden gelir" bütünlüğü için stats_core'daki kendi fonksiyonlarımız kullanıldı
    # (sc.mean: toplam / n, sc.median: doğrusal interpolasyonlu 0,5 çeyreği). Değerler bir kez
    # hesaplanıp hem çizgide hem etikette kullanılır.
    m, med = sc.mean(v), sc.median(v)
    ax1.axvline(m, color=RED, lw=2, label=f"Ortalama = {m:.2f}")
    ax1.axvline(med, color=DARK, lw=2, ls="--", label=f"Medyan = {med:.2f}")
    ax1.set_title(f"Histogram – {title}")
    ax1.set_ylabel("Frekans")
    ax1.legend(fontsize=8)
    ax2.boxplot(v, vert=True, widths=0.5, patch_artist=True,
                boxprops=dict(facecolor="#dce7fb", color=DARK),
                medianprops=dict(color=RED, lw=2),
                flierprops=dict(marker="o", markerfacecolor=RED, markersize=4, alpha=0.6))
    ax2.set_title(f"Kutu grafiği – {title}")
    ax2.set_xticks([])
    fig.tight_layout()
    return fig


def cat_bar(counts, title, top=15):
    counts = counts.sort_values(ascending=False).head(top)
    fig, ax = plt.subplots(figsize=(8, max(2.5, 0.38 * len(counts) + 1)))
    ax.barh(counts.index.astype(str)[::-1], counts.values[::-1], color=BLUE, alpha=0.8)
    total = counts.sum()
    for i, val in enumerate(counts.values[::-1]):
        ax.text(val, i, f" {val} (%{100*val/total:.1f})", va="center", fontsize=8)
    ax.set_title(title)
    ax.set_xlabel("Frekans")
    ax.margins(x=0.18)
    fig.tight_layout()
    return fig


def box_two(x1, x2, names):
    g1, g2, var = names
    fig, ax = plt.subplots(figsize=(7, 3.6))
    ax.boxplot([x1, x2], patch_artist=True,
               boxprops=dict(facecolor="#dce7fb"), medianprops=dict(color=RED, lw=2))
    ax.set_xticks([1, 2], [f"{g1}\n(n={len(x1)})", f"{g2}\n(n={len(x2)})"])
    ax.set_ylabel(var)
    ax.set_title(f"{var}: gruplara göre karşılaştırma")
    fig.tight_layout()
    return fig


def prop_two(p, names):
    g1, g2, ev = names
    fig, ax = plt.subplots(figsize=(6, 3.4))
    ax.bar([g1, g2], p, color=[BLUE, GREY])
    for i, val in enumerate(p):
        ax.text(i, val, f"%{100*val:.1f}", ha="center", va="bottom")
    ax.set_ylabel("Oran")
    ax.set_title(f"'{ev}' oranı")
    ax.set_ylim(0, max(p) * 1.25 + 0.01)
    fig.tight_layout()
    return fig


def assumption_plot(plot_data):
    kind, a, b = plot_data
    if kind == "hist":
        return hist_box(a, b)
    if kind == "bar":
        return cat_bar(a, b)
    if kind == "box2":
        return box_two(a[0], a[1], b)
    return prop_two(a, b)


def distribution_plot(res, alpha=0.05):
    """
    Teorik dağılım (t veya standart normal) üzerinde:
      - kırmızı alan: α düzeyindeki ret bölgesi
      - mavi taralı alan: p-değerine karşılık gelen alan
      - dikey çizgi: hesaplanan test istatistiği
    """
    dist, tail, df, stat = res["dist"], res["tail"], res.get("df"), res["stat"]
    pdf = (lambda v: sps.t.pdf(v, df)) if dist == "t" else sps.norm.pdf
    crit = sc.critical_values(alpha, dist, tail, df)
    sym = "t" if dist == "t" else "z"

    lim = max(4.5, min(abs(stat) * 1.15, 12))
    xs = np.linspace(-lim, lim, 2000)
    fig, ax = plt.subplots(figsize=(11, 4.2))
    ax.plot(xs, pdf(xs), color=DARK, lw=2,
            label=f"{'t dağılımı (sd = %.1f)' % df if dist == 't' else 'Standart normal dağılım (z)'}")

    # ret bölgeleri
    if tail in ("two", "less"):
        m = xs <= crit[0]
        ax.fill_between(xs[m], pdf(xs[m]), color=RED, alpha=0.35, label=f"Ret bölgesi (α = {alpha})")
    if tail in ("two", "greater"):
        c = crit[-1]
        m = xs >= c
        ax.fill_between(xs[m], pdf(xs[m]), color=RED, alpha=0.35,
                        label=None if tail == "two" else f"Ret bölgesi (α = {alpha})")
    for c in crit:
        ax.axvline(c, color=RED, ls="--", lw=1.2)
        ax.text(c, pdf(0) * 1.06, f"{c:.3f}", color=RED, ha="center", fontsize=8,
                bbox=dict(facecolor="white", edgecolor="none", pad=1))

    # p-değeri alanı
    s = max(min(stat, lim), -lim)
    if tail == "greater":
        m = xs >= s
    elif tail == "less":
        m = xs <= s
    else:
        m = np.abs(xs) >= abs(s)
    ax.fill_between(xs, 0, pdf(xs), where=m, facecolor="none", edgecolor=BLUE, hatch="///",
                    lw=0, label=f"p-değeri alanı (p = {sc.fmt_p(res['p'])})")

    # test istatistiği
    if abs(stat) <= lim:
        ax.axvline(stat, color=BLUE, lw=2.5, label=f"Hesaplanan {sym} = {stat:.4f}")
    else:
        edge = lim if stat > 0 else -lim
        ax.annotate(f"{sym} = {stat:.2f} →" if stat > 0 else f"← {sym} = {stat:.2f}",
                    xy=(edge, pdf(0) * 0.25), ha="right" if stat > 0 else "left",
                    color=BLUE, fontsize=10, fontweight="bold")
        ax.plot([], [], color=BLUE, lw=2.5, label=f"Hesaplanan {sym} = {stat:.4f} (eksen dışında)")

    ax.set_ylim(0, pdf(0) * 1.15)
    ax.set_xlabel(sym)
    ax.set_ylabel("Olasılık yoğunluğu")
    ax.set_title(f"{res['test']} – {sc.TAIL_TR[tail]}")
    ax.legend(fontsize=8, loc="upper left", bbox_to_anchor=(1.01, 1), borderaxespad=0)
    fig.tight_layout()
    return fig
