"""
stats_core.py
-------------
Ders kapsamında öğrenilen formüllerin ELLE kodlandığı modül.

- Betimsel istatistikler (ortalama, medyan, varyans, std, çeyrekler, IQR,
  kovaryans, aykırı değerler, çarpıklık) hazır fonksiyon kullanılmadan hesaplanır.
- 5 hipotez testinin test istatistikleri formüllerle hesaplanır.
- scipy.stats yalnızca teorik dağılımların CDF / PPF (tablo) değerleri için
  kullanılır; yani istatistik tablosuna bakmanın yerini tutar.
"""

import math
from scipy import stats as _dist  # sadece t / z / F tablo değerleri için

ALPHAS = (0.01, 0.05, 0.10)

TAIL_TR = {
    "two": "Çift yönlü",
    "greater": "Tek yönlü (sağ kuyruk)",
    "less": "Tek yönlü (sol kuyruk)",
}
H1_SIGN = {"two": "≠", "greater": ">", "less": "<"}


# ---------------------------------------------------------------------------
# 1) BETİMSEL İSTATİSTİKLER (elle)
# ---------------------------------------------------------------------------
def _clean(values):
    out = []
    for v in values:
        try:
            f = float(v)
        except (TypeError, ValueError):
            continue
        if not math.isnan(f):
            out.append(f)
    return out


def mean(x):
    x = _clean(x)
    return sum(x) / len(x)


def variance(x, sample=True):
    """Örneklem varyansı: s² = Σ(xi - x̄)² / (n - 1)"""
    x = _clean(x)
    n = len(x)
    m = sum(x) / n
    ss = sum((xi - m) ** 2 for xi in x)
    return ss / (n - 1) if sample else ss / n


def std(x, sample=True):
    return math.sqrt(variance(x, sample))


def quantile(x, p):
    """
    Doğrusal interpolasyonlu çeyreklik (numpy/pandas varsayılanı ile aynı yöntem):
    sıralı veride konum h = (n - 1)·p, Q = x[⌊h⌋] + (h - ⌊h⌋)·(x[⌊h⌋+1] - x[⌊h⌋])
    """
    s = sorted(_clean(x))
    n = len(s)
    h = (n - 1) * p
    lo = math.floor(h)
    hi = min(lo + 1, n - 1)
    return s[lo] + (h - lo) * (s[hi] - s[lo])


def median(x):
    return quantile(x, 0.5)


def covariance(x, y):
    """Örneklem kovaryansı: Σ(xi - x̄)(yi - ȳ) / (n - 1) (eksik değerli çiftler atılır)"""
    pairs = []
    for a, b in zip(x, y):
        try:
            fa, fb = float(a), float(b)
        except (TypeError, ValueError):
            continue
        if not (math.isnan(fa) or math.isnan(fb)):
            pairs.append((fa, fb))
    n = len(pairs)
    mx = sum(a for a, _ in pairs) / n
    my = sum(b for _, b in pairs) / n
    return sum((a - mx) * (b - my) for a, b in pairs) / (n - 1)


def correlation(x, y):
    return covariance(x, y) / (std(x) * std(y))


def skewness(x):
    """Düzeltilmiş örneklem çarpıklığı (Fisher-Pearson, pandas .skew() ile aynı)"""
    x = _clean(x)
    n = len(x)
    # DÜZELTME (PROJE_ANALIZI.md, Arayüz Madde 1 – Durum B): n ≤ 2 iken düzeltme çarpanındaki
    # (n − 2) paydası sıfır olur. Bir grubun tüm değerleri aynıysa (ör. 16 dizel aracın hepsinin
    # motor hacmi 3.0 L) m2 = 0 olur ve m3 / m2^1.5 = 0 / 0 sıfıra bölme hatası verirdi.
    # Bu durumlarda dağılımda yayılım olmadığından çarpıklık tanımsızdır; pandas'ın da yaptığı
    # gibi hata vermek yerine 0.0 (asimetri yok) döndürülür.
    if n <= 2:
        return 0.0
    m = sum(x) / n
    m2 = sum((xi - m) ** 2 for xi in x) / n
    if m2 == 0:
        return 0.0
    m3 = sum((xi - m) ** 3 for xi in x) / n
    g1 = m3 / (m2 ** 1.5)
    return math.sqrt(n * (n - 1)) / (n - 2) * g1


