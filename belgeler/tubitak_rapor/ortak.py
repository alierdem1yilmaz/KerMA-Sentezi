"""Araştırma raporu betiklerinin ortak yolları ve sabitleri.

Bütün betikler aynı yolları buradan alır. Deneme çalıştırmalarında (rapor_uret.py --girdi/--cikti) yollar
Yollar nesnesiyle değiştirilir; böylece repodaki giriş dosyası, L satırları ve PDF'e dokunulmaz.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass, field
from pathlib import Path

BURA = Path(__file__).resolve().parent
PROJE = BURA.parents[1]
if str(PROJE) not in sys.path:
    sys.path.insert(0, str(PROJE))
SENTEZ_KLASORU = PROJE / "belgeler" / "sentez_2026-12-20"
if str(SENTEZ_KLASORU) not in sys.path:
    sys.path.insert(0, str(SENTEZ_KLASORU))

PDF_ADI = "Araştırma raporu - KerMA sentezi ve keratin ekstraksiyonu optimizasyonu.pdf"

# 20 Aralık 2026 sentezi: gerçekleşen koşullar (kendi_veri/sentez_2026-12-20_ph_kaydi.csv ve deney raporu)
SENTEZ_TARIHI = "2026-12-20"
SURE_SA = 3.27                  # 11:32 → 14:48: 16 dk ekleme + 3 sa tepkime (model_tahmini.py ile aynı)
GERCEK_KOSULLAR = [             # (kod, ad, gerçekleşen MAA mL/g, MAA µL, başlangıç pH'ı, durdurma pH'ı (ayar öncesi))
    ("K1", "Koşul 1", 0.432, 270, 9.20, 8.36),
    ("K2", "Koşul 2", 0.490, 306, 9.26, 5.94),
    ("K4", "Koşul 4", 0.590, 369, 9.30, 8.00),
]
PLANLANAN_MAA = {"K1": 0.44, "K2": 0.49, "K4": 0.59, "K5": 0.66}
L_ID_ONEKI = "L-2012-"          # girdileri_isle.py'nin yazdığı L satırları (başka L satırlarına dokunulmaz)
KERATIN_KOD = "EK-2026-12"      # ilk kendi ekstraksiyon satırı
KERATIN_G = 3.5                 # liyofilize keratin (kesin; 19 Aralık 2026)
YUN_VARSAYIM_G = 6.5            # artık kesin: UYGULANAN_YUN_G (geriye uyumluluk için bırakıldı)

# Akdağ 2026 tarifi (literatür referansı; keratin_model.py ile aynı kodlama)
AKDAG = dict(yontem="2ME", T_C=70, t_sa=16.0, ure_M=4.5, flotte_mL_g=30, indirgen_M=0.41, sds=1, sds_g_g=0.96)

# Laboratuvarın GÜNCEL ekstraksiyon yöntemi (hocanın Drive'daki belgesi: "Keratin Ekstraksiyonu ve
# Metakrilasyon ile KerMA Üretimi"). Akdağ'ın 2-ME tarifi bu yönteme çevrildi. Üre + L-sistein, pH 10,5,
# SDS YOK (ne çözeltide ne yıkamada; yağ giderme aseton/etanol ile).
# Belgede 75 °C / en az 5 saat yazar; uygulamada gece boyu bırakılacağı için sıcaklık 65 °C'ye indirilir,
# çünkü 75 °C'de ısıtıcı bir anda 5-10 derece sıçrıyordu (hoca, 25 Aralık 2026).
KENDI_EKSTRAKSIYON = dict(yontem="LCYS", T_C=65, t_sa=16.0, ure_M=8.0, flotte_mL_g=20,
                          indirgen_M=0.165, sds=0, sds_g_g=0.0)
EKSTRAKSIYON_PROTOKOL = dict(
    yun="Akkaraman beyaz koyun yünü", on_yikama="deterjanla yıkama, deiyonize su, bir gece kurutma",
    yag_giderme="100 g yün, 24 sa 1:1 aseton/etanol (1 L), durulama, 60 °C fırında bir gece",
    olcek_yun_g=10.0, ure_M=8.0, lsistein_M=0.165, pH=10.5, pH_ayar="5 M NaOH",
    T_belge=75, T_uygulanan=65, sure_belge="en az 5 saat", sure_uygulanan="gece boyu (~16 sa)",
    T_gerekce="75 °C'de ısıtıcı bir anda 5-10 derece sıçradığı için gece boyunca 65 °C'de bırakılıyor",
    filtrasyon="müslin bezi, ardından MN 617 filtre kâğıdı (Macherey-Nagel)",
    diyaliz="6 gün, günde 4 kez su değişimi, deiyonize suya karşı",
    dondurma="24 saat −80 °C", liyofilizasyon="48 saat",
    # Belgedeki KerMA (metakrilasyon) adımları — 20 Aralık sentezlerinin dayandığı yerleşik protokol
    kerma_tampon="0,25 M bikarbonat, pH 9,0, 50 °C, %5 (a/h)", kerma_ekleme="MAA damla damla",
    kerma_sure="3 saat, pH kontrollü", kerma_durdurma="pH 7,0", kerma_diyaliz="5 gün, deiyonize suya karşı",
    kerma_liyofilizasyon="−20 °C 1 gün, −80 °C 1 gün, sonra 3 gün (−58 °C, <0,1 mbar)",
    kerma_saklama="−20 °C")
UYGULANAN_YUN_G = 6.5           # kesin (± 0,01 g); bu partiden 20 Aralık KerMA sentezleri yapıldı
UYGULANAN_YUN_SD = 0.01
LSISTEIN_VARSAYILAN_M = 0.165   # belgedeki doz (8 M üre yanında 0,165 M L-sistein)


@dataclass
class Yollar:
    girdi: Path = PROJE / "kendi_veri" / "rapor_girdileri.xlsx"
    l_csv: Path = PROJE / "kendi_veri" / "KerMA_L_satirlari.csv"
    keratin_csv: Path = PROJE / "kendi_veri" / "keratin_ekstraksiyon_kayit.csv"
    cikti: Path = BURA                       # rapor_verileri.json ve sekiller/ buraya
    pdf: Path = PROJE / PDF_ADI
    notlar: list[str] = field(default_factory=list)

    @property
    def veri_json(self) -> Path:
        return self.cikti / "rapor_verileri.json"

    @property
    def sekil_klasoru(self) -> Path:
        return self.cikti / "sekiller"


def tr(x, d=1) -> str:
    """Sayıyı Türkçe ondalık virgülle yazar."""
    if x is None:
        return "—"
    return f"{x:.{d}f}".replace(".", ",")
