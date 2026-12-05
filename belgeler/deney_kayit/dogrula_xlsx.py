"""Çalışma kitabını 'formulas' ile hesaplar: (1) boş dosyada hata var mı, (2) örnek veriyle sonuçlar doğru mu."""
import datetime as dt
import shutil
import tempfile
import sys
from pathlib import Path

import formulas
import openpyxl

KAYNAK = Path(sys.argv[1])
BURA = KAYNAK.parent


def hesapla(yol):
    wb = openpyxl.load_workbook(yol)
    formul_hucre = [(ws.title, c.coordinate) for ws in wb for row in ws.iter_rows() for c in row
                    if isinstance(c.value, str) and c.value.startswith("=")]
    xl = formulas.ExcelModel().loads(str(yol)).finish()
    sol = xl.calculate()
    import re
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


# ── 1. Boş dosya ──
n, d_bos, h_bos = hesapla(KAYNAK)
print(f"BOŞ DOSYA: {n} formül hücresi, {len(h_bos)} hata")
for h in h_bos[:25]:
    print("   ", h)

# ── 2. Örnek veri ──
test = Path(tempfile.mkdtemp()) / "test_dolu.xlsx"   # örnek veri repoya yazılmaz
shutil.copy(KAYNAK, test)
wb = openpyxl.load_workbook(test)
ws, wq = wb["Sentez kaydı"], wb["Hidrojel (Q)"]
bas = {ws.cell(row=4, column=j).value: openpyxl.utils.get_column_letter(j) for j in range(1, ws.max_column + 1)}
qbas = {wq.cell(row=4, column=j).value: openpyxl.utils.get_column_letter(j) for j in range(1, wq.max_column + 1)}
satir = {ws[f"A{r}"].value: r for r in range(5, 29)}


def gir(sid, alan, deger):
    ws[f"{bas[alan]}{satir[sid]}"] = deger


sinyal = {"L01": (0.412, 0.405, 0.418), "L02": (0.430, 0.425, 0.437), "L03": (0.398, 0.401, 0.395),
          "S1": (1.452, 1.448, 1.460), "S2": (1.470, 1.465, 1.475), "S3": (1.440, 1.445, 1.450)}
for sid, (a, b, c) in sinyal.items():
    gir(sid, "Test protein derişimi (mg/mL)", 0.20)
    gir(sid, "Amin sinyali 1", a)
    gir(sid, "Amin sinyali 2", b)
    gir(sid, "Amin sinyali 3", c)
gir("L01", "Keratin kütlesi (g)", 2.503)
gir("L01", "Tampon hacmi (mL)", 50.0)
gir("L01", "Eklenen MAA toplamı (mL)", 1.10)
gir("L01", "Başlangıç pH (ölçülen)", 9.01)
gir("L01", "Sıcaklık (°C, ölçülen)", 50.2)
gir("L01", "İlk porsiyon saati", dt.time(10, 15))
gir("L01", "Durdurma saati", dt.time(14, 15))
gir("L01", "P1: ekleme sonrası pH", 8.62)
gir("L01", "P1: ayar sonrası pH", 9.21)
gir("L01", "Diyaliz başlangıç", dt.date(2026, 12, 10))
gir("L01", "Diyaliz bitiş", dt.date(2026, 12, 18))
gir("L01", "KerMA kütlesi (g)", 2.10)
gir("L01", "Durum", "başarılı")
gir("L01", "Not", "örnek")
qr = 5   # Q01 = L01, Q1
for alan, deger in [("E tekrar 1 (kPa)", 85), ("E tekrar 2 (kPa)", 92), ("E tekrar 3 (kPa)", 88),
                    ("Islak kütle 1 (mg)", 54.0), ("Kuru kütle 1 (mg)", 8.5), ("Islak kütle 2 (mg)", 55.2),
                    ("Kuru kütle 2 (mg)", 8.7), ("Islak kütle 3 (mg)", 53.6), ("Kuru kütle 3 (mg)", 8.4),
                    ("Başlangıç kütle 1 (mg)", 60), ("7. gün kütle 1 (mg)", 20), ("Başlangıç kütle 2 (mg)", 58),
                    ("7. gün kütle 2 (mg)", 18), ("Başlangıç kütle 3 (mg)", 61), ("7. gün kütle 3 (mg)", 22),
                    ("Canlılık 1 (%)", 86), ("Canlılık 2 (%)", 92), ("Canlılık 3 (%)", 95)]:
    wq[f"{qbas[alan]}{qr}"] = deger
wb.save(test)
n2, d, h = hesapla(test)
print(f"\nÖRNEK VERİLİ DOSYA: {n2} formül hücresi, {len(h)} hata")
for x in h[:25]:
    print("   ", x)


def oku(sayfa, sid_ya_da_satir, alan, basliklar):
    r = satir[sid_ya_da_satir] if isinstance(sid_ya_da_satir, str) else sid_ya_da_satir
    return d.get((sayfa, f"{basliklar[alan]}{r}"))


