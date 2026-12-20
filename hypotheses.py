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


# YENİ: H₁ hipotezini sözlü (günlük dille) yazarken kullanılan yüklemler.
# Örn. "ortalama CO2 emisyonu 250 değerinden farklıdır / büyüktür / küçüktür"
REL_WORD = {"two": "farklıdır", "greater": "büyüktür", "less": "küçüktür"}

# YENİ: Test yönünün ne anlama geldiğinin açıklaması (arayüzde ve raporda hipotezlerin altında gösterilir)
TAIL_EXPLAIN = {
    "two": "H₁ '≠' içerdiği için H₀'dan iki yönde de (daha büyük veya daha küçük) sapma kanıt sayılır; "
           "ret bölgesi dağılımın iki ucuna α/2'şer olarak bölünür.",
    "greater": "H₁ '>' içerdiği için yalnızca beklenenden BÜYÜK sonuçlar H₀ aleyhine kanıt sayılır; "
               "ret bölgesinin tamamı (α) dağılımın sağ ucundadır.",
    "less": "H₁ '<' içerdiği için yalnızca beklenenden KÜÇÜK sonuçlar H₀ aleyhine kanıt sayılır; "
            "ret bölgesinin tamamı (α) dağılımın sol ucundadır.",
}


# ---------------------------------------------------------------------------
# Uygulanamayan test durumları
# ---------------------------------------------------------------------------
# DÜZELTME (PROJE_ANALIZI.md, Arayüz Madde 1): Arayüzde seçilebilen 38 parametre
# kombinasyonunda formüllerdeki paydalar sıfır olup "float division by zero" gibi
# ham bir Python hatası ekrana basılıyordu. Bu özel hata sınıfı, testin istatistiksel
# olarak NEDEN uygulanamadığını Türkçe ve anlaşılır biçimde taşır; app.py bunu
# yakalayıp st.warning ile gösterir. ValueError'dan türetildiği için eski
# "except Exception" blokları da onu yakalamaya devam eder.
class TestNotApplicable(ValueError):
    """Seçilen veri/parametrelerle testin matematiksel olarak hesaplanamadığı durum."""


# DÜZELTME (Arayüz Madde 1 – Durum A): İki oran testinde (z2) incelenen kategorik değişken
# ile grup değişkeni AYNI özelliği temsil edebiliyordu (ör. fuel_type oranını fuel_name
# grupları arasında karşılaştırmak: her grupta oran ya %0 ya %100 olur, test anlamsızdır).
# Bu sözlük hangi sütunların birbiriyle örtüştüğünü tanımlar; app.py menüde bu grupları
# gizler, run() ise yine de gelirse TestNotApplicable fırlatır.
OVERLAP = {
    "fuel_type": {"fuel_type", "fuel_name"},
    "fuel_name": {"fuel_type", "fuel_name"},
    "transmission_group": {"transmission_group", "transmission"},
    "class_group": {"class_group", "vehicle_class"},
}


def overlapping(col, group_col):
    """col (oranı incelenen değişken) ile group_col aynı bilgiyi taşıyorsa True."""
    return group_col in OVERLAP.get(col, {col})


