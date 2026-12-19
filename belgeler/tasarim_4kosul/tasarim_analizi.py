"""4 tek-sentezlik koşul seçimi için ön-sonsal (preposterior) tasarım analizi.

Her tasarım (4 MAA miktarı, hepsi porsiyonlu pH, 4 sa, 50 °C, pH 9, %5 keratin) için:
  1. Modelin öncülünden binlerce "gerçek" eğri çekilir (Hill parametreleri doğrusal olmayan biçimde +
     Matérn artığı), gerçek parti SD'si 2,5-8 arasında (K8).
  2. Her koşulda bir sentez (tek gözlem) simüle edilir.
  3. kerma_model.py'nin KerMAGSR'si bu 4 L satırıyla güncellenir (hiperparametreler < 10 satırda sabit,
     güncelleme kapalı biçimde doğrusal).
  4. Modelin öneri kuralı uygulanır (guvenilir_oneriler'in MAA eksenindeki hâli):
     uygun = P(≥55) ≥ 0,95 ve μ ≥ 65; önce %70-80 bandı, sonra en az MAA.
  5. Öneri gerçek eğriyle sınanır.
"""
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

PROJE = Path(__file__).resolve().parents[2]   # repo kökü (belgeler/tasarim_4kosul/ altında)
sys.path.insert(0, str(PROJE))
import kerma_model as km  # noqa: E402

rng = np.random.default_rng(20261219)

# ── Taban model (sonuc_verileri.py ile aynı kurulum) ──
veri = km.VARSAYILAN_VERI_KLASORU
sentez = km.csv_oku(veri / km.DOSYA_SENTEZ)
hidrojel = km.csv_oku(veri / km.DOSYA_HIDROJEL)
hedefler = km.csv_oku(veri / km.DOSYA_HEDEFLER)
lit = km.literatur_oncullerini_kur(km.csv_oku(veri / km.DOSYA_LITERATUR), sentez)
kendi, notlar = km.kendi_veriyi_oku(km.VARSAYILAN_KENDI_VERI, "TNBS")
kat = km.verileri_kategorile(sentez, kendi, hidrojel, hedefler, "TNBS", notlar)
bicim = km.ortak_bicim_uydur(kat.gorevler)
s3 = kat.gorevler["S3 jelatin/DPBS/NMR"]
oz = km.gorev_ozellikleri(s3)
g, _ = km.gorev_gsr_uydur(s3, oz)
s3p = km.gorev_gsr_parametreleri(g, oz)
destek = kat.destekleyici[~kat.destekleyici["id"].isin(list(km.DESTEKLEYICI_HARIC))].reset_index(drop=True)
taban = km.kerma_modeli_kur(kat.egitim, destek, bicim, s3p, lit)
model = taban.model
print("öncül θ:", np.round(model.oncul.theta, 3), " sd:", np.round(np.sqrt(np.diag(model.oncul.kov)), 3))
print("genlik", model.genlik, "σ_parti", model.sigma_parti, "ls(log_ml_g)", model.uzunluk[0])

# ── Izgara: modelin arama ızgarasındaki MAA değerleri, porsiyonlu pH, 4 sa ──
G = np.array(km.ARAMA_IZGARASI["reaktif_ml_g"], float)
kos = km.kosul_tablosu([{"reaktif_ml_g": x, "ph_kontrol_kod": "P", "sure_saat": 4.0} for x in G])
XG, ZG = km.tasarim_matrisi(kos, km.KERMA_OZELLIKLER), km.oncul_girdileri(kos)
KGG = model._K(XG, ZG, XG, ZG)
mG = model.oncul.ortalama(ZG)
s2 = model.sigma_parti ** 2
ESIK, P_HEDEF, MU_MIN, BANT = 55.0, 0.95, km.DERECE_ORTALAMA_MIN, km.DERECE_TERCIH_BANDI

# Önce: veri yokken öneri (doğrulama: 0,44 çıkmalı)
sd0 = np.sqrt(np.diag(KGG) + s2)
print("veri yokken:", [(round(x, 3), round(m, 1), round(norm.sf((ESIK - m) / s), 3)) for x, m, s in zip(G, mG, sd0)][12:20])


