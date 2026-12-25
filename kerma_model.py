#!/usr/bin/env python3
"""
KerMA sentez optimizasyonu: Aşama A modeli (sentez koşulu → metakrilasyon derecesi)

Dayanak: KerMA_egitim_verisi_v3 (Bölüm 0 kurallar, 1 kriterler, 11 alan bilgisi, 13 model).

Model özeti
-----------
derece(x) = m(x) + f(x) + ε
  m(x) : öncül ortalama, Hill doygunluk eğrisi  m = Dmax / (1 + (K / mL_g)^n)
         - eğri BİÇİMİ (n) S2 (jelatin/KB/TNBS) ve S3 (jelatin/DPBS/NMR) görevlerinden öğrenilir
         - KerMA SEVİYE ve ÖLÇEĞİ (Dmax, K) destekleyici S1 satırlarından (A01, A06) kestirilir;
           A04 öncülden çıkarıldı (derecesi doğrulanamadı, bkz. DESTEKLEYICI_HARIC)
         - parametre belirsizliği (Dmax, K, n) kovaryans çekirdeği olarak modele girer,
           böylece kendi veriniz geldikçe bu belirsizlik de daralır
  f(x) : GSR artığı, Matérn 5/2 (ARD); uzunluk ölçekleri S3 görevinden aktarılır veya
         alan bilgisinden (K3-K6) sabitlenir; yeterli L satırı olunca veriden öğrenilir
  ε    : parti gürültüsü, σ ≈ 5 puan (K8); L satırlarındaki tekrar partilerle güncellenir

GSR eğitimine yalnız S1 + kalite A/B + seçilen ölçüm yöntemi (varsayılan TNBS) + girdileri
eksiksiz satırlar ve kendi L satırlarınız girer (Kural 1-5). Eksik değer asla doldurulmaz.

Beş kriter (Bölüm 1; ayrıntı: bölüm 0.7b)
------------------------------------------
  H-1 derece ≥ %55, H-2 basma modülü ≥ 15 kPa (Q1): zorunlu; güven = P(H-1) × P(H-2)
  H-3 şişme %300-600, H-4 bozunma (7. gün kalan kütle ≥ %50): ikincil; Q verisi gelene kadar
      derece kuralıyla (K20): ortalama derece ≥ %65, tercihen %70-80
  H-5 canlılık ≥ %70: ikincil; saflaştırmaya bağlı (K10): diyaliz ≥ 7 gün sabit
Temkinli güven: bölüm 0.7c'deki stres senaryolarında (taban dahil) en düşük güven; aynı MAA'da
en sağlam süreyi seçmek için kullanılır.

Kullanım
--------
    python kerma_model.py                      # varsayılan: TNBS hedefi, ilk tur arama
    python kerma_model.py --yontem NMR         # NMR derecesi için ayrı model (K7)
    python kerma_model.py --aktif reaktif_ml_g,ph_kontrol_kod,ph,sicaklik_c,sure_saat
    python kerma_model.py --kendi-veri kendi_veri/KerMA_L_satirlari.csv

Yeni deney sonuçlarını kendi_veri/KerMA_L_satirlari.csv dosyasına (şablon:
kendi_veri/KerMA_L_sablon.csv) satır olarak ekleyip aynı komutu yeniden çalıştırın.
"""
from __future__ import annotations

import argparse
import json
import sys
import warnings
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.linalg import cho_factor, cho_solve, solve_triangular
from scipy.optimize import least_squares
from scipy.stats import norm
from sklearn.exceptions import ConvergenceWarning
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import ConstantKernel, Matern, WhiteKernel

warnings.filterwarnings("ignore", category=ConvergenceWarning)

# ═════════════════════════════════════════════════════════════════════════════
# 0. YAPILANDIRMA
#    0.1 Dosyalar   0.2 Kimyasal sabitler   0.3 Veri kuralları (Bölüm 0)
#    0.4 Gürültü ve ağırlıklar   0.5 Öncül varsayımları   0.6 Arama uzayı ve deney planı
#    Not: "VARSAYIM" diye işaretli her değer kaynakta yoktur; doğrulanmamış başlangıç
#    değeridir ve kendi verinizle değiştirilmelidir.
# ═════════════════════════════════════════════════════════════════════════════

# ── 0.1 Dosyalar ─────────────────────────────────────────────────────────────
PROJE = Path(__file__).resolve().parent
VARSAYILAN_VERI_KLASORU = PROJE / "cikti"
VARSAYILAN_KENDI_VERI = PROJE / "kendi_veri" / "KerMA_L_satirlari.csv"
VARSAYILAN_SONUC_KLASORU = PROJE / "sonuclar"
DOSYA_SENTEZ = "KerMA_sentez_v3.csv"
DOSYA_HIDROJEL = "KerMA_hidrojel_v3.csv"
DOSYA_HEDEFLER = "KerMA_hedefler_v3.csv"

# ── 0.2 Kimyasal sabitler ────────────────────────────────────────────────────
MAA_MMOL_ML = 6.714  # Bölüm 2: mmol/g = mL/g × 6,714 (MAA)

# ── 0.3 Veri kuralları (Bölüm 0) ─────────────────────────────────────────────
HEDEF_SISTEM = "S1"                 # Kural 1: yalnız S1 KerMA'dır
EGITIM_KALITELERI = ("A", "B")      # Kural 4: eğitimde A ve B; C, D yalnız destekleyici
KENDI_LAB = "KENDİ"                 # Bölüm 12: L satırları

# ── 0.4 Gürültü ve ağırlıklar ────────────────────────────────────────────────
SIGMA_PARTI = 5.0                   # K8: KerMA için σ ≈ 5 puanla başla
SIGMA_PARTI_ONCUL_SD = 4            # VARSAYIM: σ=5 öncülünün "sahte serbestlik derecesi";
                                    # L tekrarlarıyla birleştirilirken ağırlığı
# Kural 5: kendi veri > MAR yayınları > diğer laboratuvarlar. Sayılar VARSAYIM
# (şu an etkisiz: eğitimde literatürden A/B TNBS S1 satırı yok).
LAB_AGIRLIK = {KENDI_LAB: 1.0, "MAR": 0.8}
LAB_AGIRLIK_DIGER = 0.6

# ── 0.5 Öncül varsayımları ───────────────────────────────────────────────────
# Eğri biçimini veren görevler (Kural 1: ayrı görev / eğri biçimi öncülü).
# Her görev kendi Dmax ve K'sını alır; yalnız biçim parametresi n ortaktır (B2).
BICIM_GOREVLERI = {
    "S2 jelatin/KB/TNBS": {"sistem": "S2", "olcum": "TNBS"},
    "S3 jelatin/DPBS/NMR": {"sistem": "S3", "olcum": "NMR"},
}
N_AKTARIM_SD_ORANI = 0.30  # VARSAYIM: jelatin → keratin biçim aktarımı için n'ye ±%30 ek belirsizlik

# Destekleyici KerMA satırlarına (yalnız öncül için) eklenen sistematik sapma SD'si.
# Toplam SD² = SIGMA_PARTI² + teknik SD² + ek SD². Gerekçeleri yanda; ekip onayı 2026-12-03.
DESTEKLEYICI_EK_SD = {
    "A01": (0.0, "MAR protokolü, TNBS, özgün metin; tek fark: tepkime süresi bilinmiyor"),
    "A04": (5.0, "NMR (TNBS değil), farklı lab, ticari keratin, %2, pH 9,4, 45 °C"),
    "A06": (8.0, "ölçüm yöntemi bilinmiyor, özgün metinle doğrulanmadı, PBS, tiyol bloklama"),
}
DESTEKLEYICI_VARSAYILAN_EK_SD = 8.0
# Öncülden çıkarılan destekleyici satırlar ve gerekçeleri. Komut satırında --haric bunun yerine geçer;
# --haric "" hiçbir satırı çıkarmaz (karşılaştırma için).
DESTEKLEYICI_HARIC: dict[str, str] = {
    # Ekip kararı 2026-12-03 (literatür taraması, literatur_taramasi.md bölüm 2):
    "A04": "derece doğrulanamadı: Jiang 2026 %80 değerini Bedir 2024'e dayandırıyor, Bedir 2024 ise KerMA "
           "derecesi bildirmiyor (%80/%85, Hoch ve ark.'nın jelatin sonucunun alıntısı)",
}

# ── 0.5b Literatür öncülleri: süre, sıcaklık, pH kontrolü × asit yükü ──────────
# Kaynak tablo: cikti/KerMA_literatur_v1.csv (literatür taraması, 2026-12-03). Ayrıntı: literatur_taramasi.md
DOSYA_LITERATUR = "KerMA_literatur_v1.csv"
# Süre: m(t) = m∞ · (1 − e^(−t/τ)), yalnız karbonat-bikarbonat (KB) tamponunda uygulanır.
# Shirahama 2016 (KB 0,25 M, pH 9): derece 30 dk'ya kadar artar, 1 sa sonra anlamlı fark yok → τ ≈ 0,25 sa.
TAU_KB_MEDYAN_SA = 0.25
TAU_KB_LOG_SD = 0.8   # VARSAYIM: jelatin → keratin aktarımı için geniş (%95 aralık ≈ 0,05-1,2 sa)
# pH kontrolü × asit yükü: yalnız başta pH ayarı (B) yapılırsa, asit yükü tampon kapasitesini aştığında
# MAA'nın etkin miktarı düşer: x_etkin = x · η,  η = 1 / (1 + c · max(asit_yuku − A0, 0)).
# Porsiyonlu ekleme + pH yeniden ayarı (P) veya sürekli kontrol (S) için η = 1.
# c, Lee 2015 (pH korunmuş ideal eğri) ile MAR B01/B02 (yalnız başta pH ayarı) kalibre edilir; B03 sağlamadır.
ASIT_A0 = 0.5          # VARSAYIM: Shirahama 2016'da asit yükü 0,54'te tek kap (B) zaten %96 veriyor
C_KALIBRASYON_SATIRLARI = ("B01", "B02")
C_SAGLAMA_SATIRI = "B03"
C_AKTARIM_SD = 0.25    # VARSAYIM: jelatin → keratin ve NMR/TNBS farkı için c'ye eklenen belirsizlik

# KerMA GSR girdileri (Bölüm 13) ve alan bilgisinden sabit uzunluk ölçekleri.
KERMA_OZELLIKLER = ["log_ml_g", "ph", "kod_B", "kod_P", "kod_S",
                    "sicaklik_c", "sure_saat", "protein_yuzde", "asit_yuku_orani"]
KERMA_UZUNLUK_ALAN = {          # None = S3 görevinden aktarılır
    "log_ml_g": None,
    "ph": 1.0,                  # VARSAYIM (K3): 1 pH biriminde orta korelasyon
    "kod_B": 1.0, "kod_P": 1.0, "kod_S": 1.0,   # VARSAYIM (K17): B ve P arasında korelasyon ≈ 0,3
    "sicaklik_c": 15.0,         # Literatür: KB'de 35-50 °C arasında anlamlı fark yok (Shirahama 2016);
                                # oda sıcaklığında 1 sa'te %77-91 (Grijalva 2023). Ortalama sıcaklıktan bağımsız.
    "sure_saat": 3.0,           # VARSAYIM (K5): süre etkisinin ana kısmı öncül kinetiğinde (τ); bu artık için
    "protein_yuzde": 5.0,       # VARSAYIM (K6)
    "asit_yuku_orani": 1.0,     # VARSAYIM (K17)
}
AKTARIM_SINIRLARI = {"log_ml_g": (0.3, 3.0), "sicaklik_c": (5.0, 50.0)}  # aktarılan ölçeklere güvenlik sınırı
ARTIK_GENLIK_SINIRI = (3.0, 15.0)  # VARSAYIM: KerMA artık genliği (puan) S3'ten aktarılırken sınırlanır
HIPERPARAMETRE_OGRENME_MIN_SATIR = 10  # bu kadar KerMA eğitim satırı olunca ölçekler veriden öğrenilir

# Jelatin görev GSR'leri için aday girdiler; bir görevde bilinmeyen girdi o görevde kullanılmaz.
GOREV_ADAY_OZELLIKLER = ["log_ml_g", "ph", "sicaklik_c", "sure_saat", "protein_yuzde",
                         "ekleme_hizi_ml_dk", "karistirma_rpm"]

# ── 0.6 Arama uzayı ve deney planı (Bölüm 13) ────────────────────────────────
REFERANS_KOSUL = {  # Bölüm 13 "Sabit": %5 keratin, 0,25 M NaHCO3, pH 9,0, 50 °C, 3 sa
    "reaktif_ml_g": 0.2, "ph_kontrol_kod": "B", "ph": 9.0, "sicaklik_c": 50.0,
    "sure_saat": 3.0, "protein_yuzde": 5.0, "tampon_M": 0.25,
}
ARAMA_IZGARASI = {
    "reaktif_ml_g": np.unique(np.round(np.geomspace(0.1, 0.8, 22), 3)),  # logaritmik
    "ph_kontrol_kod": ["B", "P"],
    "ph": [8.5, 8.75, 9.0, 9.25, 9.5],
    "sicaklik_c": [40.0, 45.0, 50.0, 55.0],
    "sure_saat": [1.0, 2.0, 3.0, 4.0],
    "protein_yuzde": [2.0, 5.0, 10.0],
}
# Aramada değişen girdiler. Ekip isteği (2026-12-03): sıcaklık ve süre de aranır.
# Diğerleri REFERANS_KOSUL'da sabit. --aktif ile değiştirilebilir.
ILK_TUR_AKTIF = ("reaktif_ml_g", "ph_kontrol_kod", "sicaklik_c", "sure_saat")

D_PLANI = [  # Bölüm 13 ilk deney planı
    ("D1", 0.2, "B", "yalnız başlangıçta pH 9,0", "TNBS + NMR"),
    ("D2", 0.2, "P", "6 porsiyon; her porsiyondan sonra pH 9,0-9,5", "TNBS"),
    ("D3", 0.4, "B", "yalnız başlangıçta pH 9,0", "TNBS"),
    ("D4", 0.4, "P", "6 porsiyon; her porsiyondan sonra pH 9,0-9,5", "TNBS"),
    ("D5", 0.6, "B", "yalnız başlangıçta pH 9,0", "TNBS + NMR"),
    ("D6", 0.6, "P", "6 porsiyon; her porsiyondan sonra pH 9,0-9,5", "TNBS + NMR"),
]

