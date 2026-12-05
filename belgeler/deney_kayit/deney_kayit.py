"""KerMA deney kayıt çalışma kitabı (xlsx).

Sayfalar: Okuma · Koşullar · Sentez kaydı · Hidrojel (Q) · Özet · Model_L · Model_Q
Model tahminleri belgeler/sonuclar_pdf/sonuc_verileri.json'dan (kerma_model.py, commit 12cf6ad) okunur.
Çalıştırma: openpyxl kurulu bir python ile: python deney_kayit.py [çıktı.xlsx]
(varsayılan çıktı: kendi_veri/KerMA_deney_kayit.xlsx). Doğrulama: python dogrula_xlsx.py <dosya> (formulas paketi).
"""
import json
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.workbook.properties import CalcProperties
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.properties import PageSetupProperties

REPO = Path(__file__).resolve().parents[2]   # repo kökü (belgeler/deney_kayit/ altında)
V = json.loads((REPO / "belgeler/sonuclar_pdf/sonuc_verileri.json").read_text())
CIKTI = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "kendi_veri/KerMA_deney_kayit.xlsx"

# ── Biçim ─────────────────────────────────────────────────────────────────
MAVI, SIYAH, YESIL, GRI = "0000FF", "000000", "008000", "595959"
SARI = PatternFill("solid", fgColor="FFF59D")
BASLIK_ZEMIN = PatternFill("solid", fgColor="E7E6E6")
BOLUM_ZEMIN = PatternFill("solid", fgColor="D9E1F2")
GECTI_ZEMIN = PatternFill("solid", fgColor="C6EFCE")
KALDI_ZEMIN = PatternFill("solid", fgColor="FFC7CE")
ince = Side(style="thin", color="BFBFBF")
KENAR = Border(left=ince, right=ince, top=ince, bottom=ince)
YAZAR = "KerMA modeli"


def F(renk=SIYAH, kalin=False, boyut=10, egik=False):
    return Font(name="Arial", size=boyut, bold=kalin, italic=egik, color=renk)


def yaz(ws, ref, deger, tur="metin", fmt=None, kalin=False, sar=False, hiza=None, not_=None):
    """tur: giris (sarı, doldurulacak) · giris_dolu (sarı + mavi: önceden doldurulmuş, değiştirilebilir)
    · sabit (mavi: protokol değeri) · formul (siyah) · bag (yeşil: başka sayfadan) · metin · baslik"""
    c = ws[ref]
    c.value = deger
    renk = {"giris": SIYAH, "giris_dolu": MAVI, "sabit": MAVI, "formul": SIYAH, "bag": YESIL,
            "metin": SIYAH, "baslik": SIYAH, "soluk": GRI}[tur]
    c.font = F(renk, kalin=kalin or tur == "baslik")
    if tur in ("giris", "giris_dolu"):
        c.fill = SARI
    if tur == "baslik":
        c.fill = BASLIK_ZEMIN
    if fmt:
        c.number_format = fmt
    c.alignment = Alignment(wrap_text=sar or tur == "baslik", vertical="top" if tur != "baslik" else "center",
                            horizontal=hiza)
    if not_:
        c.comment = Comment(not_, YAZAR, width=260, height=110)
    return c


def bolum(ws, satir, metin, ilk=1, son=10):
    ws.merge_cells(start_row=satir, start_column=ilk, end_row=satir, end_column=son)
    c = ws.cell(row=satir, column=ilk, value=metin)
    c.font = F(kalin=True)
    c.fill = BOLUM_ZEMIN


def kenarlik(ws, aralik):
    for satir in ws[aralik]:
        for c in satir:
            c.border = KENAR


def gecti_kaldi(ws, aralik):
    ws.conditional_formatting.add(aralik, CellIsRule(operator="equal", formula=['"GEÇTİ"'], fill=GECTI_ZEMIN))
    ws.conditional_formatting.add(aralik, CellIsRule(operator="equal", formula=['"KALDI"'], fill=KALDI_ZEMIN))


wb = Workbook()
wb.calculation = CalcProperties(fullCalcOnLoad=True)
wb.properties.creator = "KerMA sentez optimizasyonu"
wb.properties.title = "KerMA deney kayıt çalışma kitabı"

# ══════════════════════════════════════════════════════════════════════════
# Koşullar
# ══════════════════════════════════════════════════════════════════════════
KOD = ["K1", "K2", "K3", "K4", "K5", "Ek-a", "Ek-b", "Sahte"]
KS = [get_column_letter(3 + i) for i in range(len(KOD))]        # C..J
K5 = V["bes_kosul_4sa"]
ek_a = next(r for r in V["ek_kosullar"] if r["ph_kontrol_kod"] == "B" and abs(r["reaktif_ml_g"] - 0.2) < 1e-9
            and r["sure_saat"] == 4.0)
ek_b = next(r for r in V["ek_kosullar"] if r["ph_kontrol_kod"] == "B" and abs(r["reaktif_ml_g"] - K5[0]["reaktif_ml_g"]) < 1e-9)
tahmin = K5 + [ek_a, ek_b]

wk = wb.active
wk.title = "Koşullar"
yaz(wk, "A1", "Koşullar ve sabit protokol (Sonuçlar.pdf, Tablo 1)", kalin=True)
wk["A1"].font = F(kalin=True, boyut=13)
yaz(wk, "A2", "Mavi değerler sabit protokol değerleridir; yalnız tepkime hacmini (sarı) kendi ölçeğinize göre "
              "değiştirin. Siyah değerler formüldür ve kendiliğinden hesaplanır.", "soluk")
wk.merge_cells("A2:J2")
yaz(wk, "A3", "Tepkime hacmi (mL)", kalin=True)
yaz(wk, "C3", 50, "giris_dolu", "0",
    not_="Akdağ 2026'nın ölçeği (50 mL, 2,5 g keratin). Değiştirirseniz bütün kütle ve hacimler güncellenir.")
yaz(wk, "D3", "Akdağ 2026 ölçeği; değiştirirseniz bütün kütle ve hacimler güncellenir.", "soluk")
wk.merge_cells("D3:J3")
yaz(wk, "A4", "Parametre", "baslik")
yaz(wk, "B4", "Birim / not", "baslik")
for c, k in zip(KS, KOD):
    yaz(wk, f"{c}4", k, "baslik", hiza="center")
aciklama = ["Koşul 1: önerilen üretim koşulu", "Koşul 2", "Koşul 3", "Koşul 4 (A06'yı sınar)",
            "Koşul 5 (H-4 için en yüksek derece)", "Ek koşul a (isteğe bağlı): Akdağ 2026 tekrarı",
            "Ek koşul b (isteğe bağlı): Koşul 1, pH yalnız başta", "MAA'sız sahte sentez: TNBS referansı, her gün 1"]
yaz(wk, "A5", "Açıklama", kalin=True)
for c, a in zip(KS, aciklama):
    yaz(wk, f"{c}5", a, "metin", sar=True)

R = {}   # Koşullar satır numaraları


def satir(no, anahtar, ad, birim, degerler, tur="sabit", fmt=None, not_=None):
    R[anahtar] = no
    yaz(wk, f"A{no}", ad, not_=not_)
    yaz(wk, f"B{no}", birim, "soluk", sar=True)
    for c, d in zip(KS, degerler):
        if isinstance(d, str) and d.startswith("="):
            yaz(wk, f"{c}{no}", d.replace("{c}", c), "formul", fmt, hiza="right")
        else:
            yaz(wk, f"{c}{no}", d, tur, fmt if not isinstance(d, str) else None, sar=isinstance(d, str))


bolum(wk, 6, "Değişen parametreler")
satir(7, "maa", "MAA miktarı", "mL / g keratin", [0.44, 0.49, 0.54, 0.59, 0.66, 0.20, 0.44, 0], fmt="0.00",
      not_="Sonuçlar.pdf, Tablo 1. Model ızgarası 0,442 / 0,488 / 0,538 / 0,594 / 0,656 mL/g; tahmin farkı < 0,1 puan.")
satir(8, "mmol", "MAA", "mmol / g keratin", ["={c}7*$C$53"] * 8, fmt="0.00")
satir(9, "kod", "pH kontrol kodu (model)", "P: porsiyonlu pH ayarı; B: pH yalnız başta",
      ["P"] * 5 + ["B", "B", "—"])
satir(10, "ekleme", "MAA ekleme biçimi", "", ["6 eşit porsiyon, 30 dk arayla"] * 7 + ["MAA eklenmez"],
      not_="Ek koşul a'da Akdağ 2026'nın ekleme biçimi bildirilmemiş; laboratuvar kaydında varsa onu uygulayıp "
           "Sentez kaydı'ndaki nota yazın.")
satir(11, "phk", "pH kontrolü", "",
      ["Her porsiyondan sonra pH 9,0-9,5'e yeniden ayar"] * 5
      + ["pH yalnız başta 9,0; porsiyonlardan sonra ayar yok, yalnız ölçün"] * 2
      + ["pH başta 9,0; aynı süre ve sıcaklık"])
