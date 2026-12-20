"""
hypotheses.py
-------------
Projedeki 5 araştırma sorusu, hipotezler, varsayım kontrolleri,
hazır kütüphanelerle doğrulama ve yorum metinleri.

Varsayılan parametreler DEFAULTS sözlüğündedir; arayüzden değiştirilebilir.
"""

import math

import numpy as np
from scipy import stats as sps
from statsmodels.stats.proportion import proportions_ztest

import stats_core as sc
from data_prep import VARIABLES

DEFAULTS = {
    "t1": {"var": "co2", "mu0": 250.0, "tail": "two"},
    "z1": {"col": "transmission_group", "value": "Manuel", "p0": 0.06, "tail": "less"},
    "t2": {"var": "co2", "group_col": "class_group", "g1": "SUV", "g2": "Binek otomobil",
           "tail": "greater", "var_mode": "auto"},
    "tp": {"x": "city", "y": "highway", "d0": 2.5, "tail": "greater"},
    "z2": {"col": "fuel_type", "value": "Z", "group_col": "class_group",
           "g1": "Binek otomobil", "g2": "SUV", "tail": "two"},
}

TEST_NAMES = {
    "t1": "1) Tek örneklem ortalama t-testi",
    "z1": "2) Tek örneklem oran z-testi",
    "t2": "3) Bağımsız iki örneklem t-testi",
    "tp": "4) Bağımlı (eşleştirilmiş) t-testi",
    "z2": "5) İki örneklem oran z-testi",
}

STAT_LIB_ALT = {"two": "two-sided", "greater": "greater", "less": "less"}
SM_ALT = {"two": "two-sided", "greater": "larger", "less": "smaller"}


def label(col):
    return VARIABLES.get(col, (col, ""))[0]


def lower_first(s):
    """'Şehir içi tüketim' -> 'şehir içi tüketim', 'CO2 emisyonu' aynen kalır."""
    if len(s) > 1 and s[1].isupper():
        return s
    return s[:1].lower() + s[1:]


def _event_label(col, value):
    if col == "fuel_type":
        from data_prep import FUEL_NAMES
        return f"yakıt tipi = {FUEL_NAMES.get(value, value)} ({value})"
    return f"{lower_first(label(col))} = {value}"


def _cmp_word(tail):
    return {"two": "farklı mı", "greater": "büyük mü", "less": "küçük mü"}[tail]


