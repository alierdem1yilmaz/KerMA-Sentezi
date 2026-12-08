"""keratin_model.py — Koyun yününden keratin ekstraksiyon verimi: Bayesçi mekanistik model ve koşul optimizasyonu.

Amaç: KerMA optimizasyonunun tamamı tek keratin partisiyle yapılmalı. Bunun için yünden en yüksek verimle keratin
elde eden koşulu bulmak (hedef: saf kuru keratin / yıkanmış kuru yün ≥ %50).

Yöntemler (ekip kararı, 6 Aralık 2026):
  2ME  : üre + SDS + 2-merkaptoetanol (Akdağ 2026, MAR)
  LCYS : üre + L-sistein (Wang 2016 / Bedir 2024, MAR); SDS'li ve SDS'siz
Alkali, hidrotermal, mikrodalga ve DES yalnız karşılaştırma tablosunda kalır.

Model (tek denklem; her terim bir kimyasal varsayımdır):
  çözünen kesir   D = Dmax · r(ρ) · [1 − exp(−k·t)]
  saf kuru verim  Y = D · exp(−kd·t) · q · s(SDS)
    r(ρ) = 1 − exp(−ρ/ρ0)               ρ = indirgen tiyol (mmol/g yün) / yündeki disülfit (0,50 mmol/g)
    k    = k70 · (üre/8)^β · Arrhenius(Ea)   çözünme hızı (70 °C, 8 M üre referans)
    kd   = kd70 · Arrhenius(Ea_d)        uzun ısıtmada kayıp (parçalanan zincirler diyalizde gider)
    q    = diyaliz + liyofilizasyonda geri kazanılan kesir (SDS'li)
    s    = 1 (SDS'li) ya da s0 (SDS'siz)
  Gözlem: y = 100·Y (gravimetrik ve SDS'li ölçümde ×(1 + f_SDS): keratine bağlı SDS tartıya girer) + b_lab + ε
    b_lab: laboratuvar/yün farkı (puan), ~ N(0, σ_lab²); Akdağ 2026 sizin laboratuvarınızdır (MAR).
Öğrenme: öncül dağılımlardan örnekleme + olabilirlik ağırlığı (önem örneklemesi, importance sampling).
Kendi ekstraksiyon kayıtlarınız (kendi_veri/keratin_ekstraksiyon_kayit.csv) geldikçe MAR grubuna eklenir; ≥ 4 satır
olunca kalan farkı bir Gauss süreci (GSR) öğrenir ve sonraki deneyleri Bayesçi optimizasyon (beklenen iyileşme) seçer.

Çalıştırma: .venv/bin/python keratin_model.py           → sonuclar_keratin/
"""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm, truncnorm

KOK = Path(__file__).parent
VERI = KOK / "keratin_veri" / "ekstraksiyon_literatur.csv"
KENDI = KOK / "kendi_veri" / "keratin_ekstraksiyon_kayit.csv"
SABLON = KOK / "kendi_veri" / "keratin_ekstraksiyon_sablon.csv"
CIKTI = KOK / "sonuclar_keratin"

# ── 0. Sabitler ────────────────────────────────────────────────────────────────
R_KJ = 8.314e-3            # kJ / (mol·K)
T_REF = 343.15             # 70 °C
SS_MMOL_G = 0.50           # yünde disülfit: ~%11-13 sistin → ~0,5 mmol S–S / g yıkanmış kuru yün
EA_URE = 127.0             # kJ/mol, üre → amonyum siyanat (28,4-32,4 kcal/mol; PMC2995377)
# Akdağ süresi: makalede 48 sa yazıyor; laboratuvar (7 Aralık 2026) %65'in overnight (~16 sa) ekstraksiyonla
# alındığını, yünün bu sürede tamamen çözündüğünü bildirdi. Modelde 16 sa kullanılır; 48 sa bir stres testidir.
URE_AKDAG, T_AKDAG, t_AKDAG = 4.5, 70.0, 16.0
HEDEF = 50.0               # % saf kuru keratin / yıkanmış kuru yün
KOSU_SD = 3.0              # aynı laboratuvarda bağımsız tekrarlar arası SD (puan)
T_UST = 75.0               # 2-ME uçuculuğu, üre bozunması ve zincir kopması nedeniyle üst sınır
MW = {"ure": 60.06, "2ME": 78.13, "LCYS": 121.16, "SDS": 288.38}
YOGUNLUK_2ME = 1.114       # g/mL

# Öncül dağılımlar: (tür, parametreler, gerekçe)
ONCUL = {
    "Dmax":  ("beta_ort_sd", (0.90, 0.04), "Yünün ~%95'i keratin (Banasaz 2024); kütikül ve hücre zarı kısmı zor çözünür. "
                                         "DES ve alt kritik su %90-94 çözüyor (Okoro 2022, Verdnik 2021)."),
    "q":     ("beta_ort_sd", (0.80, 0.08), "Çözünenin diyaliz + liyofilizasyondan geçen kesri. Zhang 2022: verim/çözünme = 56/67,8 = 0,83."),
    "s0":    ("beta_ort_sd", (0.55, 0.15), "SDS'siz geri kazanım çarpanı. Trojanowska 2022: SDS verimi 'neredeyse iki katına' çıkardı."),
    "rho0":  ("lognormal", (2.0, 0.6),     "İndirgeme doygunluk ölçeği (tiyol / disülfit). Tiyol-disülfit değişimi en az 2:1 ister, "
                                         "dengeyi itmek için fazlası gerekir."),
    "k70":   ("lognormal", (0.20, 0.8),    "70 °C ve 8 M ürede çözünme hızı (1/sa); medyan 0,2 → %63 çözünme ~5 sa."),
    "Ea":    ("truncnorm", (70.0, 25.0, 20.0, 150.0), "Çözünmenin aktivasyon enerjisi (kJ/mol). Yünün DTT ile indirgenmesi: "
                                         "difüzyon denetimli ~56, kimyasal denetimli ~105 kJ/mol (arama özeti)."),
    "beta_u": ("truncnorm", (0.8, 0.5, 0.0, 2.5), "Üre derişiminin hıza etkisi, k ∝ (üre/8)^β. Üre lifi şişirir; Na2S "
                                         "ile etkisiz bulunmuş (Yalçın ve Top 2024), bu yüzden geniş tutuldu. β ≥ 0: daha çok "
                                         "üre çözünmeyi yavaşlatmaz."),
    "kd70":  ("lognormal", (0.003, 1.0),   "Uzun ısıtmada geri kazanılabilir keratin kaybı (1/sa); medyan 0,003 → 48 sa'te ~%13."),
    "Ea_d":  ("truncnorm", (100.0, 20.0, 50.0, 160.0), "Kayıp hızının aktivasyon enerjisi (peptit hidrolizi tipi)."),
    "f_sds": ("gamma_ort_sd", (0.10, 0.08), "Keratine bağlı kalan SDS'nin tartıya katkısı (kesir). Denatüre proteinler 1,4 g/g'a "
                                         "kadar SDS bağlar (Reynolds ve Tanford 1970); diyaliz serbest SDS'yi uzaklaştırır, bağlıyı tam değil."),
    "sig_lab": ("halfnormal", (8.0,),      "Laboratuvarlar ve yünler arası fark (puan)."),
}

