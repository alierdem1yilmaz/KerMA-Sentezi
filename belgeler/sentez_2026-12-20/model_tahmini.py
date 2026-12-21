"""20 Aralık 2026 sentezi: gerçekleşen koşullarla model tahmini (TNBS hedefi).

Üç senaryo:
  P     — ekleme boyunca pH korundu (her porsiyondan sonra NaOH); modelde ceza yok (η = 1).
  B     — pH yalnız başta ayarlandı; modelin cezası bütün asit yüküne uygulanır (alt sınır).
  NaOH  — modelin kendi B cezası, yalnız ekleme bittiğinde NÖTRLENMEMİŞ kalan asit yüküne uygulanır.
          Kalan asit, ph_tampon_analizi.py'deki asit-baz dengesinden gelir (damla 30-40 µL).
          Bu, kerma_model.py'yi değiştirmez; modelin girdisine (asit_yuku_orani) kalan yük verilir.

Çalıştırma (proje kökünden):
    .venv/bin/python belgeler/sentez_2026-12-20/model_tahmini.py
"""
import sys
from pathlib import Path

import pandas as pd

PROJE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJE))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kerma_model as km                     # noqa: E402
import ph_tampon_analizi as pta              # noqa: E402

CIKTI = PROJE / "sonuclar" / "sentez_2026-12-20"
SURE_SA = 3.27          # 11:32 → 14:48 (ekleme 16 dk + 3 sa)
GERCEK = [("Koşul 1", "K1", 0.432), ("Koşul 2", "K2", 0.490), ("Koşul 4", "K4", 0.590)]


def model_kur():
    veri = PROJE / "cikti"
    sentez = km.csv_oku(veri / km.DOSYA_SENTEZ)
    hidrojel = km.csv_oku(veri / km.DOSYA_HIDROJEL)
    hedefler = km.csv_oku(veri / km.DOSYA_HEDEFLER)
    lit = km.literatur_oncullerini_kur(km.csv_oku(veri / km.DOSYA_LITERATUR), sentez)
    kendi, notlar = km.kendi_veriyi_oku(PROJE / "kendi_veri" / "KerMA_L_satirlari.csv", "TNBS")
    esikler = km.kriter_esikleri(hedefler)
    kat = km.verileri_kategorile(sentez, kendi, hidrojel, hedefler, "TNBS", notlar)
    bicim = km.ortak_bicim_uydur(kat.gorevler)
    s3 = kat.gorevler["S3 jelatin/DPBS/NMR"]
    s3_oz = km.gorev_ozellikleri(s3)
    s3_gsr, _ = km.gorev_gsr_uydur(s3, s3_oz)
    s3_param = km.gorev_gsr_parametreleri(s3_gsr, s3_oz)
    destek = kat.destekleyici[~kat.destekleyici["id"].isin(list(km.DESTEKLEYICI_HARIC))].reset_index(drop=True)
    return km.kerma_modeli_kur(kat.egitim, destek, bicim, s3_param, lit).model, esikler


def kalan_asit_yukleri():
    """Koşul başına kalan asit yükü (asit mM / tampon mM), damla 30 / 35 / 40 µL."""
    kayit = pd.read_csv(pta.VERI)
    denge = pta.denge_tablosu(kayit).set_index("kosul")
    tampon_mmol = pta.TAMPON_M * pta.V_ML
    yuk = {}
    for k in denge.index:
        yuk[k] = {ad: max(denge.loc[k, f"kalan_mmol_{ad}"], 0.0) / tampon_mmol for ad in pta.DAMLA_UL}
    # Koşul 1'in NaOH kaydı eksik (10,80 olayı + 11:34): eğriden hesaplanan NaOH bütün asidi karşılıyor
    yuk["K1"] = {ad: 0.0 for ad in pta.DAMLA_UL}
    return yuk


def main():
    model, esikler = model_kur()
    yuk = kalan_asit_yukleri()
    satirlar, adlar = [], []
    for ad, kod, x in GERCEK:
        temel = {"reaktif_ml_g": x, "ph": 9.25, "sicaklik_c": 50.0, "sure_saat": SURE_SA,
                 "protein_yuzde": 5.0, "tampon_M": 0.25}
        satirlar += [dict(temel, ph_kontrol_kod="P"), dict(temel, ph_kontrol_kod="B")]
        adlar += [(ad, "P", None), (ad, "B", None)]
        for d in ("alt", "orta", "ust"):
            satirlar.append(dict(temel, ph_kontrol_kod="B", asit_yuku_orani=yuk[kod][d]))
            adlar.append((ad, "NaOH", d))
    df = km.kosul_tablosu(satirlar)
    if "asit_yuku_orani" in df:
        for i, s in enumerate(satirlar):
            if "asit_yuku_orani" in s:
                df.loc[df.index[i], "asit_yuku_orani"] = s["asit_yuku_orani"]
    t = km.tahmin_et(model, df, esikler.derece)
    t.insert(0, "kosul", [a[0] for a in adlar])
    t.insert(1, "senaryo", [a[1] for a in adlar])
    t.insert(2, "damla", [a[2] for a in adlar])
    CIKTI.mkdir(parents=True, exist_ok=True)
    sutun = ["kosul", "senaryo", "damla", "reaktif_ml_g", "ph_kontrol_kod", "asit_yuku_orani",
             "mu", "sd_ortalama", "sd_parti", "alt_%95", "ust_%95", "P_derece_esik"]
    t[sutun].to_csv(CIKTI / "model_tahmini.csv", index=False, float_format="%.3f")
    pd.set_option("display.width", 200)
    print(t[sutun].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