# ---------------------------------------------------------------------------
# Aykırı değer kontrolü ve duyarlılık analizi
# ---------------------------------------------------------------------------
# DÜZELTME (PROJE_ANALIZI.md, Kritik Madde 2 / Yönerge Bölüm 12, Madde 3):
# Yönerge, normallik varsayımı değerlendirilirken örneklem büyüklüğü, çarpıklık
# ve MLT'nin yanında AYKIRI DEĞERLERİN de dikkate alınmasını istiyor. Önceki
# sürümde varsayımlar bölümünde aykırı değerlerden hiç söz edilmiyordu.
# Bu fonksiyon t1, t2 ve tp testlerinin varsayım listesine "Aykırı değerler"
# maddesini ekler. Yaptıkları:
#   1) sc.outliers_iqr() ile (kendi yazdığımız IQR yöntemi: Q1 − 1.5·IQR ve
#      Q3 + 1.5·IQR sınırları) her gruptaki aykırı değerleri ve oranlarını bulur,
#   2) sc.mean() ile ortalamanın aykırı değerler varken ve yokken aldığı değeri
#      karşılaştırır (ortalama aykırı değerlerden ne kadar etkileniyor?),
#   3) DUYARLILIK ANALİZİ: aynı testi aykırı değerler çıkarılmış veriyle yeniden
#      çalıştırır ve α = 0,01 / 0,05 / 0,10 kararlarının değişip değişmediğine bakar.
#      Böylece "aykırı değerler test sonucunu etkiliyor mu?" sorusu sayısal
#      olarak yanıtlanır.
# Aykırı değerler veriden SİLİNMEZ; çünkü bunlar veri hatası değil, gerçek
# (ör. V8/V12 motorlu) araç konfigürasyonlarıdır. Ana analiz tüm veriyle yapılır,
# temizlenmiş veriyle yapılan test yalnızca karşılaştırma amaçlıdır.
def _outlier_check(groups, names, rerun, res):
    """
    groups : numpy dizilerinden oluşan liste (t1/tp için 1, t2 için 2 grup)
    names  : her grubun rapordaki adı ("" ise ad yazılmaz)
    rerun  : maskeler listesini alıp testi aykırı değerler hariç yeniden
             çalıştıran fonksiyon (lambda); sonuç sözlüğü döndürür
    res    : tüm veriyle elde edilen asıl test sonucu
    Dönüş  : ("Aykırı değerler", açıklama metni) – assumptions listesine eklenir
    """
    parts, masks, total = [], [], 0
    for arr, nm in zip(groups, names):
        # IQR sınırları ve aykırı değer listesi stats_core'daki elle yazılmış fonksiyondan gelir
        o = sc.outliers_iqr(arr)
        lo, hi = o["alt_sinir"], o["ust_sinir"]
        k = len(o["aykiri_degerler"])
        total += k
        # numpy mantıksal maske: sınırlar İÇİNDE kalan (aykırı olmayan) gözlemler True
        m = (arr >= lo) & (arr <= hi)
        masks.append(m)
        pre = f"{nm}: " if nm else ""
        txt = f"{pre}IQR yöntemiyle [{lo:.2f}, {hi:.2f}] aralığı dışında {k} aykırı değer (%{100 * k / len(arr):.1f})"
        if k:
            # Ortalamanın aykırı değerlerle / aykırı değerler olmadan karşılaştırılması
            txt += f", ortalama bunlarla {sc.mean(arr):.3f}, bunlar olmadan {sc.mean(arr[m]):.3f}"
        parts.append(txt)
    text = "; ".join(parts) + ". "

    if total == 0:
        return ("Aykırı değerler", text + "Uç gözlem bulunmadığından test sonucunu bozacak bir etki yoktur.")

    # Duyarlılık analizi: test aykırı değerler hariç tutularak yeniden hesaplanır
    r2 = rerun(masks)
    # Her α düzeyi için ret kararını sözlüğe çevir: {0.01: True/False, ...}
    dec = lambda r: {row["α"]: row["reject"] for row in r["alpha_table"]}
    d_all, d_clean = dec(res), dec(r2)
    changed = [a for a in sc.ALPHAS if d_all[a] != d_clean[a]]
    big = min(len(g) for g in groups) >= 30  # MLT için örneklem(ler) yeterince büyük mü?

    text += (f"Duyarlılık analizi: aykırı değerler çıkarılarak test tekrarlandığında test istatistiği "
             f"{res['stat']:.4f} → {r2['stat']:.4f}, p-değeri {sc.fmt_p(res['p'])} → {sc.fmt_p(r2['p'])} olmaktadır. ")
    if not changed:
        text += ("Üç anlamlılık düzeyinde de (0,01 / 0,05 / 0,10) karar DEĞİŞMEMEKTEDİR; sonuç aykırı değerlere "
                 "karşı dayanıklıdır. "
                 + ("Örneklem büyük olduğundan (n ≥ 30) MLT gereği örneklem ortalamasının dağılımı aykırı "
                    "değerlere rağmen yaklaşık normaldir. " if big else "")
                 + "Aykırı değerler veri hatası değil gerçek araç konfigürasyonları olduğundan veriden çıkarılmamıştır.")
    else:
        text += (f"α = {', '.join(str(a) for a in changed)} düzeyinde karar DEĞİŞMEKTEDİR; sonuç aykırı değerlere "
                 "duyarlıdır ve bu düzeydeki karar dikkatle yorumlanmalıdır. Aykırı değerler gerçek gözlemler "
                 "olduğundan ana analizde tutulmuştur.")
    return ("Aykırı değerler", text)