# ---------------------------------------------------------------------------
# Sembollerin ve parametrelerin anlamları (açıklayıcı anlatım için)
# ---------------------------------------------------------------------------
# YENİ: Hipotez testi ekranında ve raporda formüldeki her sembolün (n, x̄, s, SE, sd ...)
# NE ANLAMA GELDİĞİ, testin bağlamına göre (hangi değişken, hangi gruplar) yazılır.
# Şablonlardaki {L} değişken etiketi, {G1}/{G2} grup adları, {EV} ilgilenilen kategori,
# {X}/{Y} eşleştirilmiş ölçümlerdir; _symbol_rows() bunları str.format ile doldurur.
SYMBOL_MEANINGS = {
    "n": "Örneklem büyüklüğü – teste giren araç sayısı",
    "x̄": "Örneklem ortalaması – örneklemdeki araçların ortalama {L} değeri",
    "s": "Örneklem standart sapması – {L} değerlerinin ortalama etrafında ne kadar yayıldığı",
    "μ₀": "H₀ altında iddia edilen (karşılaştırma için seçilen) ortalama değer",
    "SE = s/√n": "Standart hata – örneklem ortalamasının örnekten örneğe beklenen oynaklığı",
    "sd (n−1)": "Serbestlik derecesi – kullanılan t dağılımının biçimini belirler",
    "x (başarı)": "İlgilenilen özelliğe ({EV}) sahip araç sayısı",
    "p̂": "Örneklem oranı = x / n (özelliğe sahip araçların payı)",
    "p₀": "H₀ altında iddia edilen oran",
    "SE = √(p₀(1−p₀)/n)": "H₀ doğru olsaydı örneklem oranının standart hatası",
    "n·p₀": "H₀ altında beklenen başarı sayısı (normal yaklaşım için ≥ 10 olmalı)",
    "n·(1−p₀)": "H₀ altında beklenen başarısızlık sayısı (normal yaklaşım için ≥ 10 olmalı)",
    "n₁": "1. grubun ({G1}) araç sayısı",
    "n₂": "2. grubun ({G2}) araç sayısı",
    "x̄₁": "{G1} grubundaki araçların ortalama {L} değeri",
    "x̄₂": "{G2} grubundaki araçların ortalama {L} değeri",
    "s₁": "{G1} grubunun standart sapması",
    "s₂": "{G2} grubunun standart sapması",
    "sp² (havuzlanmış varyans)": "İki grubun ortak varyans tahmini (eşit varyans varsayımında kullanılır)",
    "n (çift sayısı)": "Eşleştirilmiş ölçüm çifti sayısı – her araç bir çifttir",
    "d̄": "Farkların ortalaması – her araç için d = {X} − {Y}",
    "s_d": "Farkların standart sapması",
    "d₀": "H₀ altında iddia edilen ortalama fark",
    "SE = s_d/√n": "Ortalama farkın standart hatası",
    "x₁": "{G1} grubunda '{EV}' olan araç sayısı",
    "x₂": "{G2} grubunda '{EV}' olan araç sayısı",
    "p̂₁": "{G1} grubundaki oran = x₁ / n₁",
    "p̂₂": "{G2} grubundaki oran = x₂ / n₂",
    "p̂ (havuzlanmış)": "H₀ (p₁ = p₂) doğruysa iki grubun ortak oranı = (x₁ + x₂) / (n₁ + n₂)",
}
# Aynı sembolün teste göre farklı anlama geldiği durumlar (SE ve sd hem t2 hem z2'de var)
SYMBOL_OVERRIDES = {
    "t2": {"SE": "İki grup ortalaması arasındaki farkın standart hatası",
           "sd": "Serbestlik derecesi (Welch testinde Welch–Satterthwaite formülüyle, kesirli olabilir)"},
    "z2": {"SE": "İki oran arasındaki farkın standart hatası (havuzlanmış oranla)"},
}
# Hipotezlerdeki ana kütle parametreleri: değerleri BİLİNMEZ, örneklemle hakkında karar verilir
PARAM_MEANINGS = {
    "t1": [("μ", "Ana kütle ortalaması: 2026 model araçların TAMAMININ gerçek ortalama {L} değeri (bilinmiyor)")],
    "z1": [("p", "Ana kütle oranı: tüm 2026 model araçlar içinde '{EV}' olanların gerçek oranı (bilinmiyor)")],
    "t2": [("μ₁", "{G1} grubundaki tüm araçların gerçek ortalama {L} değeri (bilinmiyor)"),
           ("μ₂", "{G2} grubundaki tüm araçların gerçek ortalama {L} değeri (bilinmiyor)")],
    "tp": [("μ_d", "Tüm araçlar için gerçek ortalama fark: {X} − {Y} (bilinmiyor)")],
    "z2": [("p₁", "{G1} grubunda '{EV}' olan araçların gerçek oranı (bilinmiyor)"),
           ("p₂", "{G2} grubunda '{EV}' olan araçların gerçek oranı (bilinmiyor)")],
}


def _symbol_rows(kind, ctx, res):
    """Ana kütle parametreleri + formüldeki büyüklükler için (Sembol, Anlamı, Değer) satırları.
    ctx: şablonları dolduran bağlam sözlüğü (L, G1, G2, EV, X, Y)."""
    rows = [{"Sembol": s, "Anlamı": m.format(**ctx), "Değer": "bilinmiyor (hakkında karar verilecek)"}
            for s, m in PARAM_MEANINGS[kind]]
    over = SYMBOL_OVERRIDES.get(kind, {})
    for key, val in res["details"].items():
        meaning = over.get(key, SYMBOL_MEANINGS.get(key, ""))
        rows.append({"Sembol": key, "Anlamı": meaning.format(**ctx),
                     "Değer": f"{val:.6g}" if isinstance(val, float) else str(val)})
    return rows