bolum(wk, 12, "Reçete (tepkime hacmine göre)")
satir(13, "ker_yuzde", "Keratin derişimi", "% (a/h)", [5] * 8, fmt="0.0",
      not_="Akdağ 2026'nın en iyi formülasyonu (A01) ve Bedir 2024.")
satir(14, "ker_g", "Keratin kütlesi", "g (tepkime hacmine göre)", ["=$C$3*{c}13/100"] * 8, fmt="0.000")
satir(15, "maa_ml", "MAA toplam hacmi", "mL", ["={c}7*{c}14"] * 8, fmt="0.00")
satir(16, "pors_n", "Porsiyon sayısı", "adet", [6] * 7 + [0], fmt="0")
satir(17, "pors_dk", "Porsiyon aralığı", "dakika", [30] * 7 + ["—"], fmt="0",
      not_="MAR GelMA uygulaması (Bedir 2024): 6 eşit porsiyon, 30 dk arayla.")
satir(18, "pors_ul", "Porsiyon başına MAA", "µL", ["=IF({c}16>0,{c}15*1000/{c}16,0)"] * 8, fmt="0")
satir(19, "vv", "Tepkimedeki MAA", "% (h/h)", ["={c}7*{c}13"] * 8, fmt="0.00")
satir(20, "mM", "MAA derişimi", "mM", ["={c}7*{c}13*10*$C$53"] * 8, fmt="0")
satir(21, "asit", "Asit yükü oranı", "2 × MAA (mM) / tampon (mM); 1'in üstünde pH düşer",
      ["=2*{c}20/({c}24*1000)"] * 8, fmt="0.00")
bolum(wk, 22, "Ortak protokol")
satir(23, "tampon", "Tampon", "", ["NaHCO3 (karbonat-bikarbonat)"] * 8)
satir(24, "M", "Tampon molaritesi", "M", [0.25] * 8, fmt="0.00",
      not_="Karbonat tamponunda optimum 0,25 M; 0,5 M üstünde derece düşer (Shirahama 2016, K2).")
satir(25, "ph0", "Başlangıç pH", "50 °C'de ayarlanır", [9.0] * 8, fmt="0.0",
      not_="Akdağ 2026: tampon pH 9,5 hazırlanmış, 50 °C'de 9,00'a ayarlanmış.")
satir(26, "ph_aralik", "pH hedef aralığı", "her porsiyondan sonra", ["9,0-9,5"] * 5 + ["ayar yok"] * 2 + ["—"])
satir(27, "T", "Sıcaklık", "°C", [50] * 8, fmt="0")
satir(28, "sure", "Tepkime süresi", "saat (ilk porsiyondan durdurmaya)", [4] * 8, fmt="0.0",
      not_="Son porsiyon 2,5. saatte girer; 4 saatle ona 1,5 saat kalır. Keratin yavaş tepkimeye girerse 4 saat "
           "temkinli güveni korur (Sonuçlar.pdf, bölüm 3).")
wk["H28"].comment = Comment("Ek koşul a: Akdağ 2026'nın tepkime süresi laboratuvar kayıtlarında varsa onu "
                            "kullanın ve Sentez kaydı'na yazın; yoksa 4 saat.", YAZAR, width=260, height=90)
satir(29, "rpm", "Karıştırma", "rpm (en az)", [500] * 8, fmt="0", not_="MAA suda çözünmez (K6; Zhu 2019).")
satir(30, "isik", "Işıktan koruma", "", ["Evet"] * 8)
satir(31, "dur", "Durdurma", "", ["pH 7,4'e ayar + seyreltme"] * 8)
satir(32, "mwco", "Diyaliz membranı", "kDa", ["12-14"] * 8)
satir(33, "diyaliz", "Diyaliz süresi", "gün (en az)", [7] * 8, fmt="0",
      not_="Hong 2021: diyalizsiz canlılık %64,8, 7 günde %98,4 (K10). Akdağ 2026: 10 gün.")
satir(34, "kurutma", "Kurutma", "", ["Liyofilizasyon (süreyi kaydedin)"] * 8)
satir(35, "saklama", "Saklama", "", ["Işıktan korunarak (sıcaklığı kaydedin)"] * 8)
satir(36, "tekrar", "Bağımsız sentez", "adet", [3] * 8, fmt="0")
satir(37, "tnbs_n", "TNBS teknik tekrar", "adet", [3] * 8, fmt="0")
satir(38, "nmr", "NMR", "çapraz kontrol (K7)",
      ["Evet (en az 1 parti)"] + ["İsteğe bağlı"] * 3 + ["Evet (en az 1 parti)"] + ["İsteğe bağlı"] * 2 + ["—"])
satir(39, "q", "Hidrojel testleri", "Q1 ve Q2; yalnız H-1'i geçen partiler",
      ["Evet"] + ["İsteğe bağlı"] * 3 + ["Evet"] + ["İsteğe bağlı"] * 2 + ["—"])
bolum(wk, 40, "Model tahmini (kerma_model.py, commit 12cf6ad, 5 Aralık 2026)")
satir(41, "mu", "Beklenen derece μ", "% (TNBS)", [round(r["mu"], 2) for r in tahmin] + ["—"], fmt="0.0",
      not_="Kaynak: kerma_model.py taban modeli (sonuclar/guvenilir_oneriler.csv; ek koşullar Sonuçlar.pdf bölüm 6.1).")
satir(42, "sd", "σ parti", "puan (bir partinin belirsizliği)", [round(r["sd_parti"], 2) for r in tahmin] + ["—"],
      fmt="0.0")
satir(43, "alt", "%95 aralık, alt", "%", ['=IF(ISNUMBER({c}41),MAX(0,{c}41-$C$63*{c}42),"—")'] * 8, fmt="0.0")
satir(44, "ust", "%95 aralık, üst", "% (100'de kesilir)", ['=IF(ISNUMBER({c}41),MIN(100,{c}41+$C$63*{c}42),"—")'] * 8,
      fmt="0.0")
satir(45, "p55", "P(derece ≥ %55)", "H-1, bir parti", ['=IF(ISNUMBER({c}41),1-NORMDIST($C$54,{c}41,{c}42,TRUE),"—")'] * 8,
      fmt="0.0%")
satir(46, "pE", "P(E_Q1 ≥ 15 kPa)", "H-2 (model)", ['=IF(ISNUMBER({c}41),$C$64,"—")'] * 8, fmt="0.00%")
satir(47, "guven", "Güven", "P(derece ≥ %55) × P(E ≥ 15 kPa)", ['=IF(ISNUMBER({c}41),{c}45*{c}46,"—")'] * 8,
      fmt="0.0%")
satir(48, "temk", "Temkinli güven", "5 stres senaryosunun en düşüğü (model)",
      [round(r["P_temkinli"], 4) for r in tahmin] + ["—"], fmt="0.0%",
      not_="Stres senaryoları: yavaş tepkime, parti farkı σ 7, A06'ya az güven, eğri biçimi ×2, basma değişkenliği ×2 "
           "(kerma_model.py bölüm 0.7c).")
satir(49, "bant", "P(derece %70-80)", "K20 tercih bandı, bir parti",
      ['=IF(ISNUMBER({c}41),NORMDIST($C$61,{c}41,{c}42,TRUE)-NORMDIST($C$60,{c}41,{c}42,TRUE),"—")'] * 8, fmt="0.0%")
yaz(wk, "A50", "Tahminler model ızgarasında (0,442 / 0,488 / 0,538 / 0,594 / 0,656 mL/g) ve 4 saat için "
               "hesaplandı. Ek koşullar 0,20 ve 0,442 mL/g, pH yalnız başta, 4 saat.", "soluk")
wk.merge_cells("A50:J50")
bolum(wk, 52, "Sabitler ve kriter eşikleri")
sabitler = [(53, "MAA", "mmol / mL (PDF Bölüm 2)", 6.714, "0.000"),
            (54, "H-1 eşiği", "% derece (her parti)", 55, "0"),
            (55, "H-2 eşiği", "kPa (Q1)", 15, "0"),
            (56, "H-3 alt sınır", "% şişme (Q1)", 300, "0"),
            (57, "H-3 üst sınır", "% şişme (Q1)", 600, "0"),
            (58, "H-4 eşiği", "% kalan kütle, 7. gün (Q1; ekip kararı 4 Aralık 2026)", 50, "0"),
            (59, "H-5 eşiği", "% canlılık, kontrole göre", 70, "0"),
            (60, "K20 bandı, alt", "% derece", 70, "0"),
            (61, "K20 bandı, üst", "% derece", 80, "0"),
            (62, "K15 z değeri", "tek yönlü %95", 1.645, "0.000"),
            (63, "%95 aralık z değeri", "iki yönlü %95", 1.96, "0.00"),
            (64, "P(E_Q1 ≥ 15 kPa)", "model çıktısı (Bedir 2024 H04 + varsayım)", round(V["model"]["P_basma"], 5), "0.000%")]
