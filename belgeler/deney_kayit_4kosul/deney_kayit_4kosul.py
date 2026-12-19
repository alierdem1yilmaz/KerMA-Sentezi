"""KerMA 4 koşullu deney kaydı (tek sentezli plan, Aralık 2026) → kendi_veri/KerMA_4kosul_kayit.xlsx

Koşul 1, 2, 4, 5 (MAA 0,44 / 0,49 / 0,59 / 0,66 mL/g keratin), her biri bir kez, aynı keratin partisiyle.
Laboratuvarda sentez sırasında ve sonrasında doldurulur. Önceki KerMA_deney_kayit.xlsx'ten (5 koşul × 3 tekrar)
daha sade: sayfalar deney sırasını izler, sarı hücreler doldurulur, gri hücreler kendiliğinden hesaplanır.

Çalıştırma (openpyxl kurulu bir Python ile):
    python belgeler/deney_kayit_4kosul/deney_kayit_4kosul.py
Doğrulama ('formulas' paketiyle):
    python belgeler/deney_kayit_4kosul/dogrula.py kendi_veri/KerMA_4kosul_kayit.xlsx
"""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.formatting.rule import CellIsRule
from openpyxl.workbook.properties import CalcProperties
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

PROJE = Path(__file__).resolve().parents[2]
CIKTI = PROJE / "kendi_veri" / "KerMA_4kosul_kayit.xlsx"

# ── Görünüm ──────────────────────────────────────────────────────────────────
SARI = PatternFill("solid", fgColor="FFF59D")      # siz doldurun
GRI = PatternFill("solid", fgColor="F2F2F2")       # otomatik
BASLIK = PatternFill("solid", fgColor="E7E6E6")
BOLUM = PatternFill("solid", fgColor="D9E1F2")
YESIL = PatternFill("solid", fgColor="C6EFCE")
KIRMIZI = PatternFill("solid", fgColor="FFC7CE")
INCE = Side(style="thin", color="BFBFBF")
KALIN = Side(style="medium", color="808080")
KENAR = Border(left=INCE, right=INCE, top=INCE, bottom=INCE)
MAVI, ORNEK_RENK = "0000FF", "808080"
TARIH, SAAT = "dd.mm.yyyy", "hh:mm"


def yazi(kalin=False, egik=False, renk="000000", boyut=10):
    return Font(name="Arial", size=boyut, bold=kalin, italic=egik, color=renk)


def h(ws, ref, deger, tur="etiket", bicim=None, yorum=None):
    """tur: giris (sarı), formul (gri), sabit (mavi yazı), ornek (gri italik), kosul (kalın, çerçeveli),
    baslik (tablo başlığı), etiket (düz yazı)."""
    c = ws[ref]
    c.value = deger
    c.font = {"sabit": yazi(renk=MAVI), "ornek": yazi(egik=True, renk=ORNEK_RENK),
              "baslik": yazi(kalin=True), "kosul": yazi(kalin=True)}.get(tur, yazi())
    if tur == "giris":
        c.fill = SARI
    elif tur == "formul":
        c.fill = GRI
    elif tur == "baslik":
        c.fill = BASLIK
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
    if tur != "etiket":
        c.border = KENAR
    if tur in ("giris", "formul", "sabit", "ornek") and c.alignment.horizontal is None:
        c.alignment = Alignment(horizontal="center", vertical="center")
    if bicim:
        c.number_format = bicim
    if yorum:
        c.comment = Comment(yorum, "KerMA projesi", width=320, height=120)
    return c


def baslik_satiri(ws, satir, basliklar, yukseklik=48):
    for j, b in enumerate(basliklar, 1):
        h(ws, f"{get_column_letter(j)}{satir}", b, "baslik")
    ws.row_dimensions[satir].height = yukseklik


def bolum(ws, ref, metin, genislik):
    c = h(ws, ref, metin, "etiket")
    c.font = yazi(kalin=True)
    r = ws[ref].row
    for j in range(1, genislik + 1):
        ws.cell(row=r, column=j).fill = BOLUM


def genislikler(ws, liste):
    for j, w in enumerate(liste, 1):
        ws.column_dimensions[get_column_letter(j)].width = w


def renklendir(ws, aralik, yesil=("geçti",), kirmizi=("kaldı",)):
    for d in yesil:
        ws.conditional_formatting.add(aralik, CellIsRule(operator="equal", formula=[f'"{d}"'], fill=YESIL))
    for d in kirmizi:
        ws.conditional_formatting.add(aralik, CellIsRule(operator="equal", formula=[f'"{d}"'], fill=KIRMIZI))


def yatay_sayfa(ws):
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


# ── Plan (Sonuçlar.pdf Tablo 1-2; belgeler/tasarim_4kosul) ────────────────────
# (ad, MAA mL/g, model tahmini %, model SD puan, P(derece ≥ 55))
KOSULLAR = [("Koşul 1", 0.44, 71.5, 10.0, 0.951),
            ("Koşul 2", 0.49, 72.9, 10.5, 0.955),
            ("Koşul 4", 0.59, 75.3, 11.7, 0.958),
            ("Koşul 5", 0.66, 76.4, 12.3, 0.958)]
