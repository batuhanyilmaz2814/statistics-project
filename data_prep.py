"""
data_prep.py
------------
Natural Resources Canada "2026 Fuel Consumption Ratings" CSV dosyasını okur,
sütun adlarını standartlaştırır ve ön işleme adımlarını uygular.

Kaynak: https://open.canada.ca/data/en/dataset/98f1a129-f628-4ce4-b24d-6f16bf24dd64/resource/9df1b18d-d036-4783-a61c-99f1f75b3ac5
"""

import csv
import io
import os

import pandas as pd

DATA_URL = ("https://open.canada.ca/data/en/dataset/98f1a129-f628-4ce4-b24d-6f16bf24dd64/"
            "resource/9df1b18d-d036-4783-a61c-99f1f75b3ac5")
DEFAULT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "data", "my2026-fuel-consumption-ratings.csv")

# Standart ad -> (Türkçe etiket, değişken türü)
VARIABLES = {
    "model_year": ("Model yılı", "Kategorik (sabit: 2026)"),
    "make": ("Marka", "Kategorik (nominal)"),
    "model": ("Model", "Kategorik (nominal)"),
    "vehicle_class": ("Araç sınıfı", "Kategorik (nominal)"),
    "engine_size": ("Motor hacmi (L)", "Nicel (sürekli)"),
    "cylinders": ("Silindir sayısı", "Nicel (kesikli)"),
    "transmission": ("Şanzıman kodu", "Kategorik (nominal)"),
    "fuel_type": ("Yakıt tipi", "Kategorik (nominal)"),
    "city": ("Şehir içi tüketim (L/100 km)", "Nicel (sürekli)"),
    "highway": ("Otoyol tüketimi (L/100 km)", "Nicel (sürekli)"),
    "combined": ("Karma tüketim (L/100 km)", "Nicel (sürekli)"),
    # DÜZELTME (PROJE_ANALIZI.md, 6.2 Madde 4): mpg ve CO2 fiziksel olarak sürekli büyüklüklerdir;
    # tabloda yalnızca tam sayıya yuvarlandıkları için "kesikli" görünürler. Ölçüm kuramına uygun etiket:
    "combined_mpg": ("Karma tüketim (mpg)", "Nicel (sürekli – tam sayıya yuvarlanmış)"),
    "co2": ("CO2 emisyonu (g/km)", "Nicel (sürekli – tam sayıya yuvarlanmış)"),
    "co2_rating": ("CO2 puanı (1-10)", "Kategorik (sıralı)"),
    "smog_rating": ("Smog puanı (1-10)", "Kategorik (sıralı)"),
    # türetilmiş
    "transmission_group": ("Şanzıman grubu", "Kategorik (ikili) – türetilmiş"),
    "class_group": ("Araç grubu", "Kategorik (nominal) – türetilmiş"),
    "fuel_name": ("Yakıt adı", "Kategorik (nominal) – türetilmiş"),
    # DÜZELTME (PROJE_ANALIZI.md, Orta Madde 3): prepare() içinde türetilen ve Test 4'ün
    # (bağımlı t-testi) ana değişkeni olan fark serisi sözlükte tanımlı değildi. Bu yüzden
    # arayüzdeki "Değişkenler ve türleri" tablosunda görünmüyor, app.py geçici bir
    # VARIABLES.get(...) yamasına ihtiyaç duyuyor, run_all.py ise etiketini bulamıyordu.
    # Eklenince variable_table(), app.py ve run_all.py etiketi doğrudan buradan alır.
    "city_minus_highway": ("Şehir − otoyol farkı (L/100 km)", "Nicel (sürekli) – türetilmiş"),
}

