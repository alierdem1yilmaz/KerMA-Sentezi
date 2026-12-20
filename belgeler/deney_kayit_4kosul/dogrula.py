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
# Koşul 1 (A tablosu satır 8): başlangıç, ekleme 10:00-10:15, durdurma 13:15
s2["E8"], s2["F8"], s2["H8"], s2["I8"] = 0.626, 12.5, 9.52, 50.1
s2["L8"], s2["M8"], s2["O8"] = dt.time(10, 0), dt.time(10, 15), dt.time(13, 15)
s2["R8"] = 275
# pH kontrol kaydı (satır 17'den): 6 ölçüm; 8,95 ve 9,55 bandın dışında
ph_olcum = [9.05, 9.20, 8.95, 9.30, 9.55, 9.25]
for i, v in enumerate(ph_olcum):
    s2[f"D{17 + i}"], s2[f"E{17 + i}"] = v, 120
# Saflaştırma: Koşul 1 satır 6 (4 gün), Koşul 2 satır 7 (2 gün → kısa)
s3["B6"], s3["C6"], s3["J6"] = dt.date(2026, 12, 19), dt.date(2026, 12, 23), 0.52
s3["B7"], s3["C7"] = dt.date(2026, 12, 19), dt.date(2026, 12, 21)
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
    ("Reçete K1 tampon mL", d_bos, R, "D13", 12.5),
    ("Reçete K1 toplam MAA mL", d_bos, R, "E13", 0.44 * 0.625),
    ("Reçete K1 damla hızı µL/dk", d_bos, R, "F13", 0.44 * 0.625 * 1000 / 15),
    ("Reçete K5 damla hızı µL/dk", d_bos, R, "F16", 0.66 * 0.625 * 1000 / 15),
    ("Reçete K1 MAA mmol", d_bos, R, "G13", 0.44 * 0.625 * 6.714),
    ("Reçete K1 %95 alt", d_bos, R, "J13", 71.5 - 1.96 * 10.0),
    ("Reçete K5 %95 üst (100'de kesilir)", d_bos, R, "K16", 100.0),
    ("Reçete gereken keratin", d_bos, R, "B9", 4 * 0.625 + 0.1),
    ("Reçete kalan keratin", d_bos, R, "B10", 3.5 - 2.6),
    ("Boş özet: sonuç", d_bos, Z, "E10", "henüz yok"),
    ("Boş özet K1 karar", d_bos, Z, "S5", ""),
    ("Sentez K1 keratin %", d, S, "G8", 0.626 / 12.5 * 100),
    ("Sentez K1 ekleme süresi (dk)", d, S, "N8", 15.0),
    ("Sentez K1 toplam süre (sa)", d, S, "P8", 3.25),
    ("Sentez K1 gerçek mL/g", d, S, "S8", 0.275 / 0.626),
    ("Sentez K1 toplam NaOH µL", d, S, "T8", 720),
    ("Sentez K1 pH dışı ölçüm", d, S, "U8", 2),
    ("Sentez K2 toplam NaOH (veri yok)", d, S, "T9", ""),
    ("pH kaydı 1 (9,05)", d, S, "G17", "uygun"),
    ("pH kaydı 3 (8,95)", d, S, "G19", "9,0-9,5 dışında"),
    ("pH kaydı 5 (9,55)", d, S, "G21", "9,0-9,5 dışında"),
    ("Saflaştırma K1 diyaliz gün", d, F, "D6", 4),
    ("Saflaştırma K1 ≥ 4 gün", d, F, "E6", "evet"),
    ("Saflaştırma K2 ≥ 4 gün (2 gün)", d, F, "E7", "hayır: kısa"),
    ("Saflaştırma K1 kütle verimi", d, F, "K6", 0.52 / 0.626 * 100),
    ("Ölçümler K1 H-1", d, O, "E6", "geçti"),
    ("Ölçümler K1 fark", d, O, "G6", 70.8 - 71.5),
    ("Ölçümler K1 aralıkta", d, O, "H6", "evet"),
    ("Ölçümler K2 H-1 (50)", d, O, "E7", "kaldı"),
    ("Hidrojel K1 Q1 H-2", d, H, "I6", "geçti"),
    ("Hidrojel K1 Q1 H-3", d, H, "M6", "geçti"),
    ("Hidrojel K1 Q1 H-4 (40)", d, H, "O6", "kaldı"),
    ("Hidrojel K1 Q1 H-5", d, H, "Q6", "geçti"),
    ("Hidrojel K2 Q1 H-2 (12)", d, H, "I8", "kaldı"),
    ("Özet K1 gerçek mL/g", d, Z, "C5", 0.275 / 0.626),
    ("Özet K1 süre", d, Z, "D5", 3.25),
    ("Özet K1 pH dışı", d, Z, "E5", 2),
    ("Özet K1 diyaliz", d, Z, "F5", 4),
    ("Özet K1 verim", d, Z, "G5", 0.52 / 0.626 * 100),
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