for no, ad, birim, deger, fmt in sabitler:
    yaz(wk, f"A{no}", ad)
    yaz(wk, f"B{no}", birim, "soluk", sar=True)
    yaz(wk, f"C{no}", deger, "sabit", fmt)
bolum(wk, 66, "Zaman çizelgesi (0:00 = ilk MAA porsiyonu)")
yaz(wk, "A67", "Adım", "baslik")
yaz(wk, "B67", "Zaman (sa:dk)", "baslik")
for c, k in zip(KS, KOD):
    yaz(wk, f"{c}67", f"{k}: MAA (µL)", "baslik", hiza="center")
for i in range(1, 7):
    no = 67 + i
    yaz(wk, f"A{no}", f"Porsiyon {i}: ekle; P'de pH'ı 9,0-9,5'e ayarla, B'de yalnız ölç ve kaydet")
    yaz(wk, f"B{no}", f"=({i}-1)*$C$17/1440", "formul", "[h]:mm", hiza="right")
    for c in KS:
        yaz(wk, f"{c}{no}", f'=IF({c}$16>={i},{c}$18,"—")', "formul", "0", hiza="right")
yaz(wk, "A74", "Son porsiyondan sonra tepkime sürer: 50 °C, karıştırma, ışıktan korunarak")
yaz(wk, "B74", "=B73", "formul", "[h]:mm", hiza="right")
yaz(wk, "C74", "→ durdurmaya kadar", "soluk")
yaz(wk, "A75", "Durdurma: son pH'ı kaydet, pH 7,4'e ayarla ve seyrelt")
yaz(wk, "B75", "=$C$28/24", "formul", "[h]:mm", hiza="right")
kenarlik(wk, "A4:J49")
kenarlik(wk, "A53:C64")
kenarlik(wk, "A67:J75")
wk.column_dimensions["A"].width = 30
wk.column_dimensions["B"].width = 26
for c in KS:
    wk.column_dimensions[c].width = 17
wk.row_dimensions[5].height = 42
wk.freeze_panes = "C5"
wk.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
wk.page_setup.orientation = "landscape"
wk.page_setup.fitToWidth = 1
wk.page_setup.fitToHeight = 0


def plan(r_kosullar, hedef_hucre):
    return (f"INDEX('Koşullar'!$C${r_kosullar}:$J${r_kosullar},"
            f"MATCH({hedef_hucre},'Koşullar'!$C$4:$J$4,0))")


# ══════════════════════════════════════════════════════════════════════════
# Sentez kaydı
# ══════════════════════════════════════════════════════════════════════════
ws = wb.create_sheet("Sentez kaydı")
S_SUT = [
    # anahtar, başlık, grup, tür, biçim, genişlik, not
    ("id", "Satır ID", "Kimlik", "sabit", None, 7, "Modeldeki L satırı kimliği. Sahte sentezler S1-S3."),
    ("kosul", "Koşul", "Kimlik", "sabit", None, 7, None),
    ("tekrar", "Tekrar", "Kimlik", "sabit", "0", 6, "Bağımsız sentez numarası."),
    ("gun", "Gün", "Kimlik", "giris_dolu", "0", 5,
     "Aynı gün yapılan sentez ile sahte sentezde aynı olmalı: TNBS derecesi o günün sahte sentezine göre hesaplanır. "
     "Önerilen blok düzeni: tekrar 1 → gün 1."),
    ("tarih", "Tarih", "Kimlik", "giris", "yyyy-mm-dd", 11, None),
    ("uyg", "Uygulayıcı", "Kimlik", "giris", None, 11, None),
    ("parti", "Keratin partisi no", "Kimlik", "giris", None, 9, "Bütün sentezler tek ekstraksiyon partisinden (K11)."),
    ("amin", "Keratin serbest amin (mmol/g)", "Kimlik", "giris", "0.000", 10,
     "Ham keratinin serbest amin içeriği (TNBS); her ekstraksiyon partisinde bir kez (K16)."),
    ("p_maa", "MAA hedef (mL/g)", "Plan (Koşullar'dan)", "bag", "0.00", 8, None),
    ("p_kod", "pH kontrol kodu", "Plan (Koşullar'dan)", "bag", None, 7, "P: porsiyonlu pH ayarı; B: pH yalnız başta."),
    ("p_ker", "Keratin hedef (g)", "Plan (Koşullar'dan)", "bag", "0.000", 8, None),
    ("p_maa_ml", "MAA toplam hedef (mL)", "Plan (Koşullar'dan)", "bag", "0.00", 8, None),
    ("p_pors", "Porsiyon hacmi (µL)", "Plan (Koşullar'dan)", "bag", "0", 8, "6 porsiyon, 30 dakika arayla."),
    ("p_ph", "Başlangıç pH hedef", "Plan (Koşullar'dan)", "bag", "0.0", 7, None),
    ("p_T", "Sıcaklık hedef (°C)", "Plan (Koşullar'dan)", "bag", "0", 7, None),
    ("p_t", "Süre hedef (sa)", "Plan (Koşullar'dan)", "bag", "0.0", 7, "İlk porsiyondan durdurmaya kadar."),
    ("g_ker", "Keratin kütlesi (g)", "Gerçek tartım ve hacim", "giris", "0.000", 9, "Tartılan liyofilize keratin."),
    ("g_tam", "Tampon hacmi (mL)", "Gerçek tartım ve hacim", "giris", "0.0", 8, None),
    ("g_M", "Tampon molaritesi (M)", "Gerçek tartım ve hacim", "giris", "0.00", 8,
     "Boş bırakılırsa plan değeri (0,25 M) kullanılır."),
    ("g_maa", "Eklenen MAA toplamı (mL)", "Gerçek tartım ve hacim", "giris", "0.00", 9, "Sahte sentezde 0."),
    ("g_kery", "Gerçek keratin (% a/h)", "Gerçek tartım ve hacim", "formul", "0.00", 8, None),
    ("g_mlg", "Gerçek MAA (mL/g)", "Gerçek tartım ve hacim", "formul", "0.000", 8, "Modele giden MAA miktarı."),
    ("g_asit", "Gerçek asit yükü", "Gerçek tartım ve hacim", "formul", "0.00", 7, "2 × MAA (mM) / tampon (mM)."),
    ("t_ph0", "Başlangıç pH (ölçülen)", "Tepkime", "giris", "0.00", 8, None),
    ("t_T", "Sıcaklık (°C, ölçülen)", "Tepkime", "giris", "0.0", 8, None),
    ("t_rpm", "Karıştırma (rpm)", "Tepkime", "giris", "0", 7, None),
    ("t_isik", "Işıktan korundu (E/H)", "Tepkime", "giris", None, 7, None),
    ("t_bas", "İlk porsiyon saati", "Tepkime", "giris", "hh:mm", 7, "Saat:dakika, ör. 10:15."),
    ("t_dur", "Durdurma saati", "Tepkime", "giris", "hh:mm", 7, None),
    ("t_sure", "Tepkime süresi (sa)", "Tepkime", "formul", "0.00", 7, "Modele giden süre."),
]
for i in range(1, 7):
    S_SUT.append((f"ph{i}e", f"P{i}: ekleme sonrası pH", "pH kaydı", "giris", "0.00", 7,
                  "Porsiyon eklendikten hemen sonra ölçülen pH." if i == 1 else None))
    S_SUT.append((f"ph{i}a", f"P{i}: ayar sonrası pH", "pH kaydı", "giris", "0.00", 7,
                  "Porsiyonlu koşullarda (P) 9,0-9,5'e ayardan sonra. B koşullarında ve sahte sentezde boş bırakın."
                  if i == 1 else None))
