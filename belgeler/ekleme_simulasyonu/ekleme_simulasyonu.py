"""MAA ekleme düzeni simülasyonu: porsiyonlu mu, damla damla mı?

Ana model (kerma_model.py) ekleme düzenini görmez; yalnız toplam süreyi ve "pH korunuyor mu" bilgisini
kullanır. İki düzenin farkı pH'ın tepkime boyunca nasıl seyrettiğindedir. Bu betik onu açıkça hesaplar:

  Tepkime:  MAA + R-NH2 → R-NH-metakriloil + metakrilik asit      (1 asit)
  Hidroliz: MAA + H2O    → 2 metakrilik asit                       (2 asit)

Her iki tepkime de MAA'ya göre birinci derecedendir. Hız, aminin yüksüz (-NH2) kesrine bağlıdır;
o da pH'a bağlıdır. pH her adımda karbonat tamponu + metakrilik asit + amin yük dengesinden çözülür.

Kalibrasyon: kh/k1 oranı, pH sabit tutulduğunda ana modelin Hill eğrisini vermesi için ayarlanır.
MAA hidroliz hızı literatürde ölçülmemiştir (literatur_taramasi.md bölüm 3), bu yüzden geniş taranır.
"""
import numpy as np
from scipy.optimize import brentq

# ── Sabitler (50 °C) ─────────────────────────────────────────────────────────
PKW = 13.26          # suyun iyonlaşması, 50 °C
PKA1, PKA2 = 6.29, 10.17   # karbonik asit, 50 °C
PKA_MA = 4.66        # metakrilik asit
MAA_MMOL_ML = 6.714
V_L = 0.0125         # 12,5 mL
KERATIN_G = 0.625
TAMPON_mM = 250.0    # 0,25 M NaHCO3
NAOH_M = 5.0         # 5 M NaOH


def ph_coz(Na, CT, MA, A_top, pKa_am):
    """Yük dengesinden pH. Bütün derişimler mM."""
    def f(pH):
        H = 1e3 * 10 ** (-pH)
        OH = 1e3 * 10 ** (-(PKW - pH))
        d = 1 + 10 ** (pH - PKA1) + 10 ** (2 * pH - PKA1 - PKA2)
        HCO3 = CT * 10 ** (pH - PKA1) / d
        CO3 = CT * 10 ** (2 * pH - PKA1 - PKA2) / d
        RNH3 = A_top / (1 + 10 ** (pH - pKa_am))
        MAm = MA / (1 + 10 ** (PKA_MA - pH))
        return Na + H + RNH3 - HCO3 - 2 * CO3 - OH - MAm
    return brentq(f, 1.0, 13.5, xtol=1e-7)


def naoh_gerek(hedef_ph, Na, CT, MA, A_top, pKa_am):
    """Hedef pH'a ulaşmak için eklenecek NaOH (mM)."""
    def f(x):
        return ph_coz(Na + x, CT, MA, A_top, pKa_am) - hedef_ph
    if f(0.0) >= 0:
        return 0.0
    ust = 10.0
    while f(ust) < 0 and ust < 2000:
        ust *= 2
    return brentq(f, 0.0, ust, xtol=1e-4)


def besleme(t, duzen):
    """t dakikasına kadar eklenmiş MAA kesri (0-1)."""
    if duzen["tip"] == "porsiyon":
        n, ara = duzen["n"], duzen["ara_dk"]
        return min(1.0, (np.floor(t / ara) + 1) / n) if t >= 0 else 0.0
    return min(1.0, t / duzen["sure_dk"])     # damla damla: doğrusal


def kontrol_anlari(duzen, toplam_dk):
    """pH'ın ölçülüp düzeltildiği anlar (dk)."""
    if duzen["tip"] == "porsiyon":
        # her porsiyondan hemen sonra
        return [i * duzen["ara_dk"] + 0.5 for i in range(duzen["n"])]
    # damla damla: ekleme boyunca sık, sonra seyrek
    a = list(np.arange(0, duzen["sure_dk"] + 1e-9, duzen["kontrol_dk"]))
    return a + list(np.arange(duzen["sure_dk"] + 5, min(toplam_dk, duzen["sure_dk"] + 60), 5))


def calistir(maa_ml_g, duzen, toplam_dk, baslangic_ph, p, dt=0.25):
    """Tek bir sentezi simüle eder. p: örneklenen belirsiz parametreler."""
    A0 = p["amin_mmol_g"] * KERATIN_G / V_L          # toplam amin, mM
    A_acc = A0 * p["ulasilabilir"]                   # tepkimeye girebilen
    A_in = A0 - A_acc                                 # girmeyen (yalnız tamponlar)
    M0 = maa_ml_g * KERATIN_G * MAA_MMOL_ML / V_L    # toplam MAA, mM
    kh = np.log(2) / p["maa_yari_omur_dk"]
    f9 = 1 / (1 + 10 ** (9.0 - p["pKa_am"]))         # pH 9'da yüksüz amin kesri
    k1 = kh / (p["R_mM"] * f9)                        # kalibrasyon: kh/k1 = R × f(pH 9)

    CT, MA, M, reacted = TAMPON_mM, 0.0, 0.0, 0.0
    Na = TAMPON_mM
    Na += naoh_gerek(baslangic_ph, Na, CT, MA, A0, p["pKa_am"])
    naoh_toplam = Na - TAMPON_mM
    anlar = kontrol_anlari(duzen, toplam_dk)
    ph = baslangic_ph
    min_ph, sonraki = ph, 0
    onceki_besleme = 0.0
    for adim in range(int(toplam_dk / dt)):
        t = adim * dt
        while sonraki < len(anlar) and anlar[sonraki] <= t:
            if ph < p["alt_esik"]:
                ek = naoh_gerek(p["hedef_ph"], Na, CT, MA, A_acc + A_in, p["pKa_am"])
                Na += ek
                naoh_toplam += ek
                ph = ph_coz(Na, CT, MA, A_acc + A_in, p["pKa_am"])
            sonraki += 1
        yeni = besleme(t, duzen)
        M += (yeni - onceki_besleme) * M0
        onceki_besleme = yeni
        f_dep = 1 / (1 + 10 ** (p["pKa_am"] - ph))
        v_tep = k1 * M * A_acc * f_dep
        v_hid = kh * M
        d = min(dt, 1.0)
        A_acc -= v_tep * d
        M -= (v_tep + v_hid) * d
        MA += (v_tep + 2 * v_hid) * d
        reacted += v_tep * d
        A_acc, M = max(A_acc, 0.0), max(M, 0.0)
        ph = ph_coz(Na, CT, MA, A_acc + A_in, p["pKa_am"])
        min_ph = min(min_ph, ph)
    return {"derece": 100 * reacted / A0, "min_ph": min_ph, "son_ph": ph,
            "naoh_mL": naoh_toplam * V_L / NAOH_M, "kalan_maa_%": 100 * M / M0}


def R_kalibre(maa_ml_g, hedef_derece, amin_mmol_g, ulasilabilir):
    """pH sabitken Hill eğrisinin derecesini veren R (mM). M0 = ΔA + R·ln(A0/Af)."""
    A0 = amin_mmol_g * KERATIN_G / V_L
    A_acc0 = A0 * ulasilabilir
    M0 = maa_ml_g * KERATIN_G * MAA_MMOL_ML / V_L
    tepkiyen = hedef_derece / 100 * A0
    A_f = A_acc0 - tepkiyen
    if A_f <= 0:
        return np.nan
    return (M0 - tepkiyen) / np.log(A_acc0 / A_f)