KONTROL = "Kontrol (MAA'sız)"

REC0 = 13   # 1-Reçete tablosunun ilk koşul satırı (Koşul 1); kontrol REC0 + 4

S0, S1, S2, S3, S4, S5, S6 = ("Nasıl kullanılır", "1-Reçete", "2-Sentez", "3-Saflaştırma", "4-Ölçümler",
                              "5-Hidrojel", "6-Özet")


def r(sayfa, hucre):
    return f"'{sayfa}'!{hucre}"


wb = Workbook()

# ═════════════════════════════════════════════════════════════════════════════
# 0. Nasıl kullanılır + kriterler
# ═════════════════════════════════════════════════════════════════════════════
ws = wb.active
ws.title = S0
genislikler(ws, [16, 34, 11, 11, 9, 34])
h(ws, "A1", "KerMA – 4 koşullu deney kaydı").font = yazi(kalin=True, boyut=14)
h(ws, "A2", "Koşul 1, 2, 4 ve 5 (MAA 0,44 / 0,49 / 0,59 / 0,66 mL/g keratin). Her koşul bir kez sentezlenir; "
            "bütün sentezlerde aynı keratin partisi kullanılır.")
h(ws, "A3", "Plan: Sonuçlar.pdf (Tablo 1). Dört koşulun seçimi: belgeler/tasarim_4kosul/.")
h(ws, "A5", "Renkler").font = yazi(kalin=True)
h(ws, "A6", None, "giris")
h(ws, "B6", "Sarı hücre: siz doldurun (gerçek tartım, hacim, saat, ölçüm).")
h(ws, "A7", None, "formul")
h(ws, "B7", "Gri hücre: kendiliğinden hesaplanır, değiştirmeyin.")
h(ws, "A8", 0.44, "sabit", "0.00")
h(ws, "B8", "Mavi yazı: plandaki sabit değer (Sonuçlar.pdf).")
h(ws, "A9", "ÖRNEK", "ornek")
h(ws, "B9", "Gri italik ÖRNEK satırı: nasıl doldurulacağını gösterir, hiçbir hesaba girmez.")
h(ws, "A10", "geçti", "formul").fill = YESIL
h(ws, "B10", "Yeşil / kırmızı: kriteri geçti / kaldı (kendiliğinden).")

h(ws, "A12", "Sayfalar (deney sırasıyla)").font = yazi(kalin=True)
sayfalar = [(S1, "Sentezden önce: tartılacak keratin, tampon hacmi, porsiyon başına MAA, modelin beklediği derece."),
            (S2, "Sentez günü: başlangıç bilgileri; her porsiyonda saat, MAA, NaOH ve pH; durdurma saati."),
            (S3, "Diyaliz ve liyofilizasyon tarihleri, elde edilen kuru KerMA."),
            (S4, "Metakrilasyon derecesi (NMR), FTIR ve DSC notları; model tahminiyle karşılaştırma."),
            (S5, "Hidrojel testleri: basma modülü, şişme, 7. gün kalan kütle, hücre canlılığı (Q1 ve Q2)."),
            (S6, "Kendiliğinden dolar: her koşulun bütün sonuçları ve kriterleri tek tabloda.")]
for i, (ad, ne) in enumerate(sayfalar):
    h(ws, f"A{13 + i}", ad, "kosul")
    h(ws, f"B{13 + i}", ne)

h(ws, "A20", "Kurallar").font = yazi(kalin=True)
kurallar = ["• Planlananı değil, gerçekte tarttığınızı ve eklediğinizi yazın.",
            "• Ölçülmeyen değeri boş bırakın; tahmin ya da 0 yazmayın.",
            "• Başarısız ya da yarım kalan denemeyi silmeyin; ne olduğunu 'Not' sütununa yazın.",
            "• Ondalık için virgül kullanın (9,25). Saat 10:30, tarih 21.12.2026 biçiminde yazılır.",
            "• Dolu dosyayı Claude'a gönderin; sonuçlar modele buradan aktarılır."]
for i, k in enumerate(kurallar):
    h(ws, f"A{21 + i}", k)

h(ws, "A27", "Kriterler (otomatik kontroller bu değerleri kullanır)").font = yazi(kalin=True)
baslik_satiri(ws, 28, ["Kod", "Kriter", "Alt sınır", "Üst sınır", "Birim", "Nerede kontrol edilir"], 30)
kriterler = [("H-1", "Metakrilasyon derecesi", 55, None, "%", f"{S4} (her sentez)"),
             ("H-2", "Basma modülü", 15, None, "kPa", f"{S5}, Q1"),
             ("H-3", "Şişme", 300, 600, "%", f"{S5}, Q1"),
             ("H-4", "7. gün kalan kütle", 50, None, "%", f"{S5}, Q1"),
             ("H-5", "Hücre canlılığı", 70, None, "%", f"{S5}, Q1"),
             ("pH", "Porsiyon sonrası pH", 9.0, 9.5, "", S2),
             ("Diyaliz", "Diyaliz süresi", 7, None, "gün", S3)]
