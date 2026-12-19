"""
BLM2011 İstatistik ve Olasılık Hesapları – Proje Arayüzü
Çalıştırma:  streamlit run app.py
"""

import io
import os

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import data_prep as dp
import hypotheses as hy
import plots as pl
import stats_core as sc

st.set_page_config(page_title="BLM2011 – Hipotez Testleri", layout="wide")


# ---------------------------------------------------------------------------
# Veri yükleme
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load(file_bytes):
    src = io.BytesIO(file_bytes) if file_bytes is not None else dp.DEFAULT_PATH
    return dp.prepare(src)


st.sidebar.title("BLM2011 Proje")
uploaded = st.sidebar.file_uploader("CSV yükle (isteğe bağlı)", type=["csv"])
file_bytes = uploaded.getvalue() if uploaded else None

if file_bytes is None and not os.path.exists(dp.DEFAULT_PATH):
    st.error("Veri dosyası bulunamadı. `data/my2026-fuel-consumption-ratings.csv` dosyasını "
             "ekleyin veya soldaki panelden CSV yükleyin.")
    st.markdown(f"Veri kaynağı: [{dp.DATA_URL}]({dp.DATA_URL})")
    st.stop()

try:
    df, report = load(file_bytes)
except Exception as e:  # noqa: BLE001
    st.error(f"Veri okunamadı: {e}")
    st.stop()

page = st.sidebar.radio("Bölüm", ["1. Veri seti", "2. Betimsel istatistikler",
                                  "3. Hipotez testleri", "4. Özet tablo"])
st.sidebar.caption(f"Gözlem sayısı (temiz): {len(df)}")


def show(fig):
    st.pyplot(fig, clear_figure=True)
    plt.close(fig)


def fmt(v):
    if isinstance(v, float):
        return f"{v:.6g}"
    return str(v)


# ---------------------------------------------------------------------------
# 1. Veri seti
# ---------------------------------------------------------------------------
if page == "1. Veri seti":
    st.title("2026 Fuel Consumption Ratings – Veri Seti")
    st.markdown(f"""
**Kaynak:** Natural Resources Canada, Kanada Açık Hükümet Portalı
**Erişim:** [{dp.DATA_URL}]({dp.DATA_URL})

**İçerik:** Kanada'da satışa sunulan 2026 model yeni hafif taşıtların model bazında yakıt tüketimi
(şehir içi, otoyol, karma; L/100 km) ve tahmini CO2 emisyonu (g/km) değerleri. Her satır bir araç
modeli/konfigürasyonudur (marka, model, motor, şanzıman, yakıt tipi kombinasyonu).
""")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Ham satır", report["ham_satir"])
    c2.metric("Eksik nedeniyle atılan", report["eksik_atilan"])
    c3.metric("Tekrar nedeniyle atılan", report["tekrar_atilan"])
    c4.metric("Analizdeki gözlem", report["temiz_satir"])

    st.subheader("Değişkenler ve türleri")
    st.dataframe(dp.variable_table(df), width="stretch", hide_index=True)

    st.subheader("Ön işleme adımları")
    st.markdown("""
1. Sütun başlıkları standart adlara eşlendi (ör. `City (L/100 km)` → `city`).
2. Metin alanlarındaki baştaki/sondaki boşluklar temizlendi.
3. Sayısal sütunlar sayıya çevrildi; sayıya çevrilemeyen değerler eksik kabul edildi.
4. Şehir içi, otoyol veya CO2 değeri eksik olan satırlar (dipnot satırları vb.) çıkarıldı.
5. Birebir aynı (tekrarlanan) satırlar çıkarıldı.
6. CO2 – yakıt tüketimi tutarlılığı kontrol edildi (uyumsuz satırlar raporlandı, silinmedi).
7. Türetilmiş değişkenler oluşturuldu:
   - **Şanzıman grubu**: `A, AS, AM, AV…` → Otomatik, `M…` → Manuel
   - **Araç grubu**: SUV / Binek otomobil / Kamyonet (pickup) / Diğer
   - **Yakıt adı**: X → Normal benzin, Z → Premium benzin, D → Dizel, E → E85, N → Doğal gaz
   - **Şehir − otoyol farkı** (L/100 km)
""")
    if report.get("tutarsiz_co2"):
        st.warning("Tutarlılık kontrolü: aşağıdaki satırlarda CO2 değeri karma yakıt tüketimiyle uyumsuz "
                   "(benzin/dizelde CO2 ≈ 23–27 × L/100 km beklenir). Resmi veri olduğu için satır silinmedi; "
                   "olası veri giriş hatası olarak raporlanmıştır.")
        st.dataframe(pd.DataFrame(report["tutarsiz_co2"]), hide_index=True)
    st.subheader("İlk 20 satır")
    st.dataframe(df.head(20), width="stretch")