# ── 0.7 Aşama B: basma modülü (Bölüm 13, K18) ────────────────────────────────
# Ekip kararı (2026-12-03): H-2 kriteri (≥ 15 kPa) Q1 testinde değerlendirilir
# (GelMA/KerMA 32/8, H04 koşulları); Aşama B modeli Q2 testiyle eğitilir (yalnız KerMA %20).
KRITER_TESTI = "Q1"
EGITIM_TESTI = "Q2"
Q1_ONCUL_KPA, Q1_ONCUL_SD_KPA = 90.0, 10.0   # H04 (bedir2024nano): Q1 koşullarında tek ölçüm
Q1_PARTI_LOG_SD = 0.5    # VARSAYIM: Q1 modülünün parti/derece kaynaklı log-SD'si (~%50); Q1 verisiyle güncellenir
Q1_PARTI_LOG_SD_ONCUL_SD = 2  # VARSAYIM: bu öncülün sahte serbestlik derecesi
P_HEDEF_BASMA = 0.90     # Bölüm 1: P(basma modülü ≥ 15 kPa) ≥ 0,90
ASAMA_B_GSR_MIN_SATIR = 8  # Bölüm 13: ilk 8-10 Q testine kadar kural tabanlı
VARSAYILAN_Q_VERI = PROJE / "kendi_veri" / "KerMA_Q_satirlari.csv"
Q_SABLON_SUTUNLARI = ["id", "kerma_partisi", "test", "basma_modulu_kPa", "basma_sd", "n",
                      "sisme_yuzde", "denge_dk", "kalan_kutle_7gun_yuzde", "canlilik_yuzde",
                      "hucre_yontem", "not"]

# ── 0.7b Beş kriterin modeldeki rolü (Bölüm 1, K10, K15, K18-K20) ─────────────
# H-1, H-2 (birinci aşama, zorunlu): güven = P(H-1) × P(H-2); uygunluk P(H-1) ≥ 0,95 ve P(H-2) ≥ 0,90.
# H-3 şişme, H-4 bozunma (ikincil): ilk 8-10 Q testine kadar kural tabanlı (Bölüm 13). Sentez bu ikisini
#   yalnız derece üzerinden etkiler (K20): yüksek derece bozunmayı yavaşlatır, aşırı derece şişmeyi %300'ün
#   altına iter. Bu yüzden ortalama derece en az %65 (zorunlu), tercihen %70-80 (sıralamada önce gelir).
# H-5 canlılık (ikincil): sentez koşuluna değil saflaştırmaya bağlıdır (K10): diyaliz ≥ 7 gün sabit tutulur.
# H-3, H-4, H-5 de H-2 gibi Q1'de değerlendirilir; derece → özellik ilişkisi Q2'den öğrenilir
# (ekip kararının, 2026-12-03, ikincil kriterlere uzantısı).
DERECE_ORTALAMA_MIN = 65.0            # K15 (parti σ ölçülmemişken) ve K20: ortalama derecenin alt sınırı
DERECE_TERCIH_BANDI = (70.0, 80.0)    # K20: tercih edilen ortalama derece bandı (H-3 ve H-4 için)
H4_KALAN_KUTLE_MIN = 50.0             # Ekip kararı (2026-12-04): 7. gün kalan kütle ≥ %50 ise H-4 geçer
DIYALIZ_MIN_GUN = 7                   # K10 ve Bölüm 13 sabitleri: 12-14 kDa, ≥ 7 gün (H-5)
Q1_REFERANS_SATIRI = "H04"            # hidrojel tablosunda Q1 koşullarındaki tek ölçüm (Bedir 2024)
# Q2'de derece → özellik GSR'leri (ASAMA_B_GSR_MIN_SATIR satırdan sonra; bilgi amaçlı, kriter Q1'de):
# sütun → (hedef dönüşümü, kriter kodu, rapordaki kısa ad)
Q2_OZELLIKLER = {
    "basma_modulu_kPa": ("log", "H-2", "E"),
    "sisme_yuzde": ("log", "H-3", "şişme"),
    "kalan_kutle_7gun_yuzde": ("dogrusal", "H-4", "kalan kütle"),
}

# ── 0.7c Stres testleri ve temkinli güven (ekip kararı 2026-12-04) ─────────────
# Bilinmeyenler kötü çıkarsa güven ne olur? Her senaryo ayrı bir model kurar; temkinli güven, taban
# model dahil bütün senaryoların en düşük güvenidir. PDF eşiklerini taban modelde geçen koşullar içinde,
# aynı MAA miktarında temkinli güveni en yüksek olan (ör. daha uzun süre) seçilir.
# Stres büyüklükleri VARSAYIM'dır: bilinen aralıkların kötü ucuna yakın seçildi.
STRES_TESTLERI = {
    "yavaş tepkime": ({"tau_kb_medyan": 1.0},
                      "keratin jelatinden 4 kat yavaş tepkimeye girer (τ 15 dk → 1 sa); keratinde süre ölçülmedi"),
    "parti farkı σ 7": ({"sigma_parti": 7.0},
                        "partiden partiye fark 5 yerine 7 puan (K8: KerMA tekrar SD'si 2,5-8)"),
    "A06'ya az güven": ({"ek_sd": {"A06": 15.0}},
                        "A06'nın ek sapması 8 → 15 puan (doğrulanmamış, PBS, ölçüm yöntemi bilinmiyor)"),
    "eğri biçimi ×2": ({"n_aktarim_orani": 0.60},
                       "jelatin → keratin eğri biçimi aktarım belirsizliği ±%30 → ±%60"),
    "basma değişkenliği ×2": ({"q1_log_sd": 1.0},
                              "Q1 basma modülünün parti log-SD'si 0,5 → 1,0 (H-2)"),
}

SONRAKI_DENEY_SAYISI = 3
GUVENILIR_SAYISI = 5
TOHUM = 0

# L satırı şablonu (Bölüm 12). Derece yöntem başına ayrı sütundadır (K7).
L_SABLON_SUTUNLARI = [
    "id", "parti_no", "amin_mmol_g", "tarih", "uygulayici",
    "protein_yuzde", "reaktif_ml_g", "tampon_M", "ph", "ph_kontrol_kod",
    "sicaklik_c", "sure_saat",
    "derece_tnbs", "derece_tnbs_sd", "derece_nmr", "derece_nmr_sd", "n_tekrar",
    "ph_kayit", "not",
]


# ═════════════════════════════════════════════════════════════════════════════
# 1. VERİ YÜKLEME
# ═════════════════════════════════════════════════════════════════════════════

def csv_oku(yol: Path) -> pd.DataFrame:
    """CSV'yi okur; 'NA' eksik değer sayılır (Kural 3), başka hiçbir şey doldurulmaz."""
    return pd.read_csv(yol, na_values=["NA"], keep_default_na=True)


def kendi_veriyi_oku(yol: Path, yontem: str) -> tuple[pd.DataFrame, list[str]]:
    """L satırlarını okur ve sentez tablosunun sütun adlarına çevirir.

    Seçilen ölçüm yönteminin derecesi boşsa satır o model için kullanılmaz (doldurulmaz).
    """
    notlar: list[str] = []
    if not yol.exists(): #Bu model için kendi veri dosyası olmalı
        notlar.append(f"Kendi veri dosyası yok ({yol.name}); L satırı kullanılmadı.")
        return pd.DataFrame(), notlar
    ham = csv_oku(yol)
    if ham.empty:
        notlar.append(f"{yol.name} boş; L satırı kullanılmadı.")
        return pd.DataFrame(), notlar
    eksik = [s for s in L_SABLON_SUTUNLARI if s not in ham.columns]
    if eksik:
        raise ValueError(f"{yol.name} şu sütunları içermiyor: {eksik}")
    s_derece = "derece_tnbs" if yontem == "TNBS" else "derece_nmr"
    s_sd = s_derece + "_sd"
    df = ham.copy()
    df["sistem"] = HEDEF_SISTEM
    df["lab"] = KENDI_LAB
    df["kalite"] = "A"
    df["veri_kaynagi"] = "kendi deney"
    df["reaktif"] = "MAA"
    df["olcum"] = yontem
    df["derece_yuzde"] = pd.to_numeric(df[s_derece], errors="coerce")
    df["derece_sd"] = pd.to_numeric(df[s_sd], errors="coerce")
    df["asit_yuku_orani"] = np.nan  # girdilerden hesaplanır (bölüm 3)
    yok = df["derece_yuzde"].isna()
    if yok.any():
        notlar.append(f"{yok.sum()} L satırında {yontem} derecesi yok; bu model için atlandı: "
                      + ", ".join(df.loc[yok, "id"].astype(str)))
    return df.loc[~yok].reset_index(drop=True), notlar


# ═════════════════════════════════════════════════════════════════════════════
# 2. VERİ KATEGORİLERİ (Kural 1-5)
#    egitim        : GSR'ye giren KerMA satırları (S1, A/B, hedef yöntem, girdiler tam) + L
#    destekleyici  : yalnız öncül ortalamayı kuran S1 satırları (mL/g ve derece bilinir)
#    yalniz_aralik : derecesi olan ama mL/g'si bilinmeyen S1 satırları (sağlama/aralık)
#    gorevler      : eğri biçimi ve aktarım için jelatin görevleri (S2, S3)
#    disarida      : modelde kullanılmayan satırlar (gerekçesiyle)
#    hidrojel, hedefler : Aşama B referansı ve kısıtlar
# ═════════════════════════════════════════════════════════════════════════════

@dataclass
class VeriKategorileri:
    egitim: pd.DataFrame
    destekleyici: pd.DataFrame
    yalniz_aralik: pd.DataFrame
    gorevler: dict[str, pd.DataFrame]
    hidrojel: pd.DataFrame
    hedefler: pd.DataFrame
    kayit: pd.DataFrame                      # her satırın kategorisi ve gerekçesi
    notlar: list[str] = field(default_factory=list)


def satir_agirligi(row: pd.Series) -> float:
    """Kural 5-6: sistem ağırlığı × laboratuvar önceliği."""
    return LAB_AGIRLIK.get(row.get("lab"), LAB_AGIRLIK_DIGER)


def verileri_kategorile(sentez: pd.DataFrame, kendi: pd.DataFrame, hidrojel: pd.DataFrame,
                        hedefler: pd.DataFrame, yontem: str, notlar: list[str]) -> VeriKategorileri:
    sentez = ozellik_ekle(sentez)
    kendi = ozellik_ekle(kendi) if not kendi.empty else kendi
    kayit = []

    def kaydet(r, kategori, gerekce):
        kayit.append({"id": r["id"], "sistem": r["sistem"], "kalite": r.get("kalite"),
                      "olcum": r.get("olcum"), "kategori": kategori, "gerekce": gerekce})

    # Sentez tablosunda L ile başlayan satırlar da kendi veri sayılır.
    l_icinde = sentez["id"].astype(str).str.startswith("L")
    if l_icinde.any():
        ek = sentez.loc[l_icinde & (sentez["olcum"] == yontem)].copy()
        ek["lab"] = ek["lab"].fillna(KENDI_LAB)
        kendi = pd.concat([kendi, ek], ignore_index=True) if not kendi.empty else ek
    sentez = sentez.loc[~l_icinde]

    egitim, destek, aralik = [], [], []
    for _, r in sentez.iterrows():
        if r["sistem"] != HEDEF_SISTEM:
            continue
        eksik_girdi = [o for o in KERMA_OZELLIKLER if pd.isna(r.get(o))]
        x_var = pd.notna(r.get("reaktif_ml_g")) and pd.notna(r.get("derece_yuzde"))
        if r["kalite"] in EGITIM_KALITELERI and r["olcum"] == yontem and not eksik_girdi:
            egitim.append(r)
            kaydet(r, "eğitim", f"S1, kalite {r['kalite']}, {yontem}, girdiler tam")
        elif x_var:
            destek.append(r)
            neden = []
            if r["kalite"] not in EGITIM_KALITELERI:
                neden.append(f"kalite {r['kalite']}")
            if r["olcum"] != yontem:
                neden.append(f"ölçüm {r['olcum'] if pd.notna(r['olcum']) else 'bilinmiyor'}")
            if eksik_girdi:
                neden.append("eksik girdi: " + ", ".join(eksik_girdi))
            kaydet(r, "destekleyici (öncül)", "; ".join(neden))
        elif pd.notna(r.get("derece_yuzde")):
            aralik.append(r)
            kaydet(r, "yalnız aralık/sağlama", "mL/g bilinmiyor")
        else:
            kaydet(r, "dışarıda", "derece yok")

    for _, r in kendi.iterrows() if not kendi.empty else []:
        eksik_girdi = [o for o in KERMA_OZELLIKLER if pd.isna(r.get(o))]
        if eksik_girdi:
            kaydet(r, "dışarıda", "L satırı; eksik girdi: " + ", ".join(eksik_girdi))
            notlar.append(f"{r['id']} eksik girdi nedeniyle eğitime girmedi: {eksik_girdi}")
        else:
            egitim.append(r)
            kaydet(r, "eğitim", "kendi deney (L)")

    # Jelatin görevleri (yalnız A/B; Kural 4) EĞRİ BÇİMİ VE ÖLÇEK AKTARIMI İÇİN KULLANILIR RETURN DEF
    gorevler = {}
    for ad, k in BICIM_GOREVLERI.items():
        g = sentez[(sentez["sistem"] == k["sistem"]) & (sentez["olcum"] == k["olcum"])
                   & sentez["kalite"].isin(EGITIM_KALITELERI)
                   & sentez["reaktif_ml_g"].notna() & sentez["derece_yuzde"].notna()]
        gorevler[ad] = g.reset_index(drop=True)
        for _, r in g.iterrows():
            kaydet(r, f"görev: {ad}", "eğri biçimi ve ölçek aktarımı")
    gorev_idleri = set(pd.concat(gorevler.values())["id"])
    for _, r in sentez.iterrows():
        if r["sistem"] != HEDEF_SISTEM and r["id"] not in gorev_idleri:
            neden = []
            if r["kalite"] not in EGITIM_KALITELERI:
                neden.append(f"kalite {r['kalite']}")
            if r["sistem"] in ("S4", "S5"):
                neden.append("ipek fibroini; KerMA modeline karışmaz (Kural 1)")
            elif r["olcum"] not in [k["olcum"] for k in BICIM_GOREVLERI.values()] or neden == []:
                neden.append(f"ölçüm {r['olcum']} bu görevde kullanılmıyor (Kural 2)")
            if pd.isna(r.get("reaktif_ml_g")):
                neden.append("mL/g yok")
            kaydet(r, "dışarıda", "; ".join(neden))

    def cerceve(liste):
        return pd.DataFrame(liste).reset_index(drop=True) if liste else pd.DataFrame(columns=sentez.columns)

    return VeriKategorileri(
        egitim=cerceve(egitim), destekleyici=cerceve(destek), yalniz_aralik=cerceve(aralik),
        gorevler=gorevler, hidrojel=hidrojel, hedefler=hedefler,
        kayit=pd.DataFrame(kayit), notlar=notlar)


# ═════════════════════════════════════════════════════════════════════════════
# 3. ÖZELLİKLER (girdi dönüşümleri; yalnız hesap, asla tahminle doldurma)
# ═════════════════════════════════════════════════════════════════════════════