# ---------------------------------------------------------------------------
# Kütüphane ile doğrulama
# ---------------------------------------------------------------------------
def _verify(kind, data, cfg, res):
    alt = STAT_LIB_ALT[cfg["tail"]]
    if kind == "t1":
        r = sps.ttest_1samp(data["x"], cfg["mu0"], alternative=alt)
        lib = ("scipy.stats.ttest_1samp", r.statistic, r.pvalue)
    elif kind == "z1":
        z, p = proportions_ztest(data["count"], data["n"], value=cfg["p0"],
                                 alternative=SM_ALT[cfg["tail"]], prop_var=cfg["p0"])
        lib = ("statsmodels proportions_ztest (prop_var=p₀)", z, p)
    elif kind == "t2":
        r = sps.ttest_ind(data["x1"], data["x2"], equal_var=res["equal_var"], alternative=alt)
        lib = (f"scipy.stats.ttest_ind (equal_var={res['equal_var']})", r.statistic, r.pvalue)
    elif kind == "tp":
        # H0: μd = d0  ⇔  ttest_rel(x, y + d0)
        r = sps.ttest_rel(data["x"], data["y"] + cfg["d0"], alternative=alt)
        lib = ("scipy.stats.ttest_rel (x, y + d₀)", r.statistic, r.pvalue)
    else:
        z, p = proportions_ztest([data["c1"], data["c2"]], [data["n1"], data["n2"]],
                                 alternative=SM_ALT[cfg["tail"]])
        lib = ("statsmodels proportions_ztest (havuzlanmış)", z, p)
    name, stat, p = lib
    return {
        "Yöntem": ["Elle kodlanan formül", name],
        "Test istatistiği": [res["stat"], float(stat)],
        "p-değeri": [res["p"], float(p)],
        "fark_stat": abs(res["stat"] - float(stat)),
        "fark_p": abs(res["p"] - float(p)),
    }