def _variable_rows(cols_roles):
    """Testte kullanılan veri seti değişkenleri için (Değişken, Anlamı, Türü, Testteki rolü) satırları.
    Anlam ve tür bilgisi data_prep.DESCRIPTIONS / VARIABLES sözlüklerinden gelir."""
    from data_prep import DESCRIPTIONS
    return [{"Değişken": f"{label(c)} [{c}]", "Anlamı": DESCRIPTIONS.get(c, ""),
             "Türü": VARIABLES.get(c, ("", ""))[1], "Testteki rolü": role}
            for c, role in cols_roles]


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
    # DÜZELTME (Arayüz Madde 1): Aykırı değerler çıkarılınca bir grupta 2'den az gözlem kalabilir
    # veya kalan değerlerin hepsi aynı olup varyans 0 olabilir (ör. dizel araçların motor hacmi).
    # Bu durumda asıl test sonucunu bozmadan yalnızca duyarlılık analizinin yapılamadığı yazılır.
    try:
        r2 = rerun(masks)
    except (ZeroDivisionError, ValueError):
        return ("Aykırı değerler", text + "Aykırı değerler çıkarıldığında kalan gözlemlerde yayılım kalmadığından "
                                          "(varyans 0 veya gözlem sayısı < 2) duyarlılık analizi yapılamamıştır.")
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
    # Bir grubun varyansı 0 olduğunda (ör. dizel araçların hepsi 3.0 L) scipy "precision loss"
    # RuntimeWarning'i basar; sonuç yine doğrudur, uyarı yalnızca konsolu kirletir. Bu nedenle
    # doğrulama hesabı süresince RuntimeWarning'ler bastırılır.
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return _verify_inner(kind, data, cfg, res)