def outliers_iqr(x, k=1.5):
    """IQR yöntemi: Q1 - 1.5·IQR altı veya Q3 + 1.5·IQR üstü değerler aykırıdır."""
    q1, q3 = quantile(x, 0.25), quantile(x, 0.75)
    iqr = q3 - q1
    lo, hi = q1 - k * iqr, q3 + k * iqr
    vals = [v for v in _clean(x) if v < lo or v > hi]
    return {"alt_sinir": lo, "ust_sinir": hi, "aykiri_degerler": vals}


def describe(x):
    x = _clean(x)
    q1, q2, q3 = quantile(x, 0.25), quantile(x, 0.5), quantile(x, 0.75)
    o = outliers_iqr(x)
    return {
        "n": len(x),
        "Ortalama": mean(x),
        "Medyan": q2,
        "Varyans": variance(x),
        "Std. sapma": std(x),
        "Minimum": min(x),
        "Maksimum": max(x),
        "Q1": q1,
        "Q2": q2,
        "Q3": q3,
        "IQR": q3 - q1,
        "Alt sınır (Q1-1.5·IQR)": o["alt_sinir"],
        "Üst sınır (Q3+1.5·IQR)": o["ust_sinir"],
        "Aykırı değer sayısı": len(o["aykiri_degerler"]),
        "Çarpıklık": skewness(x),
    }


def skew_comment(sk):
    if abs(sk) < 0.5:
        return "yaklaşık simetrik"
    if sk > 0:
        return "sağa çarpık (pozitif çarpık)" if sk < 1 else "belirgin şekilde sağa çarpık"
    return "sola çarpık (negatif çarpık)" if sk > -1 else "belirgin şekilde sola çarpık"


# ---------------------------------------------------------------------------
# 2) KRİTİK DEĞER / p-DEĞERİ YARDIMCILARI
# ---------------------------------------------------------------------------
def _cdf(dist, v, df):
    return _dist.t.cdf(v, df) if dist == "t" else _dist.norm.cdf(v)


def _ppf(dist, q, df):
    return _dist.t.ppf(q, df) if dist == "t" else _dist.norm.ppf(q)


def fmt_p(p):
    """Çok küçük p-değerlerini okunur yazar (kayan nokta sınırı ~1e-16)."""
    return "< 1e-16" if p < 1e-16 else f"{p:.4g}"


def p_value(stat, dist, tail, df=None):
    if tail == "two":
        return 2 * (1 - _cdf(dist, abs(stat), df))
    if tail == "greater":
        return 1 - _cdf(dist, stat, df)
    return _cdf(dist, stat, df)


def critical_values(alpha, dist, tail, df=None):
    """Ret bölgesinin sınır(lar)ı."""
    if tail == "two":
        c = _ppf(dist, 1 - alpha / 2, df)
        return (-c, c)
    if tail == "greater":
        return (_ppf(dist, 1 - alpha, df),)
    return (_ppf(dist, alpha, df),)


def rejection_text(crit, tail, sym):
    if tail == "two":
        return f"{sym} < {crit[0]:.4f}  veya  {sym} > {crit[1]:.4f}"
    if tail == "greater":
        return f"{sym} > {crit[0]:.4f}"
    return f"{sym} < {crit[0]:.4f}"


def in_rejection(stat, crit, tail):
    if tail == "two":
        return stat < crit[0] or stat > crit[1]
    if tail == "greater":
        return stat > crit[0]
    return stat < crit[0]