for i, (kod, ad, alt, ust, birim, yer) in enumerate(kriterler):
    s = 29 + i
    h(ws, f"A{s}", kod, "kosul")
    h(ws, f"B{s}", ad, "kosul").font = yazi()
    h(ws, f"C{s}", alt, "sabit", "0.0" if kod == "pH" else "0")
    h(ws, f"D{s}", ust, "sabit", "0.0" if kod == "pH" else "0")
    h(ws, f"E{s}", birim, "kosul").font = yazi()
    h(ws, f"F{s}", yer, "kosul").font = yazi()
h(ws, "A36", "Kaynak: proje kriterleri H-1…H-5 (H-4 eşiği ekip kararı, 4 Aralık 2026); H-2…H-5 Q1 testinde "
             "değerlendirilir (ekip kararı, 3 Aralık 2026). pH aralığı ve diyaliz: Sonuçlar.pdf Tablo 1.")
ws["A36"].font = yazi(egik=True, renk=ORNEK_RENK)
KR = {"H1": r(S0, "$C$29"), "H2": r(S0, "$C$30"), "H3a": r(S0, "$C$31"), "H3b": r(S0, "$D$31"),
      "H4": r(S0, "$C$32"), "H5": r(S0, "$C$33"), "pHa": r(S0, "$C$34"), "pHb": r(S0, "$D$34"),
      "diy": r(S0, "$C$35")}

# ═════════════════════════════════════════════════════════════════════════════
# 1. Reçete
# ═════════════════════════════════════════════════════════════════════════════
ws = wb.create_sheet(S1)
genislikler(ws, [26, 12, 11, 11, 11, 12, 10, 12, 10, 12, 12, 11])
h(ws, "A1", "1. Reçete: sentezden önce").font = yazi(kalin=True, boyut=12)
h(ws, "A2", "Koşul başına keratini değiştirirseniz bütün hacimler yeniden hesaplanır. "
            "Tampon hacmi %5 (a/h) keratine göre hesaplanır.")
h(ws, "A4", "Koşul başına keratin (g)")
h(ws, "B4", 0.75, "giris", "0.000", "Ekip kararı (19 Aralık 2026): her koşulda 0,75 g keratin.")
h(ws, "A5", "Keratin derişimi (% a/h)")
h(ws, "B5", 5, "sabit", "0.0", "Sonuçlar.pdf Tablo 1: %5 (a/h). 0,75 g keratin için 15 mL tampon; "
                                "12,5 mL'de derişim %6 olur.")
h(ws, "A6", "Porsiyon sayısı")
h(ws, "B6", 6, "sabit", "0", "Sonuçlar.pdf Tablo 1: MAA 6 eşit porsiyonda, 30 dk arayla eklenir.")
h(ws, "A7", "MAA (mmol / mL)")
h(ws, "B7", 6.714, "sabit", "0.000", "Metakrilik anhidrit: 1,035 g/mL ÷ 154,16 g/mol = 6,714 mmol/mL "
                                    "(kerma_model.py, MAA_MMOL_ML).")
h(ws, "A8", "Elimizdeki keratin (g)")
h(ws, "B8", 3.5, "giris", "0.000", "Laboratuvar (19 Aralık 2026): Akdağ yöntemiyle elde edilen 3,5 g keratin. Tartıp güncelleyin.")
h(ws, "A9", "Bu sentezler için gereken (g)")
h(ws, "B9", f"=SUM(C{REC0}:C{REC0 + 4})", "formul", "0.000")
h(ws, "A10", "Kalan keratin (g)")
h(ws, "B10", "=B8-B9", "formul", "0.000", "Kalanı, modelin önereceği 5. koşul için saklayın (aynı parti).")
baslik_satiri(ws, REC0 - 1, ["Koşul", "MAA (mL / g keratin)", "Keratin (g)", "Tampon hacmi (mL)", "Toplam MAA (mL)",
                      "Porsiyon başına MAA (µL)", "MAA (mmol)", "Model tahmini: derece (%)", "Model SD (puan)",
                      "Tek sentez %95 aralığı: alt (%)", "Tek sentez %95 aralığı: üst (%)", "P(derece ≥ %55)"])
ws[f"H{REC0 - 1}"].comment = Comment("Sonuçlar.pdf Tablo 2: porsiyonlu pH ayarı, 4 sa, 50 °C, pH 9,0, %5 keratin. Model "
                           "yalnız literatür verisiyle kurulmuştu; sizin sonuçlarınızla güncellenecek.",
                           "KerMA projesi", width=320, height=100)