def gercek_egriler(M, senaryo="taban"):
    """Öncülden M gerçek eğri (ızgarada) + gerçek parti SD'si."""
    th = rng.multivariate_normal(model.oncul.theta, model.oncul.kov, size=M)
    th[:, 2] = np.clip(th[:, 2], 0.3, 6.0)          # n
    th[:, 4] = np.clip(th[:, 4], 0.0, 5.0)          # c (P'de etkisiz)
    if senaryo == "yavas":
        th[:, 3] = np.log(1.0) + rng.normal(0, km.TAU_KB_LOG_SD, M)
    Kmat = model.cekirdek(XG, XG)
    Lm = np.linalg.cholesky(Kmat + 1e-8 * np.eye(len(G)))
    f = rng.standard_normal((M, len(G))) @ Lm.T
    egri = np.array([km.mekanistik_ortalama(ZG, t) for t in th]) + f
    egri = np.clip(egri, 0.0, 100.0)                # TNBS derecesi %100'ü aşamaz
    if senaryo == "sigma5":
        sig = np.full(M, 5.0)
    elif senaryo == "sigma8":
        sig = np.full(M, 8.0)
    else:
        sig = np.exp(rng.uniform(np.log(2.5), np.log(8.0), M))   # K8: 2,5-8
    return egri, sig


def karar(mu, sd_y):
    """Modelin öneri kuralı (MAA ekseni): uygun = P55 ≥ 0,95 & μ ≥ 65; önce bant, sonra en az MAA.
    Dönüş: ızgara indeksi (yoksa -1). mu, sd_y: (M, nG)."""
    p55 = norm.sf((ESIK - mu) / sd_y)
    uygun = (p55 >= P_HEDEF) & (mu >= MU_MIN)
    bant = uygun & (mu >= BANT[0]) & (mu <= BANT[1])
    nG = mu.shape[1]
    idx = np.arange(nG)
    ilk_bant = np.where(bant.any(1), np.where(bant, idx, nG).min(1), -1)
    ilk_uygun = np.where(uygun.any(1), np.where(uygun, idx, nG).min(1), -1)
    return np.where(ilk_bant >= 0, ilk_bant, ilk_uygun)


def gercek_optimum(egri, sig):
    mu = egri
    sd = np.repeat(sig[:, None], egri.shape[1], 1)
    return karar(mu, sd)


def tasarimi_degerlendir(d_idx, egri, sig, eps):
    d_idx = list(d_idx)
    Kdd = KGG[np.ix_(d_idx, d_idx)] + s2 * np.eye(len(d_idx))
    KGd = KGG[:, d_idx]
    A = np.linalg.solve(Kdd, KGd.T).T                      # nG × 4
    var = np.maximum(np.diag(KGG) - np.einsum("ij,ij->i", A, KGd), 1e-9)
    y = egri[:, d_idx] + eps[:, d_idx] * sig[:, None]      # tek sentez / koşul
    mu = mG + (y - mG[d_idx]) @ A.T                         # M × nG
    sd_f = np.sqrt(var)
    sd_y = np.sqrt(var + s2)
    oneri = karar(mu, np.broadcast_to(sd_y, mu.shape))
    return mu, sd_f, sd_y, oneri, y


