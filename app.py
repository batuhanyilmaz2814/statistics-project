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


GROUP_MEMBERS = ["Batuhan Yılmaz - 24011064", "Talha Akın - 24011109"]

OUT_MD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs", "test_sonuclari.md")


# ---------------------------------------------------------------------------
# Veri yükleme
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load(file_bytes):
    src = io.BytesIO(file_bytes) if file_bytes is not None else dp.DEFAULT_PATH
    return dp.prepare(src)


# YENİ (Arayüz Madde 7): 5 testin özet tablosu hem 4. sayfada hem de sol paneldeki indirme
# butonunda kullanılır. st.cache_data ile önbelleğe alınır; böylece her sayfa geçişinde 5 test
# (ve aykırı değer duyarlılık analizleri) yeniden hesaplanmaz. Önbellek anahtarı yüklenen
# dosyanın baytlarıdır; yeni bir CSV yüklenince özet kendiliğinden yeniden hesaplanır.
@st.cache_data(show_spinner=False)
def summary(file_bytes):
    data, _ = load(file_bytes)
    return hy.alpha_comparison(hy.run_all(data))


st.sidebar.title("BLM2011 Proje")
if GROUP_MEMBERS:
    st.sidebar.markdown("**Grup üyeleri**  \n" + "  \n".join(GROUP_MEMBERS))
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

# YENİ (Arayüz Madde 7): Özet tabloyu (CSV) ve run_all.py'nin ürettiği Markdown raporunu
# arayüzden tek tıkla indirme. "utf-8-sig" kodlaması, Excel'in Türkçe karakterleri doğru
# açması için dosyanın başına BOM ekler.
st.sidebar.divider()
st.sidebar.markdown("**İndir**")
_rows, _ = summary(file_bytes)
st.sidebar.download_button("Özet tablo (CSV)", pd.DataFrame(_rows).to_csv(index=False).encode("utf-8-sig"),
                           file_name="ozet_tablo.csv", mime="text/csv")
if os.path.exists(OUT_MD):
    with open(OUT_MD, "rb") as f:
        st.sidebar.download_button("Ayrıntılı rapor (Markdown)", f.read(), file_name="test_sonuclari.md",
                                   mime="text/markdown")
else:
    st.sidebar.caption("Ayrıntılı rapor için önce `python run_all.py` çalıştırın.")


def show(fig):
    st.pyplot(fig, clear_figure=True)
    plt.close(fig)


def fmt(v):
    if isinstance(v, float):
        return f"{v:.6g}"
    return str(v)


# DÜZELTME (Arayüz Madde 4): Arayüz tablolarında ham İngilizce sütun adları (make, model,
# vehicle_class, co2 ...) görünüyordu. Bu yardımcı, data_prep.VARIABLES'taki Türkçe etiketlerle
# sütunları yeniden adlandırır; sözlükte olmayan sütun (ör. "Oran") olduğu gibi kalır.
def tr_cols(frame):
    return frame.rename(columns=lambda c: dp.VARIABLES.get(c, (c,))[0])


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
    # Tabloda artık her değişkenin ne ölçtüğünü anlatan "Anlamı" sütunu da var (data_prep.DESCRIPTIONS)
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
        # DÜZELTME (Arayüz Madde 4): run_all.py raporundaki gibi "Oran" (CO2 / karma tüketim) sütunu
        # eklendi ve başlıklar Türkçeleştirildi (make → Marka, co2 → CO2 emisyonu (g/km) ...).
        bad = pd.DataFrame(report["tutarsiz_co2"])
        bad["Oran (CO2 / karma)"] = (bad["co2"] / bad["combined"]).round(2)
        st.dataframe(tr_cols(bad), hide_index=True)
    st.subheader("İlk 20 satır")
    # DÜZELTME (Arayüz Madde 4): İsteğe bağlı Türkçe sütun başlıkları (varsayılan açık)
    turkish = st.toggle("Sütun başlıklarını Türkçe göster", value=True)
    st.dataframe(tr_cols(df.head(20)) if turkish else df.head(20), width="stretch")