for i, (ad, mlg, mu, sd, p) in enumerate(KOSULLAR):
    s = REC0 + i
    h(ws, f"A{s}", ad, "kosul")
    h(ws, f"B{s}", mlg, "sabit", "0.00")
    h(ws, f"C{s}", "=$B$4", "formul", "0.000")
    h(ws, f"D{s}", f'=IF(ISNUMBER(C{s}),C{s}/($B$5/100),"")', "formul", "0.0")
    h(ws, f"E{s}", f"=B{s}*C{s}", "formul", "0.000")
    h(ws, f"F{s}", f"=E{s}*1000/$B$6", "formul", "0")
    h(ws, f"G{s}", f"=E{s}*$B$7", "formul", "0.00")
    h(ws, f"H{s}", mu, "sabit", "0.0")
    h(ws, f"I{s}", sd, "sabit", "0.0")
    h(ws, f"J{s}", f"=H{s}-1.96*I{s}", "formul", "0.0")
    h(ws, f"K{s}", f"=MIN(100,H{s}+1.96*I{s})", "formul", "0.0")
    h(ws, f"L{s}", p, "sabit", "0.0%")
s = REC0 + 4
h(ws, f"A{s}", KONTROL, "kosul")
h(ws, f"B{s}", 0, "sabit", "0.00")
h(ws, f"C{s}", 0.1, "giris", "0.000", "MAA eklenmeden aynı işlemlerden geçirilen keratin. Yapmazsanız boş bırakın.")
h(ws, f"D{s}", f'=IF(ISNUMBER(C{s}),C{s}/($B$5/100),"")', "formul", "0.0")
for k in "EFGHIJKL":
    h(ws, f"{k}{s}", "—", "formul")

bolum(ws, f"A{REC0 + 6}", "Bütün koşullarda ortak (Sonuçlar.pdf Tablo 1)", 12)
ortak = [("Keratin", "Koyun yünü keratini; bütün sentezlerde tek ekstraksiyon partisi; %5 (a/h)"),
         ("Tampon", "0,25 M NaHCO₃ (karbonat-bikarbonat)"),
         ("Başlangıç pH", "9,0; 50 °C'de ayarlanır"),
         ("MAA ekleme", "6 eşit porsiyon, 30 dk arayla"),
         ("pH kontrolü", "Her porsiyondan sonra pH 9,0-9,5'e yeniden ayarlanır (NaOH); her ölçüm kaydedilir"),
         ("Sıcaklık", "50 °C"),
         ("Süre", "4 saat (ilk porsiyondan itibaren)"),
         ("Karıştırma", "≥ 500 rpm, ışıktan korunarak"),
         ("Durdurma", "pH 7,4'e ayarlama ve seyreltme"),
         ("Diyaliz", "12-14 kDa membran, suya karşı en az 7 gün"),
         ("Kurutma ve saklama", "Liyofilizasyon; ışıktan korunarak saklama")]
for i, (ad, ne) in enumerate(ortak):
    h(ws, f"A{REC0 + 7 + i}", ad, "kosul")
    h(ws, f"B{REC0 + 7 + i}", ne)
yatay_sayfa(ws)

# ═════════════════════════════════════════════════════════════════════════════
# 2. Sentez günü: A) başlangıç ve bitiş, B) porsiyonlar
# ═════════════════════════════════════════════════════════════════════════════
ws = wb.create_sheet(S2)
genislikler(ws, [17, 10, 12, 13, 11, 11, 11, 11, 10, 18, 10, 10, 10, 9, 10, 11, 11, 11, 13, 30])
h(ws, "A1", "2. Sentez günü").font = yazi(kalin=True, boyut=12)
h(ws, "A2", "Önce A tablosuna başlangıç bilgilerini yazın; her porsiyonda B tablosunu doldurun; sonda durdurma "
            "saatini ve pH'ını A'ya ekleyin. Planlananı değil, gerçekte eklediğinizi yazın.")
bolum(ws, "A4", "A. Başlangıç ve bitiş", 20)
A_BAS = ["Koşul", "Başlatma sırası", "Tarih", "Uygulayıcı", "Keratin tartımı (g)", "Tampon hacmi (mL)",
         "Keratin derişimi (% a/h)", "Başlangıç pH (50 °C'de)", "Sıcaklık (°C)", "Karıştırma (rpm)",
         "NaOH derişimi (M)", "1. porsiyon saati", "Durdurma saati", "Süre (sa)", "Durdurma pH'ı",
         "Toplam MAA (µL)", "Gerçek MAA (mL / g)", "Toplam NaOH (µL)", "pH 9,0-9,5 dışında kalan porsiyon", "Not"]
baslik_satiri(ws, 5, A_BAS)
ornek_a = ["ÖRNEK", 1, "21.12.2026", "ad soyad", 0.751, 15.0, 5.0, 9.01, 50.1, 600, 5, "10:00", "14:00", 4.0,
           7.40, 331, 0.441, 900, 0, "keratin tamamen çözündü"]
for j, v in enumerate(ornek_a, 1):
    h(ws, f"{get_column_letter(j)}6", v, "ornek")