# Stres testleri: (değişiklik, açıklama)
STRES = {
    "Yamauchi dahil":       ({"veri_ekle": ["E06"]}, "Çelişkili Yamauchi 1996 değeri (%47,5 ± 12) eğitime eklenir."),
    "Akdağ 48 sa":          ({"akdag_t": 48.0}, "Akdağ'ın %65'i makalede yazan 48 sa ile alınmış olsaydı "
                             "(laboratuvar overnight ~16 sa dedi)."),
    "Tam çözünme bilgisi yok": ({"veri_cikar": ["E01b"]}, "Laboratuvarın 'yün tamamen çözünüyor' bilgisi kullanılmazsa."),
    "Akdağ yok":            ({"veri_cikar": ["E01", "E01b"]},
                             "Laboratuvarınızın bilgileri (%65 ve tam çözünme) hiç kullanılmazsa (sapma bilinmez)."),
    "SDS fazlası yüksek":   ({"oncul": {"f_sds": ("gamma_ort_sd", (0.25, 0.10))}}, "Bağlı SDS tartının ~%25'i ise."),
    "yavaş çözünme":        ({"oncul": {"k70": ("lognormal", (0.10, 0.8))}}, "Çözünme hızı öncülü yarıya iner."),
    "kayıp ×3":             ({"oncul": {"kd70": ("lognormal", (0.009, 1.0))}}, "Uzun ısıtmada kayıp üç kat hızlı."),
}


def arrhenius(T_C, Ea):
    return np.exp(-Ea / R_KJ * (1.0 / (np.asarray(T_C, float) + 273.15) - 1.0 / T_REF))


def karbamilasyon_indeksi(ure_M, T_C, t_sa):
    """Üreden siyanat oluşumuna bağıl maruziyet: üre (M) × 70 °C'ye eşdeğer saat. Akdağ 2026 = 4,5 × 48 = 216."""
    return np.asarray(ure_M, float) * np.asarray(t_sa, float) * arrhenius(T_C, EA_URE)


CI_AKDAG = float(karbamilasyon_indeksi(URE_AKDAG, T_AKDAG, t_AKDAG))


# ── 1. Öncül örnekleme ────────────────────────────────────────────────────────
def _ornekle(tur, p, n, rng):
    if tur == "beta_ort_sd":
        m, s = p
        toplam = m * (1 - m) / s ** 2 - 1
        return rng.beta(m * toplam, (1 - m) * toplam, n)
    if tur == "gamma_ort_sd":
        m, s = p
        return rng.gamma((m / s) ** 2, s ** 2 / m, n)
    if tur == "lognormal":
        med, sl = p
        return med * np.exp(sl * rng.standard_normal(n))
    if tur == "normal":
        return p[0] + p[1] * rng.standard_normal(n)
    if tur == "truncnorm":
        mu, sd, a, b = p
        return truncnorm.rvs((a - mu) / sd, (b - mu) / sd, loc=mu, scale=sd, size=n, random_state=rng)
    if tur == "halfnormal":
        return np.abs(p[0] * rng.standard_normal(n))
    raise ValueError(tur)


def oncul_ornekle(n, rng, oncul=ONCUL):
    return {ad: _ornekle(tur, p, n, rng) for ad, (tur, p, *_ ) in oncul.items()}


# ── 2. Mekanistik denklem ─────────────────────────────────────────────────────
@dataclass
class Kosullar:
    ure: np.ndarray
    rho: np.ndarray        # tiyol / disülfit
    sds: np.ndarray        # bool
    T: np.ndarray
    t: np.ndarray

    @classmethod
    def df_den(cls, df):
        return cls(ure=df["ure_M"].to_numpy(float),
                   rho=df["indirgen_mmol_g"].to_numpy(float) / SS_MMOL_G,
                   sds=df["sds"].to_numpy(float) > 0,
                   T=df["T_C"].to_numpy(float), t=df["t_sa"].to_numpy(float))


def cozunen(th, X: Kosullar):
    k = th["k70"][:, None] * (X.ure / 8.0) ** th["beta_u"][:, None] * arrhenius(X.T, th["Ea"][:, None])
    r = 1.0 - np.exp(-X.rho / th["rho0"][:, None])
    return th["Dmax"][:, None] * r * (1.0 - np.exp(-k * X.t))


def saf_verim(th, X: Kosullar):
    kd = th["kd70"][:, None] * arrhenius(X.T, th["Ea_d"][:, None])
    s = np.where(X.sds, 1.0, th["s0"][:, None])
    return cozunen(th, X) * np.exp(-kd * X.t) * th["q"][:, None] * s