S_SUT += [
    ("ph_son", "Son pH (durdurmadan önce)", "pH kaydı", "giris", "0.00", 8, None),
    ("baz", "Kullanılan baz (ad, derişim)", "pH kaydı", "giris", None, 10, None),
    ("baz_ml", "Toplam baz (mL)", "pH kaydı", "giris", "0.00", 7, None),
    ("d_ph", "Durdurma pH", "Durdurma ve saflaştırma", "giris", "0.00", 7, "Hedef 7,4."),
    ("d_hacim", "Seyreltme sonrası hacim (mL)", "Durdurma ve saflaştırma", "giris", "0", 8, None),
    ("d_mwco", "Diyaliz MWCO (kDa)", "Durdurma ve saflaştırma", "giris", None, 7, "Hedef 12-14 kDa."),
    ("d_bas", "Diyaliz başlangıç", "Durdurma ve saflaştırma", "giris", "yyyy-mm-dd", 10, None),
    ("d_bit", "Diyaliz bitiş", "Durdurma ve saflaştırma", "giris", "yyyy-mm-dd", 10, None),
    ("d_gun", "Diyaliz süresi (gün)", "Durdurma ve saflaştırma", "formul", "0", 7, "En az 7 gün (K10)."),
    ("liyo", "Liyofilizasyon süresi (gün)", "Durdurma ve saflaştırma", "giris", "0.0", 8, None),
    ("kerma_g", "KerMA kütlesi (g)", "Durdurma ve saflaştırma", "giris", "0.000", 8, None),
    ("verim", "Verim (%)", "Durdurma ve saflaştırma", "formul", "0.0", 7, "KerMA kütlesi / keratin kütlesi × 100."),
    ("tn_c", "Test protein derişimi (mg/mL)", "TNBS", "giris", "0.00", 8,
     "Sinyaller bu derişime bölünerek karşılaştırılır. Boş bırakılırsa sentez ve sahte sentezin aynı derişimde "
     "ölçüldüğü varsayılır."),
    ("tn_1", "Amin sinyali 1", "TNBS", "giris", "0.000", 7,
     "Kör çıkarılmış absorbans (335 nm) ya da kalibrasyon eğrisinden hesaplanan amin derişimi. Üç teknik tekrar. "
     "Sahte sentez satırında da aynı ölçümü girin."),
    ("tn_2", "Amin sinyali 2", "TNBS", "giris", "0.000", 7, None),
    ("tn_3", "Amin sinyali 3", "TNBS", "giris", "0.000", 7, None),
    ("tn_norm", "Normalize sinyal (ort.)", "TNBS", "formul", "0.0000", 8, "Sinyal ortalaması / test protein derişimi."),
    ("tn_ref", "Aynı günün sahte referansı", "TNBS", "formul", "0.0000", 8,
     "Aynı 'Gün' numaralı sahte sentezin normalize sinyali."),
    ("tn_d1", "Derece 1 (%)", "TNBS", "formul", "0.0", 6, "(1 − normalize sinyal / sahte referans) × 100."),
    ("tn_d2", "Derece 2 (%)", "TNBS", "formul", "0.0", 6, None),
    ("tn_d3", "Derece 3 (%)", "TNBS", "formul", "0.0", 6, None),
    ("tn_ort", "TNBS derecesi (%)", "TNBS", "formul", "0.0", 7, "Teknik tekrarların ortalaması; modele giden değer."),
    ("tn_sd", "TNBS SD (teknik)", "TNBS", "formul", "0.0", 6, None),
    ("h1", "H-1 (≥ %55)", "TNBS", "formul", None, 7, None),
    ("nmr", "NMR derecesi (%)", "NMR", "giris", "0.0", 7, "Yalnız alt kümede (K1, K5). TNBS ile birleştirilmez (K7)."),
    ("nmr_sd", "NMR SD", "NMR", "giris", "0.0", 6, None),
    ("durum", "Durum", "Sonuç", "giris", None, 10, "başarılı / başarısız / yarım kaldı"),
    ("not", "Not", "Sonuç", "giris", None, 34, "Gözlemler: tam çözünmedi, çökelti, pH tutulamadı, porsiyon gecikti vb."),
]
SL = {k: get_column_letter(i + 1) for i, (k, *_) in enumerate(S_SUT)}
SON = get_column_letter(len(S_SUT))
GRUP_RENK = {"Kimlik": "D9D9D9", "Plan (Koşullar'dan)": "E2EFDA", "Gerçek tartım ve hacim": "FCE4D6",
             "Tepkime": "DDEBF7", "pH kaydı": "E4DFEC", "Durdurma ve saflaştırma": "D9E1F2", "TNBS": "FBE5D6",
             "NMR": "E2EFDA", "Sonuç": "EDEDED"}

yaz(ws, "A1", "Sentez kaydı: her koşul için 3 bağımsız sentez + her gün 1 sahte sentez", kalin=True)
ws["A1"].font = F(kalin=True, boyut=13)
yaz(ws, "A2", "Sarı hücreleri deney sırasında doldurun; yeşil sütunlar Koşullar sayfasındaki plandır; siyah sütunlar "
              "formüldür. Ölçülmeyen değeri boş bırakın (tahminle doldurmayın). Başarısız denemeleri de yazın.", "soluk")
ws.merge_cells(f"A2:{SL['p_t']}2")


def grup_baslik(ws, sutunlar, harfler, satir=3):
    i = 0
    while i < len(sutunlar):
        grup = sutunlar[i][2]
        j = i
        while j + 1 < len(sutunlar) and sutunlar[j + 1][2] == grup:
            j += 1
        a, b = get_column_letter(i + 1), get_column_letter(j + 1)
        if a != b:
            ws.merge_cells(f"{a}{satir}:{b}{satir}")
        c = ws[f"{a}{satir}"]
        c.value = grup
        c.font = F(kalin=True)
        c.alignment = Alignment(horizontal="center")
        for k in range(i, j + 1):
            ws[f"{get_column_letter(k + 1)}{satir}"].fill = PatternFill("solid", fgColor=GRUP_RENK.get(grup, "EDEDED"))
        i = j + 1


grup_baslik(ws, S_SUT, SL)
for i, (k, baslik, grup, tur, fmt, gen, not_) in enumerate(S_SUT):
    harf = get_column_letter(i + 1)
    c = yaz(ws, f"{harf}4", baslik, "baslik", not_=not_)
    c.fill = PatternFill("solid", fgColor=GRUP_RENK.get(grup, "EDEDED"))
    ws.column_dimensions[harf].width = gen
ws.row_dimensions[4].height = 58

SATIRLAR = []      # (id, koşul, tekrar)
n = 0
for k in ["K1", "K2", "K3", "K4", "K5"]:
    for t in (1, 2, 3):
        n += 1
        SATIRLAR.append((f"L{n:02d}", k, t))
for t in (1, 2, 3):
    SATIRLAR.append((f"S{t}", "Sahte", t))
for k in ["Ek-a", "Ek-b"]:
    for t in (1, 2, 3):
        n += 1
        SATIRLAR.append((f"L{n:02d}", k, t))
ILK, SONS = 5, 5 + len(SATIRLAR) - 1
SATIR_NO = {sid: ILK + i for i, (sid, _, _) in enumerate(SATIRLAR)}


def c(anahtar, r, mutlak=False):
    return f"${SL[anahtar]}{r}" if mutlak else f"{SL[anahtar]}{r}"


for i, (sid, kosul, tekrar) in enumerate(SATIRLAR):
    r = ILK + i
    hedef = f"${SL['kosul']}{r}"
    deger = {
        "id": sid, "kosul": kosul, "tekrar": tekrar, "gun": tekrar,
        "p_maa": "=" + plan(R["maa"], hedef), "p_kod": "=" + plan(R["kod"], hedef),
        "p_ker": "=" + plan(R["ker_g"], hedef), "p_maa_ml": "=" + plan(R["maa_ml"], hedef),
        "p_pors": "=" + plan(R["pors_ul"], hedef), "p_ph": "=" + plan(R["ph0"], hedef),
        "p_T": "=" + plan(R["T"], hedef), "p_t": "=" + plan(R["sure"], hedef),
        "g_kery": f'=IF(OR({c("g_ker", r)}="",{c("g_tam", r)}=""),"",{c("g_ker", r)}/{c("g_tam", r)}*100)',
        "g_mlg": f'=IF(OR({c("g_maa", r)}="",{c("g_ker", r)}=""),"",{c("g_maa", r)}/{c("g_ker", r)})',
        "g_asit": (f'=IF(OR({c("g_mlg", r)}="",{c("g_kery", r)}=""),"",2*{c("g_mlg", r)}*{c("g_kery", r)}*10*'
                   f"'Koşullar'!$C$53/(IF({c('g_M', r)}=\"\",{plan(R['M'], hedef)},{c('g_M', r)})*1000))"),
        "t_sure": f'=IF(OR({c("t_bas", r)}="",{c("t_dur", r)}=""),"",MOD({c("t_dur", r)}-{c("t_bas", r)},1)*24)',
        "d_gun": f'=IF(OR({c("d_bas", r)}="",{c("d_bit", r)}=""),"",{c("d_bit", r)}-{c("d_bas", r)})',
        "verim": f'=IF(OR({c("kerma_g", r)}="",{c("g_ker", r)}=""),"",{c("kerma_g", r)}/{c("g_ker", r)}*100)',
        "tn_norm": (f'=IF(COUNT({c("tn_1", r)}:{c("tn_3", r)})=0,"",AVERAGE({c("tn_1", r)}:{c("tn_3", r)})/'
                    f'IF({c("tn_c", r)}="",1,{c("tn_c", r)}))'),
        "tn_ref": (f'=IF({hedef}="Sahte","",IFERROR(AVERAGEIFS(${SL["tn_norm"]}${ILK}:${SL["tn_norm"]}${SONS},'
                   f'${SL["kosul"]}${ILK}:${SL["kosul"]}${SONS},"Sahte",${SL["gun"]}${ILK}:${SL["gun"]}${SONS},'
                   f'{c("gun", r)}),""))'),
        "tn_ort": f'=IF(COUNT({c("tn_d1", r)}:{c("tn_d3", r)})=0,"",AVERAGE({c("tn_d1", r)}:{c("tn_d3", r)}))',
        "tn_sd": f'=IF(COUNT({c("tn_d1", r)}:{c("tn_d3", r)})<2,"",STDEV({c("tn_d1", r)}:{c("tn_d3", r)}))',
        "h1": f"=IF({c('tn_ort', r)}=\"\",\"\",IF({c('tn_ort', r)}>='Koşullar'!$C$54,\"GEÇTİ\",\"KALDI\"))",
    }
    for j in (1, 2, 3):
        deger[f"tn_d{j}"] = (f'=IF(OR({hedef}="Sahte",{c(f"tn_{j}", r)}="",{c("tn_ref", r)}=""),"",'
                             f'(1-{c(f"tn_{j}", r)}/IF({c("tn_c", r)}="",1,{c("tn_c", r)})/{c("tn_ref", r)})*100)')
    for k, baslik, grup, tur, fmt, gen, not_ in S_SUT:
        hucre = f"{SL[k]}{r}"
        if k in deger:
            yaz(ws, hucre, deger[k], tur if tur != "giris" else "giris_dolu", fmt,
                hiza="right" if tur in ("formul", "bag") else None)
        else:
            yaz(ws, hucre, None, tur, fmt)
    if kosul == "Sahte":
        for k in ("id", "kosul", "tekrar"):
            ws[f"{SL[k]}{r}"].font = F(GRI, kalin=True)