P0, P1 = 16, 39   # porsiyon tablosunun veri satırları
PA, PE, PG, PH = (f"${k}${P0}:${k}${P1}" for k in "AEGH")
for i, ad in enumerate([k[0] for k in KOSULLAR] + [KONTROL]):
    s = 7 + i
    h(ws, f"A{s}", ad, "kosul")
    for k, bicim in zip("BCDEF", ["0", TARIH, "@", "0.000", "0.0"]):
        h(ws, f"{k}{s}", None, "giris", bicim)
    h(ws, f"G{s}", f'=IF(AND(ISNUMBER(E{s}),ISNUMBER(F{s})),IF(F{s}>0,E{s}/F{s}*100,""),"")', "formul", "0.00")
    for k, bicim in zip("HIJKLM", ["0.00", "0.0", "0", "0.0", SAAT, SAAT]):
        h(ws, f"{k}{s}", None, "giris", bicim)
    h(ws, f"N{s}", f'=IF(AND(ISNUMBER(L{s}),ISNUMBER(M{s})),MOD(M{s}-L{s},1)*24,"")', "formul", "0.00")
    h(ws, f"O{s}", None, "giris", "0.00")
    if ad == KONTROL:
        for k in "PQRS":
            h(ws, f"{k}{s}", "—", "formul")
    else:
        # Sayım SUMPRODUCT + ISNUMBER ile: COUNTIFS(...,"<>") programdan programa farklı davranıyor.
        def sayisi(aralik):
            return f"SUMPRODUCT(({PA}=$A{s})*ISNUMBER({aralik}))"
        h(ws, f"P{s}", f'=IF({sayisi(PE)}=0,"",SUMIFS({PE},{PA},$A{s}))', "formul", "0")
        h(ws, f"Q{s}", f'=IF(AND(ISNUMBER(P{s}),ISNUMBER(E{s})),IF(E{s}>0,P{s}/1000/E{s},""),"")',
          "formul", "0.000")
        h(ws, f"R{s}", f'=IF({sayisi(PG)}=0,"",SUMIFS({PG},{PA},$A{s}))', "formul", "0")
        h(ws, f"S{s}", f'=IF({sayisi(PH)}=0,"",SUMPRODUCT(({PA}=$A{s})*ISNUMBER({PH})*'
                       f'(({PH}<{KR["pHa"]})+({PH}>{KR["pHb"]}))))', "formul", "0")
    h(ws, f"T{s}", None, "giris", "@").alignment = Alignment(wrap_text=True, vertical="center")
ws["B5"].comment = Comment("Tepkimeleri 5-7 dk arayla başlatın; hangisinin kaçıncı başladığını yazın.",
                           "KerMA projesi", width=260, height=70)
ws["Q5"].comment = Comment("Eklenen toplam MAA ÷ tartılan keratin. Modele bu değer girer.", "KerMA projesi",
                           width=260, height=60)

bolum(ws, "A13", "B. Porsiyonlar (her koşul için 6 satır)", 20)
baslik_satiri(ws, 14, ["Koşul", "Porsiyon", "Planlanan MAA (µL)", "Saat", "Eklenen MAA (µL)",
                       "pH (eklemeden önce)", "Eklenen NaOH (µL)", "pH (ayardan sonra)", "pH kontrolü", "Not"])
ws["C14"].comment = Comment("1-Reçete'den; A tablosuna gerçek keratin tartımını yazınca ona göre yeniden "
                            "hesaplanır.", "KerMA projesi", width=260, height=70)
for j, v in enumerate(["ÖRNEK", 1, 55, "10:00", 55, 9.02, 150, 9.28, "uygun", "—"], 1):
    h(ws, f"{get_column_letter(j)}15", v, "ornek")
for i, (ad, *_) in enumerate(KOSULLAR):
    a_satir, rec_satir = 7 + i, REC0 + i
    for p in range(1, 7):
        s = P0 + 6 * i + p - 1
        h(ws, f"A{s}", ad, "kosul")
        h(ws, f"B{s}", p, "kosul").alignment = Alignment(horizontal="center")
        h(ws, f"C{s}", f"=IF(ISNUMBER($E${a_satir}),{r(S1, f'$B${rec_satir}')}*$E${a_satir}*1000/"
                       f"{r(S1, '$B$6')},{r(S1, f'$F${rec_satir}')})", "formul", "0")
        for k, bicim in zip("DEFGH", [SAAT, "0", "0.00", "0", "0.00"]):
            h(ws, f"{k}{s}", None, "giris", bicim)
        h(ws, f"I{s}", f'=IF(ISNUMBER(H{s}),IF(AND(H{s}>={KR["pHa"]},H{s}<={KR["pHb"]}),"uygun",'
                       f'"9,0-9,5 dışında"),"")', "formul")
        h(ws, f"J{s}", None, "giris", "@")
        if p == 1:
            for j in range(1, 11):
                c = ws.cell(row=s, column=j)
                c.border = Border(left=INCE, right=INCE, top=KALIN, bottom=INCE)