# ---------------------------------------------------------------------------
# Testleri çalıştır
# ---------------------------------------------------------------------------
def run(kind, df, cfg=None):
    cfg = {**DEFAULTS[kind], **(cfg or {})}
    tail = cfg["tail"]
    sign = sc.H1_SIGN[tail]
    out = {"kind": kind, "cfg": cfg, "assumptions": [], "plot_data": None}

    if kind == "t1":
        x = df[cfg["var"]].dropna().astype(float).values
        res = sc.one_sample_t(x, cfg["mu0"], tail)
        v = label(cfg["var"])
        out["question"] = (f"Kanada'da 2026 model araçların ortalama {lower_first(v)} "
                           f"{cfg['mu0']:g} değerinden {_cmp_word(tail)}?")
        out["h0"] = f"H₀: μ = {cfg['mu0']:g}"
        out["h1"] = f"H₁: μ {sign} {cfg['mu0']:g}"
        out["why"] = ("Tek bir nicel değişkenin ortalaması bilinen/iddia edilen bir değerle "
                      "karşılaştırılıyor ve ana kütle varyansı bilinmiyor → tek örneklem t-testi.")
        sk = sc.skewness(x)
        out["assumptions"] = [
            ("Rastgele/bağımsız gözlemler", "Her satır farklı bir araç modelidir (tek model yılı, tekrarlar atıldı)."),
            ("Normallik", f"n = {len(x)} ≥ 30; çarpıklık = {sk:.3f} ({sc.skew_comment(sk)}). "
                          "Merkezi Limit Teoremi gereği örneklem ortalamasının dağılımı yaklaşık normaldir."),
            ("Ölçek", "Değişken oransal ölçekte nicel bir değişkendir."),
            # DÜZELTME (Kritik Madde 2): Normallik değerlendirmesine aykırı değer analizi eklendi.
            # lambda, maskelenmiş (aykırı değerleri çıkarılmış) x ile aynı tek örneklem t-testini
            # (sc.one_sample_t) aynı μ₀ ve yönle yeniden çalıştırır.
            _outlier_check([x], [""], lambda ms: sc.one_sample_t(x[ms[0]], cfg["mu0"], tail), res),
        ]
        out["plot_data"] = ("hist", x, v)
        data = {"x": x}
        effect = f"x̄ = {res['details']['x̄']:.2f}, μ₀ = {cfg['mu0']:g}"

    elif kind == "z1":
        s = df[cfg["col"]].astype(str)
        n = int(s.notna().sum())
        count = int((s == str(cfg["value"])).sum())
        res = sc.one_prop_z(count, n, cfg["p0"], tail)
        ev = _event_label(cfg["col"], cfg["value"])
        out["question"] = f"Araçlar arasında '{ev}' olanların oranı {cfg['p0']:g} değerinden {_cmp_word(tail)}?"
        out["h0"] = f"H₀: p = {cfg['p0']:g}"
        out["h1"] = f"H₁: p {sign} {cfg['p0']:g}"
        out["why"] = ("İkili (var/yok) bir özelliğin örneklem oranı tek bir varsayımsal oranla "
                      "karşılaştırılıyor → tek örneklem oran z-testi (normal yaklaşım).")
        ok = n * cfg["p0"] >= 10 and n * (1 - cfg["p0"]) >= 10
        out["assumptions"] = [
            ("Bağımsız gözlemler", "Her araç modeli bir kez sayılır."),
            ("Normal yaklaşım koşulu", f"n·p₀ = {n*cfg['p0']:.1f}, n·(1−p₀) = {n*(1-cfg['p0']):.1f} "
                                       + ("→ ikisi de ≥ 10, koşul sağlanıyor." if ok else "→ koşul SAĞLANMIYOR, sonuç dikkatle yorumlanmalı.")),
        ]
        out["plot_data"] = ("bar", s.value_counts(), label(cfg["col"]))
        data = {"count": count, "n": n}
        effect = f"p̂ = {res['details']['p̂']:.4f}, p₀ = {cfg['p0']:g}"

    elif kind == "t2":
        g = df[cfg["group_col"]].astype(str)
        x1 = df.loc[g == cfg["g1"], cfg["var"]].dropna().astype(float).values
        x2 = df.loc[g == cfg["g2"], cfg["var"]].dropna().astype(float).values
        f = sc.f_test_variances(x1, x2)
        if cfg["var_mode"] == "pooled":
            eq = True
        elif cfg["var_mode"] == "welch":
            eq = False
        else:
            eq = f["p"] >= 0.05
        res = sc.two_sample_t(x1, x2, tail, equal_var=eq)
        v = lower_first(label(cfg["var"]))
        out["question"] = (f"{cfg['g1']} ve {cfg['g2']} gruplarının ortalama {v} değerleri "
                           + {"two": "birbirinden farklı mı?", "greater": f"arasında {cfg['g1']} daha mı yüksek?",
                              "less": f"arasında {cfg['g1']} daha mı düşük?"}[tail])
        out["h0"] = f"H₀: μ₁ = μ₂   (1 = {cfg['g1']}, 2 = {cfg['g2']})"
        out["h1"] = f"H₁: μ₁ {sign} μ₂"
        out["why"] = ("Birbirinden bağımsız iki grubun (farklı araçlar) nicel bir değişkendeki "
                      "ortalamaları karşılaştırılıyor → bağımsız iki örneklem t-testi.")
        sk1, sk2 = sc.skewness(x1), sc.skewness(x2)
        out["assumptions"] = [
            ("Bağımsız gruplar", "Bir araç yalnızca bir gruptadır; gruplar birbirinden bağımsızdır."),
            ("Normallik", f"n₁ = {len(x1)}, n₂ = {len(x2)}; çarpıklıklar {sk1:.2f} / {sk2:.2f}. "
                          + ("İki grup da ≥ 30 olduğundan MLT uygulanabilir." if min(len(x1), len(x2)) >= 30
                             else "Gruplardan biri 30'dan küçük; normallik histogramdan kontrol edilmeli.")),
            ("Varyans eşitliği (F testi)", f"F = {f['F']:.3f} (sd {f['df1']}, {f['df2']}), p = {f['p']:.4g} → "
                                           + ("varyanslar eşit kabul edilebilir → havuzlanmış t-testi."
                                              if f["p"] >= 0.05 else "varyanslar eşit değil → Welch t-testi.")
                                           + ("" if cfg["var_mode"] == "auto" else
                                              f" (Kullanıcı seçimi: {'havuzlanmış' if eq else 'Welch'})")),
            # DÜZELTME (Kritik Madde 2): Aykırı değerler HER GRUP İÇİN AYRI ayrı (kendi Q1/Q3
            # sınırlarıyla) bulunur. lambda, iki grubu da aykırı değerlerden arındırıp bağımsız
            # iki örneklem t-testini (sc.two_sample_t) aynı varyans seçimiyle (eq) yeniden çalıştırır.
            _outlier_check([x1, x2], [cfg["g1"], cfg["g2"]],
                           lambda ms: sc.two_sample_t(x1[ms[0]], x2[ms[1]], tail, equal_var=eq), res),
        ]
        out["plot_data"] = ("box2", (x1, x2), (cfg["g1"], cfg["g2"], label(cfg["var"])))
        data = {"x1": x1, "x2": x2}
        out["f_test"] = f
        effect = f"x̄₁ = {res['details']['x̄₁']:.2f}, x̄₂ = {res['details']['x̄₂']:.2f}"

    elif kind == "tp":
        sub = df[[cfg["x"], cfg["y"]]].dropna().astype(float)
        x, y = sub[cfg["x"]].values, sub[cfg["y"]].values
        res = sc.paired_t(x, y, cfg["d0"], tail)
        lx, ly = label(cfg["x"]), label(cfg["y"])
        out["question"] = (f"Aynı araçlarda {lower_first(lx)} ile {lower_first(ly)} arasındaki ortalama fark "
                           f"(d = x − y) {cfg['d0']:g} değerinden {_cmp_word(tail)}?")
        out["h0"] = f"H₀: μ_d = {cfg['d0']:g}"
        out["h1"] = f"H₁: μ_d {sign} {cfg['d0']:g}"
        out["why"] = ("İki ölçüm aynı araç üzerinde ve aynı birimle yapılmıştır (eşleştirilmiş veri) → "
                      "farklar üzerinden bağımlı iki örneklem t-testi.")
        d = np.array(res["differences"])
        sk = sc.skewness(d)
        out["assumptions"] = [
            ("Eşleştirilmiş gözlemler", "Her araç için iki ölçüm vardır; çiftler birbirinden bağımsızdır."),
            ("Farkların normalliği", f"n = {len(d)}; farkların çarpıklığı = {sk:.3f} ({sc.skew_comment(sk)}). "
                                     "n ≥ 30 olduğundan MLT gereği d̄ yaklaşık normal dağılır."),
            # DÜZELTME (Kritik Madde 2): Eşleştirilmiş testte normallik varsayımı FARKLAR (dᵢ)
            # üzerinedir; bu yüzden aykırı değerler d dizisinde aranır (bu veri setinde 26 adet).
            # d, x ve y ile aynı sırada olduğundan aynı maske x ve y'ye uygulanarak çiftler
            # bozulmadan sc.paired_t yeniden çalıştırılır.
            _outlier_check([d], [""], lambda ms: sc.paired_t(x[ms[0]], y[ms[0]], cfg["d0"], tail), res),
        ]
        out["plot_data"] = ("hist", d, f"Fark: {lx} − {ly}")
        data = {"x": x, "y": y}
        effect = f"d̄ = {res['details']['d̄']:.3f}, d₀ = {cfg['d0']:g}"

    else:  # z2
        g = df[cfg["group_col"]].astype(str)
        s = df[cfg["col"]].astype(str)
        m1, m2 = g == cfg["g1"], g == cfg["g2"]
        n1, n2 = int(m1.sum()), int(m2.sum())
        c1 = int((s[m1] == str(cfg["value"])).sum())
        c2 = int((s[m2] == str(cfg["value"])).sum())
        res = sc.two_prop_z(c1, n1, c2, n2, tail)
        ev = _event_label(cfg["col"], cfg["value"])
        out["question"] = (f"'{ev}' olan araçların oranı {cfg['g1']} ile {cfg['g2']} grupları arasında "
                           + {"two": "farklı mı?", "greater": f"{cfg['g1']} grubunda daha mı yüksek?",
                              "less": f"{cfg['g1']} grubunda daha mı düşük?"}[tail])
        out["h0"] = f"H₀: p₁ = p₂   (1 = {cfg['g1']}, 2 = {cfg['g2']})"
        out["h1"] = f"H₁: p₁ {sign} p₂"
        out["why"] = ("İki bağımsız grupta ikili bir özelliğin oranları karşılaştırılıyor → "
                      "iki örneklem oran z-testi (havuzlanmış oran).")
        pp = res["details"]["p̂ (havuzlanmış)"]
        cond = [n1 * pp, n1 * (1 - pp), n2 * pp, n2 * (1 - pp)]
        ok = min(cond) >= 5
        out["assumptions"] = [
            ("Bağımsız gruplar", "Bir araç yalnızca bir gruptadır."),
            ("Normal yaklaşım koşulu", "n₁p̂, n₁(1−p̂), n₂p̂, n₂(1−p̂) = "
                                       + ", ".join(f"{c:.1f}" for c in cond)
                                       + (" → hepsi ≥ 5, koşul sağlanıyor." if ok else " → koşul SAĞLANMIYOR.")),
        ]
        out["plot_data"] = ("prop2", (c1 / n1, c2 / n2), (cfg["g1"], cfg["g2"], ev))
        data = {"c1": c1, "n1": n1, "c2": c2, "n2": n2}
        effect = f"p̂₁ = {c1/n1:.4f}, p̂₂ = {c2/n2:.4f}"

    out["res"] = res
    out["tail_text"] = sc.TAIL_TR[tail]
    out["verify"] = _verify(kind, data, cfg, res)
    out["interpretation"] = interpret(out, effect)
    return out


