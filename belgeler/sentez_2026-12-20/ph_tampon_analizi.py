"""20 Aralık 2026 sentezi: NaOH damlaları ve tampon (pH) eğrisi.

Soru: aynı bir damla 5 M NaOH neden bazen pH'ı 0,1, bazen 0,6 birim yükseltti?
Yanıt (hocanın açıklaması): bir damlanın etkisi, o pH'taki titrasyon eğrisinin eğimine bağlıdır.
Eğim = 1 / tampon kapasitesi (β). Karbonat tamponu pKa2'ye (≈9,75) yaklaştıkça güçlenir, 8,0-8,5
bölgesinde zayıftır; bu yüzden aynı damla düşük pH'ta pH'ı çok, 9,2 dolayında az yükseltir.

Bu betik:
  1. 12,5 mL 0,25 M NaHCO3'ün 50 °C titrasyon eğrisini hesaplar (iyonik şiddet düzeltmeli),
  2. her NaOH düzeltmesi için eğrinin gerektirdiği bazı bulup kaydedilen damla sayısıyla karşılaştırır
     → damla başına hacim kayıtlardan çıkarılır (hocanın tahmini: 30-40 µL),
  3. her koşul için asit-baz dengesini kurar: MAA'nın vereceği asit, verilen NaOH, ekleme bittiğinde
     kalan asit ve bunun 3 saat sonunda pH'ı nereye indireceği.

Çalıştırma (proje kökünden):
    .venv/bin/python belgeler/sentez_2026-12-20/ph_tampon_analizi.py

Çıktılar: sonuclar/sentez_2026-12-20/ altına üç CSV (eğri, düzeltmeler, denge) ve ekrana özet.

Varsayımlar (hepsi açıkça burada):
  - Karbonik asit sabitleri 50 °C: pKa1 = 6,29, pKa2 = 10,17, pKw = 13,26 (ekleme_simulasyonu.py ile aynı).
  - Aktiflik düzeltmesi: Davies, A(50 °C) = 0,534, I = 0,3 M. pH metre H+ aktifliğini ölçer; diğer
    türler derişimle sayılır ("karışık" sabitler). I = 0,25-0,6 M aralığında düzeltme neredeyse sabittir
    (log γ1 ≈ −0,14), bu yüzden tek bir I yeterlidir. Sonuç: pKa2' ≈ 9,75, pKa1' ≈ 6,15.
  - Keratinin kendi tamponlaması (serbest tiyoller, pKa ≈ 8,3) bilinmiyor; temel hesap yalnız karbonat,
    duyarlılık için 0,4 mmol/g tiyol varsayımı ayrıca verilir.
  - Her MAA molekülü sonunda ≈2 proton verir: hidrolizde 2 metakrilik asit; amine eklenince 1 asit
    + amonyumun bıraktığı proton (pH 9'da lizinin ~%85'i protonlu). Amin miktarı MAA'nın %10'undan az
    olduğu için hata %2'nin altında.
  - Bir damla 5 M NaOH = 30-40 µL (hoca, 21 Aralık 2026); merkez değer 35 µL.
  - CO2 kaçışı hesaba katılmadı (pH > 8'de küçük; pH 6'ya inen Koşul 2'de önemli olabilir).
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import brentq

PROJE = Path(__file__).resolve().parents[2]
VERI = PROJE / "kendi_veri" / "sentez_2026-12-20_ph_kaydi.csv"
CIKTI = PROJE / "sonuclar" / "sentez_2026-12-20"

# ── Sabitler ─────────────────────────────────────────────────────────────────
PKA1, PKA2, PKW = 6.29, 10.17, 13.26     # 50 °C, termodinamik
A_DAVIES = 0.534                         # 50 °C
IYONIK_SIDDET = 0.3                      # M
V_ML = 12.5                              # tepkime hacmi
TAMPON_M = 0.25                          # NaHCO3
KERATIN_G = 0.625
MAA_MMOL_ML = 6.714
NAOH_M = 5.0
DAMLA_UL = {"alt": 30.0, "orta": 35.0, "ust": 40.0}
TIYOL_DUYARLILIK = 0.4                   # mmol/g, yalnız duyarlılık
PKA_TIYOL = 8.3


def log_gamma(z, I=IYONIK_SIDDET):
    s = np.sqrt(I)
    return -A_DAVIES * z * z * (s / (1 + s) - 0.3 * I)


def karisik_sabitler(aktiflik=True):
    if not aktiflik:
        return PKA1, PKA2, PKW
    g1, g2 = log_gamma(1), log_gamma(2)
    return PKA1 + g1, PKA2 + g2 - g1, PKW + g1


def baz_icerigi(ph, tiyol_mmol_g=0.0, aktiflik=True):
    """Çözeltinin o pH'taki proton alıcı eşdeğeri (mmol). İki pH arasındaki fark = gereken baz."""
    p1, p2, pw = karisik_sabitler(aktiflik)
    ct = TAMPON_M * V_ML                                  # toplam karbonat, mmol
    d = 1 + 10 ** (ph - p1) + 10 ** (2 * ph - p1 - p2)
    hco3 = 10 ** (ph - p1) / d
    co3 = 10 ** (2 * ph - p1 - p2) / d
    oh = 10 ** (ph - pw) * V_ML
    h = 10 ** (-ph) * V_ML
    tiyolat = tiyol_mmol_g * KERATIN_G / (1 + 10 ** (PKA_TIYOL - ph))
    return ct * (hco3 + 2 * co3) + oh - h + tiyolat