renklendir(ws, f"I{P0}:I{P1}", yesil=("uygun",), kirmizi=("9,0-9,5 dışında",))
ws.freeze_panes = "B1"
yatay_sayfa(ws)

# ═════════════════════════════════════════════════════════════════════════════
# 3. Saflaştırma
# ═════════════════════════════════════════════════════════════════════════════
ws = wb.create_sheet(S3)
genislikler(ws, [17, 12, 12, 10, 13, 11, 11, 13, 13, 11, 11, 32])
h(ws, "A1", "3. Saflaştırma: diyaliz ve liyofilizasyon").font = yazi(kalin=True, boyut=12)
h(ws, "A2", "Diyaliz en az 7 gün (12-14 kDa, suya karşı). Kuru KerMA'yı tartıp yazın.")
baslik_satiri(ws, 4, ["Koşul", "Diyaliz başlangıç (tarih)", "Diyaliz bitiş (tarih)", "Diyaliz (gün)",
                      "En az 7 gün mü?", "Membran (kDa)", "Su değişimi (kez / gün)", "Liyofilizasyon başlangıç",
                      "Liyofilizasyon bitiş", "Kuru KerMA (g)", "Kütle verimi (%)", "Görünüm / not"])
ws["K4"].comment = Comment("Kuru KerMA ÷ sentezde kullanılan keratin (2-Sentez) × 100.", "KerMA projesi",
                           width=260, height=60)
for j, v in enumerate(["ÖRNEK", "22.12.2026", "29.12.2026", 7, "evet", "12-14", 3, "29.12.2026", "31.12.2026",
                       0.62, 82.6, "beyaz, süngerimsi"], 1):
    h(ws, f"{get_column_letter(j)}5", v, "ornek")
for i, ad in enumerate([k[0] for k in KOSULLAR] + [KONTROL]):
    s, a_satir = 6 + i, 7 + i
    h(ws, f"A{s}", ad, "kosul")
    h(ws, f"B{s}", None, "giris", TARIH)
    h(ws, f"C{s}", None, "giris", TARIH)
    h(ws, f"D{s}", f'=IF(AND(ISNUMBER(B{s}),ISNUMBER(C{s})),C{s}-B{s},"")', "formul", "0")
    h(ws, f"E{s}", f'=IF(ISNUMBER(D{s}),IF(D{s}>={KR["diy"]},"evet","hayır: kısa"),"")', "formul")
    for k, bicim in zip("FGHIJ", ["@", "0", TARIH, TARIH, "0.000"]):
        h(ws, f"{k}{s}", None, "giris", bicim)
    sk = r(S2, f"E{a_satir}")
    h(ws, f"K{s}", f'=IF(AND(ISNUMBER(J{s}),ISNUMBER({sk})),IF({sk}>0,J{s}/{sk}*100,""),"")', "formul", "0.0")
    h(ws, f"L{s}", None, "giris", "@").alignment = Alignment(wrap_text=True, vertical="center")
renklendir(ws, "E6:E10", yesil=("evet",), kirmizi=("hayır: kısa",))
ws.freeze_panes = "B5"
yatay_sayfa(ws)

# ═════════════════════════════════════════════════════════════════════════════
# 4. Ölçümler: metakrilasyon derecesi (NMR), FTIR, DSC
# ═════════════════════════════════════════════════════════════════════════════
ws = wb.create_sheet(S4)
genislikler(ws, [17, 13, 12, 26, 11, 11, 12, 11, 13, 24, 24, 26])
h(ws, "A1", "4. Ölçümler: metakrilasyon derecesi ve analizler").font = yazi(kalin=True, boyut=12)
h(ws, "A2", "Ölçülmeyen değeri boş bırakın. Model tahmini ve aralığı 1-Reçete sayfasından gelir.")
baslik_satiri(ws, 4, ["Koşul", "Metakrilasyon derecesi, NMR (%)", "NMR ölçüm tarihi", "NMR notu",
                      "H-1: derece ≥ %55", "Model tahmini (%)", "Fark: ölçülen − tahmin (puan)",
                      "Modelin %95 aralığında mı?", "FTIR: metakrilat grubu görüldü mü?", "FTIR notu",
                      "DSC notu", "Not"])
ws["H4"].comment = Comment("Ölçülen derece, tek bir sentez için modelin %95 aralığında mı (1-Reçete, J-K)? "
                           "'hayır' bir hata değildir; modelin en çok bu sonuçlardan öğreneceğini gösterir.",
                           "KerMA projesi", width=300, height=90)
for j, v in enumerate(["ÖRNEK", 70.8, "30.12.2026", "cihaz, çözücü", "geçti", 71.5, -0.7, "evet", "evet",
                       "", "", ""], 1):
    h(ws, f"{get_column_letter(j)}5", v, "ornek")