kenarlik(ws, f"A3:{SON}{SONS}")
gecti_kaldi(ws, f"{SL['h1']}{ILK}:{SL['h1']}{SONS}")
dv_eh = DataValidation(type="list", formula1='"E,H"', allow_blank=True)
dv_durum = DataValidation(type="list", formula1='"başarılı,başarısız,yarım kaldı"', allow_blank=True)
ws.add_data_validation(dv_eh)
ws.add_data_validation(dv_durum)
dv_eh.add(f"{SL['t_isik']}{ILK}:{SL['t_isik']}{SONS}")
dv_durum.add(f"{SL['durum']}{ILK}:{SL['durum']}{SONS}")
ws.freeze_panes = "C5"

# ══════════════════════════════════════════════════════════════════════════
# Hidrojel (Q)
# ══════════════════════════════════════════════════════════════════════════
wq = wb.create_sheet("Hidrojel (Q)")
Q_SUT = [
    ("qid", "Q ID", "Kimlik", "sabit", None, 6, "Modeldeki Q satırı kimliği."),
    ("lid", "KerMA partisi (L ID)", "Kimlik", "sabit", None, 8, None),
    ("kosul", "Koşul", "Kimlik", "bag", None, 7, None),
    ("h1", "H-1 durumu", "Kimlik", "bag", None, 8, "Yalnız H-1'i geçen partiler test edilir."),
    ("test", "Test", "Kimlik", "sabit", None, 5,
     "Q1: kriter testi (GelMA/KerMA 32/8). Q2: öğrenme testi (yalnız KerMA %20)."),
    ("form", "Formülasyon", "Test koşulu", "sabit", None, 20, None),
    ("isik", "Başlatıcı ve ışık", "Test koşulu", "sabit", None, 20, None),
    ("numune", "Numune", "Test koşulu", "sabit", None, 13, None),
    ("gelma", "GelMA partisi", "Test koşulu", "giris", None, 8, "Bütün Q1 testlerinde aynı GelMA partisi."),
    ("lap", "LAP partisi", "Test koşulu", "giris", None, 8, None),
    ("tarih", "Hazırlık tarihi", "Test koşulu", "giris", "yyyy-mm-dd", 10, "GelMA içeren jeller 37 °C üstünde hazırlanır (K13)."),
    ("e1", "E tekrar 1 (kPa)", "H-2 basma modülü", "giris", "0.0", 7,
     "8 mm × 6 mm silindir, 1 mm/dk, %0-20 gerinim doğrusal bölgesi (MAR yöntemi)."),
    ("e2", "E tekrar 2 (kPa)", "H-2 basma modülü", "giris", "0.0", 7, None),
    ("e3", "E tekrar 3 (kPa)", "H-2 basma modülü", "giris", "0.0", 7, None),
    ("e_ort", "E ortalama (kPa)", "H-2 basma modülü", "formul", "0.0", 7, None),
    ("e_sd", "E SD (kPa)", "H-2 basma modülü", "formul", "0.0", 6, None),
    ("e_n", "n", "H-2 basma modülü", "formul", "0", 4, None),
    ("h2", "H-2 (≥ 15 kPa)", "H-2 basma modülü", "formul", None, 7,
     "Kriter Q1'de değerlendirilir; Q2 satırında bilgi amaçlıdır."),
]
for i in (1, 2, 3):
    Q_SUT += [(f"w{i}", f"Islak kütle {i} (mg)", "H-3 şişme", "giris", "0.0", 7,
               "PBS, 37 °C, dengede." if i == 1 else None),
              (f"k{i}", f"Kuru kütle {i} (mg)", "H-3 şişme", "giris", "0.0", 7, None)]
Q_SUT += [(f"s{i}", f"Şişme {i} (%)", "H-3 şişme", "formul", "0", 6, "(ıslak − kuru) / kuru × 100" if i == 1 else None)
          for i in (1, 2, 3)]
Q_SUT += [("s_ort", "Şişme ortalama (%)", "H-3 şişme", "formul", "0", 7, None),
          ("denge", "Denge süresi (dk)", "H-3 şişme", "giris", "0", 7, None),
          ("h3", "H-3 (%300-600)", "H-3 şişme", "formul", None, 7,
           "Kriter Q1'de değerlendirilir; Q2 satırında bilgi amaçlıdır.")]
for i in (1, 2, 3):
    Q_SUT += [(f"m0{i}", f"Başlangıç kütle {i} (mg)", "H-4 bozunma", "giris", "0.0", 7,
               "PBS, 37 °C." if i == 1 else None),
              (f"m7{i}", f"7. gün kütle {i} (mg)", "H-4 bozunma", "giris", "0.0", 7, None)]
Q_SUT += [(f"kk{i}", f"Kalan {i} (%)", "H-4 bozunma", "formul", "0.0", 6, None) for i in (1, 2, 3)]
Q_SUT += [("kk_ort", "Kalan kütle ort. (%)", "H-4 bozunma", "formul", "0.0", 7, None),
          ("butun", "7. gün numune bütün (E/H)", "H-4 bozunma", "giris", None, 7, None),
          ("h4", "H-4 (≥ %50)", "H-4 bozunma", "formul", None, 7,
           "Eşik ekip kararı (4 Aralık 2026). Kriter Q1'de değerlendirilir; Q2 satırında bilgi amaçlıdır."),
          ("c1", "Canlılık 1 (%)", "H-5 canlılık", "giris", "0.0", 7, "MTT, MTS veya CCK-8; kontrole göre."),
          ("c2", "Canlılık 2 (%)", "H-5 canlılık", "giris", "0.0", 7, None),
          ("c3", "Canlılık 3 (%)", "H-5 canlılık", "giris", "0.0", 7, None),
          ("c_ort", "Canlılık ort. (%)", "H-5 canlılık", "formul", "0.0", 7, None),
          ("hucre", "Hücre / yöntem / gün", "H-5 canlılık", "giris", None, 12, None),
          ("h5", "H-5 (≥ %70)", "H-5 canlılık", "formul", None, 7,
           "Kriter Q1'de değerlendirilir; Q2 satırında bilgi amaçlıdır."),
          ("not", "Not", "Sonuç", "giris", None, 30, "Jelleşme, kırılma, ölçüm sorunları vb.")]
QL = {k: get_column_letter(i + 1) for i, (k, *_) in enumerate(Q_SUT)}
QSON = get_column_letter(len(Q_SUT))
GRUP_RENK.update({"Test koşulu": "DDEBF7", "H-2 basma modülü": "FCE4D6", "H-3 şişme": "E2EFDA",
                  "H-4 bozunma": "E4DFEC", "H-5 canlılık": "FBE5D6"})
yaz(wq, "A1", "Hidrojel testleri (Q): yalnız H-1'i geçen partilerle; her parti için Q1 ve Q2", kalin=True)
wq["A1"].font = F(kalin=True, boyut=13)
yaz(wq, "A2", "Q1 = kriter testi (GelMA %32 + KerMA %8; H-2…H-5 burada değerlendirilir). Q2 = öğrenme testi "
              "(yalnız KerMA %20; derece → özellik ilişkisi). Aynı GelMA ve LAP partisi, ışık kaynağı ve numune "
              "geometrisi kullanılır.", "soluk")