def _finish(res):
    """Her α için kritik değer ve p-değeri yöntemiyle kararları ekler."""
    dist, tail, df, stat = res["dist"], res["tail"], res.get("df"), res["stat"]
    sym = "t" if dist == "t" else "z"
    res["p"] = p_value(stat, dist, tail, df)
    res["alpha_table"] = []
    for a in ALPHAS:
        crit = critical_values(a, dist, tail, df)
        rej_crit = in_rejection(stat, crit, tail)
        rej_p = res["p"] < a
        res["alpha_table"].append({
            "α": a,
            "Kritik değer(ler)": ", ".join(f"{c:.4f}" for c in crit),
            "Ret bölgesi": rejection_text(crit, tail, sym),
            "Kritik değer kararı": "H₀ reddedilir" if rej_crit else "H₀ reddedilemez",
            "p-değeri kararı": f"p={fmt_p(res['p'])} {'<' if rej_p else '≥'} {a} → "
                               + ("H₀ reddedilir" if rej_p else "H₀ reddedilemez"),
            "reject": rej_crit,
        })
    return res


# ---------------------------------------------------------------------------
# 3) HİPOTEZ TESTLERİ (formüllerle)
# ---------------------------------------------------------------------------
def one_sample_t(x, mu0, tail="two"):
    """t = (x̄ - μ0) / (s / √n),  sd = n - 1"""
    x = _clean(x)
    n = len(x)
    xbar, s = mean(x), std(x)
    se = s / math.sqrt(n)
    t = (xbar - mu0) / se
    return _finish({
        "test": "Tek örneklem ortalama t-testi", "dist": "t", "tail": tail,
        "df": n - 1, "stat": t,
        "formula": "t = (x̄ − μ₀) / (s / √n)",
        "details": {"n": n, "x̄": xbar, "s": s, "μ₀": mu0, "SE = s/√n": se, "sd (n−1)": n - 1},
    })


def one_prop_z(successes, n, p0, tail="two"):
    """z = (p̂ - p0) / √(p0(1-p0)/n)   (standart hata H0 altındaki p0 ile)"""
    phat = successes / n
    se = math.sqrt(p0 * (1 - p0) / n)
    z = (phat - p0) / se
    return _finish({
        "test": "Tek örneklem oran z-testi", "dist": "z", "tail": tail, "df": None, "stat": z,
        "formula": "z = (p̂ − p₀) / √(p₀(1−p₀)/n)",
        "details": {"n": n, "x (başarı)": successes, "p̂": phat, "p₀": p0,
                    "SE = √(p₀(1−p₀)/n)": se, "n·p₀": n * p0, "n·(1−p₀)": n * (1 - p0)},
    })


def f_test_variances(x1, x2):
    """Varyans eşitliği için F testi (çift yönlü): F = s1² / s2² (büyük/küçük)"""
    v1, v2 = variance(x1), variance(x2)
    n1, n2 = len(_clean(x1)), len(_clean(x2))
    # DÜZELTME (Arayüz Madde 1 – Durum B): Gruplardan birinin varyansı 0 ise F = v_büyük / 0
    # sıfıra bölme hatası verirdi. Bir grupta hiç yayılım yokken diğerinde varsa varyanslar
    # açıkça eşit değildir: F = ∞ ve p = 0 döndürülür; böylece "auto" modunda Welch t-testi
    # seçilir (Welch, tek grubun varyansı 0 olsa da hesaplanabilir). İki varyans birden 0 ise
    # karşılaştırılacak yayılım yoktur; F = 1 (eşit) kabul edilir, bu durum hypotheses.run()
    # içinde ayrıca "test uygulanamaz" uyarısıyla yakalanır.
    if v1 == 0 and v2 == 0:
        return {"F": 1.0, "df1": n1 - 1, "df2": n2 - 1, "p": 1.0}
    if v1 == 0 or v2 == 0:
        # Pay her zaman varyansı sıfırdan büyük olan grubun serbestlik derecesidir
        d1, d2 = (n1 - 1, n2 - 1) if v2 == 0 else (n2 - 1, n1 - 1)
        return {"F": math.inf, "df1": d1, "df2": d2, "p": 0.0}
    if v1 >= v2:
        F, d1, d2 = v1 / v2, n1 - 1, n2 - 1
    else:
        F, d1, d2 = v2 / v1, n2 - 1, n1 - 1
    p = min(1.0, 2 * (1 - _dist.f.cdf(F, d1, d2)))
    return {"F": F, "df1": d1, "df2": d2, "p": p}


