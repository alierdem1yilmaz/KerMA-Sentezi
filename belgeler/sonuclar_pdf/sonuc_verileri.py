"""Sonuçlar belgesi için bütün sayılar: kerma_model.py'nin taban modeli, stres testleri ve Aşama B ile."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROJE = Path(__file__).resolve().parents[2]   # repo kökü (belgeler/sonuclar_pdf/ altında)
sys.path.insert(0, str(PROJE))
import kerma_model as km  # noqa: E402

veri = km.VARSAYILAN_VERI_KLASORU
sentez = km.csv_oku(veri / km.DOSYA_SENTEZ)
hidrojel = km.csv_oku(veri / km.DOSYA_HIDROJEL)
hedefler = km.csv_oku(veri / km.DOSYA_HEDEFLER)
lit = km.literatur_oncullerini_kur(km.csv_oku(veri / km.DOSYA_LITERATUR), sentez)
kendi, notlar = km.kendi_veriyi_oku(km.VARSAYILAN_KENDI_VERI, "TNBS")
esikler = km.kriter_esikleri(hedefler)
q, _ = km.q_verisini_oku(km.VARSAYILAN_Q_VERI)
ab = km.asama_b_kur(q, pd.DataFrame(), "TNBS", esikler, hidrojel)
kat = km.verileri_kategorile(sentez, kendi, hidrojel, hedefler, "TNBS", notlar)
bicim = km.ortak_bicim_uydur(kat.gorevler)
s3 = kat.gorevler["S3 jelatin/DPBS/NMR"]
oz = km.gorev_ozellikleri(s3)
g, _ = km.gorev_gsr_uydur(s3, oz)
s3p = km.gorev_gsr_parametreleri(g, oz)
destek = kat.destekleyici[~kat.destekleyici["id"].isin(list(km.DESTEKLEYICI_HARIC))].reset_index(drop=True)
taban = km.kerma_modeli_kur(kat.egitim, destek, bicim, s3p, lit)
stres = km.stres_testi_kur(kat.egitim, destek, bicim, s3p, lit, q, esikler.basma_kPa)
esik = esikler.derece


def tahmin(satirlar):
    t = stres.ekle(ab.ekle(km.tahmin_et(taban.model, km.kosul_tablosu(satirlar), esik)), esik)
    sut = ["reaktif_ml_g", "ph_kontrol_kod", "sure_saat", "sicaklik_c", "asit_yuku_orani", "mu", "sd_ortalama",
           "sd_parti", "alt_%95", "ust_%95", "P_derece_esik", "P_basma_15", "P_toplam", "P_temkinli",
           "en_zayif_senaryo", "P_bant"] + [c for c in t if c.startswith("P_stres|")]
    return t[sut].to_dict("records")


grid = pd.read_csv(PROJE / "sonuclar" / "guvenilir_oneriler.csv")
maa5 = grid["reaktif_ml_g"].tolist()
cikti = {
    "model_listesi": tahmin([{"reaktif_ml_g": m, "ph_kontrol_kod": k, "sure_saat": t}
                             for m, k, t in zip(grid["reaktif_ml_g"], grid["ph_kontrol_kod"], grid["sure_saat"])]),
    "bes_kosul_4sa": tahmin([{"reaktif_ml_g": m, "ph_kontrol_kod": "P", "sure_saat": 4.0} for m in maa5]),
    "ek_kosullar": tahmin([{"reaktif_ml_g": 0.2, "ph_kontrol_kod": "B", "sure_saat": 4.0},
                           {"reaktif_ml_g": 0.2, "ph_kontrol_kod": "B", "sure_saat": 3.0},
                           {"reaktif_ml_g": maa5[0], "ph_kontrol_kod": "B", "sure_saat": 4.0}]),
    "sure_karsilastirma": tahmin([{"reaktif_ml_g": maa5[0], "ph_kontrol_kod": "P", "sure_saat": t}
                                  for t in (1.0, 2.0, 3.0, 4.0)]),
    "d_plani": tahmin([{"reaktif_ml_g": ml, "ph_kontrol_kod": kod, "sure_saat": 3.0}
                       for _, ml, kod, _, _ in km.D_PLANI]),
    "sonraki": pd.read_csv(PROJE / "sonuclar" / "sonraki_deneyler.csv")[
        ["sira", "reaktif_ml_g", "ph_kontrol_kod", "sure_saat", "mu", "sd_parti", "P_derece_esik"]].to_dict("records"),
}
xs = np.geomspace(0.1, 0.8, 80)
egri = {}
for kod in ("P", "B"):
    t = km.tahmin_et(taban.model, km.kosul_tablosu([{"reaktif_ml_g": x, "ph_kontrol_kod": kod, "sure_saat": 4.0}
                                                     for x in xs]), esik)
    egri[kod] = {"x": xs.tolist(), "mu": t["mu"].tolist(), "sd_ortalama": t["sd_ortalama"].tolist(),
                 "sd_parti": t["sd_parti"].tolist()}
cikti["egri"] = egri
th, sd = taban.oncul.theta, np.sqrt(np.diag(taban.oncul.kov))
cikti["model"] = {"Dmax": th[0], "Dmax_sd": sd[0], "K": float(np.exp(th[1])), "logK_sd": sd[1], "n": th[2],
                  "n_sd": sd[2], "tau_sa": float(np.exp(th[3])), "c": th[4], "c_sd": sd[4],
                  "genlik": taban.genlik, "sigma": taban.sigma, "P_basma": ab.p_basma,
                  "Q1_E_kPa": float(np.exp(ab.log_ort)), "ikincil": ab.ikincil.to_dict("records"),
                  "oran_K": float(np.exp(th[1]) / bicim["gorevler"]["S2 jelatin/KB/TNBS"]["K_ml_g"])}
(Path(__file__).parent / "sonuc_verileri.json").write_text(json.dumps(cikti, ensure_ascii=False, indent=1,
                                                                       default=float))
for ad in ("model_listesi", "bes_kosul_4sa", "ek_kosullar", "sure_karsilastirma", "d_plani"):
    print(f"\n== {ad}")
    for r in cikti[ad]:
        print(f"  {r['reaktif_ml_g']:.3f} {r['ph_kontrol_kod']} {r['sure_saat']:.0f}sa asit {r['asit_yuku_orani']:.2f} | "
              f"μ {r['mu']:.1f} σp {r['sd_parti']:.1f} σo {r['sd_ortalama']:.1f} | %95 {r['alt_%95']:.0f}-{r['ust_%95']:.0f} | "
              f"P55 {100*r['P_derece_esik']:.1f} güven {100*r['P_toplam']:.1f} temk {100*r['P_temkinli']:.1f} "
              f"({r['en_zayif_senaryo']}) bant {100*r['P_bant']:.1f}")
print("\nmodel:", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in cikti["model"].items() if k != "ikincil"})