beklenen = [
    ("L01 TNBS derecesi", oku("Sentez kaydı", "L01", "TNBS derecesi (%)", bas), 71.674),
    ("L01 TNBS SD", oku("Sentez kaydı", "L01", "TNBS SD (teknik)", bas), 0.447),
    ("L02 TNBS derecesi", oku("Sentez kaydı", "L02", "TNBS derecesi (%)", bas), 70.703),
    ("L03 TNBS derecesi", oku("Sentez kaydı", "L03", "TNBS derecesi (%)", bas), 72.457),
    ("L01 H-1", oku("Sentez kaydı", "L01", "H-1 (≥ %55)", bas), "GEÇTİ"),
    ("L01 gerçek MAA mL/g", oku("Sentez kaydı", "L01", "Gerçek MAA (mL/g)", bas), 1.10 / 2.503),
    ("L01 gerçek keratin %", oku("Sentez kaydı", "L01", "Gerçek keratin (% a/h)", bas), 2.503 / 50 * 100),
    ("L01 asit yükü", oku("Sentez kaydı", "L01", "Gerçek asit yükü", bas),
     2 * (1.10 / 2.503) * (2.503 / 50 * 100) * 10 * 6.714 / 250),
    ("L01 tepkime süresi", oku("Sentez kaydı", "L01", "Tepkime süresi (sa)", bas), 4.0),
    ("L01 diyaliz günü", oku("Sentez kaydı", "L01", "Diyaliz süresi (gün)", bas), 8),
    ("L01 verim", oku("Sentez kaydı", "L01", "Verim (%)", bas), 2.10 / 2.503 * 100),
    ("L04 (K2) plan MAA mL", oku("Sentez kaydı", "L04", "MAA toplam hedef (mL)", bas), 0.49 * 2.5),
    ("L01 plan porsiyon µL", oku("Sentez kaydı", "L01", "Porsiyon hacmi (µL)", bas), 1.10 / 6 * 1000),
    ("Özet K1 n", d.get(("Özet", "D5")), 3),
    ("Özet K1 ortalama", d.get(("Özet", "E5")), 71.611),
    ("Özet K1 SD", d.get(("Özet", "F5")), 0.879),
    ("Özet K1 karar", d.get(("Özet", "J5")), "GEÇTİ"),
    ("Özet K2 karar", d.get(("Özet", "J6")), "bekleniyor"),
    ("Özet üretim koşulu", d.get(("Özet", "J13")), "K1"),
    ("Özet K1 Q1 E", d.get(("Özet", "O5")), (85 + 92 + 88) / 3),
    ("Özet K1 Q1 şişme", d.get(("Özet", "P5")), 535.96),
    ("Özet K1 Q1 kalan", d.get(("Özet", "Q5")), (20 / 60 + 18 / 58 + 22 / 61) / 3 * 100),
    ("Özet K1 Q1 canlılık", d.get(("Özet", "R5")), 91.0),
    ("Q01 H-2", d.get(("Hidrojel (Q)", f"{qbas['H-2 (≥ 15 kPa)']}5")), "GEÇTİ"),
    ("Q01 H-3", d.get(("Hidrojel (Q)", f"{qbas['H-3 (%300-600)']}5")), "GEÇTİ"),
    ("Q01 H-4", d.get(("Hidrojel (Q)", f"{qbas['H-4 (≥ %50)']}5")), "KALDI"),
    ("Q01 H-5", d.get(("Hidrojel (Q)", f"{qbas['H-5 (≥ %70)']}5")), "GEÇTİ"),
    ("Model_L L01 reaktif_ml_g", d.get(("Model_L", "G2")), 1.10 / 2.503),
    ("Model_L L01 sure_saat", d.get(("Model_L", "L2")), 4.0),
    ("Model_L L01 derece_tnbs", d.get(("Model_L", "M2")), 71.674),
    ("Model_L L01 n_tekrar", d.get(("Model_L", "Q2")), 3),
    ("Model_L L02 reaktif_ml_g (plan)", d.get(("Model_L", "G3")), 0.44),
    ("Model_Q Q01 basma", d.get(("Model_Q", "D2")), (85 + 92 + 88) / 3),
    ("Koşullar K1 P(≥55)", d.get(("Koşullar", "C45")), 0.951),
    ("Koşullar K1 porsiyon µL", d.get(("Koşullar", "C18")), 183.33),
    ("Koşullar K5 asit yükü", d.get(("Koşullar", "G21")), 1.7725),
]
print("\nKARŞILAŞTIRMA (hesaplanan ↔ beklenen)")
sorun = 0
for ad, v, b in beklenen:
    try:
        v = float(v) if not isinstance(b, str) else v
        dogru = (abs(v - b) <= max(0.002 * abs(b), 0.002)) if not isinstance(b, str) else v == b
    except (TypeError, ValueError):
        dogru = False
    sorun += not dogru
    print(f"  {'✓' if dogru else '✗'} {ad}: {v!r}  (beklenen {b!r})")
print("\nph_kayit:", repr(d.get(("Model_L", "R2"))), "| not:", repr(d.get(("Model_L", "S2"))))
print(f"\nSONUÇ: {sorun} uyuşmazlık")