def gereken_baz(ph_once, ph_sonra, **kw):
    return baz_icerigi(ph_sonra, **kw) - baz_icerigi(ph_once, **kw)


def ph_bul(hedef_baz, **kw):
    """baz_icerigi(pH) = hedef_baz olan pH."""
    return brentq(lambda p: baz_icerigi(p, **kw) - hedef_baz, 2.0, 13.0, xtol=1e-6)


def bir_damla_etkisi(ph, damla_ul=DAMLA_UL["orta"], **kw):
    """Verilen pH'tan bir damlanın pH'ı ne kadar yükselttiği."""
    mmol = damla_ul * 1e-3 * NAOH_M
    return ph_bul(baz_icerigi(ph, **kw) + mmol, **kw) - ph


def egri_tablosu():
    """Titrasyon eğrisi: pH 7,0'dan başlayıp eklenen damla sayısına karşı pH."""
    satirlar = []
    q0 = baz_icerigi(7.0)
    for ph in np.round(np.arange(7.0, 10.81, 0.05), 2):
        satirlar.append({
            "ph": ph,
            "damla_35ul": (baz_icerigi(ph) - q0) / (DAMLA_UL["orta"] * 1e-3 * NAOH_M),
            "beta_mmol_ph": (baz_icerigi(ph + 0.005) - baz_icerigi(ph - 0.005)) / 0.01,
            "bir_damla_dph": bir_damla_etkisi(ph),
            "bir_damla_dph_30": bir_damla_etkisi(ph, DAMLA_UL["alt"]),
            "bir_damla_dph_40": bir_damla_etkisi(ph, DAMLA_UL["ust"]),
            "bir_damla_dph_tiyol": bir_damla_etkisi(ph, tiyol_mmol_g=TIYOL_DUYARLILIK),
        })
    return pd.DataFrame(satirlar)


def duzeltme_tablosu(kayit):
    d = kayit[(kayit.olay == "porsiyon") & kayit.ph_sonra.notna()
              & (kayit.ph_sonra != kayit.ph_olculen)].copy()
    d["gereken_mmol"] = [gereken_baz(a, b) for a, b in zip(d.ph_olculen, d.ph_sonra)]
    d["gereken_mmol_tiyol"] = [gereken_baz(a, b, tiyol_mmol_g=TIYOL_DUYARLILIK)
                               for a, b in zip(d.ph_olculen, d.ph_sonra)]
    d["gereken_ul"] = d.gereken_mmol / NAOH_M * 1e3
    d["beklenen_damla_35"] = d.gereken_ul / DAMLA_UL["orta"]
    d["damla_basi_ul"] = d.gereken_ul / d.naoh_damla
    d["damla_basi_ul_tiyol"] = d.gereken_mmol_tiyol / NAOH_M * 1e3 / d.naoh_damla
    d["dph_damla_basi"] = (d.ph_sonra - d.ph_olculen) / d.naoh_damla
    return d