for i, (ad, *_) in enumerate(KOSULLAR):
    s, rec = 6 + i, REC0 + i
    h(ws, f"A{s}", ad, "kosul")
    h(ws, f"B{s}", None, "giris", "0.0")
    h(ws, f"C{s}", None, "giris", TARIH)
    h(ws, f"D{s}", None, "giris", "@")
    h(ws, f"E{s}", f'=IF(ISNUMBER(B{s}),IF(B{s}>={KR["H1"]},"geçti","kaldı"),"")', "formul")
    h(ws, f"F{s}", f"={r(S1, f'H{rec}')}", "formul", "0.0")
    h(ws, f"G{s}", f'=IF(ISNUMBER(B{s}),B{s}-F{s},"")', "formul", "0.0")
    h(ws, f"H{s}", f'=IF(ISNUMBER(B{s}),IF(AND(B{s}>={r(S1, f"J{rec}")},B{s}<={r(S1, f"K{rec}")}),'
                   f'"evet","hayır"),"")', "formul")
    for k in "IJKL":
        h(ws, f"{k}{s}", None, "giris", "@")
s = 10
h(ws, f"A{s}", KONTROL, "kosul")
h(ws, f"B{s}", "— (MAA'sız)", "formul")
h(ws, f"C{s}", None, "giris", TARIH)
h(ws, f"D{s}", None, "giris", "@")
for k in "EFGH":
    h(ws, f"{k}{s}", "—", "formul")
for k in "IJKL":
    h(ws, f"{k}{s}", None, "giris", "@")
dv = DataValidation(type="list", formula1='"evet,hayır,belirsiz"', allow_blank=True)
ws.add_data_validation(dv)
dv.add("I6:I10")
for k in "DJKL":
    for s in range(6, 11):
        ws[f"{k}{s}"].alignment = Alignment(wrap_text=True, vertical="center")
renklendir(ws, "E6:E9")
ws.freeze_panes = "B5"
yatay_sayfa(ws)

# ═════════════════════════════════════════════════════════════════════════════
# 5. Hidrojel testleri (Q1: kriter testi, Q2: öğrenme testi)
# ═════════════════════════════════════════════════════════════════════════════
ws = wb.create_sheet(S5)
genislikler(ws, [17, 7, 26, 20, 10, 11, 8, 6, 11, 11, 8, 6, 11, 12, 11, 11, 11, 28])
h(ws, "A1", "5. Hidrojel testleri").font = yazi(kalin=True, boyut=12)
h(ws, "A2", "Q1: GelMA + KerMA karışımı; kriterler (H-2…H-5) bu testte değerlendirilir. Q2: yalnız KerMA; "
            "modelin derece → özellik ilişkisini öğrenmesi için. Kullandığınız formülasyonu ve ışık koşulunu "
            "yazın. 7. gün ve hücre testi bitmediyse boş bırakın.")
baslik_satiri(ws, 4, ["Koşul", "Test", "Formülasyon", "Işık (nm, mW/cm², s)", "Jel oluştu mu?",
                      "Basma modülü ort. (kPa)", "SD", "n", "H-2: ≥ 15 kPa", "Şişme ort. (%)", "SD", "n",
                      "H-3: %300-600", "7. gün kalan kütle (%)", "H-4: ≥ %50", "Hücre canlılığı (%)",
                      "H-5: ≥ %70", "Not (numune boyutu, ölçüm koşulu)"])
for j, v in enumerate(["ÖRNEK", "Q1", "GelMA %32 + KerMA %8, LAP %0,25", "405 nm, 12 mW/cm², 90 s", "evet",
                       85, 9, 3, "geçti", 540, 40, 3, "geçti", 62, "geçti", 88, "geçti", "8 × 6 mm silindir"], 1):
    h(ws, f"{get_column_letter(j)}5", v, "ornek")
for i, (ad, *_) in enumerate(KOSULLAR):
    for t, test in enumerate(("Q1", "Q2")):
        s = 6 + 2 * i + t
        h(ws, f"A{s}", ad, "kosul")
        h(ws, f"B{s}", test, "kosul").alignment = Alignment(horizontal="center")
        for k, bicim in zip("CDEFGHJKLNP", ["@", "@", "@", "0.0", "0.0", "0", "0", "0", "0", "0.0", "0.0"]):
            h(ws, f"{k}{s}", None, "giris", bicim)
        if test == "Q1":
            h(ws, f"I{s}", f'=IF(ISNUMBER(F{s}),IF(F{s}>={KR["H2"]},"geçti","kaldı"),"")', "formul")
            h(ws, f"M{s}", f'=IF(ISNUMBER(J{s}),IF(AND(J{s}>={KR["H3a"]},J{s}<={KR["H3b"]}),"geçti","kaldı"),"")',
              "formul")
            h(ws, f"O{s}", f'=IF(ISNUMBER(N{s}),IF(N{s}>={KR["H4"]},"geçti","kaldı"),"")', "formul")
            h(ws, f"Q{s}", f'=IF(ISNUMBER(P{s}),IF(P{s}>={KR["H5"]},"geçti","kaldı"),"")', "formul")
        else:
            for k in "IMOQ":
                h(ws, f"{k}{s}", "—", "formul")
        h(ws, f"R{s}", None, "giris", "@").alignment = Alignment(wrap_text=True, vertical="center")
        if t == 0:
            for j in range(1, 19):
                c = ws.cell(row=s, column=j)
                c.border = Border(left=INCE, right=INCE, top=KALIN, bottom=INCE)