# ---------------------------------------------------------------------------
# 2. Betimsel istatistikler
# ---------------------------------------------------------------------------
elif page == "2. Betimsel istatistikler":
    st.title("Betimsel İstatistikler ve Görselleştirme")
    num_options = [c for c in ["co2", "city", "highway", "combined", "engine_size",
                               "cylinders", "combined_mpg", "city_minus_highway"] if c in df.columns]
    lab = lambda c: dp.VARIABLES.get(c, ("Şehir − otoyol farkı (L/100 km)",))[0]
    chosen = st.multiselect("Nicel değişkenler", num_options,
                            default=[c for c in ["co2", "city", "highway", "engine_size"] if c in num_options],
                            format_func=lab)
    if chosen:
        st.subheader("Betimsel istatistik tablosu (formüllerle elle hesaplandı)")
        table = pd.DataFrame({lab(c): sc.describe(df[c]) for c in chosen})
        st.dataframe(table.map(fmt), width="stretch")

        with st.expander("Doğrulama: pandas ile hesaplanan değerler"):
            chk = df[chosen].agg(["mean", "median", "var", "std", "min", "max"])
            chk.loc["Q1"] = df[chosen].quantile(0.25)
            chk.loc["Q3"] = df[chosen].quantile(0.75)
            chk.loc["skew"] = df[chosen].skew()
            chk.columns = [lab(c) for c in chosen]
            st.dataframe(chk.map(fmt), width="stretch")

        if len(chosen) >= 2:
            st.subheader("Kovaryans matrisi (elle hesaplandı)")
            cov = pd.DataFrame([[sc.covariance(df[a], df[b]) for b in chosen] for a in chosen],
                               index=[lab(c) for c in chosen], columns=[lab(c) for c in chosen])
            st.dataframe(cov.map(fmt), width="stretch")
            corr = pd.DataFrame([[sc.correlation(df[a], df[b]) for b in chosen] for a in chosen],
                                index=[lab(c) for c in chosen], columns=[lab(c) for c in chosen])
            st.caption("Korelasyon matrisi (kovaryansın yorumlanmasını kolaylaştırmak için)")
            st.dataframe(corr.map(lambda v: f"{v:.3f}"), width="stretch")

        st.subheader("Histogram ve kutu grafikleri")
        for c in chosen:
            d = sc.describe(df[c])
            show(pl.hist_box(df[c], lab(c)))
            o = sc.outliers_iqr(df[c])
            st.markdown(
                f"**Yorum – {lab(c)}:** Ortalama ({d['Ortalama']:.2f}) ile medyan ({d['Medyan']:.2f}) "
                f"{'birbirine yakındır' if abs(d['Ortalama']-d['Medyan']) < 0.1*d['Std. sapma'] else 'arasında belirgin fark vardır'}; "
                f"çarpıklık {d['Çarpıklık']:.3f} olduğundan dağılım **{sc.skew_comment(d['Çarpıklık'])}**. "
                f"IQR = {d['IQR']:.2f}; [{o['alt_sinir']:.2f}, {o['ust_sinir']:.2f}] aralığı dışında "
                f"**{len(o['aykiri_degerler'])} aykırı değer** tespit edildi.")
            if o["aykiri_degerler"]:
                with st.expander(f"{lab(c)} – aykırı değerli araçlar"):
                    mask = (df[c] < o["alt_sinir"]) | (df[c] > o["ust_sinir"])
                    cols = [x for x in ["make", "model", "vehicle_class", c] if x in df.columns]
                    st.dataframe(df.loc[mask, cols], width="stretch", hide_index=True)

    st.subheader("Kategorik değişkenler")
    cats = [c for c in ["class_group", "vehicle_class", "transmission_group", "fuel_name",
                        "make", "co2_rating", "smog_rating"] if c in df.columns]
    for c in st.multiselect("Kategorik değişkenler", cats,
                            default=[c for c in ["class_group", "transmission_group", "fuel_name"] if c in cats],
                            format_func=lambda c: dp.VARIABLES[c][0]):
        counts = df[c].value_counts()
        show(pl.cat_bar(counts, f"{dp.VARIABLES[c][0]} – frekans dağılımı"))