def denge_tablosu(kayit):
    """Koşul başına asit-baz dengesi (ekleme süresi + 3 saatlik tepkime)."""
    satirlar = []
    for k, g in kayit.groupby("kosul"):
        bas = g[g.olay == "baslangic"].iloc[0]
        por = g[g.olay == "porsiyon"]
        son = por.iloc[-1]
        dur = g[g.olay == "durdurma"]
        maa_ul = por.maa_ul.sum()
        asit = 2 * maa_ul * 1e-3 * MAA_MMOL_ML
        damla = por.naoh_damla.fillna(0).sum()
        eksik = bool(((por.ph_sonra.notna()) & (por.naoh_damla.isna())).any())
        ph_son = son.ph_sonra if pd.notna(son.ph_sonra) else son.ph_olculen
        tampon_degisim = baz_icerigi(bas.ph_olculen) - baz_icerigi(ph_son)
        s = {"kosul": k, "maa_ul": maa_ul, "asit_potansiyel_mmol": asit, "naoh_damla": damla,
             "naoh_kaydi_eksik": eksik, "ph_baslangic": bas.ph_olculen, "ph_ekleme_sonu": ph_son}
        for ad, v in DAMLA_UL.items():
            naoh = damla * v * 1e-3 * NAOH_M
            salinan = naoh + tampon_degisim
            kalan = asit - salinan
            s[f"naoh_mmol_{ad}"] = naoh
            s[f"salinan_yuzde_{ad}"] = 100 * salinan / asit
            s[f"kalan_mmol_{ad}"] = kalan
            s[f"beklenen_son_ph_{ad}"] = ph_bul(baz_icerigi(ph_son) - kalan) if kalan > 0 else ph_son
        s["olculen_son_ph"] = dur.ph_olculen.iloc[0] if len(dur) else np.nan
        satirlar.append(s)
    return pd.DataFrame(satirlar)


def k1_asiri_baz(kayit):
    """Koşul 1, 11:38: '1 damla' ile 8,74 → 10,80. Eğrinin gerektirdiği baz ve sonraki düşüş."""
    gerek = gereken_baz(8.74, 10.80)
    # 10,80'den sonraki dört 36 µL porsiyonun (11:40-11:44) en çok verebileceği asit
    dort_porsiyon_asit = 2 * 4 * 36e-3 * MAA_MMOL_ML
    tuketilen = gereken_baz(8.89, 10.80)
    return {"gereken_mmol": gerek, "gereken_ul": gerek / NAOH_M * 1e3,
            "damla_esdegeri_35": gerek / NAOH_M * 1e3 / DAMLA_UL["orta"],
            "sonraki_dusus_icin_asit_mmol": tuketilen, "dort_porsiyon_en_cok_asit_mmol": dort_porsiyon_asit}