def _verify_inner(kind, data, cfg, res):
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
        # DÜZELTME (Arayüz Madde 1): s = 0 veya n < 2 ise SE = s/√n = 0 olur ve t hesaplanamaz.
        if len(x) < 2 or sc.variance(x) == 0:
            raise TestNotApplicable(f"'{label(cfg['var'])}' değişkeninde yayılım yok (tüm değerler aynı ya da "
                                    "gözlem sayısı < 2); standart hata 0 olduğundan t-testi uygulanamaz.")
        res = sc.one_sample_t(x, cfg["mu0"], tail)
        v = label(cfg["var"])
        # YENİ (açıklayıcı anlatım): sembol şablonlarını dolduracak bağlam
        ctx = {"L": lower_first(v)}
        out["question"] = (f"Kanada'da 2026 model araçların ortalama {lower_first(v)} "
                           f"{cfg['mu0']:g} değerinden {_cmp_word(tail)}?")
        out["h0"] = f"H₀: μ = {cfg['mu0']:g}"
        out["h1"] = f"H₁: μ {sign} {cfg['mu0']:g}"
        # YENİ: Hipotezlerin günlük dille anlatımı (formüldeki sembolleri bilmeyen okuyucu için)
        out["h0_text"] = f"2026 model araçların ana kütle ortalama {lower_first(v)} {cfg['mu0']:g} değerine eşittir"
        out["h1_text"] = f"2026 model araçların ana kütle ortalama {lower_first(v)} {cfg['mu0']:g} değerinden {REL_WORD[tail]}"
        # YENİ: Testte hangi veri sütununun hangi amaçla kullanıldığı
        out["variables"] = _variable_rows([(cfg["var"], "Ortalaması test edilen nicel değişken")])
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
        # YENİ: Sonucun pratik (sayısal) anlamı – sonuç kutusunda gösterilir
        xbar = res["details"]["x̄"]
        out["effect_text"] = (f"Örneklemdeki {len(x)} aracın ortalama {lower_first(v)} değeri {xbar:.2f}; bu, "
                              f"iddia edilen {cfg['mu0']:g} değerinden {xbar - cfg['mu0']:+.2f} birim farklıdır.")

    elif kind == "z1":
        s = df[cfg["col"]].astype(str)
        n = int(s.notna().sum())
        count = int((s == str(cfg["value"])).sum())
        # DÜZELTME (Arayüz Madde 1): Gözlem yoksa oran (x / n) tanımsızdır.
        if n == 0:
            raise TestNotApplicable("Seçilen değişkende gözlem bulunmadığından oran hesaplanamaz.")
        res = sc.one_prop_z(count, n, cfg["p0"], tail)
        ev = _event_label(cfg["col"], cfg["value"])
        ctx = {"EV": ev}
        out["question"] = f"Araçlar arasında '{ev}' olanların oranı {cfg['p0']:g} değerinden {_cmp_word(tail)}?"
        out["h0"] = f"H₀: p = {cfg['p0']:g}"
        out["h1"] = f"H₁: p {sign} {cfg['p0']:g}"
        out["h0_text"] = f"tüm 2026 model araçlar içinde '{ev}' olanların oranı {cfg['p0']:g} değerine eşittir"
        out["h1_text"] = f"tüm 2026 model araçlar içinde '{ev}' olanların oranı {cfg['p0']:g} değerinden {REL_WORD[tail]}"
        out["variables"] = _variable_rows([(cfg["col"], f"İkili özellik: '{cfg['value']}' = başarı, diğer tüm değerler = başarısızlık")])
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
        out["effect_text"] = (f"{n} aracın {count} tanesi (%{100 * count / n:.2f}) '{ev}' özelliğine sahiptir; "
                              f"iddia edilen oran %{100 * cfg['p0']:g}.")

    elif kind == "t2":
        g = df[cfg["group_col"]].astype(str)
        x1 = df.loc[g == cfg["g1"], cfg["var"]].dropna().astype(float).values
        x2 = df.loc[g == cfg["g2"], cfg["var"]].dropna().astype(float).values
        # DÜZELTME (Arayüz Madde 1 – Durum B): Varyans (n − 1)'e bölündüğünden her grupta en az 2 gözlem
        # gerekir; iki grubun da varyansı 0 ise (ör. iki grupta tüm değerler sabit) SE = 0 olur.
        # Tek grubun varyansı 0 ise test yine yapılabilir: F testi bunu "varyanslar eşit değil"
        # olarak işaretler ve Welch testi seçilir (stats_core.f_test_variances düzeltmesi).
        if len(x1) < 2 or len(x2) < 2:
            raise TestNotApplicable(f"Gruplardan birinde 2'den az gözlem var (n₁ = {len(x1)}, n₂ = {len(x2)}); "
                                    "varyans hesaplanamadığından t-testi uygulanamaz.")
        if sc.variance(x1) == 0 and sc.variance(x2) == 0:
            raise TestNotApplicable(f"'{cfg['g1']}' ve '{cfg['g2']}' gruplarının ikisinde de "
                                    f"'{label(cfg['var'])}' değerleri sabit (varyans 0); iki ortalama arasındaki "
                                    "farkın standart hatası 0 olduğundan t-testi uygulanamaz.")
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
        ctx = {"L": v, "G1": cfg["g1"], "G2": cfg["g2"]}
        out["h0_text"] = f"{cfg['g1']} ve {cfg['g2']} gruplarının ana kütle ortalama {v} değerleri eşittir"
        out["h1_text"] = ({"two": f"{cfg['g1']} ve {cfg['g2']} gruplarının ana kütle ortalama {v} değerleri birbirinden farklıdır"}
                          .get(tail, f"{cfg['g1']} grubunun ana kütle ortalama {v} değeri {cfg['g2']} grubununkinden {REL_WORD[tail]}"))
        out["variables"] = _variable_rows([(cfg["var"], "Ortalamaları karşılaştırılan nicel değişken"),
                                           (cfg["group_col"], f"Grupları oluşturan değişken: 1 = {cfg['g1']}, 2 = {cfg['g2']}")])
        out["why"] = ("Birbirinden bağımsız iki grubun (farklı araçlar) nicel bir değişkendeki "
                      "ortalamaları karşılaştırılıyor → bağımsız iki örneklem t-testi.")
        sk1, sk2 = sc.skewness(x1), sc.skewness(x2)
        out["assumptions"] = [
            ("Bağımsız gruplar", "Bir araç yalnızca bir gruptadır; gruplar birbirinden bağımsızdır."),
            ("Normallik", f"n₁ = {len(x1)}, n₂ = {len(x2)}; çarpıklıklar {sk1:.2f} / {sk2:.2f}. "
                          + ("İki grup da ≥ 30 olduğundan MLT uygulanabilir." if min(len(x1), len(x2)) >= 30
                             else "Gruplardan biri 30'dan küçük; normallik histogramdan kontrol edilmeli.")),
            # Not: Bir grubun varyansı 0 ise F = ∞ olur (stats_core düzeltmesi); metinde bu açıkça belirtilir.
            ("Varyans eşitliği (F testi)", ("Gruplardan birinin varyansı 0 (tüm değerler aynı) → F = ∞, "
                                            if math.isinf(f["F"]) else "")
                                           + f"F = {f['F']:.3f} (sd {f['df1']}, {f['df2']}), p = {f['p']:.4g} → "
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
        m1_, m2_ = res["details"]["x̄₁"], res["details"]["x̄₂"]
        out["effect_text"] = (f"{cfg['g1']} grubunun ({len(x1)} araç) ortalaması {m1_:.2f}, {cfg['g2']} grubunun "
                              f"({len(x2)} araç) ortalaması {m2_:.2f}; fark x̄₁ − x̄₂ = {m1_ - m2_:+.2f}.")

    elif kind == "tp":
        sub = df[[cfg["x"], cfg["y"]]].dropna().astype(float)
        x, y = sub[cfg["x"]].values, sub[cfg["y"]].values
        # DÜZELTME (Arayüz Madde 1): Tüm farklar aynıysa (ör. x = y) s_d = 0 olur ve t hesaplanamaz.
        if len(x) < 2 or sc.variance(x - y) == 0:
            raise TestNotApplicable("Tüm araçlarda iki ölçüm arasındaki fark aynı (farkların standart sapması 0) "
                                    "ya da çift sayısı < 2; eşleştirilmiş t-testi uygulanamaz.")
        res = sc.paired_t(x, y, cfg["d0"], tail)
        lx, ly = label(cfg["x"]), label(cfg["y"])
        ctx = {"X": lower_first(lx), "Y": lower_first(ly)}
        out["question"] = (f"Aynı araçlarda {lower_first(lx)} ile {lower_first(ly)} arasındaki ortalama fark "
                           f"(d = x − y) {cfg['d0']:g} değerinden {_cmp_word(tail)}?")
        out["h0"] = f"H₀: μ_d = {cfg['d0']:g}"
        out["h1"] = f"H₁: μ_d {sign} {cfg['d0']:g}"
        out["h0_text"] = (f"aynı araçta {lower_first(lx)} ile {lower_first(ly)} arasındaki ana kütle ortalama "
                          f"farkı {cfg['d0']:g} değerine eşittir")
        out["h1_text"] = (f"aynı araçta {lower_first(lx)} ile {lower_first(ly)} arasındaki ana kütle ortalama "
                          f"farkı {cfg['d0']:g} değerinden {REL_WORD[tail]}")
        out["variables"] = _variable_rows([(cfg["x"], "1. ölçüm (x)"), (cfg["y"], "2. ölçüm (y)")])
        # Fark serisi: varsayılan (şehir, otoyol) seçiminde veri setindeki türetilmiş sütun gösterilir;
        # başka bir ölçüm çifti seçilirse fark testin içinde anlık hesaplanır.
        if (cfg["x"], cfg["y"]) == ("city", "highway"):
            out["variables"] += _variable_rows([("city_minus_highway", "Test edilen fark: d = x − y")])
        else:
            out["variables"].append({"Değişken": f"d = {lx} − {ly}", "Anlamı": "Her araç için iki ölçüm arasındaki fark",
                                     "Türü": "Nicel (sürekli) – test içinde hesaplanır",
                                     "Testteki rolü": "Test edilen fark: d = x − y"})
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
        dbar = res["details"]["d̄"]
        out["effect_text"] = (f"{len(x)} aracın ortalama farkı d̄ = {lower_first(lx)} − {lower_first(ly)} = {dbar:+.3f}; "
                              f"iddia edilen fark {cfg['d0']:g}, aradaki fark {dbar - cfg['d0']:+.3f}.")

    else:  # z2
        # DÜZELTME (Arayüz Madde 1 – Durum A): Oranı incelenen değişken ile grup değişkeni aynı
        # özelliği taşıyorsa (ör. fuel_type ↔ fuel_name) her grupta oran %0 ya da %100 olur.
        if overlapping(cfg["col"], cfg["group_col"]):
            raise TestNotApplicable(f"'{label(cfg['col'])}' ile '{label(cfg['group_col'])}' aynı özelliği temsil "
                                    "ediyor; grupların oranları kendiliğinden %0 veya %100 olacağından test anlamsızdır. "
                                    "Farklı bir grup değişkeni seçin.")
        g = df[cfg["group_col"]].astype(str)
        s = df[cfg["col"]].astype(str)
        m1, m2 = g == cfg["g1"], g == cfg["g2"]
        n1, n2 = int(m1.sum()), int(m2.sum())
        c1 = int((s[m1] == str(cfg["value"])).sum())
        c2 = int((s[m2] == str(cfg["value"])).sum())
        ev = _event_label(cfg["col"], cfg["value"])
        if n1 == 0 or n2 == 0:
            raise TestNotApplicable("Seçilen gruplardan birinde hiç araç yok; oran hesaplanamaz.")
        # DÜZELTME (Arayüz Madde 1 – Durum A): İki grupta da başarı hiç yoksa (x₁ + x₂ = 0) ya da
        # tüm araçlar başarılıysa (x₁ + x₂ = n₁ + n₂) havuzlanmış oran 0 veya 1 olur ve
        # SE = √(p̂(1−p̂)(1/n₁ + 1/n₂)) = 0 çıkar → z = 0/0. Önceden "float division by zero" yazıyordu.
        if c1 + c2 == 0 or c1 + c2 == n1 + n2:
            raise TestNotApplicable(f"Seçilen iki grupta da '{ev}' özelliği "
                                    + ("hiç gözlenmediği" if c1 + c2 == 0 else "tüm araçlarda gözlendiği")
                                    + f" için havuzlanmış oran {0 if c1 + c2 == 0 else 1} olmakta, standart hata 0 "
                                      "çıktığından iki oran z-testi uygulanamamaktadır.")
        res = sc.two_prop_z(c1, n1, c2, n2, tail)
        ctx = {"G1": cfg["g1"], "G2": cfg["g2"], "EV": ev}
        out["question"] = (f"'{ev}' olan araçların oranı {cfg['g1']} ile {cfg['g2']} grupları arasında "
                           + {"two": "farklı mı?", "greater": f"{cfg['g1']} grubunda daha mı yüksek?",
                              "less": f"{cfg['g1']} grubunda daha mı düşük?"}[tail])
        out["h0"] = f"H₀: p₁ = p₂   (1 = {cfg['g1']}, 2 = {cfg['g2']})"
        out["h1"] = f"H₁: p₁ {sign} p₂"
        out["h0_text"] = f"'{ev}' olan araçların oranı {cfg['g1']} ve {cfg['g2']} gruplarında eşittir"
        out["h1_text"] = ({"two": f"'{ev}' olan araçların oranı {cfg['g1']} ve {cfg['g2']} gruplarında birbirinden farklıdır"}
                          .get(tail, f"'{ev}' olan araçların oranı {cfg['g1']} grubunda {cfg['g2']} grubundakinden "
                                     f"{REL_WORD[tail]}"))
        out["variables"] = _variable_rows([(cfg["col"], f"İkili özellik: '{cfg['value']}' = başarı, diğer değerler = başarısızlık"),
                                           (cfg["group_col"], f"Grupları oluşturan değişken: 1 = {cfg['g1']}, 2 = {cfg['g2']}")])
        out["why"] = ("İki bağımsız grupta ikili bir özelliğin oranları karşılaştırılıyor → "
                      "iki örneklem oran z-testi (havuzlanmış oran).")
        pp = res["details"]["p̂ (havuzlanmış)"]
        cond = [n1 * pp, n1 * (1 - pp), n2 * pp, n2 * (1 - pp)]
        # DÜZELTME (Orta Madde 6): Tek oran z-testi (z1) normal yaklaşım için ≥ 10 eşiğini,
        # bu test ise ≥ 5 eşiğini kullanıyordu. Proje genelinde tutarlılık için iki oran
        # testinde de daha sıkı olan ≥ 10 kuralı kullanıldı (≥ 5 bazı kaynaklarda geçen
        # daha gevşek kuraldır; ≥ 10 sağlanıyorsa ≥ 5 de sağlanır).
        ok = min(cond) >= 10
        out["assumptions"] = [
            ("Bağımsız gruplar", "Bir araç yalnızca bir gruptadır."),
            ("Normal yaklaşım koşulu", "n₁p̂, n₁(1−p̂), n₂p̂, n₂(1−p̂) = "
                                       + ", ".join(f"{c:.1f}" for c in cond)
                                       + (" → hepsi ≥ 10, koşul sağlanıyor (tek oran testindeki ≥ 10 kuralıyla aynı)."
                                          if ok else " → koşul (≥ 10) SAĞLANMIYOR, sonuç dikkatle yorumlanmalı.")),
        ]
        out["plot_data"] = ("prop2", (c1 / n1, c2 / n2), (cfg["g1"], cfg["g2"], ev))
        data = {"c1": c1, "n1": n1, "c2": c2, "n2": n2}
        effect = f"p̂₁ = {c1/n1:.4f}, p̂₂ = {c2/n2:.4f}"
        out["effect_text"] = (f"{cfg['g1']} grubunda {n1} aracın {c1} tanesi (%{100 * c1 / n1:.2f}), {cfg['g2']} grubunda "
                              f"{n2} aracın {c2} tanesi (%{100 * c2 / n2:.2f}) '{ev}'; fark "
                              f"{100 * (c1 / n1 - c2 / n2):+.2f} yüzde puan.")

    out["res"] = res
    out["tail_text"] = sc.TAIL_TR[tail]
    # YENİ: formüldeki her sembolün bağlama göre anlamı ve değeri (Sembol | Anlamı | Değer)
    out["symbols"] = _symbol_rows(kind, ctx, res)
    out["verify"] = _verify(kind, data, cfg, res)
    out["interpretation"] = interpret(out, effect)
    out["conclusion"] = conclusion(out)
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
    # DÜZELTME (Orta Madde 5 / Yönerge Bölüm 7): Önceden α'nın etkisi yalnızca kararın değiştiği
    # testte (Test 2) açıklanıyordu; diğer testlerde sadece "karar α'dan etkilenmez" yazılıyordu.
    # Artık HER testte α = 0,10 → 0,05 → 0,01 için kritik değerler sayısal olarak listelenir,
    # ret bölgesinin nasıl daraldığı ve test istatistiğinin bu sınırlara göre konumu yazılır.
    # Kritik değerler stats_core._finish() içinde her α için hesaplanan alpha_table'dan okunur.
    rows = sorted(res["alpha_table"], key=lambda r: -r["α"])  # büyük α'dan küçüğe sırala
    sym = "t" if res["dist"] == "t" else "z"
    crit_txt = " → ".join(f"α = {r['α']}: {r['Kritik değer(ler)']}" for r in rows)
    lines.append(f"α'nın etkisi: α küçüldükçe kritik değer mutlak olarak büyür ({crit_txt}); yani ret bölgesi "
                 f"daralır. Hesaplanan {sym} = {res['stat']:.4f} değeri "
                 + ("üç sınırın da ötesinde kaldığından karar değişmez." if all(rej.values()) else
                    "üç sınırın hiçbirini aşmadığından karar değişmez." if not any(rej.values()) else
                    "bazı sınırları aşıp bazılarını aşamadığından karar α seçimine göre değişir.")
                 + f" p-değeri ({sc.fmt_p(p)}), H₀'ın reddedilebileceği en küçük α'dır: p'den büyük her α'da "
                   "H₀ reddedilir, küçük her α'da reddedilemez.")
    # Not: α = 0,05 düzeyindeki nihai "Sonuç" cümlesi artık burada değil, aşağıdaki conclusion()
    # fonksiyonunda üretilir ve arayüz/raporda ayrı, belirgin bir kutu olarak gösterilir.
    if abs(res["stat"]) > 8:
        lines.append("Not: Test istatistiği çok büyük olduğundan p-değeri pratikte sıfırdır. Örneklem "
                     "büyüklüğü arttıkça küçük farklar da anlamlı çıkar; pratik önem ayrıca değerlendirilmelidir.")
    return lines


# ---------------------------------------------------------------------------
# Araştırma sorusunun açık yanıtı (belirgin sonuç kutusu için)
# ---------------------------------------------------------------------------
# YENİ (açıklayıcı anlatım): Önceden α = 0,05 sonucu yorum maddelerinin arasında tek bir
# satırdı ve "H₁: μ ≠ 250 hipotezini destekleyen kanıt vardır" gibi sembolik bir dille
# yazılıyordu. Bu fonksiyon araştırma sorusuna EVET / HAYIR biçiminde, sembolsüz ve günlük
# dille bir yanıt üretir; app.py bunu renkli bir kutuda, run_all.py ise kalın bir başlıkla gösterir.
def conclusion(out):
    """Dönüş: {"reject": α=0,05'te H₀ reddedildi mi, "headline": kısa yanıt, "text": açıklama}"""
    res = out["res"]
    rej05 = next(r["reject"] for r in res["alpha_table"] if r["α"] == 0.05)
    p = sc.fmt_p(res["p"])
    if rej05:
        headline = "EVET – veriler araştırma sorusunu destekliyor (α = 0,05'te H₀ reddedildi)"
        text = (f"p-değeri ({p}) 0,05'ten küçük olduğu için H₀ reddedilir. Bu, \"{out['h1_text']}\" iddiasını "
                "destekleyen istatistiksel olarak anlamlı bir kanıt bulunduğu anlamına gelir: gözlenen fark, "
                "yalnızca rastlantısal örneklem değişkenliğiyle açıklanamayacak kadar büyüktür.")
    else:
        headline = "HAYIR – yeterli kanıt yok (α = 0,05'te H₀ reddedilemedi)"
        text = (f"p-değeri ({p}) 0,05'ten büyük ya da eşit olduğu için H₀ reddedilemez. Veriler, \"{out['h1_text']}\" "
                "iddiasını destekleyecek kadar güçlü bir kanıt sunmamaktadır; gözlenen fark rastlantısal örneklem "
                f"değişkenliğiyle açıklanabilir. Bu, \"{out['h0_text']}\" ifadesinin kesin doğru olduğunu "
                "KANITLAMAZ; yalnızca aksini gösterecek yeterli kanıt olmadığını söyler.")
    return {"reject": rej05, "headline": headline, "text": text, "effect": out.get("effect_text", "")}


def run_all(df, cfgs=None):
    cfgs = cfgs or {}
    return {k: run(k, df, cfgs.get(k)) for k in DEFAULTS}


# ---------------------------------------------------------------------------
# 5 testin α = 0,01 / 0,05 / 0,10 düzeylerinde karşılaştırmalı analizi
# ---------------------------------------------------------------------------
# DÜZELTME (Orta Madde 5 / Yönerge Bölüm 7): "Her hipotez testi için 0,01, 0,05 ve 0,10
# düzeylerinde kararlar belirlenmeli ve karşılaştırılmalı; α değişiminin etkisi açıklanmalı."
# Önceden 5 testi bir arada değerlendiren bir yorum yoktu. Bu fonksiyon hem app.py
# (4. Özet sayfası) hem run_all.py (rapordaki D bölümü) tarafından çağrılır; böylece iki
# çıktı aynı metni ve aynı tabloyu gösterir (kod tekrarı olmaz).
def alpha_comparison(results):
    """
    results : run_all() çıktısı {test kodu: sonuç sözlüğü}
    Dönüş   : (tablo satırları listesi, yorum satırları listesi)
    """
    rows, robust_rej, robust_keep, sensitive = [], [], [], []
    for k, out in results.items():
        r = out["res"]
        # DÜZELTME (Arayüz Madde 3): Tabloda yalnızca H₁ vardı; grup tanımları (1 = SUV, 2 = Binek ...)
        # H₀ metninde yer aldığı için μ₁ / p₁'in hangi grup olduğu tablodan okunamıyordu. H₀ sütunu
        # geri eklendi (app.py 4. sayfası ve run_all.py D bölümü bu fonksiyonu kullandığından ikisi de düzelir).
        row = {"Test": TEST_NAMES[k], "H₀": out["h0"], "H₁": out["h1"], "Yön": out["tail_text"],
               "İstatistik": f"{r['stat']:.4f}", "p-değeri": sc.fmt_p(r["p"])}
        # Her α için kritik değer ve karar aynı hücrede gösterilir (ör. "Ret (±1.9600)")
        for a in r["alpha_table"]:
            row[f"α = {a['α']}"] = ("Ret" if a["reject"] else "Reddedilemez") + f" ({a['Kritik değer(ler)']})"
        rows.append(row)
        # Testleri karar davranışına göre üç kümeye ayır
        rej = [a["reject"] for a in r["alpha_table"]]
        name = TEST_NAMES[k]
        if all(rej):
            robust_rej.append(f"{name} (p = {sc.fmt_p(r['p'])})")
        elif not any(rej):
            robust_keep.append(f"{name} (p = {sc.fmt_p(r['p'])})")
        else:
            reds = [str(a["α"]) for a in r["alpha_table"] if a["reject"]]
            keeps = [str(a["α"]) for a in r["alpha_table"] if not a["reject"]]
            sensitive.append(f"{name}: p = {sc.fmt_p(r['p'])}; α = {', '.join(reds)} düzeyinde H₀ reddedilirken "
                             f"α = {', '.join(keeps)} düzeyinde reddedilemez")

    lines = [
        "α, I. tip hata olasılığıdır (H₀ doğruyken onu yanlışlıkla reddetme riski) ve ret bölgesinin "
        "dağılım altındaki alanına eşittir. α 0,10 → 0,05 → 0,01 küçüldükçe kritik değerler mutlak olarak "
        "büyür, ret bölgesi daralır ve H₀'ı reddetmek için daha güçlü kanıt (daha uç bir test istatistiği) gerekir.",
        "Bunun bedeli II. tip hata olasılığının (β: H₀ yanlışken onu reddedememe) artması ve testin gücünün "
        "(1 − β) azalmasıdır. Yani α ile β arasında bir ödünleşim vardır; α seçimi, hangi hatanın daha "
        "maliyetli olduğuna göre yapılmalıdır.",
        "Kural: p-değeri < α ise H₀ reddedilir. Bu yüzden karar yalnızca p-değeri seçilen α düzeyleri "
        "arasında kaldığında (bu projede 0,01 ≤ p < 0,10) α'ya bağlı olarak değişir.",
    ]
    if robust_rej:
        lines.append("Üç düzeyde de H₀ reddedilen testler (p < 0,01, karar α'ya karşı dayanıklı): "
                     + "; ".join(robust_rej) + ".")
    if robust_keep:
        lines.append("Üç düzeyde de H₀ reddedilemeyen testler (p ≥ 0,10, karar α'ya karşı dayanıklı): "
                     + "; ".join(robust_keep) + ".")
    if sensitive:
        lines.append("Kararı α seçimine göre değişen testler: " + "; ".join(sensitive)
                     + ". Bu testlerde p-değeri sınırda olduğundan sonuç, hangi I. tip hata riskinin kabul "
                       "edildiğine bağlıdır ve raporda bu durum özellikle vurgulanmalıdır.")
    else:
        lines.append("Hiçbir testte karar α seçimine göre değişmemektedir.")
    return rows, lines