# YENİ (açıklayıcı anlatım): Her değişkenin NE ÖLÇTÜĞÜNÜN günlük dille açıklaması.
# Arayüzdeki "Değişkenler ve türleri" tablosunda ve hipotez testi ekranındaki
# "Bu testte kullanılan değişkenler" tablosunda (hypotheses._variable_rows) gösterilir.
DESCRIPTIONS = {
    "model_year": "Aracın model yılı; bu veri setindeki tüm araçlar 2026 modeldir.",
    "make": "Aracı üreten firma (ör. Toyota, Ford, BMW).",
    "model": "Aracın model adı; donanım paketi ve çekiş bilgisini de içerir (ör. 4MATIC, AWD, 4X4).",
    "vehicle_class": "Resmi araç sınıfı (ör. 'Sport utility vehicle: Small', 'Mid-size', 'Pickup truck: Standard').",
    "engine_size": "Motorun silindir hacmi (litre). Büyük hacim genellikle daha güçlü ve daha çok yakıt tüketen motor demektir.",
    "cylinders": "Motordaki silindir adedi (3, 4, 6, 8, 12 ...).",
    "transmission": "Şanzıman kodu: A = otomatik, AM = otomatikleştirilmiş manuel, AS = seçmeli otomatik, "
                    "AV = sürekli değişken (CVT), M = manuel; sondaki sayı vites sayısıdır.",
    "fuel_type": "Yakıt kodu: X = normal benzin, Z = premium benzin, D = dizel, E = E85 etanol.",
    "city": "Şehir içi sürüşte 100 km'de tüketilen yakıt (litre). Değer büyüdükçe araç daha çok yakıt tüketir.",
    "highway": "Otoyol sürüşünde 100 km'de tüketilen yakıt (litre).",
    "combined": "Karma tüketim: %55 şehir içi + %45 otoyol ağırlıklı ortalaması (L/100 km).",
    "combined_mpg": "Karma tüketimin mil/galon karşılığı; L/100 km'nin tersine, değer büyüdükçe araç daha az yakıt tüketir.",
    "co2": "Aracın 1 km yolda saldığı tahmini karbondioksit miktarı (gram). Yakıt tüketimiyle doğru orantılıdır.",
    "co2_rating": "CO2 emisyonuna göre verilen puan: 1 = en kötü (en çok CO2), 10 = en iyi.",
    "smog_rating": "Hava kirliliğine yol açan diğer egzoz gazlarına (NOx, partikül vb.) göre puan: 1 = en kötü, 10 = en iyi.",
    "transmission_group": "Şanzıman kodundan türetildi: M ile başlayanlar 'Manuel', A ile başlayanlar 'Otomatik'.",
    "class_group": "13 resmi araç sınıfı 4 ana gruba indirildi: SUV, Binek otomobil, Kamyonet (pickup), Diğer (minivan vb.).",
    "fuel_name": "Yakıt kodunun Türkçe adı (X → Normal benzin, Z → Premium benzin, D → Dizel, E → Etanol (E85)).",
    "city_minus_highway": "Her araç için şehir içi tüketim − otoyol tüketimi (L/100 km). Pozitif değer aracın "
                          "şehir içinde daha çok yakıt tükettiğini gösterir.",
}

NUMERIC_COLS = ["engine_size", "cylinders", "city", "highway", "combined",
                "combined_mpg", "co2", "co2_rating", "smog_rating"]

FUEL_NAMES = {"X": "Normal benzin", "Z": "Premium benzin", "D": "Dizel",
              "E": "Etanol (E85)", "N": "Doğal gaz", "B": "Elektrik", "Y": "Elektrik"}

CAR_CLASSES = ("compact", "mid-size", "full-size", "subcompact", "minicompact",
               "two-seater", "station wagon")


def _match(header):
    """Ham sütun başlığını standart ada eşler (İngilizce/Fransızca, tek/çift satırlı başlık)."""
    h = header.lower().replace("\n", " ").strip()
    if not h:
        return None
    if "smog" in h:
        return "smog_rating"
    if "co2" in h or "co₂" in h:
        if "rating" in h or "cote" in h or "note" in h:
            return "co2_rating"
        return "co2"
    if "mpg" in h or "mi/gal" in h:
        return "combined_mpg"
    if "city" in h or "ville" in h:
        return "city"
    if "hwy" in h or "highway" in h or "route" in h:
        return "highway"
    if ("comb" in h) and ("l/100" in h or "l / 100" in h):
        return "combined"
    if ("model" in h or "modèle" in h) and ("year" in h or "année" in h):
        return "model_year"
    if "make" in h or "marque" in h:
        return "make"
    if "model" in h or "modèle" in h:
        return "model"
    if "class" in h or "catégorie" in h or "categorie" in h:
        return "vehicle_class"
    if "engine" in h or "moteur" in h or "cylindrée" in h:
        return "engine_size"
    if "cylind" in h:
        return "cylinders"
    if "transm" in h:
        return "transmission"
    if ("fuel" in h or "carburant" in h) and "consum" not in h and "consom" not in h:
        return "fuel_type"
    return None