def main():
    kayit = pd.read_csv(VERI)
    CIKTI.mkdir(parents=True, exist_ok=True)
    p1, p2, _ = karisik_sabitler()
    print(f"Karışık sabitler (50 °C, I = {IYONIK_SIDDET} M): pKa1' = {p1:.2f}, pKa2' = {p2:.2f}")

    egri = egri_tablosu()
    egri.to_csv(CIKTI / "titrasyon_egrisi.csv", index=False, float_format="%.4f")
    print("\nBir damlanın (35 µL) etkisi, başlangıç pH'ına göre:")
    for ph in (7.6, 8.0, 8.2, 8.5, 8.8, 9.0, 9.2, 9.5):
        r = egri.loc[(egri.ph - ph).abs().idxmin()]
        print(f"  pH {ph:.1f}: +{r.bir_damla_dph:.2f} (30-40 µL: +{r.bir_damla_dph_30:.2f} … "
              f"+{r.bir_damla_dph_40:.2f}; tiyollü +{r.bir_damla_dph_tiyol:.2f}), β = {r.beta_mmol_ph:.2f} mmol/pH")

    duz = duzeltme_tablosu(kayit)
    duz.to_csv(CIKTI / "naoh_duzeltmeleri.csv", index=False, float_format="%.4f")
    # damla sayısı yazılmış ve pH 10'un altında kalmış düzeltmeler
    normal = duz[(duz.naoh_damla > 0) & (duz.ph_sonra < 10)]
    for k, g in normal.groupby("kosul"):
        print(f"  {k}: {len(g)} düzeltme, {g.naoh_damla.sum():.0f} damla → damla başına "
              f"{g.gereken_ul.sum() / g.naoh_damla.sum():.0f} µL")
    toplu = normal.gereken_ul.sum() / normal.naoh_damla.sum()
    toplu_t = (normal.gereken_mmol_tiyol.sum() / NAOH_M * 1e3) / normal.naoh_damla.sum()
    q25, q50, q75 = np.percentile(normal.damla_basi_ul, [25, 50, 75])
    print(f"\nKayıtlardan çıkan damla hacmi ({len(normal)} düzeltme, 10,80 hariç): "
          f"ortanca {q50:.0f} µL (çeyrekler {q25:.0f}-{q75:.0f}), toplu {toplu:.0f} µL; "
          f"tiyol varsayımıyla toplu {toplu_t:.0f} µL")
    print(f"Aktiflik düzeltmesi olmadan toplu: "
          f"{sum(gereken_baz(a, b, aktiflik=False) for a, b in zip(normal.ph_olculen, normal.ph_sonra)) / NAOH_M * 1e3 / normal.naoh_damla.sum():.0f} µL")

    k1 = k1_asiri_baz(kayit)
    print(f"\nKoşul 1, 11:38 (8,74 → 10,80): eğri {k1['gereken_ul']:.0f} µL ister "
          f"(≈{k1['damla_esdegeri_35']:.0f} damla). Sonraki 10,80 → 8,89 düşüşü "
          f"{k1['sonraki_dusus_icin_asit_mmol']:.2f} mmol asit ister; dört porsiyon en çok "
          f"{k1['dort_porsiyon_en_cok_asit_mmol']:.2f} mmol verebilir.")

    # Koşul 1'de kaydedilen damla sayısı eksik: NaOH'u eğriden hesapla
    k1d = duz[duz.kosul == "K1"]
    k1_naoh = k1d.gereken_mmol.sum()
    k1_asit = 2 * kayit[(kayit.kosul == "K1") & (kayit.olay == "porsiyon")].maa_ul.sum() * 1e-3 * MAA_MMOL_ML
    k1_kalan = k1_asit - k1_naoh - (baz_icerigi(9.20) - baz_icerigi(9.33))
    print(f"Koşul 1, eğriden NaOH: {k1_naoh:.2f} mmol ({k1_naoh / NAOH_M * 1e3:.0f} µL, kayıtta 4 damla ≈ 140 µL); "
          f"kalan asit {k1_kalan:.2f} mmol → 3 sa sonra beklenen pH {ph_bul(baz_icerigi(9.33) - k1_kalan):.2f}, ölçülen 8,36")

    # Koşul 2, 11:59: tek bir 40 µL porsiyondan sonra 9,12 → 7,56
    k2_gerek = gereken_baz(7.56, 9.12)
    print(f"Koşul 2, 11:59: 9,12 → 7,56 düşüşü {k2_gerek:.2f} mmol asit ister; 40 µL MAA en çok "
          f"{2 * 40e-3 * MAA_MMOL_ML:.2f} mmol verir (anında ve tamamen hidroliz olsa bile).")

    denge = denge_tablosu(kayit)
    denge.to_csv(CIKTI / "asit_baz_dengesi.csv", index=False, float_format="%.4f")
    print("\nAsit-baz dengesi (damla 30 / 35 / 40 µL):")
    for _, r in denge.iterrows():
        print(f"  {r.kosul}: MAA {r.maa_ul:.0f} µL → asit {r.asit_potansiyel_mmol:.2f} mmol; NaOH {r.naoh_damla:.0f} damla"
              f"{' (kayıt eksik)' if r.naoh_kaydi_eksik else ''} = {r.naoh_mmol_alt:.2f}/{r.naoh_mmol_orta:.2f}/{r.naoh_mmol_ust:.2f} mmol; "
              f"eklemede salınan %{r.salinan_yuzde_alt:.0f}/{r.salinan_yuzde_orta:.0f}/{r.salinan_yuzde_ust:.0f}; "
              f"kalan {r.kalan_mmol_orta:.2f} mmol → 3 sa sonra beklenen pH {r.beklenen_son_ph_ust:.2f}-{r.beklenen_son_ph_alt:.2f}, "
              f"ölçülen {r.olculen_son_ph}")


if __name__ == "__main__":
    main()