wq.merge_cells(f"A2:{QL['h2']}2")
grup_baslik(wq, Q_SUT, QL)
for i, (k, baslik, grup, tur, fmt, gen, not_) in enumerate(Q_SUT):
    harf = get_column_letter(i + 1)
    cc = yaz(wq, f"{harf}4", baslik, "baslik", not_=not_)
    cc.fill = PatternFill("solid", fgColor=GRUP_RENK.get(grup, "EDEDED"))
    wq.column_dimensions[harf].width = gen
wq.row_dimensions[4].height = 58
QSATIR = []
for sid, kosul, _ in SATIRLAR:
    if kosul == "Sahte":
        continue
    for test in ("Q1", "Q2"):
        QSATIR.append((f"Q{len(QSATIR) + 1:02d}", sid, test))
QILK, QSONS = 5, 5 + len(QSATIR) - 1
TEST_METIN = {"Q1": ("GelMA %32 + KerMA %8 (a/h)", "LAP %0,25; 405 nm; 12 mW/cm²; 90 s (Bedir 2024 koşulları)"),
              "Q2": ("KerMA %20 (a/h); önce jelleşme denenmeli", "LAP %0,25; 405 nm; 12 mW/cm²; 90 s")}
S_AR = f"'Sentez kaydı'!${SL['id']}${ILK}:${SL['id']}${SONS}"


def q(anahtar, r):
    return f"{QL[anahtar]}{r}"


for i, (qid, lid, test) in enumerate(QSATIR):
    r = QILK + i
    deger = {
        "qid": qid, "lid": lid, "test": test, "form": TEST_METIN[test][0], "isik": TEST_METIN[test][1],
        "numune": "Silindir 8 mm × 6 mm",
        "kosul": f"=IFERROR(INDEX('Sentez kaydı'!${SL['kosul']}${ILK}:${SL['kosul']}${SONS},MATCH({q('lid', r)},{S_AR},0)),\"\")",
        "h1": f"=IFERROR(INDEX('Sentez kaydı'!${SL['h1']}${ILK}:${SL['h1']}${SONS},MATCH({q('lid', r)},{S_AR},0)),\"\")",
        "e_ort": f'=IF(COUNT({q("e1", r)}:{q("e3", r)})=0,"",AVERAGE({q("e1", r)}:{q("e3", r)}))',
        "e_sd": f'=IF(COUNT({q("e1", r)}:{q("e3", r)})<2,"",STDEV({q("e1", r)}:{q("e3", r)}))',
        "e_n": f'=IF(COUNT({q("e1", r)}:{q("e3", r)})=0,"",COUNT({q("e1", r)}:{q("e3", r)}))',
        "h2": f"=IF({q('e_ort', r)}=\"\",\"\",IF({q('e_ort', r)}>='Koşullar'!$C$55,\"GEÇTİ\",\"KALDI\"))",
        "s_ort": f'=IF(COUNT({q("s1", r)}:{q("s3", r)})=0,"",AVERAGE({q("s1", r)}:{q("s3", r)}))',
        "h3": (f"=IF({q('s_ort', r)}=\"\",\"\",IF(AND({q('s_ort', r)}>='Koşullar'!$C$56,"
               f"{q('s_ort', r)}<='Koşullar'!$C$57),\"GEÇTİ\",\"KALDI\"))"),
        "kk_ort": f'=IF(COUNT({q("kk1", r)}:{q("kk3", r)})=0,"",AVERAGE({q("kk1", r)}:{q("kk3", r)}))',
        "h4": f"=IF({q('kk_ort', r)}=\"\",\"\",IF({q('kk_ort', r)}>='Koşullar'!$C$58,\"GEÇTİ\",\"KALDI\"))",
        "c_ort": f'=IF(COUNT({q("c1", r)}:{q("c3", r)})=0,"",AVERAGE({q("c1", r)}:{q("c3", r)}))',
        "h5": f"=IF({q('c_ort', r)}=\"\",\"\",IF({q('c_ort', r)}>='Koşullar'!$C$59,\"GEÇTİ\",\"KALDI\"))",
    }
    for j in (1, 2, 3):
        deger[f"s{j}"] = f'=IF(OR({q(f"w{j}", r)}="",{q(f"k{j}", r)}=""),"",({q(f"w{j}", r)}-{q(f"k{j}", r)})/{q(f"k{j}", r)}*100)'
        deger[f"kk{j}"] = f'=IF(OR({q(f"m0{j}", r)}="",{q(f"m7{j}", r)}=""),"",{q(f"m7{j}", r)}/{q(f"m0{j}", r)}*100)'
    for k, baslik, grup, tur, fmt, gen, not_ in Q_SUT:
        hucre = f"{QL[k]}{r}"
        if k in deger:
            yaz(wq, hucre, deger[k], tur, fmt, sar=k in ("form", "isik"),
                hiza="right" if tur == "formul" else None)
        else:
            yaz(wq, hucre, None, tur, fmt)
    if test == "Q2":
        yaz(wq, q("gelma", r), "—", "giris_dolu")
kenarlik(wq, f"A3:{QSON}{QSONS}")
for k in ("h2", "h3", "h4", "h5"):
    gecti_kaldi(wq, f"{QL[k]}{QILK}:{QL[k]}{QSONS}")
dv_eh2 = DataValidation(type="list", formula1='"E,H"', allow_blank=True)
wq.add_data_validation(dv_eh2)
dv_eh2.add(f"{QL['butun']}{QILK}:{QL['butun']}{QSONS}")
wq.freeze_panes = "F5"

# ══════════════════════════════════════════════════════════════════════════
# Özet
# ══════════════════════════════════════════════════════════════════════════
wo = wb.create_sheet("Özet")
yaz(wo, "A1", "Özet: koşul başına sonuçlar ve kararlar (otomatik)", kalin=True)
wo["A1"].font = F(kalin=True, boyut=13)
yaz(wo, "A2", "Karar (Sonuçlar.pdf 6.2; K15): üç partinin hepsi ≥ %55 ve ortalama − 1,645 × SD ≥ %55 ise GEÇTİ. "
              "Hidrojel ortalamaları Hidrojel (Q) sayfasından.", "soluk")
wo.merge_cells("A2:U2")
O_SUT = [("Koşul", 8), ("MAA (mL/g)", 8), ("pH kontrol kodu", 8), ("Ölçülen parti (n)", 8),
         ("Ortalama derece (%)", 9), ("Parti SD (puan)", 8), ("En düşük parti (%)", 8), ("≥ %55 parti sayısı", 8),
         ("Ortalama − 1,645 × SD", 9), ("Karar (H-1, K15)", 11), ("Model beklentisi (%)", 9),
         ("Model σ parti", 8), ("Fark: ölçülen − model (puan)", 10), ("NMR ortalama (%)", 8),
         ("Q1 E ort. (kPa)", 8), ("Q1 şişme ort. (%)", 8), ("Q1 kalan kütle ort. (%)", 9), ("Q1 canlılık ort. (%)", 9),
         ("Q2 E ort. (kPa)", 8), ("Q2 şişme ort. (%)", 8), ("Q2 kalan kütle ort. (%)", 9)]
for i, (baslik, gen) in enumerate(O_SUT):
    harf = get_column_letter(i + 1)
    yaz(wo, f"{harf}4", baslik, "baslik")
    wo.column_dimensions[harf].width = gen
wo.row_dimensions[4].height = 58
BLOK = {}
for sid, kosul, _ in SATIRLAR:
    BLOK.setdefault(kosul, []).append(SATIR_NO[sid])