SANSURLU = ["ust_sinir", "cozunme_alt"]   # sayı değil sınır bildiren gözlemler (Gauss olabilirliğine girmez)


def gozlem_ortalamasi(th, X: Kosullar, olcum: np.ndarray):
    """Gözlenen yüzde (laboratuvar sapması hariç). olcum: 'cozunme' | 'cozunme_alt' | 'saf' | 'kuru' | 'ust_sinir'
    (SDS'li gravimetrik ölçümde tartıya keratine bağlı SDS de girer)."""
    y_saf = 100 * saf_verim(th, X)
    y_coz = 100 * cozunen(th, X)
    sds_tarti = (np.isin(olcum, ["kuru", "ust_sinir"]) & X.sds)
    y_kuru = y_saf * np.where(sds_tarti, 1.0 + th["f_sds"][:, None], 1.0)
    return np.where(np.isin(olcum, ["cozunme", "cozunme_alt"]), y_coz, y_kuru)


# ── 3. Veri ───────────────────────────────────────────────────────────────────
def veriyi_oku(kendi_yol: Path | None = KENDI, akdag_t=None, veri_ekle=(), veri_cikar=()):
    lit = pd.read_csv(VERI)
    egitim = lit[(lit["modelde"] == "evet") | lit["kod"].isin(veri_ekle)].copy()
    egitim = egitim[~egitim["kod"].isin(veri_cikar)].copy()
    if akdag_t:
        egitim.loc[egitim["kod"].isin(["E01", "E01b"]), "t_sa"] = akdag_t
    egitim["kaynak_turu"] = "literatür"
    kendi = pd.DataFrame()
    if kendi_yol is not None and Path(kendi_yol).exists():
        kendi = kendi_verisini_oku(Path(kendi_yol))
        egitim = pd.concat([egitim, kendi], ignore_index=True)
    return lit, egitim.reset_index(drop=True), kendi


def kendi_verisini_oku(yol: Path) -> pd.DataFrame:
    """Kendi ekstraksiyon kayıtlarınız. Verim = liyofilize kütle × protein oranı / yıkanmış kuru yün (protein oranı
    yoksa liyofilize kütle; SDS'liyse tartıdaki SDS payı modelde f_SDS ile hesaba katılır)."""
    d = pd.read_csv(yol, sep=None, engine="python", decimal=",") if yol.suffix == ".csv" else pd.read_excel(yol)
    d = d.dropna(subset=["yun_g", "liyofilize_g"])
    out = pd.DataFrame({
        "kod": d["kod"].astype(str), "kaynak": "MAR laboratuvar kaydı", "yontem": d["yontem"],
        "ure_M": d["ure_M"].astype(float), "indirgen_mmol_g": d["indirgen_M"].astype(float) * d["flotte_mL_g"].astype(float),
        "sds": (d["sds_g_g"].fillna(0).astype(float) > 0).astype(int), "T_C": d["T_C"].astype(float),
        "t_sa": d["t_sa"].astype(float), "laboratuvar": "MAR", "modelde": "evet", "kaynak_turu": "kendi"})
    p = d["protein_orani"].astype(float) if "protein_orani" in d else pd.Series(np.nan, index=d.index)
    out["olcum"] = np.where(p.notna(), "saf", "kuru")
    out["deger_yuzde"] = 100 * d["liyofilize_g"].astype(float) * p.fillna(1.0) / d["yun_g"].astype(float)
    out["sd_yuzde"] = KOSU_SD
    return out.reset_index(drop=True)


# ── 4. Olabilirlik (laboratuvar sapması analitik olarak integre edilir) ───────────
def log_olabilirlik(th, egitim: pd.DataFrame):
    X = Kosullar.df_den(egitim)
    olcum = egitim["olcum"].to_numpy()
    mu = gozlem_ortalamasi(th, X, olcum)                     # (n, m)
    y = egitim["deger_yuzde"].to_numpy(float)
    s2 = egitim["sd_yuzde"].to_numpy(float) ** 2
    sig2 = th["sig_lab"] ** 2 + 1e-9
    ll = np.zeros(len(sig2))
    for lab, g in egitim.groupby("laboratuvar").groups.items():
        g = np.asarray(list(g))
        gauss = g[~np.isin(olcum[g], SANSURLU)]
        sansur = g[olcum[g] == "ust_sinir"]
        # Alt sınır (ör. 'yün tamamen çözünüyor'): gözle görülen fiziksel durum; tartı farkı içermediği için
        # laboratuvar sapması eklenmez. P(çözünen ≥ sınır), sınırın belirsizliği SD kadar.
        for i in g[olcum[g] == "cozunme_alt"]:
            ll += norm.logcdf((mu[:, i] - y[i]) / np.sqrt(s2[i]))
        if len(gauss):
            r = y[gauss][None, :] - mu[:, gauss]
            a = (1.0 / s2[gauss]).sum()
            br = (r / s2[gauss]).sum(1)
            Q = (r ** 2 / s2[gauss]).sum(1) - sig2 * br ** 2 / (1 + sig2 * a)
            logdet = np.log(s2[gauss]).sum() + np.log1p(sig2 * a)
            ll += -0.5 * (Q + logdet + len(gauss) * np.log(2 * np.pi))
            v_b = 1.0 / (1.0 / sig2 + a)
            m_b = v_b * br
        else:
            v_b, m_b = sig2, np.zeros_like(sig2)
        for i in sansur:
            z = (y[i] - mu[:, i] - m_b) / np.sqrt(s2[i] + v_b)
            ll += norm.logcdf(z)
    return ll