# ---------------------------------------------------------------------------
# 3. Hipotez testleri
# ---------------------------------------------------------------------------
elif page == "3. Hipotez testleri":
    st.title("Hipotez Testleri")
    kind = st.selectbox("Test", list(hy.TEST_NAMES), format_func=lambda k: hy.TEST_NAMES[k])
    D = hy.DEFAULTS[kind]
    tails = ["two", "greater", "less"]
    tail_fmt = lambda t: sc.TAIL_TR[t]

    with st.expander("Test parametreleri (varsayılanlar rapordaki sorulardır)", expanded=False):
        cfg = {}
        if kind == "t1":
            num = ["co2", "city", "highway", "combined", "engine_size"]
            cfg["var"] = st.selectbox("Değişken", num, index=num.index(D["var"]), format_func=hy.label)
            st.caption(f"Örneklem ortalaması: {df[cfg['var']].mean():.3f}")
            cfg["mu0"] = st.number_input("μ₀", value=float(D["mu0"]))
        elif kind == "z1":
            cols = ["transmission_group", "fuel_type", "class_group"]
            cfg["col"] = st.selectbox("Kategorik değişken", cols, index=cols.index(D["col"]), format_func=hy.label)
            vals = sorted(df[cfg["col"]].astype(str).unique())
            cfg["value"] = st.selectbox("Başarı (ilgilenilen) kategori", vals,
                                        index=vals.index(D["value"]) if D["value"] in vals else 0)
            st.caption(f"Örneklem oranı: {(df[cfg['col']].astype(str) == cfg['value']).mean():.4f}")
            cfg["p0"] = st.number_input("p₀", value=float(D["p0"]), min_value=0.001, max_value=0.999, step=0.01)
        elif kind == "t2":
            num = ["co2", "city", "highway", "combined", "engine_size"]
            cfg["var"] = st.selectbox("Değişken", num, index=num.index(D["var"]), format_func=hy.label)
            gc = ["class_group", "transmission_group", "fuel_name"]
            cfg["group_col"] = st.selectbox("Grup değişkeni", gc, index=gc.index(D["group_col"]), format_func=hy.label)
            gv = sorted(df[cfg["group_col"]].astype(str).unique())
            cfg["g1"] = st.selectbox("Grup 1", gv, index=gv.index(D["g1"]) if D["g1"] in gv else 0)
            cfg["g2"] = st.selectbox("Grup 2", gv, index=gv.index(D["g2"]) if D["g2"] in gv else min(1, len(gv) - 1))
            cfg["var_mode"] = st.radio("Varyans varsayımı", ["auto", "pooled", "welch"], horizontal=True,
                                       format_func={"auto": "F testine göre otomatik", "pooled": "Havuzlanmış",
                                                    "welch": "Welch"}.get)
        elif kind == "tp":
            num = ["city", "highway", "combined"]
            cfg["x"] = st.selectbox("x (1. ölçüm)", num, index=num.index(D["x"]), format_func=hy.label)
            cfg["y"] = st.selectbox("y (2. ölçüm)", num, index=num.index(D["y"]), format_func=hy.label)
            st.caption(f"Ortalama fark d̄ = {(df[cfg['x']] - df[cfg['y']]).mean():.3f}")
            cfg["d0"] = st.number_input("d₀ (H₀ altındaki ortalama fark)", value=float(D["d0"]), step=0.1)
        else:
            cols = ["fuel_type", "transmission_group"]
            cfg["col"] = st.selectbox("Kategorik değişken", cols, index=cols.index(D["col"]), format_func=hy.label)
            vals = sorted(df[cfg["col"]].astype(str).unique())
            cfg["value"] = st.selectbox("Başarı kategorisi", vals,
                                        index=vals.index(D["value"]) if D["value"] in vals else 0)
            gc = ["class_group", "transmission_group", "fuel_name"]
            cfg["group_col"] = st.selectbox("Grup değişkeni", gc, index=gc.index(D["group_col"]), format_func=hy.label)
            gv = sorted(df[cfg["group_col"]].astype(str).unique())
            cfg["g1"] = st.selectbox("Grup 1", gv, index=gv.index(D["g1"]) if D["g1"] in gv else 0)
            cfg["g2"] = st.selectbox("Grup 2", gv, index=gv.index(D["g2"]) if D["g2"] in gv else min(1, len(gv) - 1))
        cfg["tail"] = st.radio("Test yönü", tails, index=tails.index(D["tail"]), format_func=tail_fmt, horizontal=True)

    try:
        out = hy.run(kind, df, cfg)
    except Exception as e:  # noqa: BLE001
        st.error(f"Test çalıştırılamadı (grup/kategori seçimlerini kontrol edin): {e}")
        st.stop()
    res = out["res"]

    st.subheader("1. Araştırma sorusu")
    st.info(out["question"])
    st.subheader("2–3. Hipotezler ve test yönü")
    st.markdown(f"- **{out['h0']}**\n- **{out['h1']}**\n- Test yönü: **{out['tail_text']}**")
    st.subheader("4. Test seçimi ve gerekçesi")
    st.markdown(f"**{res['test']}** – {out['why']}")
    st.subheader("5. Varsayımların incelenmesi")
    for name, txt in out["assumptions"]:
        st.markdown(f"- **{name}:** {txt}")
    show(pl.assumption_plot(out["plot_data"]))

    st.subheader("6. Anlamlılık düzeyi")
    alpha = st.select_slider("Grafik için α", options=list(sc.ALPHAS), value=0.05)
    st.markdown("Ana karar α = 0,05 ile verilir; ayrıca 0,01 ve 0,10 düzeyleri karşılaştırılır (bkz. adım 10).")

    st.subheader("7. Test istatistiğinin hesaplanması")
    st.markdown(f"Formül: `{res['formula']}`")
    st.dataframe(pd.DataFrame({"Büyüklük": list(res["details"]),
                               "Değer": [str(fmt(v)) for v in res["details"].values()]}),
                 hide_index=True, width="stretch")
    sym = "t" if res["dist"] == "t" else "z"
    st.markdown(f"### {sym} = {res['stat']:.4f}")

    st.subheader("8. Kritik değerler ve ret bölgesi")
    crit = sc.critical_values(alpha, res["dist"], res["tail"], res.get("df"))
    st.markdown(f"α = {alpha} için kritik değer(ler): **{', '.join(f'{c:.4f}' for c in crit)}**  \n"
                f"Ret bölgesi: **{sc.rejection_text(crit, res['tail'], sym)}**")

    st.subheader("9. p-değeri")
    st.markdown(f"**p = {sc.fmt_p(res['p'])}**" + ("  (p-değeri bilgisayarın hesaplayabileceği en küçük değerden de küçüktür; pratikte 0)" if res['p'] < 1e-16 else ""))

    st.subheader("Teorik dağılım grafiği")
    show(pl.distribution_plot(res, alpha))

    st.subheader("10. Karar – kritik değer ve p-değeri yöntemleri, α = 0,01 / 0,05 / 0,10")
    st.dataframe(pd.DataFrame(res["alpha_table"]).drop(columns="reject"),
                 hide_index=True, width="stretch")

    st.subheader("Hazır kütüphane ile doğrulama")
    v = out["verify"]
    st.dataframe(pd.DataFrame({k: v[k] for k in ["Yöntem", "Test istatistiği", "p-değeri"]}).map(fmt),
                 hide_index=True, width="stretch")
    st.caption(f"Mutlak fark: istatistik {v['fark_stat']:.2e}, p-değeri {v['fark_p']:.2e}")

    st.subheader("11. Yorum")
    for line in out["interpretation"]:
        st.markdown(f"- {line}")


# ---------------------------------------------------------------------------
# 4. Özet
# ---------------------------------------------------------------------------
else:
    st.title("Özet: 5 test, 3 anlamlılık düzeyi (varsayılan parametrelerle)")
    rows = []
    for k, out in hy.run_all(df).items():
        r = out["res"]
        row = {"Test": hy.TEST_NAMES[k], "H₀": out["h0"], "H₁": out["h1"], "Yön": out["tail_text"],
               "İstatistik": f"{r['stat']:.4f}", "p-değeri": sc.fmt_p(r["p"])}
        for a in r["alpha_table"]:
            row[f"α={a['α']}"] = "Ret" if a["reject"] else "Reddedilemez"
        rows.append(row)
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    st.markdown("Bu tablo `python run_all.py` komutuyla `outputs/` klasörüne de kaydedilir.")