def interpret(out, effect):
    res = out["res"]
    rej = {row["α"]: row["reject"] for row in res["alpha_table"]}
    p = res["p"]
    lines = [f"Örneklemde {effect}; test istatistiği {res['stat']:.4f}, p-değeri {sc.fmt_p(p)}."]
    if all(rej.values()):
        lines.append("H₀ üç anlamlılık düzeyinde de (0,01 / 0,05 / 0,10) reddedilmektedir. "
                     "Kanıt çok güçlüdür; karar α seçiminden etkilenmez.")
    elif not any(rej.values()):
        lines.append("H₀ üç anlamlılık düzeyinde de reddedilememektedir. "
                     "Verideki fark, rastlantısal örneklem değişkenliğiyle açıklanabilir düzeydedir.")
    else:
        reds = [str(a) for a, r in rej.items() if r]
        keeps = [str(a) for a, r in rej.items() if not r]
        lines.append(f"Karar α'ya bağlıdır: α = {', '.join(reds)} düzeyinde H₀ reddedilirken "
                     f"α = {', '.join(keeps)} düzeyinde reddedilemez. α küçüldükçe ret bölgesi daralır, "
                     "yani H₀'ı reddetmek için daha güçlü kanıt gerekir (I. tip hata olasılığı azalır, "
                     "II. tip hata olasılığı artar).")
    q = out["question"]
    if rej[0.05]:
        lines.append(f"Sonuç (α = 0,05): '{q}' sorusuna verinin yanıtı EVET yönündedir; "
                     f"{out['h1']} hipotezini destekleyen istatistiksel olarak anlamlı kanıt vardır.")
    else:
        lines.append(f"Sonuç (α = 0,05): '{q}' sorusu için istatistiksel olarak anlamlı kanıt bulunamamıştır; "
                     f"{out['h0']} reddedilemez (bu, H₀'ın doğru olduğu anlamına gelmez).")
    if abs(res["stat"]) > 8:
        lines.append("Not: Test istatistiği çok büyük olduğundan p-değeri pratikte sıfırdır. Örneklem "
                     "büyüklüğü arttıkça küçük farklar da anlamlı çıkar; pratik önem ayrıca değerlendirilmelidir.")
    return lines


def run_all(df, cfgs=None):
    cfgs = cfgs or {}
    return {k: run(k, df, cfgs.get(k)) for k in DEFAULTS}