def _read_text(source):
    if hasattr(source, "read"):
        raw = source.read()
    else:
        with open(source, "rb") as f:
            raw = f.read()
    if isinstance(raw, str):
        return raw
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def load_raw(source=DEFAULT_PATH):
    """CSV'yi okur ve standart sütun adlı bir DataFrame döndürür (temizlik yapılmadan)."""
    text = _read_text(source)
    rows = list(csv.reader(io.StringIO(text)))
    rows = [r for r in rows if any(c.strip() for c in r)]

    # başlık satırını bul ("Make"/"Marque" içeren ilk satır)
    hdr_i = next(i for i, r in enumerate(rows)
                 if any(("make" in c.lower() or "marque" in c.lower()) for c in r))
    header = [c.strip() for c in rows[hdr_i]]
    start = hdr_i + 1

    # eski NRCan dosyalarında başlık iki satırdır (2. satır birimler) -> birleştir
    nxt = rows[start] if start < len(rows) else []
    def _is_num(s):
        try:
            float(s)
            return True
        except ValueError:
            return False
    if nxt and not _is_num(nxt[0].strip()) and not any(_is_num(c.strip()) for c in nxt[:6]):
        header = [f"{a} {b}".strip() for a, b in
                  zip(header + [""] * (len(nxt) - len(header)), nxt + [""] * (len(header) - len(nxt)))]
        start += 1

    names, seen = [], set()
    for h in header:
        std_name = _match(h)
        if std_name is None or std_name in seen:
            std_name = f"_extra_{len(names)}"
        seen.add(std_name)
        names.append(std_name)

    data = [r + [""] * (len(names) - len(r)) for r in rows[start:]]
    df = pd.DataFrame([r[:len(names)] for r in data], columns=names)
    df = df[[c for c in df.columns if not c.startswith("_extra_")]]

    required = ["vehicle_class", "transmission", "fuel_type", "city", "highway", "co2"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(
            f"CSV'de beklenen sütunlar bulunamadı: {missing}. Bulunan başlıklar: {header}")
    return df


def transmission_group(code):
    c = str(code).strip().upper()
    if c.startswith("M"):
        return "Manuel"
    if c.startswith("A"):
        return "Otomatik"
    return "Diğer"


def class_group(cls):
    c = str(cls).strip().lower()
    if "suv" in c or "sport utility" in c:
        return "SUV"
    if "pickup" in c:
        return "Kamyonet (pickup)"
    if any(k in c for k in CAR_CLASSES):
        return "Binek otomobil"
    return "Diğer (van, özel amaçlı)"


def prepare(source=DEFAULT_PATH):
    """
    Ön işleme adımları:
      1. Başlıkların standart adlara eşlenmesi
      2. Metin alanlarındaki boşlukların temizlenmesi
      3. Sayısal sütunların sayıya çevrilmesi
      4. Temel ölçümleri eksik satırların (dipnot vb.) atılması
      5. Tekrarlanan (birebir aynı) satırların atılması
      6. Türetilmiş değişkenler: şanzıman grubu, araç grubu, yakıt adı, şehir−otoyol farkı
    Dönüş: (temiz DataFrame, ön işleme raporu sözlüğü)
    """
    df = load_raw(source)
    report = {"ham_satir": len(df)}

    for c in df.columns:
        if c not in NUMERIC_COLS:
            df[c] = df[c].astype(str).str.strip()
    for c in NUMERIC_COLS:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c].astype(str).str.replace(",", ".").str.strip(),
                                  errors="coerce")

    before = len(df)
    df = df.dropna(subset=["city", "highway", "co2"])
    df = df[df["vehicle_class"].astype(str).str.len() > 0]
    report["eksik_atilan"] = before - len(df)

    before = len(df)
    df = df.drop_duplicates()
    report["tekrar_atilan"] = before - len(df)

    df["transmission_group"] = df["transmission"].map(transmission_group)
    df["class_group"] = df["vehicle_class"].map(class_group)
    df["fuel_name"] = df["fuel_type"].str.upper().map(FUEL_NAMES).fillna(df["fuel_type"])
    df["city_minus_highway"] = df["city"] - df["highway"]

    # Tutarlılık kontrolü: benzin/dizelde CO2 (g/km) ≈ 23–27 × karma tüketim (L/100 km).
    # Bu aralığın dışındaki satırlar SİLİNMEZ, yalnızca raporlanır (E85 yakıt hariç).
    if "combined" in df.columns:
        ratio = df["co2"] / df["combined"]
        bad = (df["fuel_type"].str.upper() != "E") & ((ratio < 20) | (ratio > 30))
        cols = [c for c in ["make", "model", "fuel_type", "combined", "co2"] if c in df.columns]
        report["tutarsiz_co2"] = df.loc[bad, cols].to_dict("records")

    df = df.reset_index(drop=True)
    report["temiz_satir"] = len(df)
    return df, report


def variable_table(df):
    rows = []
    for col, (label, kind) in VARIABLES.items():
        if col in df.columns:
            # YENİ: "Anlamı" sütunu eklendi (DESCRIPTIONS) – değişkenin ne ölçtüğü günlük dille anlatılır
            rows.append({"Sütun": col, "Açıklama": label, "Anlamı": DESCRIPTIONS.get(col, ""), "Tür": kind,
                         "Benzersiz değer": df[col].nunique()})
    return pd.DataFrame(rows)
