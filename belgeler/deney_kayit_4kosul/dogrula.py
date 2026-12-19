"""KerMA_4kosul_kayit.xlsx'i 'formulas' ile hesaplar: (1) boş dosyada formül hatası var mı,
(2) örnek veriyle sonuçlar elle hesaplananlarla aynı mı. Örnek veri geçici bir kopyaya yazılır, repoya yazılmaz."""
import datetime as dt
import re
import shutil
import sys
import tempfile
from pathlib import Path

import formulas
import openpyxl

KAYNAK = Path(sys.argv[1])


def hesapla(yol):
    wb = openpyxl.load_workbook(yol)
    formul_hucre = [(ws.title, c.coordinate) for ws in wb for row in ws.iter_rows() for c in row
                    if isinstance(c.value, str) and c.value.startswith("=")]
    sol = formulas.ExcelModel().loads(str(yol)).finish().calculate()
    sozluk = {}
    for k, v in sol.items():
        m = re.match(r"'\[(.+?)\](.+)'!([A-Z]+[0-9]+)$", k)
        if m:
            sozluk[(m.group(2).upper(), m.group(3).upper())] = v
    deger, hata = {}, []
    for sayfa, hucre in formul_hucre:
        anahtar = (sayfa.upper(), hucre.upper())
        if anahtar not in sozluk:
            hata.append((sayfa, hucre, "HESAPLANMADI"))
            continue
        v = sozluk[anahtar].value[0][0]
        deger[(sayfa, hucre)] = v
        if str(v).startswith("#"):
            hata.append((sayfa, hucre, str(v)))
    return len(formul_hucre), deger, hata


n, d_bos, h_bos = hesapla(KAYNAK)
print(f"BOŞ DOSYA: {n} formül hücresi, {len(h_bos)} hata")
for x in h_bos[:25]:
    print("   ", x)

test = Path(tempfile.mkdtemp()) / "test_dolu.xlsx"
shutil.copy(KAYNAK, test)
wb = openpyxl.load_workbook(test)
s2, s3, s4, s5 = wb["2-Sentez"], wb["3-Saflaştırma"], wb["4-Ölçümler"], wb["5-Hidrojel"]
# Koşul 1: başlangıç ve 6 porsiyon
s2["E7"], s2["F7"], s2["H7"], s2["I7"] = 0.751, 15.0, 9.01, 50.1
s2["L7"], s2["M7"] = dt.time(10, 0), dt.time(14, 0)
maa = [55, 55, 55, 55, 55, 56]
ph_sonra = [9.20, 9.35, 8.95, 9.30, 9.55, 9.25]
for p in range(6):
    s2[f"E{16 + p}"], s2[f"G{16 + p}"], s2[f"H{16 + p}"] = maa[p], 150, ph_sonra[p]
# Saflaştırma
s3["B6"], s3["C6"], s3["J6"] = dt.date(2026, 12, 22), dt.date(2026, 12, 29), 0.62
s3["B7"], s3["C7"] = dt.date(2026, 12, 22), dt.date(2026, 12, 27)
# Ölçümler
s4["B6"], s4["B7"] = 70.8, 50.0
# Hidrojel: Koşul 1 Q1 (satır 6), Koşul 2 Q1 (satır 8)
s5["F6"], s5["J6"], s5["N6"], s5["P6"] = 85, 540, 40, 88
s5["F8"] = 12
wb.save(test)
n2, d, h = hesapla(test)
print(f"\nÖRNEK VERİLİ DOSYA: {n2} formül hücresi, {len(h)} hata")
for x in h[:25]:
    print("   ", x)