def lab_sapmasi(th, egitim: pd.DataFrame, lab="MAR"):
    """Laboratuvarınızın sapmasının (b_MAR) koşullu ortalaması ve varyansı, her parametre örneği için."""
    sig2 = th["sig_lab"] ** 2 + 1e-9
    g = egitim.index[(egitim["laboratuvar"] == lab) & ~egitim["olcum"].isin(SANSURLU)].to_numpy()
    if len(g) == 0:
        return np.zeros_like(sig2), sig2
    X = Kosullar.df_den(egitim.loc[g])
    mu = gozlem_ortalamasi(th, X, egitim.loc[g, "olcum"].to_numpy())
    s2 = egitim.loc[g, "sd_yuzde"].to_numpy(float) ** 2
    r = egitim.loc[g, "deger_yuzde"].to_numpy(float)[None, :] - mu
    v_b = 1.0 / (1.0 / sig2 + (1.0 / s2).sum())
    return v_b * (r / s2).sum(1), v_b


@dataclass
class Sonsal:
    th: dict                  # yeniden örneklenmiş parametreler (M örnek)
    b_ort: np.ndarray
    b_var: np.ndarray
    ess: float
    n_oncul: int
    egitim: pd.DataFrame
    oncul_th: dict = field(default_factory=dict)


# Sınırsız uzaya dönüşüm (uyarlamalı önem örneklemesi için) ve öncülün o uzaydaki log yoğunluğu
def _z_den(tur, p, x):
    if tur == "beta_ort_sd":
        return np.log(x) - np.log1p(-x)
    if tur in ("gamma_ort_sd", "lognormal", "halfnormal"):
        return np.log(x)
    if tur == "normal":
        return x
    if tur == "truncnorm":
        a, b = p[2], p[3]
        u = (x - a) / (b - a)
        return np.log(u) - np.log1p(-u)
    raise ValueError(tur)


def _x_den(tur, p, z):
    if tur == "beta_ort_sd":
        return 1 / (1 + np.exp(-z))
    if tur in ("gamma_ort_sd", "lognormal", "halfnormal"):
        return np.exp(z)
    if tur == "normal":
        return z
    if tur == "truncnorm":
        a, b = p[2], p[3]
        return a + (b - a) / (1 + np.exp(-z))
    raise ValueError(tur)


def _log_oncul_z(tur, p, z):
    from scipy import stats
    x = _x_den(tur, p, z)
    if tur == "beta_ort_sd":
        m, s = p
        toplam = m * (1 - m) / s ** 2 - 1
        return stats.beta.logpdf(x, m * toplam, (1 - m) * toplam) + np.log(x) + np.log1p(-x)
    if tur == "gamma_ort_sd":
        m, s = p
        return stats.gamma.logpdf(x, (m / s) ** 2, scale=s ** 2 / m) + z
    if tur == "lognormal":
        return stats.norm.logpdf(z, np.log(p[0]), p[1])
    if tur == "normal":
        return stats.norm.logpdf(z, p[0], p[1])
    if tur == "truncnorm":
        mu, sd, a, b = p
        u = (x - a) / (b - a)
        return truncnorm.logpdf(x, (a - mu) / sd, (b - mu) / sd, loc=mu, scale=sd) + np.log((b - a) * u * (1 - u))
    if tur == "halfnormal":
        return stats.halfnorm.logpdf(x, scale=p[0]) + z
    raise ValueError(tur)


def uydur(egitim, n=150_000, tohum=7, M=4000, oncul=ONCUL, tur_sayisi=3) -> Sonsal:
    """Uyarlamalı önem örneklemesi: (0) öncülden örnek → ağırlık; (1..) ağırlıklı örneklere uyan çok değişkenli t
    dağılımı (+ %15 öncül karışımı, savunmacı) önerilir ve ağırlıklar yeniden hesaplanır. Sonuç: M sonsal örnek."""
    from scipy import stats
    rng = np.random.default_rng(tohum)
    adlar = list(oncul)
    turler = [(oncul[k][0], oncul[k][1]) for k in adlar]

    def z_matris(th):
        return np.column_stack([_z_den(t, p, th[k]) for k, (t, p) in zip(adlar, turler)])

    def th_den(Z):
        return {k: _x_den(t, p, Z[:, i]) for i, (k, (t, p)) in enumerate(zip(adlar, turler))}

    def log_oncul(Z):
        return sum(_log_oncul_z(t, p, Z[:, i]) for i, (t, p) in enumerate(turler))

    th0 = oncul_ornekle(n, rng, oncul)
    Z = z_matris(th0)
    lw = log_olabilirlik(th0, egitim)
    oncul_ozet = {k: v[:M] for k, v in th0.items()}
    df, kar = 6, 0.15
    for _ in range(tur_sayisi):
        w = np.exp(lw - lw.max())
        w /= w.sum()
        m = w @ Z
        C = np.cov(Z.T, aweights=w) * 1.5 + 1e-6 * np.eye(Z.shape[1])
        t_dag = stats.multivariate_t(loc=m, shape=C, df=df, seed=rng)
        n_t = int(n * (1 - kar))
        Z = np.vstack([t_dag.rvs(n_t), z_matris(oncul_ornekle(n - n_t, rng, oncul))])
        lp = log_oncul(Z)
        lq = np.logaddexp(np.log(1 - kar) + t_dag.logpdf(Z), np.log(kar) + lp)
        th = th_den(Z)
        lw = log_olabilirlik(th, egitim) + lp - lq
        lw[~np.isfinite(lw)] = -np.inf
    w = np.exp(lw - lw.max())
    w /= w.sum()
    ess = 1.0 / (w ** 2).sum()
    u = (rng.random() + np.arange(M)) / M
    idx = np.minimum(np.searchsorted(np.cumsum(w), u), n - 1)
    ths = {k: v[idx] for k, v in th_den(Z).items()}
    b_ort, b_var = lab_sapmasi(ths, egitim)
    return Sonsal(ths, b_ort, b_var, float(ess), n, egitim, oncul_ozet)