def metrikler(d_idx, egri, sig, eps, opt):
    mu, sd_f, sd_y, oneri, y = tasarimi_degerlendir(d_idx, egri, sig, eps)
    M = len(egri)
    var_oneri = oneri >= 0
    r = np.where(var_oneri, oneri, 0)
    mu_T = egri[np.arange(M), r]
    p_T = norm.sf((ESIK - mu_T) / sig)
    basari = var_oneri & (p_T >= P_HEDEF) & (mu_T >= MU_MIN)
    opt_var = opt >= 0
    # Öneri, gerçek optimumla aynı mı / bir ızgara adımı içinde mi
    dogru = var_oneri & opt_var & (np.abs(oneri - opt) <= 0)
    yakin = var_oneri & opt_var & (np.abs(oneri - opt) <= 1)
    fazla = np.where(basari & opt_var, G[r] / G[np.where(opt_var, opt, 0)] - 1, np.nan)
    hata = np.where(var_oneri, np.abs(mu[np.arange(M), r] - mu_T), np.nan)
    kapsama = np.where(var_oneri, np.abs(mu[np.arange(M), r] - mu_T) <= 1.96 * sd_f[r], np.nan)
    # Her 4 grubun da H-1'i geçmesi (hidrojel testleri için kullanılabilir KerMA)
    gecen = (y >= ESIK).sum(1)
    aralik = (G >= 0.2) & (G <= 0.66)
    return {
        "tasarim": " / ".join(f"{G[i]:.2f}" for i in d_idx),
        "öneri başarılı %": 100 * basari.mean(),
        "öneri yok %": 100 * (~var_oneri).mean(),
        "başarısız öneri %": 100 * (var_oneri & ~basari).mean(),
        "gerçek optimumu bulur %": 100 * dogru.mean(),
        "±1 adım %": 100 * yakin.mean(),
        "fazla MAA % (başarılıda)": 100 * np.nanmean(fazla),
        "5. sentez ≥55 olasılığı %": 100 * np.mean(p_T[var_oneri]),
        "önerilen MAA ort.": float(np.mean(G[r][var_oneri])),
        "tahmin hatası (puan)": np.nanmean(hata),
        "%95 kapsama": np.nanmean(kapsama),
        "ort. σ_ort 0,2-0,66": sd_f[aralik].mean(),
        "4 grubun hepsi ≥55 %": 100 * (gecen == 4).mean(),
        "≥55 grup sayısı": gecen.mean(),
    }


if __name__ == "__main__":
    M = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
    senaryo = sys.argv[2] if len(sys.argv) > 2 else "taban"
    egri, sig = gercek_egriler(M, senaryo)
    eps = rng.standard_normal((M, len(G)))
    opt = gercek_optimum(egri, sig)
    print(f"\nsenaryo={senaryo}, M={M}")
    print("gerçek optimum yok (hiçbir MAA güvenli değil) %:", round(100 * (opt < 0).mean(), 1))
    oc = pd.Series(np.where(opt >= 0, G[np.where(opt >= 0, opt, 0)], np.nan)).describe(percentiles=[.1, .25, .5, .75, .9])
    print("gerçek optimum MAA dağılımı:\n", oc.round(3).to_string())

    def gi(v):
        return int(np.argmin(np.abs(G - v)))
    bes = [gi(v) for v in (0.44, 0.49, 0.54, 0.59, 0.66)]
    satirlar = []
    for alt in itertools.combinations(bes, 4):
        m = metrikler(alt, egri, sig, eps, opt)
        m["grup"] = "5'ten 4"
        satirlar.append(m)
    m = metrikler(bes, egri, sig, eps, opt)
    m["grup"] = "beşi birden (karşılaştırma)"
    satirlar.append(m)
    t = pd.DataFrame(satirlar)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 30)
    print("\n== 5 koşuldan 4'ü")
    print(t.round(2).to_string(index=False))
    t.to_csv(Path(__file__).parent / f"bes_ten_dort_{senaryo}.csv", index=False)
    if len(sys.argv) <= 3 or sys.argv[3] != "kapsamli":
        sys.exit(0)
    # Kapsamlı arama: 0,20-0,80 arası ızgarada bütün 4'lü tasarımlar
    aday = [i for i in range(len(G)) if 0.199 <= G[i] <= 0.801]
    hepsi = []
    for alt in itertools.combinations(aday, 4):
        hepsi.append(metrikler(alt, egri, sig, eps, opt))
    hepsi = pd.DataFrame(hepsi)
    hepsi["grup"] = "kapsamlı"
    print("\n== Kapsamlı arama: öneri başarısına göre ilk 15")
    print(hepsi.sort_values("öneri başarılı %", ascending=False).head(15).round(2).to_string(index=False))
    print("\n== Kapsamlı arama: 'gerçek optimumu bulur' metriğine göre ilk 10")
    print(hepsi.sort_values("gerçek optimumu bulur %", ascending=False).head(10).round(2).to_string(index=False))
    hepsi.to_csv(Path(__file__).parent / f"tasarim_{senaryo}.csv", index=False)
    en_iyi = hepsi["öneri başarılı %"].max()
    print(f"\nKapsamlı en iyi öneri başarısı: {en_iyi:.2f}; 5'ten 4 en iyi: {t['öneri başarılı %'].iloc[:5].max():.2f}")
