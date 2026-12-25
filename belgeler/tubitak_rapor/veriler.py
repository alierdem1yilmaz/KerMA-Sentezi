"""Araştırma raporunun bütün sayıları → rapor_verileri.json.

Hiçbir sayı elle yazılmaz: modeller (kerma_model.py, keratin_model.py) ve 20 Aralık analizleri
(belgeler/sentez_2026-12-20/) burada yeniden çalıştırılır ya da çıktıları okunur. Bilinen değerler
(Sonuçlar PDF'leri ve 20 Aralık raporu) KONTROL listesiyle sınanır; biri tutmazsa betik durur.

Çalıştırma (proje kökünden):
    .venv/bin/python belgeler/tubitak_rapor/veriler.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from ortak import (AKDAG, EKSTRAKSIYON_PROTOKOL, GERCEK_KOSULLAR, KENDI_EKSTRAKSIYON, KERATIN_G,
                   LSISTEIN_VARSAYILAN_M, PROJE, SURE_SA, UYGULANAN_YUN_G, YUN_VARSAYIM_G, Yollar)
import kerma_model as km            # noqa: E402
import keratin_model as kmk         # noqa: E402
import ph_tampon_analizi as pta     # noqa: E402
import girdileri_isle as gi         # noqa: E402

SONUC_20ARA = PROJE / "sonuclar" / "sentez_2026-12-20"
TASARIM = PROJE / "belgeler" / "tasarim_4kosul"
ESIK_P = 0.95


# ── yardımcılar ──────────────────────────────────────────────────────────────
def temiz(o):
    """JSON için: numpy → Python, NaN/inf → None."""
    if isinstance(o, dict):
        return {str(k): temiz(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [temiz(v) for v in o]
    if isinstance(o, (np.floating, float)):
        f = float(o)
        return None if (math.isnan(f) or math.isinf(f)) else f
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, np.ndarray):
        return temiz(o.tolist())
    if isinstance(o, pd.DataFrame):
        return temiz(o.to_dict("records"))
    return o


class Kontrol:
    def __init__(self):
        self.satirlar = []

    def __call__(self, ad, deger, beklenen, tol):
        ok = deger is not None and abs(float(deger) - float(beklenen)) <= tol
        self.satirlar.append({"ad": ad, "deger": float(deger), "beklenen": beklenen, "tol": tol, "ok": bool(ok)})
        return ok

    def bitir(self):
        kotu = [s for s in self.satirlar if not s["ok"]]
        for s in self.satirlar:
            print(f"  {'✓' if s['ok'] else '✗'} {s['ad']}: {s['deger']:.3f} (beklenen {s['beklenen']} ± {s['tol']})")
        if kotu:
            raise SystemExit(f"{len(kotu)} kontrol tutmadı; rapor üretilmedi. Yukarıdaki ✗ satırlarına bakın.")


# ── KerMA GSR kurulumu (kerma_model.calistir ile aynı adımlar) ───────────────
def gsr_kur(yontem: str, l_csv: Path | None):
    veri = km.VARSAYILAN_VERI_KLASORU
    sentez = km.csv_oku(veri / km.DOSYA_SENTEZ)
    hidrojel = km.csv_oku(veri / km.DOSYA_HIDROJEL)
    hedefler = km.csv_oku(veri / km.DOSYA_HEDEFLER)
    lit = km.literatur_oncullerini_kur(km.csv_oku(veri / km.DOSYA_LITERATUR), sentez)
    if l_csv is not None and l_csv.exists():
        kendi, notlar = km.kendi_veriyi_oku(l_csv, yontem)
        l_ham = km.csv_oku(l_csv)
    else:
        kendi, notlar, l_ham = pd.DataFrame(), [], pd.DataFrame()
    esikler = km.kriter_esikleri(hedefler)
    q, _ = km.q_verisini_oku(km.VARSAYILAN_Q_VERI)
    ab = km.asama_b_kur(q, l_ham, yontem, esikler, hidrojel)
    kat = km.verileri_kategorile(sentez, kendi, hidrojel, hedefler, yontem, notlar)
    bicim = km.ortak_bicim_uydur(kat.gorevler)
    s3 = kat.gorevler["S3 jelatin/DPBS/NMR"]
    oz = km.gorev_ozellikleri(s3)
    g, _ = km.gorev_gsr_uydur(s3, oz)
    s3p = km.gorev_gsr_parametreleri(g, oz)
    haric = km.DESTEKLEYICI_HARIC
    destek = kat.destekleyici[~kat.destekleyici["id"].isin(kat.egitim["id"] if len(kat.egitim) else [])]
    destek = destek[~destek["id"].isin(list(haric))].reset_index(drop=True)
    egitim = kat.egitim[~kat.egitim["id"].isin(list(haric))].reset_index(drop=True) if len(kat.egitim) \
        else kat.egitim
    cikan = kat.kayit["id"].isin(list(haric)) & kat.kayit["kategori"].isin(["destekleyici (öncül)", "eğitim"])
    kat.kayit.loc[cikan, "kategori"] = "dışarıda (öncülden çıkarıldı)"
    taban = km.kerma_modeli_kur(egitim, destek, bicim, s3p, lit)
    stres = km.stres_testi_kur(egitim, destek, bicim, s3p, lit, q, esikler.basma_kPa)
    return dict(sentez=sentez, lit=lit, esikler=esikler, ab=ab, kat=kat, bicim=bicim, s3=s3, s3_oz=oz,
                s3p=s3p, destek=destek, egitim=egitim, taban=taban, stres=stres, esik=esikler.derece)


def tahmin(G, satirlar, model=None):
    model = model or G["taban"].model
    t = km.tahmin_et(model, km.kosul_tablosu(satirlar), G["esik"])
    return G["stres"].ekle(G["ab"].ekle(t), G["esik"])


SUT = ["reaktif_ml_g", "ph_kontrol_kod", "ph", "sure_saat", "asit_yuku_orani", "mu", "sd_ortalama", "sd_parti",
       "alt_%95", "ust_%95", "P_derece_esik", "P_basma_15", "P_toplam", "P_temkinli", "en_zayif_senaryo", "P_bant"]


def kayitlar(t):
    return t[[c for c in SUT if c in t] + [c for c in t if c.startswith("P_stres|")]].to_dict("records")


def egri(G, xs, kod, sure, model=None, ph=None):
    satir = [{"reaktif_ml_g": float(x), "ph_kontrol_kod": kod, "sure_saat": sure, **({"ph": ph} if ph else {})}
             for x in xs]
    t = km.tahmin_et(model or G["taban"].model, km.kosul_tablosu(satir), G["esik"])
    return {"x": list(map(float, xs)), "mu": t["mu"].tolist(), "sd_ortalama": t["sd_ortalama"].tolist(),
            "sd_parti": t["sd_parti"].tolist(), "P55": t["P_derece_esik"].tolist()}


def gsr_oncesi(K: Kontrol) -> dict:
    """Deney öncesi (Sonuçlar.pdf ile aynı): TNBS hedefi, kendi veri yok."""
    G = gsr_kur("TNBS", None)
    taban, oncul = G["taban"], G["taban"].oncul
    grid = pd.read_csv(PROJE / "sonuclar" / "guvenilir_oneriler.csv")
    model_listesi = tahmin(G, [{"reaktif_ml_g": m, "ph_kontrol_kod": k, "sure_saat": s}
                               for m, k, s in zip(grid["reaktif_ml_g"], grid["ph_kontrol_kod"], grid["sure_saat"])])
    bes = tahmin(G, [{"reaktif_ml_g": m, "ph_kontrol_kod": "P", "sure_saat": 4.0} for m in grid["reaktif_ml_g"]])
    for i, b in enumerate([71.5, 72.9, 74.1, 75.3, 76.4]):
        K(f"Sonuçlar.pdf {i + 1}. koşul μ", bes["mu"].iloc[i], b, 0.06)
    K("1. koşul güveni (%)", 100 * bes["P_toplam"].iloc[0], 95.1, 0.06)
    K("1. koşul temkinli güveni (%)", 100 * bes["P_temkinli"].iloc[0], 88.1, 0.06)

    # Belirsizlik bileşenleri (1. koşul): öncül parametreleri + KerMA artık genliği + parti
    Z = km.oncul_girdileri(km.kosul_tablosu([{"reaktif_ml_g": float(grid["reaktif_ml_g"].iloc[0]),
                                              "ph_kontrol_kod": "P", "sure_saat": 4.0}]))
    v_oncul = float(oncul.sd(Z)[0] ** 2)
    v_artik, v_parti = taban.genlik ** 2, taban.sigma ** 2
    toplam = v_oncul + v_artik + v_parti
    bilesen = {"oncul": v_oncul / toplam, "artik": v_artik / toplam, "parti": v_parti / toplam,
               "sd_toplam": math.sqrt(toplam)}
    K("belirsizlik payı: öncül", 100 * bilesen["oncul"], 55, 1.0)

    xs = np.geomspace(0.1, 0.8, 120)
    egriler = {"P": egri(G, xs, "P", 4.0), "B": egri(G, xs, "B", 4.0)}

    # Edinim (Bayesçi optimizasyon, deney öncesi)
    adaylar = km.aday_izgarasi(km.ILK_TUR_AKTIF)
    maa_ref = km.en_az_maa_uygun(taban.model, adaylar, G["esik"], ESIK_P, G["ab"].basma_uygun)
    K("en az MAA ile uygun koşul (mL/g)", maa_ref, 0.442, 0.001)
    xe = np.round(np.arange(0.10, 0.805, 0.005), 3)
    te = km.tahmin_et(taban.model, km.kosul_tablosu([{"reaktif_ml_g": float(x), "ph_kontrol_kod": "P",
                                                       "sure_saat": 4.0} for x in xe]), G["esik"])
    iy = np.clip((maa_ref - xe) / maa_ref, 0, None)
    edinim = {"x": xe.tolist(), "P55": te["P_derece_esik"].tolist(), "iyilesme": iy.tolist(),
              "P_basma": G["ab"].p_basma, "edinim": (iy * te["P_derece_esik"] * G["ab"].p_basma).tolist(),
              "maa_ref": maa_ref}
    sonraki, _, _ = km.sonraki_deneyler(taban.model, adaylar, G["egitim"], G["esik"], ESIK_P, 3, G["ab"])
    for i, b in enumerate([0.221, 0.244, 0.200]):
        K(f"sonraki deney {i + 1} (mL/g)", sonraki["reaktif_ml_g"].iloc[i], b, 0.001)

    # Doğrulama: jelatin S3 birini dışarıda bırak
    s3_loo, s3_ozet = km.loo_gorev(G["s3"], G["s3_oz"])
    K("S3 LOO RMSE", s3_ozet["RMSE"], 3.56, 0.01)
    hill_rmse = float(np.sqrt(np.mean((s3_loo["gercek"] - s3_loo["yalniz_hill"]) ** 2)))
    sabit_rmse = float(np.sqrt(np.mean((s3_loo["gercek"] - s3_loo["sabit_ortalama"]) ** 2)))
    K("S3 yalnız Hill RMSE", hill_rmse, 4.54, 0.01)
    K("S3 sabit ortalama RMSE", sabit_rmse, 16.12, 0.01)

    # Veri haritası ve öncülün kuruluşu
    S = G["sentez"]
    kayit = G["kat"].kayit.set_index("id")
    harita = []
    for _, r in S[S["sistem"].isin(["S1", "S2", "S3"])].iterrows():
        harita.append({"id": r["id"], "sistem": r["sistem"], "kalite": r["kalite"], "olcum": r["olcum"],
                       "kaynak": r["kaynak_id"], "ml_g": r["reaktif_ml_g"], "derece": r["derece_yuzde"],
                       "sd": r["derece_sd"], "tampon": r["cozucu_tampon"], "ph_kod": r["ph_kontrol_kod"],
                       "kategori": kayit["kategori"].get(r["id"]) if r["id"] in kayit.index else None})
    lit = G["lit"]
    th, kov = oncul.theta, oncul.kov
    oncul_bilgi = {"Dmax": th[0], "Dmax_sd": math.sqrt(kov[0, 0]), "K": math.exp(th[1]),
                   "logK_sd": math.sqrt(kov[1, 1]), "n": th[2], "n_sd": math.sqrt(kov[2, 2]),
                   "tau_sa": math.exp(th[3]), "c": th[4], "c_sd": math.sqrt(kov[4, 4]),
                   "genlik": taban.genlik, "sigma": taban.sigma, "ls": dict(zip(km.KERMA_OZELLIKLER, taban.ls)),
                   "ls_kaynak": taban.ls_kaynak, "n0": taban.n0, "n0_sd": taban.n0_sd, "kaynak": oncul.kaynak}
    gor = G["bicim"]["gorevler"]
    oncul_bilgi["K_orani"] = oncul_bilgi["K"] / gor["S2 jelatin/KB/TNBS"]["K_ml_g"]
    K("keratin/jelatin K oranı", oncul_bilgi["K_orani"], 5.3, 0.05)
    c_tablo = lit["c_tablo"].to_dict("records") if hasattr(lit["c_tablo"], "to_dict") else lit["c_tablo"]

    d_plani = tahmin(G, [{"reaktif_ml_g": ml, "ph_kontrol_kod": kod, "sure_saat": 3.0}
                         for _, ml, kod, _, _ in km.D_PLANI])
    d_plani.insert(0, "kosul", [k[0] for k in km.D_PLANI])
    ek = tahmin(G, [{"reaktif_ml_g": 0.2, "ph_kontrol_kod": "B", "sure_saat": 4.0},
                    {"reaktif_ml_g": float(grid["reaktif_ml_g"].iloc[0]), "ph_kontrol_kod": "B", "sure_saat": 4.0}])
    sure = tahmin(G, [{"reaktif_ml_g": float(grid["reaktif_ml_g"].iloc[0]), "ph_kontrol_kod": "P", "sure_saat": t}
                      for t in (1.0, 2.0, 3.0, SURE_SA, 4.0)])
    kat_sayim = G["kat"].kayit["kategori"].value_counts().to_dict()
    return {
        "model_listesi": kayitlar(model_listesi), "bes_kosul_4sa": kayitlar(bes), "bilesen": bilesen,
        "egriler": egriler, "edinim": edinim, "sonraki": kayitlar(sonraki),
        "s3_loo": s3_loo[["id", "gercek", "tahmin", "sd", "yalniz_hill", "sabit_ortalama"]].to_dict("records"),
        "s3_ozet": {**s3_ozet, "hill_rmse": hill_rmse, "sabit_rmse": sabit_rmse},
        "harita": harita, "bicim": G["bicim"], "oncul": oncul_bilgi, "c_tablo": c_tablo, "c": lit["c"],
        "c_sd": lit["c_sd"], "c_saglama": lit.get("saglama"),
        "d_plani": d_plani[["kosul"] + [c for c in SUT if c in d_plani]].to_dict("records"),
        "ek_kosullar": kayitlar(ek), "sure": kayitlar(sure), "P_basma": G["ab"].p_basma,
        "Q1_E_kPa": math.exp(G["ab"].log_ort), "kategori_sayim": kat_sayim,
        "stres_aciklama": {ad: a for ad, (_, a) in km.STRES_TESTLERI.items()},
    }


def gerceklesen(K: Kontrol) -> dict:
    """20 Aralık: gerçekleşen üç koşul için modelin beklentisi (model_tahmini.py çıktısı) + NMR kipi."""
    mt = pd.read_csv(SONUC_20ARA / "model_tahmini.csv")
    for kod, b in (("Koşul 1", 71.2), ("Koşul 2", 72.9), ("Koşul 4", 75.2)):
        K(f"20 Ara {kod} P senaryosu", mt[(mt["kosul"] == kod) & (mt["senaryo"] == "P")]["mu"].iloc[0], b, 0.06)
    # Düzeltilmiş NMR kipinde, kendi veri yokken aynı tahmin (karşılaştırma için)
    Gn = gsr_kur("NMR", None)
    tn = tahmin(Gn, [{"reaktif_ml_g": m, "ph_kontrol_kod": "P", "sure_saat": SURE_SA} for _, _, m, *_ in
                     GERCEK_KOSULLAR])
    for (_, ad, *_r), mu in zip(GERCEK_KOSULLAR, tn["mu"]):
        K(f"NMR kipi = TNBS kipi ({ad})", mu, float(mt[(mt["kosul"] == ad) & (mt["senaryo"] == "P")]["mu"].iloc[0]),
          0.01)
    return {"senaryolar": mt.to_dict("records"), "nmr_kipi_oncesi": kayitlar(tn)}


def gsr_sonrasi(l_csv: Path, nmr: dict) -> dict | None:
    """NMR değerleri girildiyse: L satırlarıyla güncellenmiş model (NMR kipi), yeni öneriler, KerMA LOO."""
    dolu = {k: d for k, d in nmr.items() if d.get("nmr_derece") is not None}
    if not dolu or not l_csv.exists():
        return None
    G = gsr_kur("NMR", l_csv)
    eg = G["egitim"]
    if not len(eg):
        return None
    taban = G["taban"]
    ph_ort = float(np.mean([p for _, _, _, _, p, _ in GERCEK_KOSULLAR]))
    xs = np.geomspace(0.1, 0.8, 120)
    G0 = gsr_kur("NMR", None)
    adaylar = km.aday_izgarasi(km.ILK_TUR_AKTIF)
    sonraki, maa_ref, maa_kaynak = km.sonraki_deneyler(taban.model, adaylar, eg, G["esik"], ESIK_P, 3, G["ab"])
    guven = km.guvenilir_oneriler(taban.model, adaylar, G["esik"], ESIK_P, 5, G["ab"], G["stres"])
    if len(eg) >= 3:
        loo_df, loo_oz = km.loo_kerma(eg, taban.oncul, taban.ls, taban.genlik, taban.sigma)
        loo = {"tablo": loo_df.to_dict("records"), "ozet": loo_oz}
    else:
        loo = None
    noktalar = tahmin(G, [{"reaktif_ml_g": m, "ph_kontrol_kod": "P", "sure_saat": SURE_SA, "ph": p}
                          for _, _, m, _, p, _ in GERCEK_KOSULLAR])
    return {
        "egitim": eg[["id", "reaktif_ml_g", "derece_yuzde"]].to_dict("records"),
        "egri_sonra": egri(G, xs, "P", SURE_SA, ph=ph_ort), "egri_once": egri(G0, xs, "P", SURE_SA, ph=ph_ort),
        "noktalar_sonra": kayitlar(noktalar), "sonraki": kayitlar(sonraki), "maa_ref": maa_ref,
        "maa_ref_kaynak": maa_kaynak, "guvenilir": kayitlar(guven), "loo": loo, "sigma": taban.sigma,
        "sigma_not": taban.sigma_not, "hp_not": taban.hp_not,
    }


# ── pH ve tampon (20 Aralık) ─────────────────────────────────────────────────
def ph_verileri(K: Kontrol) -> dict:
    kayit = pd.read_csv(pta.VERI)
    egri_t = pd.read_csv(SONUC_20ARA / "titrasyon_egrisi.csv")
    duz = pd.read_csv(SONUC_20ARA / "naoh_duzeltmeleri.csv")
    denge = pd.read_csv(SONUC_20ARA / "asit_baz_dengesi.csv")
    basamak = {f"{p:.1f}": float(pta.bir_damla_etkisi(p)) for p in (8.0, 8.5, 9.0, 9.5)}
    for p, b in (("8.0", 0.57), ("8.5", 0.32), ("9.0", 0.16), ("9.5", 0.10)):
        K(f"bir damlanın etkisi, pH {p}", basamak[p], b, 0.015)
    d = duz[duz["naoh_damla"].notna()].copy()
    aykiri = (d["kosul"] == "K1") & (d["saat"] == "11:38")
    t = d[~aykiri]
    toplu = float(t["gereken_ul"].sum() / t["naoh_damla"].sum())
    K("toplu damla hacmi (µL)", toplu, 38, 0.6)
    K("düzeltme sayısı", len(t), 19, 0)
    K("damla sayısı", t["naoh_damla"].sum(), 48, 0)
    kosul_toplu = {k: float(g["gereken_ul"].sum() / g["naoh_damla"].sum()) for k, g in t.groupby("kosul")}
    K("Koşul 4 damla hacmi (µL)", kosul_toplu["K4"], 31, 0.6)
    ka = pta.karisik_sabitler(True)
    return {"kayit": kayit.to_dict("records"), "titrasyon": egri_t.to_dict("records"), "basamak": basamak,
            "duzeltmeler": d.assign(aykiri=aykiri).to_dict("records"), "toplu_ul": toplu,
            "ortanca_ul": float(t["damla_basi_ul"].median()), "kosul_toplu_ul": kosul_toplu,
            "aykiri_ul": float(d[aykiri]["gereken_ul"].iloc[0]), "denge": denge.to_dict("records"),
            "pKa2": float(ka[1]),          # karisik_sabitler pKa' döndürür (aktiflik düzeltmeli)
            "olcum_sayisi": int((kayit["olay"] == "porsiyon").sum())}


# ── Keratin ekstraksiyonu ────────────────────────────────────────────────────
def keratin_tartilan(s, kos: pd.DataFrame, tohum=11) -> dict:
    """keratin_model.tahmin ile aynı rastgele sayılar: saf ve tartılan (bağlı SDS dahil) verim dağılımı."""
    rng = np.random.default_rng(tohum)
    M = len(s.b_ort)
    z_b, z_k = rng.standard_normal(M), rng.standard_normal(M)
    b = s.b_ort + np.sqrt(s.b_var) * z_b
    X = kmk.Kosullar.df_den(kos)
    mu = 100 * kmk.saf_verim(s.th, X)[:, 0] + b
    saf = mu + kmk.KOSU_SD * z_k
    tarti = mu * (1 + s.th["f_sds"]) + kmk.KOSU_SD * z_k
    oz = lambda y: {"ort": float(y.mean()), "P10": float(np.percentile(y, 10)), "P90": float(np.percentile(y, 90)),
                    "P_50": float((y >= 50).mean())}
    return {"saf": oz(saf), "tartilan": oz(tarti), "b_MAR": {"ort": float(s.b_ort.mean()),
                                                            "sd": float(np.sqrt(s.b_var.mean()))}}


def keratin_verileri(K: Kontrol, eksik: dict, keratin_csv: Path, guncelle: bool) -> dict:
    J = json.loads((PROJE / "sonuclar_keratin" / "model_sonuclari.json").read_text())
    akdag = next(r for r in J["referans"] if r["ad"].startswith("Akdağ tarifi, 16"))
    K("keratin: Akdağ 16 sa saf verim", akdag["verim_ort"], 59.9, 0.06)
    K("keratin: Akdağ 16 sa tartılan", akdag["tartilan_ort"], 64.1, 0.06)
    kos_akdag = kmk.kosul_tablosu([dict(ad="Akdağ tarifi, 16 sa", **AKDAG)])
    _, egitim, _ = kmk.veriyi_oku(None)
    s = kmk.uydur(egitim, n=150_000, tohum=7)
    K("keratin: Akdağ tarifi yeniden hesaplandı", keratin_tartilan(s, kos_akdag)["saf"]["ort"],
      akdag["verim_ort"], 0.05)
    # Laboratuvarın uyguladığı koşul: Akdağ koşulları ama indirgen L-sistein (doz girişten gelir)
    lsis_M = gi.lsistein_molarite(eksik, eksik.get("yun_g") if isinstance(eksik.get("yun_g"), float) else None)
    doz_girildi = lsis_M is not None
    lsis_M = lsis_M if doz_girildi else LSISTEIN_VARSAYILAN_M
    kos = kmk.kosul_tablosu([dict(ad="uygulanan koşul", **{**KENDI_EKSTRAKSIYON, "indirgen_M": lsis_M})])
    once = keratin_tartilan(s, kos)
    mmol_g = lsis_M * KENDI_EKSTRAKSIYON["flotte_mL_g"]
    # Karşılaştırma: aynı koşul ama ekstraksiyon çözeltisinde SDS olsaydı (modelin en büyük iddiası)
    kos_sds = kmk.kosul_tablosu([dict(ad="SDS'li olsaydı",
                                      **{**KENDI_EKSTRAKSIYON, "indirgen_M": lsis_M, "sds": 1, "sds_g_g": 0.6})])
    sdsli = keratin_tartilan(s, kos_sds)
    K("keratin: uygulanan koşul (SDS'siz) tahmini", once["saf"]["ort"], 35.1, 0.6)
    K("keratin: aynı koşul SDS'li olsaydı", sdsli["saf"]["ort"], 60.3, 0.6)

    # Uygulanan koşulun sıcaklık × süre eğrileri (Şekil 5)
    tg = [1, 2, 3, 4, 5, 6, 8, 10, 12, 14, 16, 18, 20, 24, 30, 36, 42, 48]
    akdag_egri = []
    for T in (60, 65, 70, 75):
        kt = kmk.kosul_tablosu([dict(ad=f"{T}/{t}", **{**KENDI_EKSTRAKSIYON, "indirgen_M": lsis_M,
                                                       "T_C": T, "t_sa": float(t)}) for t in tg])
        out, _ = kmk.tahmin(s, kt)
        akdag_egri.append({"T_C": T, "t": tg, "ort": out["verim_ort"].tolist(), "P10": out["verim_P10"].tolist(),
                           "P90": out["verim_P90"].tolist(), "karb": out["karbamilasyon"].tolist(),
                           "tartilan": out["tartilan_ort"].tolist()})
    i65 = next(i for i, e in enumerate(akdag_egri) if e["T_C"] == 65)
    K("keratin: eğrinin 65 °C/16 sa noktası", akdag_egri[i65]["ort"][tg.index(16)], once["saf"]["ort"], 0.05)

    keratin_g = eksik.get("keratin_g") if isinstance(eksik.get("keratin_g"), float) else KERATIN_G
    yun = eksik.get("yun_g") if isinstance(eksik.get("yun_g"), float) else UYGULANAN_YUN_G
    ymin = eksik.get("yun_g_min") if isinstance(eksik.get("yun_g_min"), float) else None
    ymax = eksik.get("yun_g_max") if isinstance(eksik.get("yun_g_max"), float) else None
    if yun:
        durum, merkez, alt, ust = "kesin", 100 * keratin_g / yun, None, None
    elif ymin and ymax:
        durum, merkez = "aralik", 100 * keratin_g / ((ymin + ymax) / 2)
        alt, ust = 100 * keratin_g / ymax, 100 * keratin_g / ymin
    else:
        durum, merkez, alt, ust = "varsayim", 100 * keratin_g / YUN_VARSAYIM_G, None, None
    # SDS yalnız yıkamada: ekstraktta bağlı SDS yok, bu yüzden tartılan kütle ≈ saf keratin
    kendi = {"durum": durum, "keratin_g": keratin_g, "yun_g": yun, "yun_min": ymin, "yun_max": ymax,
             "yun_varsayim": YUN_VARSAYIM_G, "tartilan_yuzde": merkez, "alt": alt, "ust": ust,
             "saf_tahmini": merkez, "fark": merkez - once["saf"]["ort"],
             "z": (merkez - once["saf"]["ort"]) / max((once["saf"]["P90"] - once["saf"]["P10"]) / 2.563, 1e-9),
             "aralikta": once["saf"]["P10"] <= merkez <= once["saf"]["P90"],
             "sdsli_fark": merkez - sdsli["saf"]["ort"]}
    sonra = None
    if guncelle and yun and keratin_csv.exists():
        _, eg2, kendi_df = kmk.veriyi_oku(keratin_csv)
        if len(kendi_df):
            s2 = kmk.uydur(eg2, n=150_000, tohum=7)
            sonra = keratin_tartilan(s2, kos)
            sonra["kendi_satir"] = kendi_df.to_dict("records")
    return {"J": {k: J[k] for k in ("parametreler", "referans", "en_iyi", "loo", "egriler", "doz", "literatur",
                                    "stres", "b_MAR", "ess", "n_oncul", "egitim_n", "CI_akdag")},
            "akdag_once": once, "kendi": kendi, "akdag_sonra": sonra, "akdag_egri": akdag_egri,
            "indirgen": {"ad": "L-sistein", "M": lsis_M, "mmol_g": mmol_g, "doz_girildi": doz_girildi,
                         "doygunlukta": mmol_g >= 1.2, "varsayilan_M": LSISTEIN_VARSAYILAN_M},
            "sdsli": sdsli, "protokol": EKSTRAKSIYON_PROTOKOL, "kosul": KENDI_EKSTRAKSIYON,
            "f_sds_medyan": float(np.median(s.th["f_sds"]))}


def tasarim_verileri() -> dict:
    out = {}
    for sen in ("taban", "sigma5", "sigma8", "yavas"):
        t = pd.read_csv(TASARIM / f"bes_ten_dort_{sen}.csv")
        t = t[t["grup"].isin(["5'ten 4", "beşi birden (karşılaştırma)"])]
        out[sen] = t[["tasarim", "öneri başarılı %", "gerçek optimumu bulur %", "tahmin hatası (puan)",
                      "grup"]].to_dict("records")
    return out


def topla(y: Yollar, girdiler: dict | None = None) -> dict:
    K = Kontrol()
    if girdiler is None:
        girdiler = gi.isle(y)
    print("KerMA GSR (deney öncesi) …")
    V = {"gsr_oncesi": gsr_oncesi(K)}
    print("20 Aralık koşulları …")
    V["gerceklesen"] = gerceklesen(K)
    print("pH ve tampon …")
    V["ph"] = ph_verileri(K)
    print("Keratin modeli …")
    V["keratin"] = keratin_verileri(K, girdiler["eksik"], y.keratin_csv, guncelle=bool(girdiler.get("keratin_satiri")))
    V["tasarim"] = tasarim_verileri()
    print("NMR sonrası güncelleme …")
    V["gsr_sonrasi"] = gsr_sonrasi(y.l_csv, girdiler["nmr"])
    V["girdiler"] = {"nmr": girdiler["nmr"], "eksik": girdiler["eksik"]}
    V["kontroller"] = K.satirlar
    K.bitir()
    y.cikti.mkdir(parents=True, exist_ok=True)
    y.veri_json.write_text(json.dumps(temiz(V), ensure_ascii=False, indent=1))
    print(f"→ {y.veri_json}")
    return V


if __name__ == "__main__":
    topla(Yollar())