# ── 5. Tahmin (MAR laboratuvarı için) ──────────────────────────────────────────
def kosul_tablosu(satirlar: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(satirlar)
    df["indirgen_mmol_g"] = df["indirgen_M"] * df["flotte_mL_g"]
    return df


def tahmin(s: Sonsal, kos: pd.DataFrame, tohum=11, gp=None, parca=400):
    """Her koşul için tek bir yeni ekstraksiyon partisinin verim dağılımı (parametre + laboratuvar sapması + tekrar
    belirsizliği). Ortak rastgele sayılar: bütün koşullar aynı sapma örneklerini paylaşır (karşılaştırma adil olur)."""
    rng = np.random.default_rng(tohum)
    M = len(s.b_ort)
    z_b = rng.standard_normal(M)
    z_kosu = rng.standard_normal(M)
    b = s.b_ort + np.sqrt(s.b_var) * z_b
    gm = gs = None
    if gp is not None:
        gm, gs = gp.tahmin(kos)
    yk = np.empty((M, len(kos)), dtype=np.float32)
    coz = np.empty(len(kos))
    tarti = np.empty(len(kos))
    for a in range(0, len(kos), parca):
        sl = slice(a, a + parca)
        X = Kosullar.df_den(kos.iloc[sl])
        mu = 100 * saf_verim(s.th, X) + b[:, None]
        if gm is not None:
            mu = mu + gm[None, sl] + gs[None, sl] * rng.standard_normal(mu.shape)
        yk[:, sl] = mu + KOSU_SD * z_kosu[:, None]
        coz[sl] = (100 * cozunen(s.th, X)).mean(0)
        tarti[sl] = (mu * np.where(X.sds[None, :], 1 + s.th["f_sds"][:, None], 1.0)).mean(0)
    out = kos.copy()
    out["verim_ort"] = yk.mean(0)
    out["verim_sd"] = yk.std(0)
    out["verim_P10"] = np.percentile(yk, 10, axis=0)
    out["verim_P90"] = np.percentile(yk, 90, axis=0)
    out["P_hedef50"] = (yk >= HEDEF).mean(0)
    out["P_60"] = (yk >= 60).mean(0)
    out["P_65"] = (yk >= 65).mean(0)
    out["cozunme_ort"] = coz
    out["tartilan_ort"] = tarti
    out["karbamilasyon"] = karbamilasyon_indeksi(kos["ure_M"], kos["T_C"], kos["t_sa"])
    out["karb_akdag_orani"] = out["karbamilasyon"] / CI_AKDAG
    return out, yk


# ── 6. Arama ızgarası ─────────────────────────────────────────────────────────
def izgara() -> pd.DataFrame:
    satir = []
    for T in [50, 55, 60, 65, 70, 75]:
        for t in [4, 6, 8, 12, 16, 20, 24, 36, 48]:
            for ure in [4.5, 5, 6, 7, 8]:
                for F in [20, 30]:
                    for c in [0.2, 0.41, 0.6, 0.83]:      # 2-ME, M
                        satir.append(dict(yontem="2ME", T_C=T, t_sa=t, ure_M=ure, flotte_mL_g=F, indirgen_M=c, sds=1,
                                          sds_g_g=0.03 * F))
    for T in [60, 65, 70, 75]:
        for t in [2, 3, 4, 5, 6, 8, 12, 16, 24]:
            for ure in [6, 8]:
                for F in [20, 30]:
                    for c in [0.041, 0.083, 0.165, 0.25, 0.33]:   # L-sistein, M
                        for sds in [0, 1]:
                            satir.append(dict(yontem="LCYS", T_C=T, t_sa=t, ure_M=ure, flotte_mL_g=F, indirgen_M=c,
                                              sds=sds, sds_g_g=0.03 * F * sds))
    return kosul_tablosu(satir)


def reaktif_miktari(r) -> dict:
    """10 g yıkanmış kuru yün için çözelti ve reaktifler (son hacme tamamlanarak)."""
    V = 10 * r["flotte_mL_g"] / 1000                                   # L
    d = {"cozelti_mL": 1000 * V, "ure_g": r["ure_M"] * MW["ure"] * V, "sds_g": r["sds_g_g"] * 10}
    if r["yontem"] == "2ME":
        g = r["indirgen_M"] * MW["2ME"] * V
        d.update(indirgen_g=g, indirgen_mL=g / YOGUNLUK_2ME)
    else:
        d.update(indirgen_g=r["indirgen_M"] * MW["LCYS"] * V, indirgen_mL=np.nan)
    return d


ESDEGER_PUAN = 1.0   # beklenen verimi yöntemin en iyisine bu kadar yakın koşullar pratikçe eşdeğer sayılır
T_SURE_UST = 24.0    # önerilen koşulda en uzun süre (sa): model 24 sa'ten sonra kazanç görmüyor
# Literatürde sınanmış en düşük indirgen dozu (mmol tiyol / g yün): ρ0 yalnız sistein verisinden öğrenildi; 2-ME'nin pKa'sı
# (9,6) sisteininkinden (8,3) yüksek, pH 9,5-10'da tiyolatın ancak yarısı etkin. Bu yüzden sınanmış dozun altına inilmez.
INDIRGEN_ALT = {"2ME": 12.0, "LCYS": 3.3}


def oneriler(t: pd.DataFrame) -> pd.DataFrame:
    """Uygun bölge: T ≤ 75 °C, karbamilasyon ≤ Akdağ. Her yöntemde (ve SDS durumunda) en yüksek beklenen verime
    1 puandan yakın koşullar 'eşdeğer'dir (tahmin SD'si ~8 puan); bunlar arasında kısa süre, düşük karbamilasyon,
    az indirgen ve az çözelti öne alınır. Eşdeğer olmayanlar beklenen verime göre sıralanır."""
    alt = t["yontem"].map(INDIRGEN_ALT)
    u = t[(t["T_C"] <= T_UST) & (t["karbamilasyon"] <= CI_AKDAG + 1e-9) & (t["t_sa"] <= T_SURE_UST) &
          (t["indirgen_mmol_g"] >= alt - 1e-9)].copy()
    tepe = u.groupby(["yontem", "sds"])["verim_ort"].transform("max")
    u["esdeger"] = u["verim_ort"] >= tepe - ESDEGER_PUAN
    return u.sort_values(["esdeger", "verim_ort"], ascending=[False, False]).pipe(
        lambda d: pd.concat([d[d["esdeger"]].sort_values(["karbamilasyon", "t_sa", "indirgen_mmol_g", "flotte_mL_g"]),
                             d[~d["esdeger"]]]))


# ── 7. Gauss süreci katmanı (kendi verileriniz ≥ 4 satır olunca) ──────────────────
class ArtikGSR:
    OZ = ["T_C", "log_t", "log_rho", "ure_M", "sds", "lcys"]

    def __init__(self, s: Sonsal, kendi: pd.DataFrame):
        from sklearn.gaussian_process import GaussianProcessRegressor
        from sklearn.gaussian_process.kernels import ConstantKernel, Matern, WhiteKernel
        X = Kosullar.df_den(kendi)
        mu = (100 * saf_verim(s.th, X)).mean(0) + s.b_ort.mean()
        r = kendi["deger_yuzde"].to_numpy(float) - mu
        Z = self._oz(kendi)
        self.ort, self.olc = Z.mean(0), Z.std(0) + 1e-9
        ker = ConstantKernel(16.0, (1.0, 400.0)) * Matern(np.ones(Z.shape[1]), (0.3, 30.0), nu=2.5) + \
            WhiteKernel(KOSU_SD ** 2, (1.0, 100.0))
        self.gp = GaussianProcessRegressor(ker, normalize_y=False, n_restarts_optimizer=5, random_state=0)
        self.gp.fit((Z - self.ort) / self.olc, r)

    def _oz(self, df):
        return np.column_stack([df["T_C"], np.log(df["t_sa"]), np.log(df["indirgen_mmol_g"] / SS_MMOL_G),
                                df["ure_M"], df["sds"], (df["yontem"] == "LCYS").astype(float)]).astype(float)

    def tahmin(self, kos):
        m, sd = self.gp.predict((self._oz(kos) - self.ort) / self.olc, return_std=True)
        return m, sd


def beklenen_iyilesme(yk: np.ndarray, en_iyi: float) -> np.ndarray:
    return np.maximum(yk - en_iyi, 0).mean(0)


# ── 8. Doğrulama: birini dışarıda bırak ─────────────────────────────────────────
def loo(egitim, n, tohum):
    satirlar = []
    for i in egitim.index[~egitim["olcum"].isin(SANSURLU)]:
        e = egitim.drop(index=i).reset_index(drop=True)
        s = uydur(e, n=n, tohum=tohum)
        row = egitim.loc[[i]]
        X = Kosullar.df_den(row)
        mu = gozlem_ortalamasi(s.th, X, row["olcum"].to_numpy())[:, 0]
        lab = row["laboratuvar"].iloc[0]
        b_ort, b_var = lab_sapmasi(s.th, e, lab)
        rng = np.random.default_rng(3)
        yk = mu + b_ort + np.sqrt(b_var) * rng.standard_normal(len(mu)) + \
            row["sd_yuzde"].iloc[0] * rng.standard_normal(len(mu))
        y = row["deger_yuzde"].iloc[0]
        satirlar.append(dict(kod=row["kod"].iloc[0], kaynak=row["kaynak"].iloc[0], gozlenen=y,
                             tahmin_ort=yk.mean(), tahmin_sd=yk.std(), P10=np.percentile(yk, 10),
                             P90=np.percentile(yk, 90), z=(y - yk.mean()) / yk.std(),
                             aralikta=bool(np.percentile(yk, 5) <= y <= np.percentile(yk, 95))))
    return pd.DataFrame(satirlar)


# ── 9. Rapor ─────────────────────────────────────────────────────────────────
def ozet_parametre(s: Sonsal):
    d = {}
    for k in ONCUL:
        a, b = s.oncul_th[k], s.th[k]
        d[k] = dict(oncul_medyan=float(np.median(a)), oncul_P10=float(np.percentile(a, 10)),
                    oncul_P90=float(np.percentile(a, 90)), sonsal_medyan=float(np.median(b)),
                    sonsal_P10=float(np.percentile(b, 10)), sonsal_P90=float(np.percentile(b, 90)),
                    daralma=float(1 - (np.percentile(b, 90) - np.percentile(b, 10)) /
                                  max(np.percentile(a, 90) - np.percentile(a, 10), 1e-12)),
                    gerekce=ONCUL[k][2])
    return d


def md_tablo(df, sutunlar, adlar, bicim=None):
    bicim = bicim or {}
    satir = ["| " + " | ".join(adlar) + " |", "|" + "---|" * len(adlar)]
    for _, r in df.iterrows():
        h = []
        for c in sutunlar:
            v = r[c]
            f = bicim.get(c)
            h.append(f(v) if f else (f"{v:.2f}".replace(".", ",") if isinstance(v, float) else str(v)))
        satir.append("| " + " | ".join(h) + " |")
    return "\n".join(satir)


def calistir(arg):
    global CIKTI
    if arg.cikti:
        CIKTI = Path(arg.cikti)
    CIKTI.mkdir(exist_ok=True, parents=True)
    if not SABLON.exists():
        pd.DataFrame(columns=["kod", "tarih", "yontem", "yun_g", "ure_M", "indirgen_M", "flotte_mL_g", "sds_g_g",
                              "pH_baslangic", "T_C", "t_sa", "cozunmeyen_kalinti_g", "liyofilize_g", "protein_orani",
                              "parti", "not"]).to_csv(SABLON, index=False)
    lit, egitim, kendi = veriyi_oku(Path(arg.kendi) if arg.kendi else KENDI)
    s = uydur(egitim, n=arg.n, tohum=arg.tohum)
    print(f"Eğitim satırı: {len(egitim)} (kendi: {len(kendi)}); önem örneklemesi ESS = {s.ess:.0f} / {s.n_oncul}")
    gp = ArtikGSR(s, kendi) if len(kendi) >= 4 else None

    G = izgara()
    T, yk = tahmin(s, G, gp=gp)
    sira = oneriler(T)
    GRUP = {"2ME": ("2ME", 1), "LCYS": ("LCYS", 1), "LCYS_sdssiz": ("LCYS", 0)}
    grup = lambda g: sira[(sira["yontem"] == GRUP[g][0]) & (sira["sds"] == GRUP[g][1])]
    en_iyi = {g: grup(g).iloc[0] for g in GRUP}

    # Referans ve yakın alternatifler
    ref_satir = [
        dict(ad="Akdağ tarifi, 16 sa (şimdiki)", yontem="2ME", T_C=70, t_sa=t_AKDAG, ure_M=4.5, flotte_mL_g=30,
             indirgen_M=0.41, sds=1, sds_g_g=0.96),
        dict(ad="Akdağ tarifi, 48 sa (makaledeki)", yontem="2ME", T_C=70, t_sa=48, ure_M=4.5, flotte_mL_g=30,
             indirgen_M=0.41, sds=1, sds_g_g=0.96),
        dict(ad="Wang 2016 / Bedir 2024 tarifi", yontem="LCYS", T_C=75, t_sa=5, ure_M=8, flotte_mL_g=20,
             indirgen_M=0.165, sds=0, sds_g_g=0),
        dict(ad="Wang tarifi + SDS", yontem="LCYS", T_C=75, t_sa=5, ure_M=8, flotte_mL_g=20, indirgen_M=0.165, sds=1,
             sds_g_g=0.6),
        dict(ad="Trojanowska 2022 sistein", yontem="LCYS", T_C=70, t_sa=24, ure_M=8, flotte_mL_g=20, indirgen_M=0.041,
             sds=1, sds_g_g=0.5),
        dict(ad="Akdağ tarifi, 8 sa (süre testi)", yontem="2ME", T_C=70, t_sa=8, ure_M=4.5, flotte_mL_g=30,
             indirgen_M=0.41, sds=1, sds_g_g=0.96),
    ]
    for ad, r in [("Önerilen: 2-ME", en_iyi["2ME"]), ("Önerilen: L-sistein", en_iyi["LCYS"]),
                  ("Önerilen: L-sistein, SDS'siz", en_iyi["LCYS_sdssiz"])]:
        ref_satir.append(dict(ad=ad, **{k: r[k] for k in ["yontem", "T_C", "t_sa", "ure_M", "flotte_mL_g", "indirgen_M",
                                                          "sds", "sds_g_g"]}))
    R = kosul_tablosu(ref_satir)
    RT, Ryk = tahmin(s, R, gp=gp)

    # Stres testleri (önerilen koşullarda)
    stres = []
    for ad, (deg, acik) in STRES.items():
        lit2, eg2, _ = veriyi_oku(Path(arg.kendi) if arg.kendi else KENDI, akdag_t=deg.get("akdag_t"),
                                  veri_ekle=deg.get("veri_ekle", ()), veri_cikar=deg.get("veri_cikar", ()))
        onc = dict(ONCUL)
        for k, v in deg.get("oncul", {}).items():
            onc[k] = (*v, ONCUL[k][2])
        s2 = uydur(eg2, n=arg.n, tohum=arg.tohum, oncul=onc)
        t2, _ = tahmin(s2, R)
        for _, r in t2.iterrows():
            stres.append(dict(senaryo=ad, aciklama=acik, ad=r["ad"], verim_ort=r["verim_ort"], P_hedef50=r["P_hedef50"],
                              verim_P10=r["verim_P10"], ess=s2.ess))
    stres = pd.DataFrame(stres)
    temk = stres.groupby("ad").agg(P_temkinli=("P_hedef50", "min"), verim_temkinli=("verim_ort", "min"))
    RT = RT.merge(temk, left_on="ad", right_index=True, how="left")
    RT["en_zayif_senaryo"] = [stres.loc[stres[stres["ad"] == a]["P_hedef50"].idxmin(), "senaryo"] for a in RT["ad"]]

    L = loo(egitim, n=arg.n // 2, tohum=arg.tohum)
    par = ozet_parametre(s)

    # Süre-sıcaklık eğrileri (şekiller için)
    egriler = []
    for m, r in [("2ME", en_iyi["2ME"]), ("LCYS", en_iyi["LCYS"])]:
        taban = [50, 60, 70, 75] if m == "2ME" else [60, 65, 70, 75]
        if r["T_C"] not in taban:                         # önerilen sıcaklık her zaman çizilsin (şekil 1 gölgesi)
            taban[int(np.argmin([abs(x - r["T_C"]) for x in taban]))] = int(r["T_C"])
        for Tc in sorted(taban):
            ts = np.array([1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 24, 30, 36, 42, 48, 60, 72], float)
            K = kosul_tablosu([dict(yontem=m, T_C=Tc, t_sa=x, ure_M=r["ure_M"], flotte_mL_g=r["flotte_mL_g"],
                                    indirgen_M=r["indirgen_M"], sds=r["sds"], sds_g_g=r["sds_g_g"]) for x in ts])
            kt, _ = tahmin(s, K)
            egriler.append(dict(yontem=m, T_C=Tc, t=ts.tolist(), ort=kt["verim_ort"].tolist(),
                                P10=kt["verim_P10"].tolist(), P90=kt["verim_P90"].tolist(),
                                karb=kt["karbamilasyon"].tolist()))
    doz = []
    r = en_iyi["LCYS"]
    for sds in [1, 0]:
        cs = np.array([0.02, 0.041, 0.06, 0.083, 0.12, 0.165, 0.2, 0.25, 0.33])
        K = kosul_tablosu([dict(yontem="LCYS", T_C=r["T_C"], t_sa=r["t_sa"], ure_M=r["ure_M"], flotte_mL_g=20,
                                indirgen_M=c, sds=sds, sds_g_g=0.6 * sds) for c in cs])
        kt, _ = tahmin(s, K)
        doz.append(dict(sds=sds, mmol_g=(cs * 20).tolist(), ort=kt["verim_ort"].tolist(), P10=kt["verim_P10"].tolist(),
                        P90=kt["verim_P90"].tolist()))

    # Sonraki deneyler
    if gp is None:
        sonraki = "tarama"   # kendi veriniz yok: PDF'teki ilk tarama planı
        ei = None
    else:
        best = kendi["deger_yuzde"].max()
        T["EI"] = beklenen_iyilesme(yk, best)
        ei = (oneriler(T).sort_values("EI", ascending=False)
              .drop_duplicates(["yontem", "sds", "T_C", "t_sa", "ure_M"]).head(6))
        sonraki = "EI"

    # Çıktılar
    T.to_csv(CIKTI / "izgara_tahminleri.csv", index=False)
    sira.groupby(["yontem", "sds"]).head(15).to_csv(CIKTI / "en_iyi_kosullar.csv", index=False)
    RT.to_csv(CIKTI / "onerilen_ve_referans.csv", index=False)
    stres.to_csv(CIKTI / "stres_testleri.csv", index=False)
    L.to_csv(CIKTI / "loo_dogrulama.csv", index=False)
    egitim.to_csv(CIKTI / "egitim_verisi.csv", index=False)
    if ei is not None:
        ei.to_csv(CIKTI / "sonraki_deneyler.csv", index=False)

    def kayit(r):
        d = {k: (v.item() if hasattr(v, "item") else v) for k, v in r.items()}
        d.update(reaktif_10g=reaktif_miktari(r))
        return d

    J = dict(ess=s.ess, n_oncul=s.n_oncul, egitim_n=len(egitim), kendi_n=len(kendi), CI_akdag=CI_AKDAG,
             b_MAR=dict(ort=float(s.b_ort.mean()), sd=float(np.sqrt(s.b_var.mean() + s.b_ort.var()))),
             parametreler=par, referans=[kayit(r) for _, r in RT.iterrows()],
             en_iyi={m: kayit(r) for m, r in en_iyi.items()},
             ilk15={g: [kayit(r) for _, r in grup(g).head(15).iterrows()] for g in GRUP},
             stres=stres.to_dict("records"), loo=L.to_dict("records"), egriler=egriler, doz=doz, sonraki=sonraki,
             literatur=lit.astype(object).where(lit.notna(), "").to_dict("records"))
    (CIKTI / "model_sonuclari.json").write_text(json.dumps(J, ensure_ascii=False, indent=1, default=float))

    yaz_rapor(J, RT, sira, stres, L, par, egitim)
    print(RT[["ad", "verim_ort", "verim_P10", "verim_P90", "P_hedef50", "P_temkinli", "karb_akdag_orani"]].round(3)
          .to_string())
    return J


def yaz_rapor(J, RT, sira, stres, L, par, egitim):
    y = lambda p: f"%{100 * p:.0f}"
    s1 = lambda v: f"{v:.1f}".replace(".", ",")
    h = ["# Keratin ekstraksiyonu: model raporu", "",
         f"Eğitim satırı {J['egitim_n']} (kendi kaydınız {J['kendi_n']}); önem örneklemesi etkin örnek sayısı "
         f"{J['ess']:.0f}. Verim = saf kuru keratin / yıkanmış kuru yün. Tahminler laboratuvarınız (MAR) içindir; "
         f"laboratuvar sapması b_MAR = {s1(J['b_MAR']['ort'])} ± {s1(J['b_MAR']['sd'])} puan.", "",
         "## Önerilen ve referans koşullar", "",
         md_tablo(RT, ["ad", "yontem", "T_C", "t_sa", "ure_M", "indirgen_M", "flotte_mL_g", "sds", "verim_ort", "verim_P10",
                       "verim_P90", "P_hedef50", "P_temkinli", "en_zayif_senaryo", "karb_akdag_orani"],
                  ["Koşul", "Yöntem", "T °C", "t sa", "Üre M", "İndirgen M", "mL/g", "SDS", "Verim", "P10", "P90",
                   "P(≥%50)", "Temkinli P", "En zayıf senaryo", "Karbamilasyon / Akdağ"],
                  {"P_hedef50": y, "P_temkinli": y, "verim_ort": s1, "verim_P10": s1, "verim_P90": s1,
                   "T_C": lambda v: f"{v:.0f}", "t_sa": lambda v: f"{v:g}", "sds": lambda v: "evet" if v else "hayır"}),
         "", "## Parametreler: öncül → sonsal (medyan [P10-P90])", "",
         "| Parametre | Öncül | Sonsal | Daralma | Gerekçe |", "|---|---|---|---|---|"]
    for k, d in par.items():
        h.append(f"| {k} | {d['oncul_medyan']:.3g} [{d['oncul_P10']:.3g}-{d['oncul_P90']:.3g}] | "
                 f"{d['sonsal_medyan']:.3g} [{d['sonsal_P10']:.3g}-{d['sonsal_P90']:.3g}] | {100 * d['daralma']:.0f}% | "
                 f"{d['gerekce']} |")
    h += ["", "## Birini dışarıda bırak doğrulaması", "",
          md_tablo(L, ["kod", "kaynak", "gozlenen", "tahmin_ort", "P10", "P90", "z", "aralikta"],
                   ["Kod", "Kaynak", "Gözlenen", "Tahmin", "P10", "P90", "z", "%90 aralıkta"]),
          "", "## Stres testleri", "",
          md_tablo(stres, ["senaryo", "ad", "verim_ort", "P_hedef50"], ["Senaryo", "Koşul", "Verim", "P(≥%50)"],
                   {"P_hedef50": y, "verim_ort": s1})]
    (CIKTI / "rapor.md").write_text("\n".join(h) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--kendi", default=None, help="kendi ekstraksiyon kaydı (csv/xlsx)")
    ap.add_argument("--n", type=int, default=150_000)
    ap.add_argument("--cikti", default=None, help="çıktı klasörü (varsayılan: sonuclar_keratin/)")
    ap.add_argument("--tohum", type=int, default=7)
    calistir(ap.parse_args())