Q_AR = {k: f"'Hidrojel (Q)'!${QL[k]}${QILK}:${QL[k]}${QSONS}" for k in ("kosul", "test", "e_ort", "s_ort", "kk_ort", "c_ort")}
for i, kosul in enumerate(["K1", "K2", "K3", "K4", "K5", "Ek-a", "Ek-b"]):
    r = 5 + i
    a, b = min(BLOK[kosul]), max(BLOK[kosul])
    blok = f"'Sentez kaydı'!{SL['tn_ort']}{a}:{SL['tn_ort']}{b}"
    nmr = f"'Sentez kaydı'!{SL['nmr']}{a}:{SL['nmr']}{b}"

    def qort(alan, test):
        return f'=IFERROR(AVERAGEIFS({Q_AR[alan]},{Q_AR["kosul"]},$A{r},{Q_AR["test"]},"{test}"),"")'

    satir_deger = [
        (kosul, "sabit", None),
        ("=" + plan(R["maa"], f"$A{r}"), "bag", "0.00"),
        ("=" + plan(R["kod"], f"$A{r}"), "bag", None),
        (f"=COUNT({blok})", "formul", "0"),
        (f'=IF(D{r}=0,"",AVERAGE({blok}))', "formul", "0.0"),
        (f'=IF(D{r}<2,"",STDEV({blok}))', "formul", "0.0"),
        (f'=IF(D{r}=0,"",MIN({blok}))', "formul", "0.0"),
        (f"=COUNTIF({blok},\">=\"&'Koşullar'!$C$54)", "formul", "0"),
        (f"=IF(F{r}=\"\",\"\",E{r}-'Koşullar'!$C$62*F{r})", "formul", "0.0"),
        (f"=IF(D{r}<3,\"bekleniyor\",IF(AND(H{r}=D{r},I{r}>='Koşullar'!$C$54),\"GEÇTİ\",\"KALDI\"))", "formul", None),
        ("=" + plan(R["mu"], f"$A{r}"), "bag", "0.0"),
        ("=" + plan(R["sd"], f"$A{r}"), "bag", "0.0"),
        (f'=IF(OR(E{r}="",NOT(ISNUMBER(K{r}))),"",E{r}-K{r})', "formul", "0.0"),
        (f'=IF(COUNT({nmr})=0,"",AVERAGE({nmr}))', "formul", "0.0"),
        (qort("e_ort", "Q1"), "formul", "0.0"), (qort("s_ort", "Q1"), "formul", "0"),
        (qort("kk_ort", "Q1"), "formul", "0.0"), (qort("c_ort", "Q1"), "formul", "0.0"),
        (qort("e_ort", "Q2"), "formul", "0.0"), (qort("s_ort", "Q2"), "formul", "0"),
        (qort("kk_ort", "Q2"), "formul", "0.0"),
    ]
    for j, (d, tur, fmt) in enumerate(satir_deger):
        yaz(wo, f"{get_column_letter(j + 1)}{r}", d, tur, fmt, hiza="right" if j else None)
kenarlik(wo, "A4:U11")
gecti_kaldi(wo, "J5:J11")
yaz(wo, "A13", "Üretim koşulu (H-1'i geçen en az MAA'lı koşul, K1-K5):", kalin=True)
wo.merge_cells("A13:I13")
yaz(wo, "J13", '=IFERROR(INDEX(A5:A9,MATCH("GEÇTİ",J5:J9,0)),"henüz yok")', "formul", kalin=True)
yaz(wo, "A14", "K1-K5 MAA miktarına göre sıralı olduğu için GEÇTİ alan ilk koşul en az MAA'lı olandır. Ek koşullar "
               "karşılaştırma içindir.", "soluk")
wo.merge_cells("A14:U14")
wo.freeze_panes = "B5"

# ══════════════════════════════════════════════════════════════════════════
# Model_L ve Model_Q (kerma_model.py şablonları)
# ══════════════════════════════════════════════════════════════════════════
wl = wb.create_sheet("Model_L")
L_SUT = ["id", "parti_no", "amin_mmol_g", "tarih", "uygulayici", "protein_yuzde", "reaktif_ml_g", "tampon_M", "ph",
         "ph_kontrol_kod", "sicaklik_c", "sure_saat", "derece_tnbs", "derece_tnbs_sd", "derece_nmr", "derece_nmr_sd",
         "n_tekrar", "ph_kayit", "not"]
for i, b in enumerate(L_SUT):
    yaz(wl, f"{get_column_letter(i + 1)}1", b, "baslik")
    wl.column_dimensions[get_column_letter(i + 1)].width = 12
wl.column_dimensions["R"].width = 60
wl.column_dimensions["S"].width = 40
PH_SUT = ["t_ph0"] + [f"ph{i}{x}" for i in range(1, 7) for x in "ea"] + ["ph_son"]
PH_ETIKET = ["başta"] + [f"P{i}{x}" for i in range(1, 7) for x in "ea"] + ["son"]
r_l = 2
for sid, kosul, _ in SATIRLAR:
    if kosul == "Sahte":
        continue
    s = SATIR_NO[sid]

    def sk(anahtar):
        return f"'Sentez kaydı'!{SL[anahtar]}{s}"

    def bos_ya_da(anahtar):
        return f'=IF({sk(anahtar)}="","",{sk(anahtar)})'

    ph_kayit = "=TRIM(" + "&".join(f'IF({sk(a)}<>"","{e}="&{sk(a)}&"; ","")' for a, e in zip(PH_SUT, PH_ETIKET)) + ")"
    deger = [
        (f"={sk('id')}", None), (bos_ya_da("parti"), None), (bos_ya_da("amin"), "0.000"),
        (bos_ya_da("tarih"), "yyyy-mm-dd"), (bos_ya_da("uyg"), None),
        (f"=IF({sk('g_kery')}<>\"\",{sk('g_kery')},{plan(R['ker_yuzde'], sk('kosul'))})", "0.00"),
        (f"=IF({sk('g_mlg')}<>\"\",{sk('g_mlg')},{sk('p_maa')})", "0.000"),
        (f"=IF({sk('g_M')}<>\"\",{sk('g_M')},{plan(R['M'], sk('kosul'))})", "0.00"),
        (f"=IF({sk('t_ph0')}<>\"\",{sk('t_ph0')},{sk('p_ph')})", "0.00"),
        (f"={sk('p_kod')}", None),
        (f"=IF({sk('t_T')}<>\"\",{sk('t_T')},{sk('p_T')})", "0.0"),
        (f"=IF({sk('t_sure')}<>\"\",{sk('t_sure')},{sk('p_t')})", "0.00"),
        (f"={sk('tn_ort')}", "0.00"), (f"={sk('tn_sd')}", "0.00"),
        (bos_ya_da("nmr"), "0.0"), (bos_ya_da("nmr_sd"), "0.0"),
        (f"=IF(COUNT({sk('tn_d1')}:{SL['tn_d3']}{s})=0,\"\",COUNT({sk('tn_d1')}:{SL['tn_d3']}{s}))", "0"),
        (ph_kayit, None),
        (f"=TRIM(IF({sk('durum')}=\"\",\"\",{sk('durum')}&\". \")&{sk('not')})", None),
    ]
    for j, (d, fmt) in enumerate(deger):
        yaz(wl, f"{get_column_letter(j + 1)}{r_l}", d, "bag", fmt)
    r_l += 1
kenarlik(wl, f"A1:S{r_l - 1}")
wl.freeze_panes = "B2"

wm = wb.create_sheet("Model_Q")
Q_SABLON = ["id", "kerma_partisi", "test", "basma_modulu_kPa", "basma_sd", "n", "sisme_yuzde", "denge_dk",
            "kalan_kutle_7gun_yuzde", "canlilik_yuzde", "hucre_yontem", "not"]
for i, b in enumerate(Q_SABLON):
    yaz(wm, f"{get_column_letter(i + 1)}1", b, "baslik")
    wm.column_dimensions[get_column_letter(i + 1)].width = 13
wm.column_dimensions["L"].width = 40
for i in range(len(QSATIR)):
    rq, rm = QILK + i, 2 + i

    def hq(anahtar):
        return f"'Hidrojel (Q)'!{QL[anahtar]}{rq}"

    deger = [(f"={hq('qid')}", None), (f"={hq('lid')}", None), (f"={hq('test')}", None),
             (f"={hq('e_ort')}", "0.0"), (f"={hq('e_sd')}", "0.0"), (f"={hq('e_n')}", "0"),
             (f"={hq('s_ort')}", "0"), (f'=IF({hq("denge")}="","",{hq("denge")})', "0"),
             (f"={hq('kk_ort')}", "0.0"), (f"={hq('c_ort')}", "0.0"),
             (f'=IF({hq("hucre")}="","",{hq("hucre")})', None), (f'=IF({hq("not")}="","",{hq("not")})', None)]
    for j, (d, fmt) in enumerate(deger):
        yaz(wm, f"{get_column_letter(j + 1)}{rm}", d, "bag", fmt)
kenarlik(wm, f"A1:L{1 + len(QSATIR)}")
wm.freeze_panes = "B2"