def two_sample_t(x1, x2, tail="two", equal_var=True):
    """
    Havuzlanmış (eşit varyans):  sp² = ((n1-1)s1² + (n2-1)s2²)/(n1+n2-2)
                                 t = (x̄1 - x̄2) / (sp·√(1/n1 + 1/n2)),  sd = n1+n2-2
    Welch (eşit olmayan varyans): t = (x̄1 - x̄2) / √(s1²/n1 + s2²/n2)
                                 sd = Welch–Satterthwaite yaklaşımı
    """
    x1, x2 = _clean(x1), _clean(x2)
    n1, n2 = len(x1), len(x2)
    m1, m2 = mean(x1), mean(x2)
    v1, v2 = variance(x1), variance(x2)
    if equal_var:
        sp2 = ((n1 - 1) * v1 + (n2 - 1) * v2) / (n1 + n2 - 2)
        se = math.sqrt(sp2 * (1 / n1 + 1 / n2))
        df = n1 + n2 - 2
        extra = {"sp² (havuzlanmış varyans)": sp2}
        formula = "t = (x̄₁ − x̄₂) / (sₚ·√(1/n₁ + 1/n₂))"
    else:
        a, b = v1 / n1, v2 / n2
        se = math.sqrt(a + b)
        df = (a + b) ** 2 / (a ** 2 / (n1 - 1) + b ** 2 / (n2 - 1))
        extra = {}
        formula = "t = (x̄₁ − x̄₂) / √(s₁²/n₁ + s₂²/n₂)  (Welch)"
    t = (m1 - m2) / se
    return _finish({
        "test": "Bağımsız iki örneklem ortalama t-testi"
                + (" (havuzlanmış varyans)" if equal_var else " (Welch)"),
        "dist": "t", "tail": tail, "df": df, "stat": t, "formula": formula,
        "equal_var": equal_var,
        "details": {"n₁": n1, "n₂": n2, "x̄₁": m1, "x̄₂": m2, "s₁": math.sqrt(v1),
                    "s₂": math.sqrt(v2), **extra, "SE": se, "sd": df},
    })


def paired_t(x, y, d0=0.0, tail="two"):
    """di = xi - yi;  t = (d̄ - d0) / (sd / √n),  sd = n - 1"""
    pairs = []
    for a, b in zip(x, y):
        try:
            fa, fb = float(a), float(b)
        except (TypeError, ValueError):
            continue
        if not (math.isnan(fa) or math.isnan(fb)):
            pairs.append(fa - fb)
    n = len(pairs)
    dbar, sd = mean(pairs), std(pairs)
    se = sd / math.sqrt(n)
    t = (dbar - d0) / se
    res = _finish({
        "test": "Bağımlı (eşleştirilmiş) iki örneklem t-testi", "dist": "t", "tail": tail,
        "df": n - 1, "stat": t, "formula": "t = (d̄ − d₀) / (s_d / √n),  dᵢ = xᵢ − yᵢ",
        "details": {"n (çift sayısı)": n, "d̄": dbar, "s_d": sd, "d₀": d0,
                    "SE = s_d/√n": se, "sd (n−1)": n - 1},
    })
    res["differences"] = pairs
    return res


def two_prop_z(x1, n1, x2, n2, tail="two"):
    """
    p̂ = (x1 + x2)/(n1 + n2)  (havuzlanmış oran, H0: p1 = p2)
    z = (p̂1 - p̂2) / √(p̂(1-p̂)(1/n1 + 1/n2))
    """
    p1, p2 = x1 / n1, x2 / n2
    pp = (x1 + x2) / (n1 + n2)
    se = math.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2))
    z = (p1 - p2) / se
    return _finish({
        "test": "İki örneklem oran z-testi", "dist": "z", "tail": tail, "df": None, "stat": z,
        "formula": "z = (p̂₁ − p̂₂) / √(p̂(1−p̂)(1/n₁ + 1/n₂))",
        "details": {"n₁": n1, "x₁": x1, "p̂₁": p1, "n₂": n2, "x₂": x2, "p̂₂": p2,
                    "p̂ (havuzlanmış)": pp, "SE": se},
    })