ws["I4"].comment = Comment("Kriterler yalnız Q1'de değerlendirilir (ekip kararı, 3 Aralık 2026); Q2 satırında '—'.",
                           "KerMA projesi", width=260, height=60)
dv = DataValidation(type="list", formula1='"evet,hayır"', allow_blank=True)
ws.add_data_validation(dv)
dv.add("E6:E13")
renklendir(ws, "I6:Q13")
ws.freeze_panes = "C5"
yatay_sayfa(ws)

# ═════════════════════════════════════════════════════════════════════════════
# 6. Özet (kendiliğinden)
# ═════════════════════════════════════════════════════════════════════════════
ws = wb.create_sheet(S6)
genislikler(ws, [17, 11, 11, 9, 11, 9, 11, 11, 11, 9, 11, 9, 10, 9, 11, 9, 11, 9, 13])
h(ws, "A1", "6. Özet (kendiliğinden dolar; bu sayfaya yazmayın)").font = yazi(kalin=True, boyut=12)
h(ws, "A2", "Her koşul bir kez sentezlendi. 'geçti', ölçülen tek değere göredir; %95 güvenle geçme kararını "
            "sonuçlar modele girdikten sonra model verir.")
baslik_satiri(ws, 4, ["Koşul", "Planlanan MAA (mL/g)", "Gerçek MAA (mL/g)", "Süre (sa)",
                      "pH 9,0-9,5 dışı porsiyon", "Diyaliz (gün)", "KerMA kütle verimi (%)",
                      "Derece, NMR (%)", "Model tahmini (%)", "H-1", "Basma, Q1 (kPa)", "H-2", "Şişme, Q1 (%)",
                      "H-3", "7. gün kalan kütle, Q1 (%)", "H-4", "Canlılık, Q1 (%)", "H-5",
                      "Zorunlu iki kriter (H-1 ve H-2)"], 60)


def sayi(ref):
    return f'=IF(ISNUMBER({ref}),{ref},"")'


for i, (ad, *_) in enumerate(KOSULLAR):
    s, a2, a3, a4, q1, rec = 5 + i, 7 + i, 6 + i, 6 + i, 6 + 2 * i, REC0 + i
    h(ws, f"A{s}", ad, "kosul")
    hucreler = {"B": (f"={r(S1, f'B{rec}')}", "0.00"),
                "C": (f"={r(S2, f'Q{a2}')}", "0.000"),
                "D": (f"={r(S2, f'N{a2}')}", "0.00"),
                "E": (f"={r(S2, f'S{a2}')}", "0"),
                "F": (f"={r(S3, f'D{a3}')}", "0"),
                "G": (f"={r(S3, f'K{a3}')}", "0.0"),
                "H": (sayi(r(S4, f"B{a4}")), "0.0"),
                "I": (f"={r(S4, f'F{a4}')}", "0.0"),
                "J": (f"={r(S4, f'E{a4}')}", None),
                "K": (sayi(r(S5, f"F{q1}")), "0.0"),
                "L": (f"={r(S5, f'I{q1}')}", None),
                "M": (sayi(r(S5, f"J{q1}")), "0"),
                "N": (f"={r(S5, f'M{q1}')}", None),
                "O": (sayi(r(S5, f"N{q1}")), "0.0"),
                "P": (f"={r(S5, f'O{q1}')}", None),
                "Q": (sayi(r(S5, f"P{q1}")), "0.0"),
                "R": (f"={r(S5, f'Q{q1}')}", None),
                "S": (f'=IF(OR(J{s}="",L{s}=""),"",IF(AND(J{s}="geçti",L{s}="geçti"),"geçti","kaldı"))', None)}
    for k, (f, bicim) in hucreler.items():
        h(ws, f"{k}{s}", f, "formul", bicim)
renklendir(ws, "J5:S8")
h(ws, "A10", "Zorunlu iki kriteri geçen en az MAA'lı koşul:").font = yazi(kalin=True)
h(ws, "E10", '=IFERROR(INDEX(A5:A8,MATCH("geçti",S5:S8,0)),"henüz yok")', "formul")
h(ws, "A11", "Tek sentezin sonucudur. Bu koşulun %95 güvenle geçip geçmediğini, sonuçlar modele girdikten sonra "
             "model söyler.")
ws["A11"].font = yazi(egik=True, renk=ORNEK_RENK)
ws.freeze_panes = "B5"
yatay_sayfa(ws)

for sayfa in wb.worksheets:
    sayfa.sheet_view.zoomScale = 110
wb.properties.creator = "KerMA projesi"
wb.calculation = CalcProperties(fullCalcOnLoad=True)   # açılışta bütün formüller hesaplansın
wb.save(CIKTI)
print("yazıldı:", CIKTI)