# ---------------------------------------------------------------------------
# 2. Betimsel istatistikler
# ---------------------------------------------------------------------------
elif page == "2. Betimsel istatistikler":
    st.title("Betimsel İstatistikler ve Görselleştirme")
    num_options = [c for c in ["co2", "city", "highway", "combined", "engine_size",
                               "cylinders", "combined_mpg", "city_minus_highway"] if c in df.columns]
    # DÜZELTME (Orta Madde 3): city_minus_highway artık dp.VARIABLES içinde tanımlı olduğundan
    # eski geçici yama (.get(c, ("Şehir − otoyol farkı ...",))) kaldırıldı; tüm etiketler tek
    # kaynaktan (data_prep.VARIABLES) okunur.
    lab = lambda c: dp.VARIABLES[c][0]
    # DÜZELTME (Arayüz Madde 5): Test 4'ün ana değişkeni olan city_minus_highway varsayılan seçime eklendi.
    chosen = st.multiselect("Nicel değişkenler", num_options,
                            default=[c for c in ["co2", "city", "highway", "engine_size", "city_minus_highway"]
                                     if c in num_options],
                            format_func=lab)

    # DÜZELTME (Arayüz Madde 7): Çok değişken seçildiğinde sayfa alt alta çok uzuyordu. İçerik
    # st.tabs ile 3 sekmeye ayrıldı; sunum videosunda sekmeler arasında hızlıca geçilebilir.
    tab1, tab2, tab3 = st.tabs(["1. Özet tablo & kovaryans", "2. Nicel dağılım grafikleri",
                                "3. Kategorik grafikler"])

    with tab1:
        if not chosen:
            st.info("Yukarıdan en az bir nicel değişken seçin.")
        else:
            st.subheader("Betimsel istatistik tablosu")
            table = pd.DataFrame({lab(c): sc.describe(df[c]) for c in chosen})
            st.dataframe(table.map(fmt), width="stretch")

            with st.expander("Doğrulama: pandas ile hesaplanan değerler"):
                # DÜZELTME (Arayüz Madde 5): Doğrulama tablosu önceden İngilizce adlarla (mean, var, skew ...)
                # yalnızca 9 satır gösteriyordu (n, Q2, IQR, sınırlar ve aykırı sayısı yoktu). Artık ana
                # tabloyla AYNI 15 satır, AYNI Türkçe adlar ve AYNI sırayla pandas'ın hazır fonksiyonlarıyla
                # hesaplanır; böylece iki tablo satır satır karşılaştırılabilir.
                sub = df[chosen]
                q1, q2, q3 = sub.quantile(0.25), sub.quantile(0.5), sub.quantile(0.75)
                iqr = q3 - q1
                lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
                chk = pd.DataFrame({
                    "n": sub.count(), "Ortalama": sub.mean(), "Medyan": sub.median(), "Varyans": sub.var(),
                    "Std. sapma": sub.std(), "Minimum": sub.min(), "Maksimum": sub.max(),
                    "Q1": q1, "Q2": q2, "Q3": q3, "IQR": iqr,
                    "Alt sınır (Q1-1.5·IQR)": lo, "Üst sınır (Q3+1.5·IQR)": hi,
                    "Aykırı değer sayısı": ((sub < lo) | (sub > hi)).sum(), "Çarpıklık": sub.skew(),
                }).T
                chk.columns = [lab(c) for c in chosen]
                st.dataframe(chk.map(fmt), width="stretch")
                # Elle hesaplanan tablo ile pandas tablosu arasındaki en büyük mutlak fark
                diff = (table.astype(float) - chk.loc[table.index].astype(float)).abs().max().max()
                st.caption(f"Elle hesap (stats_core) ile pandas arasındaki en büyük mutlak fark: {diff:.2e}")

            if len(chosen) >= 2:
                st.subheader("Kovaryans matrisi")
                cov = pd.DataFrame([[sc.covariance(df[a], df[b]) for b in chosen] for a in chosen],
                                   index=[lab(c) for c in chosen], columns=[lab(c) for c in chosen])
                st.dataframe(cov.map(fmt), width="stretch")
                corr = pd.DataFrame([[sc.correlation(df[a], df[b]) for b in chosen] for a in chosen],
                                    index=[lab(c) for c in chosen], columns=[lab(c) for c in chosen])
                st.caption("Korelasyon matrisi (kovaryansın yorumlanmasını kolaylaştırmak için)")
                st.dataframe(corr.map(lambda v: f"{v:.3f}"), width="stretch")

    with tab2:
        if not chosen:
            st.info("Yukarıdan en az bir nicel değişken seçin.")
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
                    # DÜZELTME (Arayüz Madde 4): başlıklar Türkçe (Marka | Model | Araç sınıfı | ...)
                    st.dataframe(tr_cols(df.loc[mask, cols]), width="stretch", hide_index=True)

    with tab3:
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
    kind = st.selectbox("Test", list(hy.TEST_NAMES), format_func=lambda k: hy.TEST_NAMES[k], key="test_kind")
    D = hy.DEFAULTS[kind]
    tails = ["two", "greater", "less"]
    tail_fmt = lambda t: sc.TAIL_TR[t]

    # DÜZELTME (Arayüz Madde 2): Parametre bileşenlerinin "key"i yoktu. Streamlit key'siz bileşenleri
    # (tip, etiket, seçenekler, varsayılan) imzasıyla eşleştirdiği için örneğin Test 1'de değiştirilen
    # "Test yönü", Test 5'e geçildiğinde de aynen kalıyordu (parametre sızıntısı). Artık her bileşenin
    # test koduna özgü bir key'i var (ör. "z2_tail") ve değerleri st.session_state'te test başına ayrı tutulur.
    # Bileşenler session_state üzerinden başlatılır (index/value parametresi verilmez): böylece
    # "Varsayılanlara dön" butonu yalnızca bu key'leri silerek varsayılanlara dönebilir ve Streamlit'in
    # "hem varsayılan hem session_state atanmış" uyarısı oluşmaz.
    def _widget(fn, label, options, name, default, **kw):
        """Seçenekli bileşen (selectbox / radio). Kayıtlı değer artık seçenekler arasında değilse
        (ör. grup değişkeni değişince eski grup adı) varsayılana veya ilk seçeneğe döner."""
        key = f"{kind}_{name}"
        if st.session_state.get(key) not in options:
            st.session_state[key] = default if default in options else options[0]
        return fn(label, options, key=key, **kw)

    def _number(label, name, default, **kw):
        key = f"{kind}_{name}"
        if key not in st.session_state:
            st.session_state[key] = float(default)
        return st.number_input(label, key=key, **kw)

    def _reset():
        """Bu teste ait tüm parametre key'lerini siler; sonraki çalıştırmada varsayılanlar yüklenir."""
        for k in [k for k in st.session_state if str(k).startswith(f"{kind}_")]:
            del st.session_state[k]

    with st.expander("Test parametreleri", expanded=False):
        cfg = {}
        if kind == "t1":
            num = ["co2", "city", "highway", "combined", "engine_size"]
            cfg["var"] = _widget(st.selectbox, "Değişken", num, "var", D["var"], format_func=hy.label)
            # DÜZELTME (Arayüz Madde 6): pandas .mean() yerine elle yazılmış sc.mean() kullanılır
            st.caption(f"Örneklem ortalaması: {sc.mean(df[cfg['var']]):.3f}")
            cfg["mu0"] = _number("μ₀", "mu0", D["mu0"])
        elif kind == "z1":
            cols = ["transmission_group", "fuel_type", "class_group"]
            cfg["col"] = _widget(st.selectbox, "Kategorik değişken", cols, "col", D["col"], format_func=hy.label)
            vals = sorted(df[cfg["col"]].astype(str).unique())
            cfg["value"] = _widget(st.selectbox, "Başarı (ilgilenilen) kategori", vals, "value", D["value"])
            # sc.mean, True/False değerlerini 1/0 olarak ortalar → örneklem oranı (Arayüz Madde 6)
            st.caption(f"Örneklem oranı: {sc.mean(df[cfg['col']].astype(str) == cfg['value']):.4f}")
            cfg["p0"] = _number("p₀", "p0", D["p0"], min_value=0.001, max_value=0.999, step=0.01)
        elif kind == "t2":
            num = ["co2", "city", "highway", "combined", "engine_size"]
            cfg["var"] = _widget(st.selectbox, "Değişken", num, "var", D["var"], format_func=hy.label)
            gc = ["class_group", "transmission_group", "fuel_name"]
            cfg["group_col"] = _widget(st.selectbox, "Grup değişkeni", gc, "group_col", D["group_col"],
                                       format_func=hy.label)
            gv = sorted(df[cfg["group_col"]].astype(str).unique())
            cfg["g1"] = _widget(st.selectbox, "Grup 1", gv, "g1", D["g1"])
            cfg["g2"] = _widget(st.selectbox, "Grup 2", gv, "g2", D["g2"] if D["g2"] in gv else gv[min(1, len(gv) - 1)])
            cfg["var_mode"] = _widget(st.radio, "Varyans varsayımı", ["auto", "pooled", "welch"], "var_mode",
                                      D["var_mode"], horizontal=True,
                                      format_func={"auto": "F testine göre otomatik", "pooled": "Havuzlanmış",
                                                   "welch": "Welch"}.get)
            # DÜZELTME (Arayüz Madde 6): t2 için iki grubun gözlem sayısı ve ortalaması önizlemesi
            # (ör. Etanol (E85) seçilince grupta yalnızca 3 araç olduğu hemen görülür).
            g = df[cfg["group_col"]].astype(str)
            prev = []
            for i, name in ((1, cfg["g1"]), (2, cfg["g2"])):
                vals_ = df.loc[g == name, cfg["var"]].dropna()
                prev.append(f"Grup {i} ({name}): n{'₁' if i == 1 else '₂'} = {len(vals_)}"
                            + (f", ortalama = {sc.mean(vals_):.3f}" if len(vals_) else ""))
            st.caption("  |  ".join(prev))
        elif kind == "tp":
            num = ["city", "highway", "combined"]
            cfg["x"] = _widget(st.selectbox, "x (1. ölçüm)", num, "x", D["x"], format_func=hy.label)
            cfg["y"] = _widget(st.selectbox, "y (2. ölçüm)", num, "y", D["y"], format_func=hy.label)
            st.caption(f"Ortalama fark d̄ = {sc.mean(df[cfg['x']] - df[cfg['y']]):.3f}")
            cfg["d0"] = _number("d₀ (H₀ altındaki ortalama fark)", "d0", D["d0"], step=0.1)
        else:
            cols = ["fuel_type", "transmission_group"]
            cfg["col"] = _widget(st.selectbox, "Kategorik değişken", cols, "col", D["col"], format_func=hy.label)
            vals = sorted(df[cfg["col"]].astype(str).unique())
            cfg["value"] = _widget(st.selectbox, "Başarı kategorisi", vals, "value", D["value"])
            # DÜZELTME (Arayüz Madde 1 – Durum A): Oranı incelenen değişkenle AYNI özelliği taşıyan grup
            # değişkenleri (fuel_type ↔ fuel_name, transmission_group ↔ transmission_group) menüden çıkarılır.
            gc = [c for c in ["class_group", "transmission_group", "fuel_name"]
                  if not hy.overlapping(cfg["col"], c)]
            cfg["group_col"] = _widget(st.selectbox, "Grup değişkeni", gc, "group_col", D["group_col"],
                                       format_func=hy.label)
            gv = sorted(df[cfg["group_col"]].astype(str).unique())
            cfg["g1"] = _widget(st.selectbox, "Grup 1", gv, "g1", D["g1"])
            cfg["g2"] = _widget(st.selectbox, "Grup 2", gv, "g2", D["g2"] if D["g2"] in gv else gv[min(1, len(gv) - 1)])
            # DÜZELTME (Arayüz Madde 6): z2 için iki grubun gözlem sayısı ve örneklem oranı önizlemesi
            g = df[cfg["group_col"]].astype(str)
            s = df[cfg["col"]].astype(str)
            prev = []
            for i, name in ((1, cfg["g1"]), (2, cfg["g2"])):
                m = g == name
                prev.append(f"Grup {i} ({name}): n{'₁' if i == 1 else '₂'} = {int(m.sum())}"
                            + (f", oran = {sc.mean(s[m] == cfg['value']):.4f}" if m.any() else ""))
            st.caption("  |  ".join(prev))
        cfg["tail"] = _widget(st.radio, "Test yönü", tails, "tail", D["tail"], format_func=tail_fmt, horizontal=True)

    # DÜZELTME (Arayüz Madde 2): Parametre kutusu kapalıyken varsayılandan sapıldığı fark edilmiyordu.
    # Herhangi bir parametre hy.DEFAULTS'tan farklıysa belirgin bir bilgi çubuğu ve tek tıkla
    # varsayılan araştırma sorusuna dönen "Varsayılanlara dön" butonu gösterilir.
    changed = [k for k in cfg if cfg[k] != D[k]]
    if changed:
        c_info, c_btn = st.columns([4, 1])
        c_info.info("Özel parametrelerle görüntülüyorsunuz (varsayılandan farklı: "
                    + ", ".join(f"{k} = {cfg[k]}" for k in changed) + ").")
        c_btn.button("Varsayılanlara dön", on_click=_reset, width="stretch")

    # DÜZELTME (Orta Madde 7): Kullanıcı bağımsız iki örneklem testlerinde (t2, z2) aynı grubu iki kez
    # seçebiliyordu (grup kendisiyle karşılaştırılıp t = 0 çıkıyordu); eşleştirilmiş testte (tp) ise
    # x ve y aynı değişken seçildiğinde tüm farklar 0 olup s_d = 0 → ZeroDivisionError oluşuyordu.
    # Test çalıştırılmadan önce seçimler kontrol edilir; hatalıysa st.warning ile açıklayıcı bir
    # uyarı gösterilir ve st.stop() ile sayfanın geri kalanı çizilmez.
    if kind in ("t2", "z2") and cfg["g1"] == cfg["g2"]:
        st.warning("Lütfen birbirinden farklı iki grup seçin: Grup 1 ve Grup 2 aynı olduğunda bir grup "
                   "kendisiyle karşılaştırılmış olur ve test anlamsızdır.")
        st.stop()
    if kind == "tp" and cfg["x"] == cfg["y"]:
        st.warning("Lütfen birbirinden farklı iki ölçüm seçin: x ve y aynı değişken olduğunda tüm farklar 0 "
                   "olur, farkların standart sapması 0 çıkar ve t istatistiği hesaplanamaz.")
        st.stop()

    try:
        out = hy.run(kind, df, cfg)
    except hy.TestNotApplicable as e:
        # DÜZELTME (Arayüz Madde 1): Önceden 38 kombinasyonda ham "float division by zero" hatası
        # basılıyordu. Artık testin NEDEN uygulanamadığı istatistiksel bir açıklamayla gösterilir.
        st.warning(f"**Bu seçimle test uygulanamıyor.** {e}")
        st.stop()
    except Exception as e:  # noqa: BLE001
        st.error(f"Test çalıştırılamadı (grup/kategori seçimlerini kontrol edin): {e}")
        st.stop()
    res = out["res"]
    sym = "t" if res["dist"] == "t" else "z"

    # -----------------------------------------------------------------------
    # YENİ (açıklayıcı anlatım): Araştırma sorusu sayfanın en üstünde büyük ve renkli bir kutuda,
    # hemen altında testte kullanılan veri seti değişkenlerinin ne anlama geldiği gösterilir.
    # -----------------------------------------------------------------------
    st.subheader("1. Araştırma sorusu")
    st.info(f"#### {out['question']}")
    st.markdown("**Bu testte kullanılan değişkenler ve anlamları**")
    st.dataframe(pd.DataFrame(out["variables"]), hide_index=True, width="stretch")

    # YENİ: Hipotezler hem sembolik hem günlük dille; test yönünün anlamı da açıklanır
    st.subheader("2–3. Hipotezler ve test yönü")
    c_h0, c_h1 = st.columns(2)
    with c_h0.container(border=True):
        st.markdown(f"**H₀ – Sıfır hipotezi (\"fark / etki yok\")**\n\n### {out['h0'].replace('H₀: ', '')}\n\n"
                    f"Günlük dille: *{out['h0_text']}.*")
    with c_h1.container(border=True):
        st.markdown(f"**H₁ – Alternatif hipotez (araştırmacının iddiası)**\n\n### {out['h1'].replace('H₁: ', '')}\n\n"
                    f"Günlük dille: *{out['h1_text']}.*")
    st.markdown(f"**Test yönü: {out['tail_text']}.** {hy.TAIL_EXPLAIN[res['tail']]}")

    st.subheader("4. Test seçimi ve gerekçesi")
    st.markdown(f"**{res['test']}** – {out['why']}")
    st.subheader("5. Varsayımların incelenmesi")
    for name, txt in out["assumptions"]:
        st.markdown(f"- **{name}:** {txt}")
    show(pl.assumption_plot(out["plot_data"]))

    st.subheader("6. Anlamlılık düzeyi")
    alpha = st.select_slider("Grafik için α", options=list(sc.ALPHAS), value=0.05, key="alpha_slider")
    st.markdown("**α (anlamlılık düzeyi)**, H₀ aslında doğruyken onu yanlışlıkla reddetme olasılığıdır "
                "(I. tip hata). Ana karar α = 0,05 ile verilir; ayrıca 0,01 ve 0,10 düzeyleri karşılaştırılır "
                "(bkz. adım 10).")

    st.subheader("7. Test istatistiğinin hesaplanması")
    st.markdown(f"Formül: `{res['formula']}`")
    # YENİ: Formüldeki her sembolün bu testteki anlamı (önceden yalnızca "Büyüklük | Değer" vardı)
    st.markdown("**Formüldeki semboller ve anlamları**")
    st.dataframe(pd.DataFrame(out["symbols"]), hide_index=True, width="stretch")
    st.markdown(f"### {sym} = {res['stat']:.4f}")
    st.caption(f"Yorum: örneklemden elde edilen sonuç, H₀'ın öngördüğü değerden yaklaşık {abs(res['stat']):.2f} "
               f"standart hata {'yukarıdadır' if res['stat'] > 0 else 'aşağıdadır'}. {sym} değeri 0'dan uzaklaştıkça "
               "H₀ aleyhine kanıt güçlenir.")

    st.subheader("8. Kritik değerler ve ret bölgesi")
    crit = sc.critical_values(alpha, res["dist"], res["tail"], res.get("df"))
    st.markdown(f"α = {alpha} için kritik değer(ler): **{', '.join(f'{c:.4f}' for c in crit)}**  \n"
                f"Ret bölgesi: **{sc.rejection_text(crit, res['tail'], sym)}**  \n"
                f"Kritik değer, ret bölgesinin sınırıdır: {sym} bu bölgeye düşerse H₀ reddedilir.")

    st.subheader("9. p-değeri")
    st.markdown(f"**p = {sc.fmt_p(res['p'])}**" + ("  (p-değeri bilgisayarın hesaplayabileceği en küçük değerden de küçüktür; pratikte 0)" if res['p'] < 1e-16 else ""))
    st.caption("p-değeri: H₀ doğru olsaydı, en az bu kadar uç bir test istatistiği gözleme olasılığı. "
               "p < α ise H₀ reddedilir.")

    # DÜZELTME (Arayüz Madde 7): Grafiğin hemen üstünde seçili α için 4'lü karar kartı (st.metric).
    # α kaydırıcısı oynatıldığında kritik değer ve kararın değişimi tek bakışta görülür.
    row = next(r for r in res["alpha_table"] if r["α"] == alpha)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Test istatistiği", f"{sym} = {res['stat']:.4f}")
    m2.metric(f"Kritik değer (α = {alpha})", row["Kritik değer(ler)"])
    m3.metric("p-değeri", sc.fmt_p(res["p"]))
    m4.metric(f"Karar (α = {alpha})", "H₀ reddedilir" if row["reject"] else "H₀ reddedilemez")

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

    # YENİ (açıklayıcı anlatım): Sonuç artık yorum maddelerinin arasında kaybolmuyor. Araştırma
    # sorusu tekrar yazılır ve EVET / HAYIR yanıtı renkli bir kutuda (H₀ reddedildiyse yeşil,
    # reddedilemediyse turuncu) sayısal özetle birlikte gösterilir; ayrıntılar altında listelenir.
    st.subheader("11. Sonuç ve yorum")
    con = out["conclusion"]
    box = st.success if con["reject"] else st.warning
    box(f"**Soru:** {out['question']}\n\n### {con['headline']}\n\n{con['text']}\n\n**Sayısal özet:** {con['effect']}")
    st.markdown("**Ayrıntılı yorum**")
    for line in out["interpretation"]:
        st.markdown(f"- {line}")


# ---------------------------------------------------------------------------
# 4. Özet
# ---------------------------------------------------------------------------
else:
    st.title("Özet: 5 test, 3 anlamlılık düzeyi")
    # DÜZELTME (Orta Madde 5 / Yönerge Bölüm 7): Bu sayfa önceden yalnızca karar tablosunu
    # gösteriyordu; 5 testi α = 0,01 / 0,05 / 0,10 düzeylerinde karşılaştıran bir yorum yoktu.
    # Tablo ve yorum artık hy.alpha_comparison() ortak fonksiyonundan gelir (run_all.py'deki
    # D bölümü de aynı fonksiyonu kullanır). Tabloda her α hücresinde karar + kritik değer yer alır.
    # Sonuç önbellekli summary() fonksiyonundan alınır (sol paneldeki CSV indirme butonuyla aynı veri).
    rows, lines = summary(file_bytes)
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    st.subheader("Anlamlılık düzeyinin etkisi – karşılaştırmalı yorum")
    for line in lines:
        st.markdown(f"- {line}")
    st.markdown("Bu tablo `python run_all.py` komutuyla `outputs/` klasörüne de kaydedilir.")