def ozellik_ekle(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for s in ["reaktif_ml_g", "protein_yuzde", "tampon_M", "ph", "sicaklik_c", "sure_saat",
              "asit_yuku_orani", "derece_yuzde", "derece_sd"]:
        if s in df:
            df[s] = pd.to_numeric(df[s], errors="coerce")
    x = df["reaktif_ml_g"]
    df["log_ml_g"] = np.where(x > 0, np.log(x.where(x > 0)), np.nan)
    kod = df["ph_kontrol_kod"] if "ph_kontrol_kod" in df else pd.Series(np.nan, index=df.index)
    for k in "BPS":
        df[f"kod_{k}"] = np.where(kod.isna(), np.nan, (kod == k).astype(float))
    # Asit yükü (Bölüm 2): 2 × mM / (tampon_M × 1000); mM = mL/g × protein% × 10 × 6,714
    hesap = 2 * x * df["protein_yuzde"] * 10 * MAA_MMOL_ML / (df["tampon_M"] * 1000)
    maa = df.get("reaktif", pd.Series("MAA", index=df.index)).eq("MAA")
    mevcut = df["asit_yuku_orani"] if "asit_yuku_orani" in df else pd.Series(np.nan, index=df.index)
    df["asit_yuku_orani"] = mevcut.where(mevcut.notna(), hesap.where(maa))
    return df



def tasarim_matrisi(df: pd.DataFrame, ozellikler: list[str]) -> np.ndarray:
    return df[ozellikler].to_numpy(dtype=float)


# ═════════════════════════════════════════════════════════════════════════════
# 4. ÖNCÜL: MEKANİSTİK DOYGUNLUK EĞRİSİ
#    m = Hill(x_etkin; Dmax, K, n) · (1 − e^(−t/τ))
#    Hill(x) = Dmax / (1 + (K/x)^n),  x_etkin = x · η,  η = 1/(1 + c·max(asit_yuku − A0, 0)) (yalnız B)
#    θ = [Dmax, log K, n, log τ, c]; kovaryans Σθ modele J Σθ Jᵀ çekirdeği olarak girer.
#    Parametreler θ = [Dmax, log K, n]. Kovaryans Σθ, modele J Σθ Jᵀ çekirdeği olarak girer.
# ═════════════════════════════════════════════════════════════════════════════

def hill(x, D, logK, n):
    u = np.exp(np.clip(n * (logK - np.log(x)), -50, 50))
    return D / (1 + u)


# Öncül girdileri (Z): her koşul için [mL/g, süre sa, asit yükü, pH korunuyor mu (P/S), KB tamponu mu]
Z_SUTUN = ["x", "t", "a", "korunan_ph", "kb"]


def oncul_girdileri(df: pd.DataFrame) -> np.ndarray:
    """Öncül ortalamanın girdileri. Bilinmeyen süre veya asit yükü, öncülde ilgili çarpanı
    devre dışı bırakır (plato / tampon aşılmadı sayılır) ve raporda belirtilir; GSR girdisi doldurulmaz."""
    n = len(df)
    x = df["reaktif_ml_g"].to_numpy(float)
    t = df["sure_saat"].to_numpy(float) if "sure_saat" in df else np.full(n, np.nan)
    a = df["asit_yuku_orani"].to_numpy(float) if "asit_yuku_orani" in df else np.full(n, np.nan)
    kod = df["ph_kontrol_kod"] if "ph_kontrol_kod" in df else pd.Series([np.nan] * n)
    korunan = kod.isin(["P", "S"]).to_numpy(float)
    if "cozucu_tampon" in df:
        tam = df["cozucu_tampon"].astype(str).str.lower()
        kb = (tam.str.contains("karbonat") | tam.str.contains("nahco3") | tam.str.contains("bikarbonat")).to_numpy(float)
        kb[df["cozucu_tampon"].isna().to_numpy()] = 1.0  # L satırları ve adaylar: KB protokolü (Bölüm 13)
    else:
        kb = np.ones(n)
    return np.column_stack([x, t, a, korunan, kb])


def mekanistik_ortalama(Z: np.ndarray, theta: np.ndarray) -> np.ndarray:
    D, logK, n, logtau, c = theta
    x, t, a, korunan, kb = (Z[:, i] for i in range(5))
    asim = np.where(np.isfinite(a), np.maximum(a - ASIT_A0, 0.0), 0.0)
    eta = np.where(korunan > 0, 1.0, 1.0 / (1.0 + c * asim))
    g_t = np.where((kb > 0) & np.isfinite(t), 1.0 - np.exp(-np.nan_to_num(t) / np.exp(logtau)), 1.0)
    return hill(x * eta, D, logK, n) * g_t


@dataclass
class MekanistikOncul:
    theta: np.ndarray       # [Dmax, logK, n, logτ, c]
    kov: np.ndarray         # 5×5
    kaynak: str = ""

    def ortalama(self, Z):
        return mekanistik_ortalama(np.atleast_2d(Z), self.theta)

    def J(self, Z):
        """Sayısal türev ∂m/∂θ (merkezi fark)."""
        Z = np.atleast_2d(Z)
        J = np.empty((len(Z), len(self.theta)))
        for i in range(len(self.theta)):
            h = 1e-5 * max(1.0, abs(self.theta[i]))
            tp, tm = self.theta.copy(), self.theta.copy()
            tp[i] += h
            tm[i] -= h
            J[:, i] = (mekanistik_ortalama(Z, tp) - mekanistik_ortalama(Z, tm)) / (2 * h)
        return J

    def kovaryans(self, Z1, Z2):
        return self.J(Z1) @ self.kov @ self.J(Z2).T

    def sd(self, Z):
        J = self.J(Z)
        return np.sqrt(np.maximum(np.einsum("ij,jk,ik->i", J, self.kov, J), 0.0))


def _kov_jakobyenden(jac: np.ndarray) -> np.ndarray:
    return np.linalg.pinv(jac.T @ jac)


def ortak_bicim_uydur(gorevler: dict[str, pd.DataFrame]) -> dict:
    """Jelatin görevlerine ortak n, göreve özel Dmax ve K ile Hill eğrisi uydurur.

    Her görevin hata SD'si artıklarından iteratif olarak kestirilir; böylece görevler
    arası biçim uyuşmazlığı n'nin standart hatasına yansır.
    """
    adlar = list(gorevler)
    veri = [(g["reaktif_ml_g"].to_numpy(float), g["derece_yuzde"].to_numpy(float),
             g["derece_sd"].fillna(0).to_numpy(float)) for g in gorevler.values()]
    sig = np.full(len(adlar), 2.0)
    p0 = []
    for x, y, _ in veri:
        p0 += [min(max(y.max(), 15), 99), np.log(np.median(x))]
    p0 = np.array(p0 + [1.5])
    alt = np.array([10, np.log(1e-3)] * len(adlar) + [0.3])
    ust = np.array([100, np.log(10)] * len(adlar) + [6.0])

    def artik(p):
        n = p[-1]
        out = []
        for i, (x, y, sd) in enumerate(veri):
            out.append((hill(x, p[2 * i], p[2 * i + 1], n) - y) / np.sqrt(sd**2 + sig[i]**2))
        return np.concatenate(out)

    for _ in range(4):
        cozum = least_squares(artik, p0, bounds=(alt, ust))
        p0 = cozum.x
        for i, (x, y, _) in enumerate(veri):
            ham = hill(x, p0[2 * i], p0[2 * i + 1], p0[-1]) - y
            sig[i] = max(np.sqrt(np.sum(ham**2) / max(len(y) - 1, 1)), 1.0)
    kov = _kov_jakobyenden(cozum.jac)
    sonuc = {"n": p0[-1], "n_se": float(np.sqrt(kov[-1, -1])), "gorevler": {}}
    for i, ad in enumerate(adlar):
        sonuc["gorevler"][ad] = {"Dmax": p0[2 * i], "K_ml_g": float(np.exp(p0[2 * i + 1])),
                                 "artik_sd": float(sig[i]), "satir": len(veri[i][1])}
    return sonuc


def destekleyici_sd(df: pd.DataFrame, sigma_parti: float | None = None,
                    ek_sd: dict[str, float] | None = None) -> np.ndarray:
    """Destekleyici satırın toplam SD'si. sigma_parti ve ek_sd stres testlerinde varsayılanın yerine geçer."""
    sigma_parti = SIGMA_PARTI if sigma_parti is None else sigma_parti
    tablo = {**{k: v[0] for k, v in DESTEKLEYICI_EK_SD.items()}, **(ek_sd or {})}
    ek = np.array([tablo.get(i, DESTEKLEYICI_VARSAYILAN_EK_SD) for i in df["id"]])
    teknik = df["derece_sd"].fillna(0).to_numpy(float)
    return np.sqrt(sigma_parti**2 + teknik**2 + ek**2)


def kerma_oncul_uydur(destek: pd.DataFrame, n0: float, n0_sd: float, lit: dict,
                      tau_kb_medyan: float | None = None, sigma_parti: float | None = None,
                      ek_sd: dict[str, float] | None = None) -> MekanistikOncul:
    """KerMA Dmax ve K'sını destekleyici satırlardan kestirir; n (jelatin biçimi), τ (Shirahama) ve
    c (Lee + MAR kalibrasyonu) öncül olarak girer ve veriyle birlikte güncellenir.
    Son üç argüman yalnız stres testlerinde verilir (varsayılan: bölüm 0 değerleri)."""
    Z = oncul_girdileri(destek)
    y = destek["derece_yuzde"].to_numpy(float)
    s = destekleyici_sd(destek, sigma_parti, ek_sd)
    lt0 = np.log(TAU_KB_MEDYAN_SA if tau_kb_medyan is None else tau_kb_medyan)
    lt_sd = TAU_KB_LOG_SD
    c0, c_sd = lit["c"], lit["c_sd"]

    def artik(p):
        return np.concatenate([(mekanistik_ortalama(Z, p) - y) / s,
                               [(p[2] - n0) / n0_sd, (p[3] - lt0) / lt_sd, (p[4] - c0) / c_sd]])

    x = destek["reaktif_ml_g"].to_numpy(float)
    p0 = np.array([min(max(y.max() * 1.1, 30), 99), np.log(np.median(x)) if len(x) else np.log(0.2), n0, lt0, c0])
    cozum = least_squares(artik, p0, bounds=([20, np.log(0.005), 0.3, np.log(0.01), 0.0],
                                             [100, np.log(20), 6.0, np.log(10.0), 5.0]))
    return MekanistikOncul(theta=cozum.x, kov=_kov_jakobyenden(cozum.jac),
                           kaynak="destekleyici: " + ", ".join(destek["id"]))


# ── 4b. Literatür kalibrasyonu ────────────────────────────────────────────────

def literatur_oncullerini_kur(lit_df: pd.DataFrame, sentez: pd.DataFrame) -> dict:
    """Literatür tablosundan (KerMA_literatur_v1.csv) öncül parametrelerini kestirir.

    c: pH korunmuş ideal eğri (Lee 2015, P) ile yalnız başta pH ayarlı MAR jelatin satırları (B01, B02)
       karşılaştırılır. Her satır için ideal eğride aynı dereceyi veren x_etkin bulunur;
       η = x_etkin / x,  c = (1/η − 1) / (asit_yuku − A0). B03 (Shirahama, asit yükü 0,54) sağlamadır.
    τ_PBS: Aljaber 2025 süre serisinden (bilgi amaçlı; arama uzayı KB'dir).
    """
    sonuc = {"notlar": []}
    ideal = lit_df[lit_df["kullanim"] == "ideal_egri"].sort_values("reaktif_ml_g")
    xi, di = ideal["reaktif_ml_g"].to_numpy(float), ideal["derece_yuzde"].to_numpy(float)
    sentez = ozellik_ekle(sentez)
    c_satir = []
    for sid in C_KALIBRASYON_SATIRLARI:
        r = sentez[sentez["id"] == sid].iloc[0]
        if r["derece_yuzde"] >= di.max() or r["asit_yuku_orani"] - ASIT_A0 < 0.3:
            continue
        x_etkin = float(np.interp(r["derece_yuzde"], di, xi))
        eta = x_etkin / r["reaktif_ml_g"]
        c_satir.append({"id": sid, "asit_yuku": r["asit_yuku_orani"], "derece": r["derece_yuzde"],
                        "olcum": r["olcum"], "x": r["reaktif_ml_g"], "x_etkin": x_etkin, "eta": eta,
                        "c": (1 / eta - 1) / (r["asit_yuku_orani"] - ASIT_A0)})
    ct = pd.DataFrame(c_satir)
    c = float(ct["c"].mean())
    c_yayilim = float(ct["c"].std(ddof=1)) if len(ct) > 1 else 0.3
    sonuc.update(c=c, c_sd=float(np.sqrt(c_yayilim**2 + C_AKTARIM_SD**2)), c_tablo=ct)
    # Sağlama
    r = sentez[sentez["id"] == C_SAGLAMA_SATIRI].iloc[0]
    eta = 1 / (1 + c * max(r["asit_yuku_orani"] - ASIT_A0, 0))
    sonuc["saglama"] = {"id": C_SAGLAMA_SATIRI, "asit_yuku": float(r["asit_yuku_orani"]), "eta": eta,
                        "gercek": float(r["derece_yuzde"]),
                        "tahmin": float(np.interp(r["reaktif_ml_g"] * eta, xi, di))}
    # pH kontrolü etkisi (Lee 2015 Tablo 1; bilgi)
    ph = lit_df[lit_df["kullanim"].isin(["ph_kontrol_bilgi", "ideal_egri"]) & (lit_df["reaktif_ml_g"] == 0.1)]
    sonuc["ph_kontrol"] = ph[["id", "cozucu_tampon", "ph_kontrol_kod", "derece_yuzde", "derece_sd"]]
    # Süre: PBS'te birinci derece kinetik uydurma (Aljaber 2025; bilgi amaçlı)
    sr = lit_df[lit_df["kullanim"] == "sure_bilgi"]
    if len(sr) >= 2:
        t, d = sr["sure_saat"].to_numpy(float), sr["derece_yuzde"].to_numpy(float)
        cz = least_squares(lambda q: q[0] * (1 - np.exp(-t / np.exp(q[1]))) - d, [90, 0.0],
                           bounds=([30, np.log(0.01)], [100, np.log(50)]))
        sonuc["tau_pbs"] = {"Dinf": float(cz.x[0]), "tau_sa": float(np.exp(cz.x[1])), "n": len(sr)}
    return sonuc


# ═════════════════════════════════════════════════════════════════════════════
# 5. GAUSS SÜRECİ MODELLERİ
#    5.1 Jelatin görev GSR'si (scikit-learn; hiperparametreler veriden)
#    5.2 KerMA GSR'si (scikit-learn Matérn çekirdeği + Hill öncül kovaryansı)
# ═════════════════════════════════════════════════════════════════════════════

def gorev_ozellikleri(df: pd.DataFrame) -> list[str]:
    """Bir görevde bilinmeyen (herhangi bir satırda NA) veya sabit girdi o görevde kullanılmaz."""
    secilen = []
    for o in GOREV_ADAY_OZELLIKLER:
        if o not in df:
            continue
        v = pd.to_numeric(df[o], errors="coerce")
        if v.notna().all() and v.nunique() > 1:
            secilen.append(o)
    return secilen


# Sınırlar S3 LOO hatasına göre seçildi (log_ml_g alt sınırı 0,2 iken RMSE 4,30; 0,05 iken 3,56).
# KerMA'ya aktarılırken AKTARIM_SINIRLARI ayrıca uygulanır.
GOREV_UZUNLUK_BASLANGIC = {"log_ml_g": (1.0, (0.05, 20)), "ph": (1.0, (0.1, 20)),
                           "sicaklik_c": (10.0, (3, 500)), "sure_saat": (2.0, (0.1, 100)),
                           "protein_yuzde": (5.0, (0.5, 100)), "ekleme_hizi_ml_dk": (1.0, (0.05, 50)),
                           "karistirma_rpm": (100.0, (5, 1e4))}


def gorev_gsr_uydur(df: pd.DataFrame, ozellikler: list[str]) -> tuple[GaussianProcessRegressor, tuple]:
    """Göreve özel Hill ortalaması + Matérn 5/2 ARD artık GSR'si (gürültü veriden)."""
    x = df["reaktif_ml_g"].to_numpy(float)
    y = df["derece_yuzde"].to_numpy(float)
    cozum = least_squares(lambda p: hill(x, *p) - y, [min(y.max(), 99), np.log(np.median(x)), 1.5],
                          bounds=([10, np.log(1e-3), 0.3], [100, np.log(10), 6.0]))
    m = hill(x, *cozum.x)
    ls = [GOREV_UZUNLUK_BASLANGIC[o][0] for o in ozellikler]
    sinir = [GOREV_UZUNLUK_BASLANGIC[o][1] for o in ozellikler]
    cekirdek = (ConstantKernel(25.0, (1.0, 400.0))
                * Matern(length_scale=ls, length_scale_bounds=sinir, nu=2.5)
                + WhiteKernel(4.0, (0.1, 100.0)))
    gsr = GaussianProcessRegressor(cekirdek, normalize_y=False, n_restarts_optimizer=8, random_state=TOHUM)
    gsr.fit(tasarim_matrisi(df, ozellikler), y - m)
    return gsr, tuple(cozum.x)


def gorev_gsr_parametreleri(gsr: GaussianProcessRegressor, ozellikler: list[str]) -> dict:
    k = gsr.kernel_
    return {"genlik": float(np.sqrt(k.k1.k1.constant_value)),
            "uzunluk": dict(zip(ozellikler, np.atleast_1d(k.k1.k2.length_scale).astype(float))),
            "gurultu_sd": float(np.sqrt(k.k2.noise_level))}


class KerMAGSR:
    """KerMA Aşama A modeli.

    Kovaryans:  k(x, x') = genlik² · Matérn₅/₂(x, x'; ARD) + J(x) Σθ J(x')ᵀ
    Ortalama :  Hill öncülü m(x)
    Gürültü  :  her satıra σ_parti² / ağırlık (sklearn'deki alpha ile aynı anlam)
    Veri yokken model öncülün kendisidir; veri geldikçe hem artık hem öncül belirsizliği daralır.
    """

    def __init__(self, oncul: MekanistikOncul, uzunluk: np.ndarray, genlik: float, sigma_parti: float):
        self.oncul = oncul
        self.genlik = genlik
        self.uzunluk = np.asarray(uzunluk, float)
        self.sigma_parti = sigma_parti
        self.cekirdek = (ConstantKernel(genlik**2, "fixed")
                         * Matern(length_scale=self.uzunluk, length_scale_bounds="fixed", nu=2.5))
        self.X = np.empty((0, len(self.uzunluk)))
        self.Z = np.empty((0, len(Z_SUTUN)))
        self.y = np.empty(0)
        self.alpha = np.empty(0)

    def _K(self, X1, Z1, X2, Z2):
        return self.cekirdek(X1, X2) + self.oncul.kovaryans(Z1, Z2)

    def fit(self, X, Z, y, agirlik):
        self.X, self.Z, self.y = np.asarray(X, float), np.atleast_2d(np.asarray(Z, float)), np.asarray(y, float)
        self.alpha = self.sigma_parti**2 / np.asarray(agirlik, float)
        if len(self.y):
            K = self._K(self.X, self.Z, self.X, self.Z) + np.diag(self.alpha) + 1e-8 * np.eye(len(self.y))
            self._L = cho_factor(K, lower=True)
            self._a = cho_solve(self._L, self.y - self.oncul.ortalama(self.Z))
        return self

    def predict(self, X, Z):
        """Gizil ortalama ve SD'si (μ, σ_f); yeni bir partinin SD'si σ_y = √(σ_f² + σ_parti²)."""
        X, Z = np.asarray(X, float), np.atleast_2d(np.asarray(Z, float))
        m = self.oncul.ortalama(Z)
        var = self.genlik**2 + self.oncul.sd(Z) ** 2
        if not len(self.y):
            return m, np.sqrt(var)
        ks = self._K(X, Z, self.X, self.Z)
        mu = m + ks @ self._a
        v = solve_triangular(self._L[0], ks.T, lower=True)
        var = np.maximum(var - np.sum(v**2, axis=0), 1e-9)
        return mu, np.sqrt(var)

    def kopya_ile_ekle(self, X_yeni, x_yeni, y_yeni):
        """Sahte gözlem ekleyerek yeni model döndürür (toplu öneri için kriging believer)."""
        yeni = KerMAGSR(self.oncul, self.uzunluk, self.genlik, self.sigma_parti)
        agirlik = np.concatenate([self.sigma_parti**2 / self.alpha, np.ones(len(y_yeni))]) if len(self.y) \
            else np.ones(len(y_yeni))
        return yeni.fit(np.vstack([self.X, X_yeni]), np.vstack([self.Z, x_yeni]),
                        np.concatenate([self.y, y_yeni]), agirlik)


def parti_sigmasi(egitim: pd.DataFrame, sigma0: float | None = None) -> tuple[float, str]:
    """K8: σ_parti = 5 öncülünü L satırlarındaki tekrar partilerle birleştirir (sigma0: stres testi öncülü)."""
    s0 = SIGMA_PARTI if sigma0 is None else sigma0
    l = egitim[egitim["lab"] == KENDI_LAB] if len(egitim) else egitim
    if len(l) < 2:
        return s0, f"öncül değer {s0} (K8); tekrar parti verisi yok"
    anahtar = l[KERMA_OZELLIKLER].round(4).astype(str).agg("|".join, axis=1)
    ss, sd = 0.0, 0
    for _, g in l.groupby(anahtar):
        if len(g) > 1:
            ss += float(np.sum((g["derece_yuzde"] - g["derece_yuzde"].mean()) ** 2))
            sd += len(g) - 1
    if sd == 0:
        return s0, f"öncül değer {s0} (K8); aynı koşulda tekrar yok"
    s2 = (SIGMA_PARTI_ONCUL_SD * s0**2 + ss) / (SIGMA_PARTI_ONCUL_SD + sd)
    return float(np.sqrt(s2)), f"öncül {s0} ile {sd} serbestlik dereceli L tekrarları birleştirildi"


def kerma_uzunluklari(s3_param: dict | None) -> tuple[np.ndarray, dict]:
    kaynak = {}
    ls = []
    for o in KERMA_OZELLIKLER:
        deger = KERMA_UZUNLUK_ALAN[o]
        if deger is None:
            if s3_param and o in s3_param["uzunluk"]:
                alt, ust = AKTARIM_SINIRLARI[o]
                ham = s3_param["uzunluk"][o]
                deger = float(np.clip(ham, alt, ust))
                kaynak[o] = f"S3'ten aktarıldı ({ham:.3g}" + (f", [{alt}, {ust}] aralığına kırpıldı)" if deger != ham else ")")
            else:
                deger = float(np.mean(AKTARIM_SINIRLARI[o]))
                kaynak[o] = "S3'te yok; sınırların ortası"
        else:
            kaynak[o] = "alan bilgisi (VARSAYIM)"
        ls.append(deger)
    return np.array(ls), kaynak


def kerma_hiperparametre_ogren(egitim, oncul, ls0, genlik0, sigma) -> tuple[np.ndarray, float, str]:
    """Yeterli L satırı varsa uzunluk ve genliği sklearn ile veriden öğrenir (sınırlı MLE)."""
    if len(egitim) < HIPERPARAMETRE_OGRENME_MIN_SATIR:
        return ls0, genlik0, (f"sabit (eğitim satırı {len(egitim)} < {HIPERPARAMETRE_OGRENME_MIN_SATIR}); "
                              "S3 aktarımı + alan bilgisi")
    X = tasarim_matrisi(egitim, KERMA_OZELLIKLER)
    r = egitim["derece_yuzde"].to_numpy(float) - oncul.ortalama(oncul_girdileri(egitim))
    alpha = sigma**2 / egitim.apply(satir_agirligi, axis=1).to_numpy(float)
    cek = (ConstantKernel(genlik0**2, (1.0, 400.0))
           * Matern(length_scale=ls0, length_scale_bounds=[(l / 5, l * 5) for l in ls0], nu=2.5))
    gsr = GaussianProcessRegressor(cek, alpha=alpha, n_restarts_optimizer=8, random_state=TOHUM).fit(X, r)
    return (np.atleast_1d(gsr.kernel_.k2.length_scale).astype(float),
            float(np.sqrt(gsr.kernel_.k1.constant_value)), "veriden öğrenildi (öncül ±5 kat sınır)")


@dataclass
class ModelKurulumu:
    """Aşama A modelinin kurulumu (taban model veya bir stres senaryosu)."""
    model: KerMAGSR
    oncul: MekanistikOncul
    n0: float
    n0_sd: float
    sigma: float
    sigma_not: str
    ls: np.ndarray
    ls_kaynak: dict
    genlik: float
    hp_not: str


def kerma_modeli_kur(egitim: pd.DataFrame, destek: pd.DataFrame, bicim: dict, s3_param: dict, lit: dict,
                     senaryo: dict | None = None) -> ModelKurulumu:
    """Öncülü ve GSR'yi kurar, eğitim satırlarını modele işler. senaryo (STRES_TESTLERI) verilirse
    ilgili varsayımlar (τ, σ_parti, ek SD, n aktarım belirsizliği) onunla değiştirilir."""
    s = senaryo or {}
    n0 = bicim["n"]
    n0_sd = float(np.sqrt(bicim["n_se"] ** 2 + (s.get("n_aktarim_orani", N_AKTARIM_SD_ORANI) * n0) ** 2))
    oncul = kerma_oncul_uydur(destek, n0, n0_sd, lit, s.get("tau_kb_medyan"), s.get("sigma_parti"), s.get("ek_sd"))
    sigma, sigma_not = parti_sigmasi(egitim, s.get("sigma_parti"))
    ls0, ls_kaynak = kerma_uzunluklari(s3_param)
    genlik0 = float(np.clip(s3_param["genlik"], *ARTIK_GENLIK_SINIRI))
    ls, genlik, hp_not = kerma_hiperparametre_ogren(egitim, oncul, ls0, genlik0, sigma)
    model = KerMAGSR(oncul, ls, genlik, sigma)
    if len(egitim):
        model.fit(tasarim_matrisi(egitim, KERMA_OZELLIKLER), oncul_girdileri(egitim),
                  egitim["derece_yuzde"], egitim.apply(satir_agirligi, axis=1))
    return ModelKurulumu(model, oncul, n0, n0_sd, sigma, sigma_not, ls, ls_kaynak, genlik, hp_not)


# ═════════════════════════════════════════════════════════════════════════════
# 6. DOĞRULAMA (birini dışarıda bırak)
# ═════════════════════════════════════════════════════════════════════════════

def loo_ozet(y, mu, sd) -> dict:
    y, mu, sd = map(np.asarray, (y, mu, sd))
    z = (y - mu) / sd
    return {"n": int(len(y)), "RMSE": float(np.sqrt(np.mean((y - mu) ** 2))),
            "MAE": float(np.mean(np.abs(y - mu))), "ort_|z|": float(np.mean(np.abs(z))),
            "kapsama_%95": float(np.mean(np.abs(z) <= 1.96))}


def loo_gorev(df: pd.DataFrame, ozellikler: list[str]) -> tuple[pd.DataFrame, dict]:
    """Görev GSR'si için LOO: her katlamada Hill ve GSR yeniden uydurulur."""
    satirlar = []
    for i in range(len(df)):
        egit = df.drop(index=i).reset_index(drop=True)
        test = df.iloc[[i]]
        gsr, th = gorev_gsr_uydur(egit, ozellikler)
        r, s = gsr.predict(tasarim_matrisi(test, ozellikler), return_std=True)  # s gürültüyü içerir
        m = hill(test["reaktif_ml_g"].to_numpy(float), *th)
        sadece_hill = m[0]
        satirlar.append({"id": test["id"].iloc[0], "gercek": test["derece_yuzde"].iloc[0],
                         "tahmin": m[0] + r[0], "sd": s[0], "yalniz_hill": sadece_hill,
                         "sabit_ortalama": egit["derece_yuzde"].mean()})
    t = pd.DataFrame(satirlar)
    ozet = loo_ozet(t["gercek"], t["tahmin"], t["sd"])
    ozet["RMSE_yalniz_hill"] = float(np.sqrt(np.mean((t["gercek"] - t["yalniz_hill"]) ** 2)))
    ozet["RMSE_sabit_ortalama"] = float(np.sqrt(np.mean((t["gercek"] - t["sabit_ortalama"]) ** 2)))
    return t, ozet


def loo_oncul(destek: pd.DataFrame, n0, n0_sd, genlik, lit) -> tuple[pd.DataFrame, dict | None]:
    """KerMA öncülünün sağlaması: bir destekleyici satır çıkarılır, kalanlarla tahmin edilir."""
    if len(destek) < 3:
        return pd.DataFrame(), None
    satirlar = []
    for i in range(len(destek)):
        egit = destek.drop(index=i).reset_index(drop=True)
        test = destek.iloc[[i]]
        on = kerma_oncul_uydur(egit, n0, n0_sd, lit)
        x = oncul_girdileri(test)
        sd = np.sqrt(on.sd(x) ** 2 + genlik**2 + destekleyici_sd(test) ** 2)
        satirlar.append({"id": test["id"].iloc[0], "olcum": test["olcum"].iloc[0],
                         "gercek": test["derece_yuzde"].iloc[0], "tahmin": on.ortalama(x)[0], "sd": sd[0]})
    t = pd.DataFrame(satirlar)
    return t, loo_ozet(t["gercek"], t["tahmin"], t["sd"])


def loo_kerma(egitim, oncul, ls, genlik, sigma) -> tuple[pd.DataFrame, dict | None]:
    if len(egitim) < 3:
        return pd.DataFrame(), None
    satirlar = []
    for i in range(len(egitim)):
        egit = egitim.drop(index=i).reset_index(drop=True)
        test = egitim.iloc[[i]]
        mdl = KerMAGSR(oncul, ls, genlik, sigma).fit(
            tasarim_matrisi(egit, KERMA_OZELLIKLER), oncul_girdileri(egit), egit["derece_yuzde"],
            egit.apply(satir_agirligi, axis=1))
        mu, sf = mdl.predict(tasarim_matrisi(test, KERMA_OZELLIKLER), oncul_girdileri(test))
        satirlar.append({"id": test["id"].iloc[0], "gercek": test["derece_yuzde"].iloc[0],
                         "tahmin": mu[0], "sd": float(np.sqrt(sf[0] ** 2 + sigma**2))})
    t = pd.DataFrame(satirlar)
    return t, loo_ozet(t["gercek"], t["tahmin"], t["sd"])


# ═════════════════════════════════════════════════════════════════════════════
# 7. TAHMİN (koşul tablosu → μ ± σ, P(derece ≥ eşik))
# ═════════════════════════════════════════════════════════════════════════════

def kosul_tablosu(satirlar: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame([{**REFERANS_KOSUL, **s} for s in satirlar])
    df["reaktif"] = "MAA"
    return ozellik_ekle(df)


def tahmin_et(model: KerMAGSR, kosullar: pd.DataFrame, esik: float) -> pd.DataFrame:
    mu, sf = model.predict(tasarim_matrisi(kosullar, KERMA_OZELLIKLER), oncul_girdileri(kosullar))
    sy = np.sqrt(sf**2 + model.sigma_parti**2)
    out = kosullar.copy()
    out["mu"] = mu
    out["sd_ortalama"] = sf               # ortalama derecenin belirsizliği
    out["sd_parti"] = sy                  # tek bir yeni partinin belirsizliği
    out["alt_%95"] = mu - 1.96 * sy
    out["ust_%95"] = mu + 1.96 * sy
    out["alt_sinir_1.645"] = mu - 1.645 * sy   # K15 kısıtı: ≥ eşik olmalı
    out["P_derece_esik"] = norm.sf((esik - mu) / sy)
    # K15/K20: ortalama derece alt sınırı ve tercih bandı (H-3, H-4 için kural tabanlı)
    alt, ust = DERECE_TERCIH_BANDI
    out["derece_min_ok"] = mu >= DERECE_ORTALAMA_MIN
    out["bantta"] = (mu >= alt) & (mu <= ust)
    out["P_bant"] = norm.cdf((ust - mu) / sy) - norm.cdf((alt - mu) / sy)   # bir partinin bantta olma olasılığı
    return out


# ═════════════════════════════════════════════════════════════════════════════
# 8. ÖNERİ: kısıtlı beklenen iyileşme  a(x) = EI(x) × P(derece ≥ 55 | x) × P(E ≥ 15 | x)
# ═════════════════════════════════════════════════════════════════════════════

def en_az_maa_uygun(model, kosullar, esik, p_hedef, basma_uygun=True) -> float | None:
    """P(derece ≥ eşik) ≥ p_hedef ve ortalama derece ≥ DERECE_ORTALAMA_MIN (K15, K20) olan koşulların
    en küçük MAA miktarı (yoksa None). H-2 kısıtı (Q1) sağlanmıyorsa hiçbir koşul uygun değildir."""
    if not len(kosullar) or not basma_uygun:
        return None
    t = tahmin_et(model, kosullar, esik)
    u = t[(t["P_derece_esik"] >= p_hedef) & t["derece_min_ok"]]
    return float(u["reaktif_ml_g"].min()) if len(u) else None


def aday_izgarasi(aktif: tuple[str, ...]) -> pd.DataFrame:
    eksenler = {k: (ARAMA_IZGARASI[k] if k in aktif else [REFERANS_KOSUL[k]]) for k in ARAMA_IZGARASI}
    izgara = pd.MultiIndex.from_product(list(eksenler.values()), names=list(eksenler)).to_frame(index=False)
    izgara["tampon_M"] = REFERANS_KOSUL["tampon_M"]
    izgara["reaktif"] = "MAA"
    return ozellik_ekle(izgara)


def _esitlik_bozucu(df: pd.DataFrame) -> pd.DataFrame:
    """Bölüm 1 ikincil amaçları: en az MAA, en kısa süre; sonra referans protokole yakınlık."""
    uzak = (df["ph_kontrol_kod"] != REFERANS_KOSUL["ph_kontrol_kod"]).astype(float)
    for k in ("ph", "sicaklik_c", "protein_yuzde"):
        uzak += (df[k] - REFERANS_KOSUL[k]).abs() / max(np.ptp(ARAMA_IZGARASI[k]), 1e-9)
    return df.assign(_uzak=uzak)


def sonraki_deneyler(model, adaylar, egitim, esik, p_hedef, sayi, asama_b) -> tuple[pd.DataFrame, float | None, str]:
    """Kısıtlı beklenen iyileşme (bilinen amaç, belirsiz kısıt; Gelbart 2014, Gardner 2014).

    Amaç (Bölüm 1): en az MAA. İyileşme = mevcut en iyi uygun koşula göre göreli MAA tasarrufu,
        a(x) = [(MAA* − MAA(x)) / MAA*]+ × P(derece ≥ 55 | x) × P(E ≥ 15 | x)
    MAA*: gözlenmiş (L) koşullar içinde P ≥ p_hedef olan en az MAA; yoksa modelin tahmini.
    Toplu seçim: kriging believer. Seçilen koşula sahte gözlem (y = μ) eklenir; o koşul artık
    uygun görünüyorsa MAA* güncellenir. Aynı koşul iki kez seçilmez. Hiçbir koşulda iyileşme
    kalmazsa en belirsiz koşul (keşif) seçilir. Süre ve referansa uzaklık eşitlik bozucudur.
    """
    b_ok = asama_b.basma_uygun
    maa_best = en_az_maa_uygun(model, egitim, esik, p_hedef, b_ok) if len(egitim) else None
    kaynak = "gözlenen L koşulu"
    if maa_best is None:
        maa_best = en_az_maa_uygun(model, adaylar, esik, p_hedef, b_ok)
        kaynak = "model tahmini (gözlenmiş uygun koşul yok)"
    p_b = asama_b.p_basma
    adaylar = adaylar.reset_index(drop=True)
    secilen, kullanilan, kullanilan_cift = [], set(), set()
    mdl = model
    for k in range(sayi):
        t = tahmin_et(mdl, adaylar, esik)
        x = t["reaktif_ml_g"].to_numpy(float)
        t["iyilesme"] = 1.0 if maa_best is None else np.clip((maa_best - x) / maa_best, 0, None)
        t["P_basma_15"] = p_b
        t["edinim"] = t["iyilesme"] * t["P_derece_esik"] * t["P_basma_15"]
        t = _esitlik_bozucu(t).drop(index=list(kullanilan))
        # Aynı (MAA, pH kontrolü) çifti bir partide iki kez önerilmez (yalnız T/t farkı bilgi kazandırmaz)
        cift = list(zip(t["reaktif_ml_g"].round(4), t["ph_kontrol_kod"]))
        t = t[[c not in kullanilan_cift for c in cift]]
        if t["edinim"].max() > 0:
            t = t.sort_values(["edinim", "reaktif_ml_g", "sure_saat", "_uzak"], ascending=[False, True, True, True])
        else:
            t = t.sort_values(["sd_ortalama", "_uzak"], ascending=[False, True])
        en_iyi = t.iloc[[0]]
        kullanilan.add(en_iyi.index[0])
        kullanilan_cift.add((round(float(en_iyi["reaktif_ml_g"].iloc[0]), 4), en_iyi["ph_kontrol_kod"].iloc[0]))
        secilen.append(en_iyi.assign(sira=k + 1, MAA_referans=maa_best))
        mdl = mdl.kopya_ile_ekle(tasarim_matrisi(en_iyi, KERMA_OZELLIKLER),
                                 oncul_girdileri(en_iyi), en_iyi["mu"].to_numpy(float))
        if en_az_maa_uygun(mdl, en_iyi, esik, p_hedef, b_ok) is not None:
            yeni = float(en_iyi["reaktif_ml_g"].iloc[0])
            maa_best = yeni if maa_best is None else min(maa_best, yeni)
    # Seçilen koşulların asıl (sahte gözlemsiz) modeldeki tahmini raporlanır
    sec = pd.concat(secilen, ignore_index=True)
    asil = asama_b.ekle(tahmin_et(model, sec[list(REFERANS_KOSUL) + ["reaktif"]].pipe(ozellik_ekle), esik))
    for s in ["sira", "MAA_referans", "iyilesme", "edinim"]:
        asil[s] = sec[s].to_numpy()
    asil.loc[asil["MAA_referans"].isna(), "iyilesme"] = np.nan  # referans yokken tasarruf tanımsız
    return asil, (None if not secilen else secilen[0]["MAA_referans"].iloc[0]), kaynak


def guvenilir_oneriler(model, adaylar, esik, p_hedef, sayi, asama_b, stres) -> pd.DataFrame:
    """Bölüm 1 optimumu, beş kriterle:
    uygun  = P(derece ≥ 55) ≥ 0,95 (H-1) ve P(E_Q1 ≥ 15) ≥ 0,90 (H-2) ve ortalama derece ≥ %65 (K15, K20).
    sıra   = önce ortalaması %70-80 bandında olanlar (K20: H-3, H-4), sonra en az MAA; aynı MAA'da
             temkinli güveni en yüksek olan (stres testleri), sonra en kısa süre ve referansa yakınlık.
    H-5 sentez koşulundan bağımsızdır (diyaliz ≥ 7 gün sabit). Yeterli uygun koşul yoksa en yüksek
    olasılıklılar (uygun değil diye işaretli) eklenir."""
    t = stres.ekle(asama_b.ekle(tahmin_et(model, adaylar, esik)), esik)
    t["uygun"] = (t["P_derece_esik"] >= p_hedef) & asama_b.basma_uygun & t["derece_min_ok"]
    t = _esitlik_bozucu(t)
    # Temkinli güven tam yüzde puanıyla karşılaştırılır: 1 puandan küçük farklar için süre uzatılmaz.
    t["_temk_sira"] = (100 * t["P_temkinli"]).round()
    # Her (MAA, pH kontrolü) çifti için tek satır: uygunsa temkinli güveni en yüksek (eşitse en kısa
    # süreli, referansa en yakın) olanı, değilse olasılığı en yüksek olanı
    uygun = (t[t["uygun"]].sort_values(["bantta", "reaktif_ml_g", "_temk_sira", "sure_saat", "_uzak"],
                                       ascending=[False, True, False, True, True])
             .drop_duplicates(["reaktif_ml_g", "ph_kontrol_kod"]))
    diger = (t[~t["uygun"]].sort_values(["P_toplam", "P_temkinli", "_uzak"], ascending=[False, False, True])
             .drop_duplicates(["reaktif_ml_g", "ph_kontrol_kod"]))
    return pd.concat([uygun, diger]).head(sayi).reset_index(drop=True)


# ═════════════════════════════════════════════════════════════════════════════
# 8b. AŞAMA B: beş kriterin ürün tarafı (kriterler Q1'de, derece → özellik öğrenmesi Q2'de)
#     H-2       : P(E_Q1 ≥ 15 kPa); öncül H04 tek ölçümü, kendi Q1 ölçümleriyle güncellenir (log-normal)
#     H-3/4/5   : Q1 kanıtı (H04 + kendi Q1 ölçümleri; geçen / ölçülen); sentez koşulundan bağımsız
#     Q2        : derece → E, şişme ve 7. gün kalan kütle GSR'leri (≥ ASAMA_B_GSR_MIN_SATIR satır; bilgi amaçlı)
# 8c. STRES TESTLERİ: temkinli güven
# ═════════════════════════════════════════════════════════════════════════════

Q_SAYISAL_SUTUNLAR = ("basma_modulu_kPa", "sisme_yuzde", "kalan_kutle_7gun_yuzde", "canlilik_yuzde")


def q_verisini_oku(yol: Path) -> tuple[pd.DataFrame, list[str]]:
    if not yol.exists():
        q, notlar = pd.DataFrame(columns=Q_SABLON_SUTUNLARI), [f"Q veri dosyası yok ({yol.name}); Q satırı kullanılmadı."]
    else:
        q, notlar = csv_oku(yol), []
        eksik = [s for s in Q_SABLON_SUTUNLARI if s not in q.columns]
        if eksik:
            raise ValueError(f"{yol.name} şu sütunları içermiyor: {eksik}")
    for s in Q_SAYISAL_SUTUNLAR:
        q[s] = pd.to_numeric(q[s], errors="coerce")
    return q, notlar


@dataclass
class KriterEsikleri:
    """KerMA_hedefler_v3.csv'deki beş kriterin eşikleri."""
    derece: float                    # H-1: derece ≥ (%)
    basma_kPa: float                 # H-2: basma modülü ≥ (kPa)
    sisme: tuple[float, float]       # H-3: şişme aralığı (%)
    bozunma_gun: float               # H-4: ≥ gün; o gün kalan kütle ≥ H4_KALAN_KUTLE_MIN
    canlilik: float                  # H-5: canlılık ≥ (%, kontrole göre)


def kriter_esikleri(hedefler: pd.DataFrame) -> KriterEsikleri:
    e = dict(zip(hedefler["kod"], hedefler["esik"].astype(str).str.strip()))
    alt, ust = (float(v) for v in e["H-3"].split("-"))
    return KriterEsikleri(float(e["H-1"]), float(e["H-2"]), (alt, ust), float(e["H-4"]), float(e["H-5"]))


def kriter_gecer(kod: str, v, e: KriterEsikleri):
    """Ölçülen (veya örneklenen) değerin kriteri geçip geçmediği (H-2, H-3, H-4, H-5)."""
    v = np.asarray(v, float)
    if kod == "H-2":
        return v >= e.basma_kPa
    if kod == "H-3":
        return (v >= e.sisme[0]) & (v <= e.sisme[1])
    if kod == "H-4":
        return v >= H4_KALAN_KUTLE_MIN
    if kod == "H-5":
        return v >= e.canlilik
    raise ValueError(kod)


def q1_basma_olasiligi(q: pd.DataFrame, esik_kPa: float, parti_log_sd: float) -> tuple[float, float, float, str]:
    """H-2: P(E_Q1 ≥ eşik). Öncül H04 tek ölçümü (log-normal); kendi Q1 ölçümleriyle güncellenir.
    Döner: (olasılık, log ortalama, log SD, kaynak)."""
    q1 = q[(q["test"] == KRITER_TESTI) & (q["basma_modulu_kPa"] > 0)]
    on_log = np.log(Q1_ONCUL_KPA)
    if len(q1) == 0:
        log_ort = on_log
        log_sd = float(np.sqrt((Q1_ONCUL_SD_KPA / Q1_ONCUL_KPA) ** 2 + parti_log_sd**2))
        kaynak = (f"{Q1_REFERANS_SATIRI} tek ölçümü ({Q1_ONCUL_KPA:g} ± {Q1_ONCUL_SD_KPA:g} kPa; KerMA derecesi "
                  f"bilinmiyor) + VARSAYIM log-SD {parti_log_sd}; Q1 verisi yok")
    else:
        y = np.log(q1["basma_modulu_kPa"].to_numpy(float))
        tum = np.r_[on_log, y]
        log_ort = float(tum.mean())
        ss = float(np.sum((y - y.mean()) ** 2)) if len(y) > 1 else 0.0
        s2 = (Q1_PARTI_LOG_SD_ONCUL_SD * parti_log_sd**2 + ss) / (Q1_PARTI_LOG_SD_ONCUL_SD + len(y) - 1)
        log_sd = float(np.sqrt(s2 * (1 + 1 / len(tum))))
        kaynak = f"{Q1_REFERANS_SATIRI} + {len(y)} kendi Q1 ölçümü (geometrik ort. {np.exp(y.mean()):.1f} kPa)"
    return float(norm.sf((np.log(esik_kPa) - log_ort) / log_sd)), log_ort, log_sd, kaynak


def q1_ikincil_kanit(q: pd.DataFrame, hidrojel: pd.DataFrame, e: KriterEsikleri) -> pd.DataFrame:
    """H-3, H-4, H-5 için Q1 kanıtı: referans satırı (H04) ve kendi Q1 ölçümleri; geçen / ölçülen.
    Q1'de KerMA polimerin yalnız %20'sidir; bu kriterler sentez koşulundan bağımsız raporlanır (K18-K20)."""
    q1 = q[q["test"] == KRITER_TESTI]
    ref = hidrojel[hidrojel["id"] == Q1_REFERANS_SATIRI]
    ref = ref.iloc[0] if len(ref) else None
    tanim = {  # kod: (kriter, Q sütunu, H04 karar sütunu, H04 değer sütunu)
        "H-3": ("şişme", "sisme_yuzde", "k_sisme", "sisme_yuzde"),
        "H-4": ("bozunma", "kalan_kutle_7gun_yuzde", "k_bozunma7", "bozunma"),
        "H-5": ("canlılık", "canlilik_yuzde", "k_canlilik70", "canlilik_yuzde"),
    }
    satirlar = []
    for kod, (ad, q_sutun, ref_karar, ref_deger) in tanim.items():
        olculen, gecen, ayrinti = 0, 0, []
        if ref is not None and pd.notna(ref.get(ref_karar)):
            ok = str(ref[ref_karar]).startswith("geçer")
            olculen, gecen = 1, int(ok)
            deger = str(ref[ref_deger]).split(" (")[0]
            ayrinti.append(f"{Q1_REFERANS_SATIRI}: {deger} → {'geçer' if ok else 'kalır'}")
        v = q1[q_sutun].dropna().to_numpy(float)
        if len(v):
            ok = kriter_gecer(kod, v, e)
            olculen += len(v)
            gecen += int(ok.sum())
            ayrinti.append(f"kendi Q1: {int(ok.sum())}/{len(v)} geçer (" + ", ".join(f"{x:g}" for x in v) + ")")
        satirlar.append({"kod": kod, "kriter": ad, "olculen": olculen, "gecen": gecen,
                         "ayrinti": "; ".join(ayrinti) if ayrinti else "ölçüm yok"})
    return pd.DataFrame(satirlar)


def q2_gsr_kur(q2: pd.DataFrame, sutun: str, donusum: str) -> tuple[GaussianProcessRegressor | None, dict | None, int]:
    """Q2: derece → özellik GSR'si ve LOO özeti (dönüştürülmüş birimde). Yetersiz veri: (None, None, n)."""
    v = pd.to_numeric(q2[sutun], errors="coerce") if len(q2) else pd.Series(dtype=float)
    d = q2[v.notna() & ((v > 0) if donusum == "log" else True)] if len(q2) else q2
    if len(d) < ASAMA_B_GSR_MIN_SATIR:
        return None, None, len(d)
    X = d[["derece"]].to_numpy(float)
    y = d[sutun].to_numpy(float)
    y = np.log(y) if donusum == "log" else y

    def uydur(X_, y_):
        cek = ConstantKernel(1.0, (0.01, 100.0)) * Matern(20.0, (3.0, 300.0), nu=2.5) + WhiteKernel(0.05, (1e-3, 1.0))
        return GaussianProcessRegressor(cek, normalize_y=True, n_restarts_optimizer=5, random_state=TOHUM).fit(X_, y_)

    gsr = uydur(X, y)
    mu, sd = [], []
    for i in range(len(y)):
        m, s = uydur(np.delete(X, i, 0), np.delete(y, i)).predict(X[[i]], return_std=True)
        mu.append(m[0])
        sd.append(s[0])
    return gsr, loo_ozet(y, mu, sd), len(d)


@dataclass
class AsamaB:
    esikler: KriterEsikleri
    p_basma: float                     # P(E_Q1 ≥ eşik), koşuldan bağımsız (Q1'de KerMA payı %20)
    log_ort: float
    log_sd: float
    q1_kaynak: str
    ikincil: pd.DataFrame              # H-3, H-4, H-5 için Q1 kanıtı
    q2_gsr: dict = field(default_factory=dict)   # sütun → GSR (derece → dönüştürülmüş özellik)
    q2_loo: dict = field(default_factory=dict)   # sütun → LOO özeti (dönüştürülmüş birimde)
    q2_n: dict = field(default_factory=dict)     # sütun → dereceye bağlanmış Q2 satırı

    @property
    def basma_uygun(self) -> bool:
        return self.p_basma >= P_HEDEF_BASMA

    def ekle(self, t: pd.DataFrame) -> pd.DataFrame:
        """Tahmin tablosuna H-2 olasılığı, güven (H-1 × H-2) ve (varsa) Q2 tahminlerini ekler."""
        t = t.copy()
        t["P_basma_15"] = self.p_basma
        t["P_toplam"] = t["P_derece_esik"] * t["P_basma_15"]
        t["guven_yuzde"] = 100 * t["P_toplam"]  # H-1 ve H-2'nin birlikte sağlanma olasılığı (%)
        rng = np.random.default_rng(TOHUM)
        for sutun, gsr in self.q2_gsr.items():
            donusum, kod, _ = Q2_OZELLIKLER[sutun]
            med, p = [], []
            for mu, sd in zip(t["mu"], t["sd_parti"]):
                d = rng.normal(mu, sd, 300)[:, None]       # partinin derecesi belirsiz: örneklenir
                m, s = gsr.predict(d, return_std=True)
                v = rng.normal(m, s)
                v = np.exp(v) if donusum == "log" else v
                med.append(float(np.median(v)))
                p.append(float(np.mean(kriter_gecer(kod, v, self.esikler))))
            t[f"Q2_{sutun}_medyan"] = med
            t[f"P_Q2_{kod}"] = p
        return t


def asama_b_kur(q: pd.DataFrame, l_ham: pd.DataFrame, yontem: str, esikler: KriterEsikleri,
                hidrojel: pd.DataFrame) -> AsamaB:
    p, log_ort, log_sd, kaynak = q1_basma_olasiligi(q, esikler.basma_kPa, Q1_PARTI_LOG_SD)
    ab = AsamaB(esikler, p, log_ort, log_sd, kaynak, q1_ikincil_kanit(q, hidrojel, esikler))

    # Q2 satırları L partilerine kerma_partisi ile bağlanır; girdi seçilen yöntemin derecesidir
    s_derece = "derece_tnbs" if yontem == "TNBS" else "derece_nmr"
    q2 = q[q["test"] == EGITIM_TESTI]
    if len(q2) and len(l_ham) and s_derece in l_ham:
        bag = l_ham[["id", s_derece]].rename(columns={"id": "kerma_partisi", s_derece: "derece"})
        q2 = q2.merge(bag, on="kerma_partisi", how="left")
        q2["derece"] = pd.to_numeric(q2["derece"], errors="coerce")
        q2 = q2[q2["derece"].notna()]
    else:
        q2 = q2.iloc[0:0].assign(derece=pd.Series(dtype=float))
    for sutun, (donusum, _, _) in Q2_OZELLIKLER.items():
        gsr, loo, n = q2_gsr_kur(q2, sutun, donusum)
        ab.q2_n[sutun] = n
        if gsr is not None:
            ab.q2_gsr[sutun], ab.q2_loo[sutun] = gsr, loo
    return ab


@dataclass
class StresTesti:
    """Temkinli güven: taban model ve her stres senaryosunda güven (H-1 × H-2); en düşüğü temkinli güvendir."""
    senaryolar: dict[str, tuple[KerMAGSR, float]]   # ad → (senaryo modeli, senaryodaki P(E_Q1 ≥ 15))

    def ekle(self, t: pd.DataFrame, esik: float) -> pd.DataFrame:
        t = t.copy()
        X, Z = tasarim_matrisi(t, KERMA_OZELLIKLER), oncul_girdileri(t)
        g = {"taban": t["P_toplam"].to_numpy(float)}
        for ad, (m, p_b) in self.senaryolar.items():
            mu, sf = m.predict(X, Z)
            g[ad] = norm.sf((esik - mu) / np.sqrt(sf**2 + m.sigma_parti**2)) * p_b
        g = pd.DataFrame(g, index=t.index)
        for ad in g:
            t[f"P_stres|{ad}"] = g[ad]
        t["P_temkinli"] = g.min(axis=1)
        t["temkinli_guven_yuzde"] = 100 * t["P_temkinli"]
        t["en_zayif_senaryo"] = g.idxmin(axis=1)
        return t


def stres_testi_kur(egitim, destek, bicim, s3_param, lit, q, esik_kPa) -> StresTesti:
    senaryolar = {}
    for ad, (degisim, _) in STRES_TESTLERI.items():
        kur = kerma_modeli_kur(egitim, destek, bicim, s3_param, lit, degisim)
        p_b = q1_basma_olasiligi(q, esik_kPa, degisim.get("q1_log_sd", Q1_PARTI_LOG_SD))[0]
        senaryolar[ad] = (kur.model, p_b)
    return StresTesti(senaryolar)


# ═════════════════════════════════════════════════════════════════════════════
# 9. RAPOR
# ═════════════════════════════════════════════════════════════════════════════

def md_tablo(df: pd.DataFrame, sutunlar: list[str], basliklar: list[str] | None = None, ondalik=2) -> str:
    """Markdown tablo. Olasılık sütunları (adı "P_" ile başlayan) yüzde olarak yazılır."""
    basliklar = basliklar or sutunlar
    satirlar = ["| " + " | ".join(basliklar) + " |", "|" + "---|" * len(sutunlar)]
    for _, r in df.iterrows():
        h = []
        for s in sutunlar:
            v = r[s]
            if isinstance(v, (bool, np.bool_)):
                h.append("evet" if v else "hayır")
            elif s.startswith("P_") and isinstance(v, (float, np.floating)) and not pd.isna(v):
                h.append(f"%{100 * v:.1f}")
            elif isinstance(v, (float, np.floating)):
                h.append("NA" if pd.isna(v) else f"{v:.{ondalik}f}")
            else:
                h.append(str(v))
        satirlar.append("| " + " | ".join(h) + " |")
    return "\n".join(satirlar)


KOSUL_SUTUNLARI = ["reaktif_ml_g", "ph_kontrol_kod", "ph", "sicaklik_c", "sure_saat", "protein_yuzde"]
KOSUL_BASLIK = ["MAA mL/g", "pH kod", "pH", "T °C", "t sa", "keratin %"]
TAHMIN_SUTUNLARI = ["mu", "sd_ortalama", "sd_parti", "alt_%95", "ust_%95", "P_derece_esik",
                    "P_basma_15", "P_toplam"]
TAHMIN_BASLIK = ["μ %", "σ ortalama", "σ parti", "%95 alt", "%95 üst", "P(≥55)",
                 "P(E_Q1≥15)", "güven: P(ikisi)"]


# ═════════════════════════════════════════════════════════════════════════════
# ANA AKIŞ
# ═════════════════════════════════════════════════════════════════════════════

def calistir(args) -> None:
    veri = Path(args.veri_klasoru)
    sonuc = Path(args.sonuc_klasoru)
    sonuc.mkdir(parents=True, exist_ok=True)
    yontem = args.yontem
    aktif = tuple(a.strip() for a in args.aktif.split(",")) if args.aktif else ILK_TUR_AKTIF
    bilinmeyen = [a for a in aktif if a not in ARAMA_IZGARASI]
    if bilinmeyen:
        sys.exit(f"--aktif içinde bilinmeyen değişken: {bilinmeyen}; seçenekler: {list(ARAMA_IZGARASI)}")

    # 1. Veri ve kriterler
    sentez = csv_oku(veri / DOSYA_SENTEZ)
    hidrojel = csv_oku(veri / DOSYA_HIDROJEL)
    hedefler = csv_oku(veri / DOSYA_HEDEFLER)
    lit_df = csv_oku(veri / DOSYA_LITERATUR)
    lit = literatur_oncullerini_kur(lit_df, sentez)
    kendi, notlar = kendi_veriyi_oku(Path(args.kendi_veri), yontem)
    esikler = kriter_esikleri(hedefler)
    esik, esik_basma = esikler.derece, esikler.basma_kPa
    q, q_not = q_verisini_oku(Path(args.q_veri))
    notlar += q_not
    l_ham = csv_oku(Path(args.kendi_veri)) if Path(args.kendi_veri).exists() else pd.DataFrame()
    asama_b = asama_b_kur(q, l_ham, yontem, esikler, hidrojel)

    # 2. Kategoriler
    kat = verileri_kategorile(sentez, kendi, hidrojel, hedefler, yontem, notlar)

    # 4-5. Biçim öncülü ve S3 görev GSR'si
    bicim = ortak_bicim_uydur(kat.gorevler)
    s3_ad = "S3 jelatin/DPBS/NMR"
    s3 = kat.gorevler[s3_ad]
    s3_oz = gorev_ozellikleri(s3)
    s3_gsr, _ = gorev_gsr_uydur(s3, s3_oz)
    s3_param = gorev_gsr_parametreleri(s3_gsr, s3_oz)

    # Destekleyici satırlar eğitimde olan satırları içermez (çift sayım yok)
    destek = kat.destekleyici[~kat.destekleyici["id"].isin(kat.egitim["id"] if len(kat.egitim) else [])]
    if args.haric is not None:
        haric = {h.strip(): "komut satırı (--haric)" for h in args.haric.split(",") if h.strip()}
    else:
        haric = DESTEKLEYICI_HARIC
    for h, gerekce in haric.items():
        notlar.append(f"{h} öncülden çıkarıldı: {gerekce}.")
    destek = destek[~destek["id"].isin(list(haric))].reset_index(drop=True)
    # Çıkarılan satır başka bir kategoriden de modele girmesin: NMR kipinde A04 (Jiang 2026, NMR, kalite B)
    # destekleyici değil eğitim satırı sayılıyordu ve çıkarılmasına rağmen GSR'ye giriyordu (24 Aralık 2026).
    if len(kat.egitim):
        kat.egitim = kat.egitim[~kat.egitim["id"].isin(list(haric))].reset_index(drop=True)
    # Kategori kaydı öncülden çıkarılan satırları da göstersin (rapor bölüm 1 ve veri_kategorileri.csv)
    cikan = kat.kayit["id"].isin(list(haric)) & kat.kayit["kategori"].isin(["destekleyici (öncül)", "eğitim"])
    kat.kayit.loc[cikan, "kategori"] = "dışarıda (öncülden çıkarıldı)"
    kat.kayit.loc[cikan, "gerekce"] = kat.kayit.loc[cikan, "id"].map(haric)
    kat.kayit.to_csv(sonuc / "veri_kategorileri.csv", index=False)

    # KerMA modeli (taban) ve stres senaryoları
    taban = kerma_modeli_kur(kat.egitim, destek, bicim, s3_param, lit)
    model, oncul = taban.model, taban.oncul
    n0, n0_sd, sigma, genlik, ls = taban.n0, taban.n0_sd, taban.sigma, taban.genlik, taban.ls
    stres = stres_testi_kur(kat.egitim, destek, bicim, s3_param, lit, q, esik_basma)

    # 6. Doğrulama
    s3_loo, s3_loo_ozet = loo_gorev(s3, s3_oz)
    on_loo, on_loo_ozet = loo_oncul(destek, n0, n0_sd, genlik, lit)
    k_loo, k_loo_ozet = loo_kerma(kat.egitim, oncul, ls, genlik, sigma)
    pd.concat([s3_loo.assign(model=s3_ad), on_loo.assign(model="KerMA öncülü (sağlama)"),
               k_loo.assign(model="KerMA GSR")], ignore_index=True).to_csv(sonuc / "loo_dogrulama.csv", index=False)

    # 7. D1-D6
    d = kosul_tablosu([{"reaktif_ml_g": ml, "ph_kontrol_kod": kod} for _, ml, kod, _, _ in D_PLANI])
    d_t = stres.ekle(asama_b.ekle(tahmin_et(model, d, esik)), esik)
    d_t.insert(0, "kosul", [k[0] for k in D_PLANI])
    d_t["ph_kontrolu"] = [k[3] for k in D_PLANI]
    d_t["olcum"] = [k[4] for k in D_PLANI]
    d_t.to_csv(sonuc / "d_plani_tahminleri.csv", index=False)

    # 8. Öneriler
    adaylar = aday_izgarasi(aktif)
    guven = guvenilir_oneriler(model, adaylar, esik, args.p_hedef, GUVENILIR_SAYISI, asama_b, stres)
    sonraki, maa_ref, maa_ref_kaynak = sonraki_deneyler(model, adaylar, kat.egitim, esik, args.p_hedef,
                                                        SONRAKI_DENEY_SAYISI, asama_b)
    b_not = (f"P(E_Q1 ≥ {esik_basma:g} kPa) = {asama_b.p_basma:.4f} "
             f"({'sağlanıyor' if asama_b.basma_uygun else 'SAĞLANMIYOR'}, eşik {P_HEDEF_BASMA})")
    guven.drop(columns=[c for c in guven if c.startswith("_")]).to_csv(sonuc / "guvenilir_oneriler.csv", index=False)
    sonraki.to_csv(sonuc / "sonraki_deneyler.csv", index=False)

    # Bilgi taşımayan girdiler: eğitim verisinde hiç değişmeyen (veya veri yok)
    bilgisiz = [o for o in KERMA_OZELLIKLER
                if not len(kat.egitim) or kat.egitim[o].nunique() < 2]

    ikincil = asama_b.ikincil.set_index("kod")
    alt_b, ust_b = DERECE_TERCIH_BANDI
    kriter_tablosu = pd.DataFrame([
        {"kod": "H-1", "kriter": "metakrilasyon derecesi", "esik": f"≥ %{esik:g}", "oncelik": "zorunlu",
         "rol": (f"kısıt: P(≥{esik:g}) ≥ {args.p_hedef} (parti başına, K15) ve ortalama ≥ %{DERECE_ORTALAMA_MIN:g} "
                 "(K15, K20); güvenin parçası"),
         "kanit": "Aşama A (sentez → derece)", "durum": "koşula bağlı (bölüm 5-6)"},
        {"kod": "H-2", "kriter": "basma modülü", "esik": f"≥ {esik_basma:g} kPa ({KRITER_TESTI})", "oncelik": "zorunlu",
         "rol": f"kısıt: P(E_{KRITER_TESTI} ≥ {esik_basma:g}) ≥ {P_HEDEF_BASMA}; güvenin parçası",
         "kanit": asama_b.q1_kaynak,
         "durum": f"%{100 * asama_b.p_basma:.2f} ({'sağlanıyor' if asama_b.basma_uygun else 'SAĞLANMIYOR'})"},
        {"kod": "H-3", "kriter": "şişme", "esik": f"%{esikler.sisme[0]:g}-{esikler.sisme[1]:g} ({KRITER_TESTI})",
         "oncelik": "ikincil",
         "rol": (f"K20: ortalama derece %{alt_b:g}-{ust_b:g} bandı sıralamada önce gelir (aşırı derece şişmeyi "
                 f"%{esikler.sisme[0]:g}'ün altına iter); Q2 GSR'si ≥ {ASAMA_B_GSR_MIN_SATIR} satırla"),
         "kanit": ikincil.loc["H-3", "ayrinti"],
         "durum": f"{ikincil.loc['H-3', 'gecen']}/{ikincil.loc['H-3', 'olculen']} ölçüm geçti"},
        {"kod": "H-4", "kriter": "bozunma",
         "esik": f"{esikler.bozunma_gun:g}. gün kalan kütle ≥ %{H4_KALAN_KUTLE_MIN:g} ({KRITER_TESTI})",
         "oncelik": "ikincil",
         "rol": (f"K20: ortalama derece ≥ %{DERECE_ORTALAMA_MIN:g}, tercihen %{alt_b:g}-{ust_b:g} (yüksek derece "
                 f"bozunmayı yavaşlatır); Q2 GSR'si ≥ {ASAMA_B_GSR_MIN_SATIR} satırla"),
         "kanit": ikincil.loc["H-4", "ayrinti"],
         "durum": f"{ikincil.loc['H-4', 'gecen']}/{ikincil.loc['H-4', 'olculen']} ölçüm geçti"},
        {"kod": "H-5", "kriter": "hücre canlılığı", "esik": f"≥ %{esikler.canlilik:g} ({KRITER_TESTI})",
         "oncelik": "ikincil",
         "rol": f"K10: diyaliz ≥ {DIYALIZ_MIN_GUN} gün (12-14 kDa) sabit protokol; sentez koşuluna bağlı değil",
         "kanit": ikincil.loc["H-5", "ayrinti"],
         "durum": f"{ikincil.loc['H-5', 'gecen']}/{ikincil.loc['H-5', 'olculen']} ölçüm geçti"},
    ])

    parametreler = {
        "yontem": yontem, "esik_derece": esik, "esik_basma_kPa": esik_basma, "p_hedef": args.p_hedef,
        "aktif_degiskenler": list(aktif),
        "kriterler": kriter_tablosu.to_dict("records"),
        "derece_ortalama_min": DERECE_ORTALAMA_MIN, "derece_tercih_bandi": list(DERECE_TERCIH_BANDI),
        "H4_kalan_kutle_min": H4_KALAN_KUTLE_MIN, "diyaliz_min_gun": DIYALIZ_MIN_GUN,
        "bicim_oncul": bicim, "n_aktarim_sd": n0_sd,
        "kerma_oncul": {"Dmax": oncul.theta[0], "K_ml_g": float(np.exp(oncul.theta[1])), "n": oncul.theta[2],
                        "tau_sa": float(np.exp(oncul.theta[3])), "c_asit": oncul.theta[4],
                        "kov": oncul.kov.tolist(), "kaynak": oncul.kaynak},
        "s3_gsr": s3_param, "s3_ozellikler": s3_oz,
        "kerma_gsr": {"uzunluk": dict(zip(KERMA_OZELLIKLER, ls.tolist())), "uzunluk_kaynak": taban.ls_kaynak,
                      "genlik": genlik, "hiperparametre": taban.hp_not, "sigma_parti": sigma,
                      "sigma_not": taban.sigma_not},
        "stres_testleri": {ad: {"degisim": d_, "aciklama": a_} for ad, (d_, a_) in STRES_TESTLERI.items()},
        "loo": {"S3": s3_loo_ozet, "kerma_oncul": on_loo_ozet, "kerma_gsr": k_loo_ozet},
        "literatur": {"c": lit["c"], "c_sd": lit["c_sd"], "c_kalibrasyon": lit["c_tablo"].to_dict("records"),
                      "c_saglama": lit["saglama"], "tau_pbs": lit.get("tau_pbs"),
                      "tau_kb_oncul": [TAU_KB_MEDYAN_SA, TAU_KB_LOG_SD], "asit_A0": ASIT_A0},
        "MAA_referans": maa_ref, "MAA_referans_kaynak": maa_ref_kaynak,
        "asama_b": {"kriter_testi": KRITER_TESTI, "egitim_testi": EGITIM_TESTI, "p_basma_Q1": asama_b.p_basma,
                    "Q1_log_ort": asama_b.log_ort, "Q1_log_sd": asama_b.log_sd, "Q1_kaynak": asama_b.q1_kaynak,
                    "Q1_ikincil": asama_b.ikincil.to_dict("records"),
                    "Q2_satir": asama_b.q2_n, "Q2_loo": asama_b.q2_loo},
    }
    (sonuc / "model_parametreleri.json").write_text(json.dumps(parametreler, ensure_ascii=False, indent=2,
                                                               default=float))

    # ── Rapor ──
    q2_sut, q2_bas = [], []
    for sutun, (_, kod, ad) in Q2_OZELLIKLER.items():
        if sutun in asama_b.q2_gsr:
            q2_sut += [f"Q2_{sutun}_medyan", f"P_Q2_{kod}"]
            q2_bas += [f"{ad} (Q2)", f"P({kod}, Q2)"]
    r = []
    r.append("# KerMA modeli (Aşama A + B): çalıştırma raporu\n")
    r.append(f"Hedef: **{yontem} derecesi**. Zorunlu kriterler: H-1 (derece ≥ %{esik:g}, P ≥ {args.p_hedef}) ve "
             f"H-2 (basma modülü ≥ {esik_basma:g} kPa, P ≥ {P_HEDEF_BASMA}); ikincil kriterler H-3, H-4, H-5 "
             "(bölüm 4b).\n")
    r.append("## 1. Veri kategorileri\n")
    sayim = kat.kayit.groupby("kategori").size().reset_index(name="satır")
    r.append(md_tablo(sayim, ["kategori", "satır"]))
    r.append(f"\n- GSR eğitim satırı (KerMA): **{len(kat.egitim)}**"
             + (f" ({', '.join(kat.egitim['id'])})" if len(kat.egitim) else
                " → model şu an yalnız öncüle dayanıyor; L satırları geldikçe öğrenecek."))
    r.append(f"- Destekleyici (yalnız öncül): {', '.join(destek['id'])}")
    if len(kat.yalniz_aralik):
        r.append("- Yalnız aralık/sağlama: " + ", ".join(
            f"{a.id} (%{a.derece_yuzde:g}, {a.olcum})" for a in kat.yalniz_aralik.itertuples()))
    for n_ in kat.notlar:
        r.append(f"- Not: {n_}")
    r.append("\n## 2. Literatür öncülleri (süre, sıcaklık, pH kontrolü × asit yükü)\n")
    r.append("Kaynak tablo: `cikti/KerMA_literatur_v1.csv`; ayrıntılı tarama: `literatur_taramasi.md`.\n")
    r.append(f"- **Süre (KB tamponu):** m(t) = m∞·(1 − e^(−t/τ)); τ öncülü medyan {TAU_KB_MEDYAN_SA} sa, "
             f"log-SD {TAU_KB_LOG_SD} (Shirahama 2016: 30 dk'ya kadar artış, 1 sa sonra anlamlı fark yok).")
    if lit.get("tau_pbs"):
        tp = lit["tau_pbs"]
        r.append(f"  Karşılaştırma, PBS (pH kontrolsüz, Aljaber 2025): τ = {tp['tau_sa']:.1f} sa, plato %{tp['Dinf']:.0f}. "
                 "pH 7,4'te tepkime yavaştır; KB/pH 9'da hızlıdır. Bu yüzden süre etkisi tampona bağlıdır.")
    r.append("- **Sıcaklık:** KB'de 35-50 °C arasında anlamlı fark yok (Shirahama 2016), oda sıcaklığında 1 sa'te "
             "%77-91 (Grijalva 2023). Ortalama sıcaklıktan bağımsız; GSR uzunluk ölçeği 15 °C. 60 °C üstü zincir "
             "bozunması riski nedeniyle arama 40-55 °C.")
    r.append(f"- **pH kontrolü × asit yükü:** yalnız başta pH ayarında (B) x_etkin = x/(1 + c·max(asit yükü − {ASIT_A0}, 0)); "
             f"porsiyonlu ekleme + pH yeniden ayarında (P) kayıp yok. c = {lit['c']:.2f} ± {lit['c_sd']:.2f} "
             "(aktarım belirsizliği dahil).\n")
    r.append(md_tablo(lit["c_tablo"], ["id", "olcum", "x", "asit_yuku", "derece", "x_etkin", "eta", "c"],
                      ["satır", "ölçüm", "MAA mL/g", "asit yükü", "derece %", "ideal eğride eşdeğer mL/g", "η", "c"], 3))
    sg = lit["saglama"]
    r.append(f"\nSağlama ({sg['id']}, asit yükü {sg['asit_yuku']:.2f}): η = {sg['eta']:.3f} → tahmin %{sg['tahmin']:.1f}, "
             f"gerçek %{sg['gercek']:.2f}.\n")
    r.append("Lee 2015 Tablo 1 (jelatin, 0,1 mL/g, 50 °C, 3 sa, 6 porsiyon; TNBS): pH yeniden ayarının etkisi\n")
    r.append(md_tablo(lit["ph_kontrol"], ["id", "cozucu_tampon", "ph_kontrol_kod", "derece_yuzde", "derece_sd"],
                      ["satır", "tampon", "pH kod", "derece %", "SD"]))
    r.append("\n## 2b. Öncül (doygunluk eğrisi)\n")
    r.append(f"Jelatin görevlerinin ortak biçim parametresi n = {n0:.2f} ± {bicim['n_se']:.2f}; "
             f"aktarım belirsizliği eklenince ± {n0_sd:.2f}.\n")
    bt = pd.DataFrame([{"görev": k, **v} for k, v in bicim["gorevler"].items()])
    r.append(md_tablo(bt, ["görev", "satir", "Dmax", "K_ml_g", "artik_sd"],
                      ["görev", "satır", "Dmax %", "K (mL/g)", "artık SD"], 3))
    sd_th = np.sqrt(np.diag(oncul.kov))
    r.append(f"\nKerMA öncülü ({oncul.kaynak}): Dmax = {oncul.theta[0]:.1f} ± {sd_th[0]:.1f}, "
             f"K = {np.exp(oncul.theta[1]):.3f} mL/g (log K ± {sd_th[1]:.2f}), n = {oncul.theta[2]:.2f} ± {sd_th[2]:.2f}, "
             f"τ = {np.exp(oncul.theta[3]):.2f} sa (log τ ± {sd_th[3]:.2f}), c = {oncul.theta[4]:.2f} ± {sd_th[4]:.2f}.")
    r.append("A01'in tepkime süresi bilinmediği için öncülde A01'e süre çarpanı uygulanmadı (plato sayıldı); "
             "A06 KB tamponunda olmadığı için süre çarpanı yalnız KB satırlarına uygulanır.")
    k_tnbs = bicim["gorevler"]["S2 jelatin/KB/TNBS"]["K_ml_g"]
    r.append(f"Örtük keratin/jelatin(KB, TNBS) MAA oranı K_keratin / K_jelatin = "
             f"{np.exp(oncul.theta[1]) / k_tnbs:.1f} kat (PDF B2/K16: ~6 kat).\n")
    r.append("## 3. GSR hiperparametreleri\n")
    r.append(f"- S3 görev GSR'si (girdiler: {', '.join(s3_oz)}): genlik {s3_param['genlik']:.2f}, "
             f"gürültü SD {s3_param['gurultu_sd']:.2f}, uzunluklar "
             + ", ".join(f"{k} {v:.3g}" for k, v in s3_param["uzunluk"].items()))
    r.append(f"- KerMA artık genliği: {genlik:.2f} puan; σ_parti = {sigma:.2f} ({taban.sigma_not}); {taban.hp_not}")
    r.append("- KerMA uzunluk ölçekleri: " + "; ".join(
        f"{o} = {v:.3g} ({taban.ls_kaynak[o]})" for o, v in zip(KERMA_OZELLIKLER, ls)))
    r.append("\n## 4. Birini dışarıda bırak doğrulaması\n")
    loo_satir = [{"model": s3_ad, **s3_loo_ozet}]
    if on_loo_ozet:
        loo_satir.append({"model": "KerMA öncülü (sağlama)", **on_loo_ozet})
    if k_loo_ozet:
        loo_satir.append({"model": "KerMA GSR", **k_loo_ozet})
    lt = pd.DataFrame(loo_satir)
    r.append(md_tablo(lt, ["model", "n", "RMSE", "MAE", "ort_|z|", "kapsama_%95"],
                      ["model", "n", "RMSE", "MAE", "ortalama mutlak z", "%95 kapsama"]))
    r.append("\nİyi kalibre edilmiş bir modelde ortalama mutlak z ≈ 0,8 ve %95 kapsama ≈ 0,95 olur.")
    r.append(f"\nS3 karşılaştırma: yalnız Hill RMSE {s3_loo_ozet['RMSE_yalniz_hill']:.2f}, "
             f"sabit ortalama RMSE {s3_loo_ozet['RMSE_sabit_ortalama']:.2f}.")
    if len(on_loo):
        r.append("\nKerMA öncül sağlaması (her satır diğer ikisinden tahmin edildi):\n")
        r.append(md_tablo(on_loo, ["id", "olcum", "gercek", "tahmin", "sd"]))
    else:
        r.append(f"\nKerMA öncül sağlaması yapılamadı: destekleyici satır {len(destek)} (< 3). "
                 "Öncülün doğruluğu ancak kendi deney sonuçlarınızla sınanabilir.")
    if not k_loo_ozet:
        r.append(f"\nKerMA GSR'si için LOO yapılamadı: eğitim satırı {len(kat.egitim)} (< 3).")

    r.append(f"\n## 4b. Beş kriter (H-1…H-5) ve Aşama B (kriterler {KRITER_TESTI}'de, öğrenme {EGITIM_TESTI}'de)\n")
    r.append(f"Bölüm 1: ilk aşamada H-1 ve H-2 zorunludur; güven = P(H-1) × P(H-2). H-3, H-4 ve H-5 ikincildir ve "
             f"ilk {ASAMA_B_GSR_MIN_SATIR}-10 Q testine kadar kural tabanlı izlenir (Bölüm 13, K18-K20). "
             f"{KRITER_TESTI} = GelMA/KerMA 32/8 (H04 koşulları); {EGITIM_TESTI} = yalnız KerMA %20.\n")
    r.append(md_tablo(kriter_tablosu, ["kod", "kriter", "esik", "oncelik", "rol", "kanit", "durum"],
                      ["kod", "kriter", "eşik", "öncelik", "modeldeki rolü", f"{KRITER_TESTI} kanıtı", "durum"]))
    r.append(f"\n- H-2: tahmini {KRITER_TESTI} modülü {np.exp(asama_b.log_ort):.0f} kPa (log-SD {asama_b.log_sd:.2f}); "
             f"{b_not}. {KRITER_TESTI}'de KerMA polimerin yalnız %20'si olduğundan bu olasılık koşuldan bağımsız "
             "alınmıştır.")
    if ikincil.loc["H-4", "gecen"] == 0:
        r.append(f"- H-4 {KRITER_TESTI}'de şimdiye kadar hiç sağlanmadı. Sentez buna yalnız dereceyi %{alt_b:g}-{ust_b:g} "
                 "bandına taşıyarak katkı yapabilir; ışık dozu (K19), polimer derişimi ve kaplama gibi formülasyon "
                 "değişkenleri bu modelin dışındadır.")
    for sutun, (donusum, kod, ad) in Q2_OZELLIKLER.items():
        n_q2 = asama_b.q2_n.get(sutun, 0)
        if sutun in asama_b.q2_gsr:
            l2 = asama_b.q2_loo[sutun]
            birim = "log birim" if donusum == "log" else "puan"
            r.append(f"- {EGITIM_TESTI} {ad} ({kod}) GSR'si {n_q2} satırla eğitildi (girdi: {yontem} derecesi). "
                     f"LOO ({birim}): RMSE {l2['RMSE']:.3f}, ortalama mutlak z {l2['ort_|z|']:.2f}, %95 kapsama "
                     f"{l2['kapsama_%95']:.2f}. Tablolardaki {EGITIM_TESTI} sütunları bilgi amaçlıdır.")
        else:
            r.append(f"- {EGITIM_TESTI} {ad} ({kod}) GSR'si kurulmadı: dereceye bağlanmış {EGITIM_TESTI} satırı "
                     f"{n_q2} < {ASAMA_B_GSR_MIN_SATIR}.")

    tahmin_kisa = ["mu", "sd_ortalama", "sd_parti", "alt_%95", "ust_%95", "P_derece_esik", "P_basma_15",
                   "P_toplam", "P_temkinli", "P_bant"]
    tahmin_kisa_bas = ["μ %", "σ ortalama", "σ parti", "%95 alt", "%95 üst", "P(≥55)", f"P(E_{KRITER_TESTI}≥15)",
                       "güven", "temkinli güven", f"P(%{alt_b:g}-{ust_b:g})"]
    r.append("\n## 5. D1-D6 tahminleri\n")
    r.append(md_tablo(d_t, ["kosul", "reaktif_ml_g", "ph_kontrol_kod"] + tahmin_kisa + ["en_zayif_senaryo"] + q2_sut,
                      ["koşul", "MAA mL/g", "pH kod"] + tahmin_kisa_bas + ["en zayıf senaryo"] + q2_bas))
    r.append("\nσ ortalama: koşulun gerçek ortalamasının belirsizliği. σ parti: tek bir yeni partinin "
             "belirsizliği (H-1 parti başına sağlanmalı, bu yüzden P(≥55) σ parti ile hesaplanır). "
             f"Güven = P(≥55) × P(E_{KRITER_TESTI}≥15): bir partinin iki zorunlu kriteri birlikte sağlama olasılığı. "
             "Temkinli güven: bölüm 6b'deki stres testlerinde (taban dahil) en düşük güven. "
             f"P(%{alt_b:g}-{ust_b:g}): bir partinin derecesinin K20 tercih bandına düşme olasılığı (H-3, H-4).")
    if not len(kat.egitim):
        r.append("\nKerMA eğitim satırı olmadığından tahminler öncüle dayanır: MAA miktarı (doygunluk eğrisi), "
                 "süre (τ kinetiği) ve pH kontrolü × asit yükü (c) literatürden; sıcaklığın ortalama etkisi sıfır "
                 "kabul edilir, yalnız belirsizliğe katkı yapar. pH değeri ve keratin derişiminin etkisi bilinmiyor.")
    elif bilgisiz:
        r.append(f"\nEğitim verisinde hiç değişmeyen girdiler (model bunların etkisini henüz bilmiyor): "
                 f"{', '.join(bilgisiz)}. Bu girdilerde farklı koşulların tahmini aynı çıkar.")

    r.append(f"\n## 6. En güvenilir {GUVENILIR_SAYISI} koşul (Bölüm 1 optimumu, beş kriterle)\n")
    r.append(f"Arama: {', '.join(aktif)} değişiyor; diğerleri referansta sabit. Uygunluk: P(≥{esik:g}) ≥ "
             f"{args.p_hedef} (H-1), P(E_{KRITER_TESTI}≥{esik_basma:g}) ≥ {P_HEDEF_BASMA} (H-2) ve ortalama derece ≥ "
             f"%{DERECE_ORTALAMA_MIN:g} (K15, K20). Sıralama: önce ortalaması %{alt_b:g}-{ust_b:g} bandında olanlar "
             "(K20; H-3, H-4), sonra en az MAA; aynı MAA'da temkinli güveni en yüksek süre (1 puandan küçük farkta "
             "kısa süre), sonra referans protokole yakınlık. Sabit protokol: diyaliz 12-14 kDa, ≥ "
             f"{DIYALIZ_MIN_GUN} gün (K10; H-5).\n")
    r.append(md_tablo(guven, KOSUL_SUTUNLARI + tahmin_kisa + ["en_zayif_senaryo", "uygun"] + q2_sut,
                      KOSUL_BASLIK + tahmin_kisa_bas + ["en zayıf senaryo", "uygun"] + q2_bas))

    r.append("\n## 6b. Stres testleri (temkinli güven)\n")
    r.append("Bilinmeyenler kötü çıkarsa güven ne olur? Her senaryo ayrı bir model kurar; büyüklükler VARSAYIM'dır "
             "(kerma_model.py, bölüm 0.7c).\n")
    for ad, (_, aciklama) in STRES_TESTLERI.items():
        r.append(f"- **{ad}:** {aciklama}")
    stres_sut = ["P_stres|taban"] + [f"P_stres|{ad}" for ad in STRES_TESTLERI] + ["P_temkinli"]
    r.append("")
    r.append(md_tablo(guven, ["reaktif_ml_g", "ph_kontrol_kod", "sure_saat"] + stres_sut,
                      ["MAA mL/g", "pH kod", "t sa", "taban"] + list(STRES_TESTLERI) + ["temkinli"]))

    r.append(f"\n## 7. Sonraki {SONRAKI_DENEY_SAYISI} deney (kısıtlı EI, kriging believer)\n")
    r.append(f"Amaç: kısıtı sağlayan en az MAA. Edinim = göreli MAA tasarrufu × P(≥55) × P(E_{KRITER_TESTI}≥15) "
             "(Bölüm 13). "
             + (f"Başlangıç referansı MAA* = {maa_ref:.3f} mL/g ({maa_ref_kaynak}). " if maa_ref else
                "Uygun koşul yok; önce uygunluk olasılığı en yüksek koşullar aranır. ")
             + f"Aşama B: {b_not}.\n")
    r.append(md_tablo(sonraki, ["sira"] + KOSUL_SUTUNLARI + TAHMIN_SUTUNLARI + ["iyilesme", "edinim"],
                      ["sıra"] + KOSUL_BASLIK + TAHMIN_BASLIK + ["MAA tasarrufu", "edinim"], 3))
    r.append("\nμ, σ ve P sütunları asıl modelden; edinim ise seçim anındaki (önceki seçimlerin sahte "
             "gözlemlerini içeren) modelden hesaplanmıştır.")
    r.append("\nBu öneriler bilinçli olarak sınıra yakındır: amaç, %55'i güvenle sağlayan en düşük MAA "
             "miktarını öğrenmektir. Güvenli seçenekler 6. bölümdedir.")
    r.append("\n## 8. Varsayımlar ve sınırlar\n")
    r.append("- `VARSAYIM` işaretli değerler (kerma_model.py, bölüm 0) kaynakta yoktur; kendi verinizle güncellenmelidir.")
    r.append("- Öncül ortalama MAA miktarına, süreye (yalnız KB tamponunda) ve pH kontrolü × asit yüküne bağlıdır; "
             "pH değeri, sıcaklık ve keratin derişiminin etkisi GSR artığına bırakılmıştır.")
    r.append("- A01 Akdağ'ın beş formülasyonunun en iyisidir (seçim yanlılığı); A06 doğrulanmamış. "
             "A04 öncülden çıkarıldı (derecesi doğrulanamadı); öncül yalnız iki KerMA noktasına dayanır.")
    r.append(f"- H-2 olasılığı {KRITER_TESTI} verisi gelene kadar tek bir yayımlanmış ölçüme ({Q1_REFERANS_SATIRI}) ve "
             f"VARSAYIM log-SD {Q1_PARTI_LOG_SD} değerine dayanır.")
    r.append(f"- H-3 ve H-4, Q verisi gelene kadar yalnız derece kuralıyla (K20) temsil edilir; H-5 saflaştırmaya "
             f"bağlıdır (diyaliz ≥ {DIYALIZ_MIN_GUN} gün). {KRITER_TESTI} kanıtı tek bir yayımlanmış hidrojele "
             f"({Q1_REFERANS_SATIRI}) dayanır ve o hidrojeldeki KerMA'nın derecesi bilinmiyor.")
    r.append(f"- H-4 eşiği ({esikler.bozunma_gun:g}. gün kalan kütle ≥ %{H4_KALAN_KUTLE_MIN:g}) ekip kararıdır (2026-12-04).")
    rapor = "\n".join(r) + "\n"
    (sonuc / "rapor.md").write_text(rapor, encoding="utf-8")
    print(rapor)
    print(f"Çıktılar: {sonuc}/")


def arguman_ayristir(argv=None):
    p = argparse.ArgumentParser(description="KerMA Aşama A GSR modeli ve kısıtlı Bayesçi öneri")
    p.add_argument("--veri-klasoru", default=str(VARSAYILAN_VERI_KLASORU))
    p.add_argument("--kendi-veri", default=str(VARSAYILAN_KENDI_VERI), help="L satırları CSV")
    p.add_argument("--q-veri", default=str(VARSAYILAN_Q_VERI), help="Q satırları CSV (Q1/Q2 testleri)")
    p.add_argument("--sonuc-klasoru", default=str(VARSAYILAN_SONUC_KLASORU))
    p.add_argument("--yontem", default="TNBS", choices=["TNBS", "NMR"], help="hedef ölçüm yöntemi (K7)")
    p.add_argument("--aktif", default=None,
                   help="aramada değişecek girdiler, virgülle (varsayılan: reaktif_ml_g,ph_kontrol_kod)")
    p.add_argument("--haric", default=None,
                   help="öncülden çıkarılacak destekleyici satırlar, virgülle; varsayılan: A04. "
                        "--haric \"\" hiçbirini çıkarmaz")
    p.add_argument("--p-hedef", type=float, default=0.95, help="P(derece ≥ 55) uygunluk eşiği (Bölüm 1)")
    return p.parse_args(argv)


if __name__ == "__main__":
    calistir(arguman_ayristir())