# ══════════════════════════════════════════════════════════════════════════
# Okuma (kılavuz) — ilk sayfa
# ══════════════════════════════════════════════════════════════════════════
wr = wb.create_sheet("Okuma", 0)
wr.column_dimensions["A"].width = 30
wr.column_dimensions["B"].width = 95
satirlar = [
    ("KerMA deney kayıt çalışma kitabı", None, "baslik1"),
    ("Sonuçlar.pdf'teki beş koşulun (ve iki isteğe bağlı ek koşulun) laboratuvarda denenmesi için. Model: "
     "kerma_model.py, commit 12cf6ad (5 Aralık 2026). Google Sheets'te kullanmak için: Google Drive → Yeni → "
     "Dosya yükle → dosyaya sağ tık → Birlikte aç → Google E-Tablolar.", None, "soluk"),
    (None, None, None),
    ("Sayfalar", None, "bolum"),
    ("Koşullar", "Beş koşulun ve ek koşulların bütün parametreleri (MAA, ekleme biçimi, pH, sıcaklık, süre, "
                 "saflaştırma), reçete, model tahminleri, kriter eşikleri ve 4 saatlik zaman çizelgesi.", None),
    ("Sentez kaydı", "Her koşul için 3 bağımsız sentez satırı ve her gün 1 sahte sentez: gerçek tartımlar, pH kaydı, "
                     "saatler, saflaştırma, TNBS ve NMR. Derece otomatik hesaplanır.", None),
    ("Hidrojel (Q)", "H-1'i geçen her parti için Q1 ve Q2 testleri: basma modülü, şişme, 7. gün kalan kütle, "
                     "canlılık. Kriter kontrolleri otomatik.", None),
    ("Özet", "Koşul başına ortalama, SD, karar (GEÇTİ / KALDI / bekleniyor), model beklentisiyle fark ve hidrojel "
             "ortalamaları; üretim koşulu önerisi.", None),
    ("Model_L, Model_Q", "Modelin istediği sütunlar (kendi_veri/KerMA_L_sablon.csv ve KerMA_Q_sablon.csv) otomatik "
                         "oluşur. Bu sayfalara yazmayın; dosyayı Claude'a gönderin, satırlar modele aktarılır.", None),
    (None, None, None),
    ("Renk anahtarı", None, "bolum"),
    ("Sarı dolgu", "Deney sırasında siz doldurursunuz.", "ornek_giris"),
    ("Sarı dolgu, mavi yazı", "Önceden doldurulmuş ama değiştirilebilir (ör. Gün, tepkime hacmi).", "ornek_dolu"),
    ("Mavi yazı", "Sabit protokol değeri (Sonuçlar.pdf); gerekmedikçe değiştirmeyin.", "ornek_sabit"),
    ("Yeşil yazı", "Başka sayfadan gelen formül (plan değerleri, Model_L/Model_Q).", "ornek_bag"),
    ("Siyah yazı", "Formül; kendiliğinden hesaplanır, üzerine yazmayın.", None),
    ("Yeşil / kırmızı dolgu", "GEÇTİ / KALDI kararları.", None),
    (None, None, None),
    ("Nasıl doldurulur", None, "bolum"),
    ("1", "Koşullar sayfasında tepkime hacmini (C3, varsayılan 50 mL) kendi ölçeğinize göre ayarlayın; bütün kütle ve "
          "hacimler buna göre hesaplanır.", None),
    ("2", "Sentezden önce Sentez kaydı'ndaki satırın plan sütunlarından (yeşil) keratin kütlesini, MAA toplamını ve "
          "porsiyon hacmini okuyun. Zaman çizelgesi Koşullar sayfasının sonunda.", None),
    ("3", "Sentez sırasında gerçek tartım ve hacimleri, saatleri ve her porsiyondaki pH değerlerini sarı hücrelere "
          "yazın.", None),
    ("4", "Her gün bir MAA'sız sahte sentez yapın (S1-S3 satırları). TNBS derecesi aynı günün sahte sentezine göre "
          "hesaplanır; bu yüzden 'Gün' sütunu iki satırda aynı olmalı.", None),
    ("5", "TNBS sinyallerini (kör çıkarılmış absorbans ya da kalibrasyondan derişim) ve test protein derişimini girin; "
          "sahte sentezin sinyallerini de kendi satırına girin. Derece otomatik hesaplanır.", None),
    ("6", "H-1'i geçen partilerle Hidrojel (Q) sayfasını doldurun (en az Koşul 1 ve 5).", None),
    ("7", "Özet sayfası kararları gösterir. Dosyayı Claude'a gönderin: Model_L ve Model_Q satırları modele aktarılır ve "
          "Bayesçi optimizasyon yeni öneriler üretir.", None),
    (None, None, None),
    ("Kurallar", None, "bolum"),
    ("Boş bırakın", "Ölçülmeyen değeri boş bırakın; tahminle doldurmayın (PDF Kural 3).", None),
    ("Başarısızlar", "Başarısız denemeleri de yazın (Durum = başarısız + not); satır silmeyin.", None),
    ("Tek keratin partisi", "Bütün sentezler tek keratin ekstraksiyon partisinden yapılır (K11).", None),
    ("Gerçek tartım", "Gerçek tartım ve hacimleri girin; girilmezse modele plan değeri gider.", None),
    ("Tekrarlar", "Her koşul 3 bağımsız sentez; her TNBS ölçümü 3 teknik tekrar; NMR yalnız alt kümede (K1, K5).", None),
    ("Blok düzeni", "Önerilen: her gün bütün koşulların birer tekrarı + 1 sahte sentez, gün içinde rastgele sırayla.",
     None),
    (None, None, None),
    ("Örnek (gerçek veri değil)", "Yalnız biçimi göstermek için; Sentez kaydı'nda L01 satırının nasıl doldurulacağı:",
     "bolum"),
]
ornek = [("Gün / Tarih / Uygulayıcı", "1 / 2026-12-10 / (ad soyad)"),
         ("Keratin partisi / serbest amin", "KP-01 / 0,245 mmol/g"),
         ("Keratin kütlesi / Tampon hacmi / Tampon M", "2,503 g / 50,0 mL / 0,25 M → gerçek keratin %5,01"),
         ("Eklenen MAA toplamı", "1,10 mL → gerçek MAA 0,439 mL/g"),
         ("Başlangıç pH / Sıcaklık / Karıştırma / Işık", "9,01 / 50,2 °C / 600 rpm / E"),
         ("İlk porsiyon / Durdurma saati", "10:15 / 14:15 → tepkime süresi 4,00 sa"),
         ("P1: ekleme sonrası / ayar sonrası pH", "8,62 / 9,21 (P2…P6 aynı biçimde)"),
         ("Son pH / Durdurma pH", "8,95 / 7,40"),
         ("Diyaliz", "12-14 kDa; 2026-12-10 → 2026-12-18 (8 gün)"),
         ("TNBS test derişimi / sinyaller", "0,20 mg/mL / 0,412 – 0,405 – 0,418"),
         ("Aynı günün sahte sentezi (S1)", "0,20 mg/mL / 1,452 – 1,448 – 1,460"),
         ("Hesaplanan TNBS derecesi", "%71,7 (teknik SD 0,4) → H-1 GEÇTİ")]
no = 1
for a, b, tur in satirlar:
    if a is not None:
        ca = wr.cell(row=no, column=1, value=a)
        ca.font = F(kalin=tur in ("bolum", "baslik1"), boyut=14 if tur == "baslik1" else 10)
        ca.alignment = Alignment(vertical="top", wrap_text=True)
        if tur == "bolum":
            ca.fill = BOLUM_ZEMIN
            wr.cell(row=no, column=2).fill = BOLUM_ZEMIN
        if tur == "soluk":
            ca.font = F(GRI)
            wr.merge_cells(start_row=no, start_column=1, end_row=no, end_column=2)
            wr.row_dimensions[no].height = 42
        if tur == "ornek_giris":
            ca.fill = SARI
        if tur == "ornek_dolu":
            ca.fill = SARI
            ca.font = F(MAVI)
        if tur == "ornek_sabit":
            ca.font = F(MAVI)
        if tur == "ornek_bag":
            ca.font = F(YESIL)
    if b is not None:
        cb = wr.cell(row=no, column=2, value=b)
        cb.font = F(kalin=tur == "bolum")
        cb.alignment = Alignment(vertical="top", wrap_text=True)
        if len(b) > 95:
            wr.row_dimensions[no].height = 27
    no += 1
for a, b in ornek:
    wr.cell(row=no, column=1, value=a).font = F(GRI)
    wr.cell(row=no, column=1).alignment = Alignment(wrap_text=True, vertical="top")
    wr.cell(row=no, column=2, value=b).font = F(GRI, egik=True)
    no += 1
no += 1
wr.cell(row=no, column=1, value="Kriter eşikleri").font = F(kalin=True)
wr.cell(row=no, column=1).fill = BOLUM_ZEMIN
wr.cell(row=no, column=2).fill = BOLUM_ZEMIN
no += 1
for kod, metin in [("H-1 (zorunlu)", "Metakrilasyon derecesi ≥ %55, her parti (TNBS)"),
                   ("H-2 (zorunlu)", "Basma modülü ≥ 15 kPa, Q1 testinde"),
                   ("H-3", "Şişme %300-600, Q1"),
                   ("H-4", "7. günde kalan kütle ≥ %50, Q1 (ekip kararı)"),
                   ("H-5", "Hücre canlılığı ≥ %70, kontrole göre")]:
    wr.cell(row=no, column=1, value=kod).font = F()
    wr.cell(row=no, column=2, value=metin).font = F()
    no += 1

wb.active = 0
CIKTI.parent.mkdir(parents=True, exist_ok=True)
wb.save(CIKTI)
print("yazıldı:", CIKTI, "| sentez satırı:", len(SATIRLAR), "| Q satırı:", len(QSATIR),
      "| Sentez kaydı sütunu:", len(S_SUT), "| Hidrojel sütunu:", len(Q_SUT))