R, S, F, O, H, Z = "1-Reçete", "2-Sentez", "3-Saflaştırma", "4-Ölçümler", "5-Hidrojel", "6-Özet"
beklenen = [
    # (ad, sözlük, sayfa, hücre, beklenen)
    ("Reçete K1 tampon mL", d_bos, R, "D13", 15.0),
    ("Reçete K1 toplam MAA mL", d_bos, R, "E13", 0.33),
    ("Reçete K1 porsiyon µL", d_bos, R, "F13", 55.0),
    ("Reçete K1 MAA mmol", d_bos, R, "G13", 0.33 * 6.714),
    ("Reçete K2 porsiyon µL", d_bos, R, "F14", 0.49 * 0.75 * 1000 / 6),
    ("Reçete K4 porsiyon µL", d_bos, R, "F15", 0.59 * 0.75 * 1000 / 6),
    ("Reçete K5 porsiyon µL", d_bos, R, "F16", 0.66 * 0.75 * 1000 / 6),
    ("Reçete K1 %95 alt", d_bos, R, "J13", 71.5 - 1.96 * 10.0),
    ("Reçete K5 %95 üst (100'de kesilir)", d_bos, R, "K16", 100.0),
    ("Reçete kontrol tampon mL", d_bos, R, "D17", 2.0),
    ("Reçete gereken keratin", d_bos, R, "B9", 4 * 0.75 + 0.1),
    ("Reçete kalan keratin", d_bos, R, "B10", 3.5 - 3.1),
    ("Boş özet: sonuç", d_bos, Z, "E10", "henüz yok"),
    ("Boş özet K1 karar", d_bos, Z, "S5", ""),
    ("Sentez K1 keratin %", d, S, "G7", 0.751 / 15 * 100),
    ("Sentez K1 süre (sa)", d, S, "N7", 4.0),
    ("Sentez K1 toplam MAA µL", d, S, "P7", 331),
    ("Sentez K1 gerçek mL/g", d, S, "Q7", 0.331 / 0.751),
    ("Sentez K1 toplam NaOH µL", d, S, "R7", 900),
    ("Sentez K1 pH dışı porsiyon", d, S, "S7", 2),
    ("Sentez K2 toplam MAA (veri yok)", d, S, "P8", ""),
    ("Porsiyon K1-1 planlanan µL (gerçek tartımla)", d, S, "C16", 0.44 * 0.751 * 1000 / 6),
    ("Porsiyon K2-1 planlanan µL (reçeteden)", d, S, "C22", 0.49 * 0.75 * 1000 / 6),
    ("Porsiyon K1-1 pH kontrolü", d, S, "I16", "uygun"),
    ("Porsiyon K1-3 pH kontrolü (8,95)", d, S, "I18", "9,0-9,5 dışında"),
    ("Porsiyon K1-5 pH kontrolü (9,55)", d, S, "I20", "9,0-9,5 dışında"),
    ("Saflaştırma K1 diyaliz gün", d, F, "D6", 7),
    ("Saflaştırma K1 ≥ 7 gün", d, F, "E6", "evet"),
    ("Saflaştırma K2 ≥ 7 gün (5 gün)", d, F, "E7", "hayır: kısa"),
    ("Saflaştırma K1 kütle verimi", d, F, "K6", 0.62 / 0.751 * 100),
    ("Ölçümler K1 H-1", d, O, "E6", "geçti"),
    ("Ölçümler K1 fark", d, O, "G6", 70.8 - 71.5),
    ("Ölçümler K1 aralıkta", d, O, "H6", "evet"),
    ("Ölçümler K2 H-1 (50)", d, O, "E7", "kaldı"),
    ("Ölçümler K2 aralıkta (50 < 52,3)", d, O, "H7", "hayır"),
    ("Hidrojel K1 Q1 H-2", d, H, "I6", "geçti"),
    ("Hidrojel K1 Q1 H-3", d, H, "M6", "geçti"),
    ("Hidrojel K1 Q1 H-4 (40)", d, H, "O6", "kaldı"),
    ("Hidrojel K1 Q1 H-5", d, H, "Q6", "geçti"),
    ("Hidrojel K2 Q1 H-2 (12)", d, H, "I8", "kaldı"),
    ("Özet K1 gerçek mL/g", d, Z, "C5", 0.331 / 0.751),
    ("Özet K1 süre", d, Z, "D5", 4.0),
    ("Özet K1 pH dışı", d, Z, "E5", 2),
    ("Özet K1 diyaliz", d, Z, "F5", 7),
    ("Özet K1 verim", d, Z, "G5", 0.62 / 0.751 * 100),
    ("Özet K1 derece", d, Z, "H5", 70.8),
    ("Özet K1 tahmin", d, Z, "I5", 71.5),
    ("Özet K1 basma", d, Z, "K5", 85),
    ("Özet K1 H-4", d, Z, "P5", "kaldı"),
    ("Özet K1 iki kriter", d, Z, "S5", "geçti"),
    ("Özet K2 iki kriter", d, Z, "S6", "kaldı"),
    ("Özet K4 iki kriter (veri yok)", d, Z, "S7", ""),
    ("Özet sonuç", d, Z, "E10", "Koşul 1"),
]
print("\nKARŞILAŞTIRMA (hesaplanan ↔ beklenen)")
sorun = 0
for ad, kaynak, sayfa, hucre, b in beklenen:
    v = kaynak.get((sayfa, hucre))
    try:
        dogru = v == b if isinstance(b, str) else abs(float(v) - b) <= max(0.001 * abs(b), 1e-6)
    except (TypeError, ValueError):
        dogru = False
    sorun += not dogru
    print(f"  {'✓' if dogru else '✗'} {ad}: {v!r}  (beklenen {b!r})")
print(f"\nSONUÇ: {sorun} uyuşmazlık, boş dosyada {len(h_bos)}, dolu dosyada {len(h)} formül hatası")
