"""'Sonuçlar-maksimum verimde keratin elde etme koyun yününden.pdf'.
Sayılar sonuclar_keratin/model_sonuclari.json'dan (keratin_model.py çıktısı) okunur.
Sıra: (1) .venv/bin/python keratin_model.py  (2) .venv/bin/python belgeler/keratin_pdf/sekiller.py
      (3) reportlab kurulu bir python ile: python belgeler/keratin_pdf/keratin_pdf.py → repo kökünde PDF
Yazı tipi: macOS Arial (Türkçe karakterler için).
"""
import json
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.fonts import addMapping
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

BURA = Path(__file__).parent
KOK = BURA.parents[1]
J = json.loads((KOK / "sonuclar_keratin" / "model_sonuclari.json").read_text())
CIKTI = Path(sys.argv[1]) if len(sys.argv) > 1 else KOK / "Sonuçlar-maksimum verimde keratin elde etme koyun yününden.pdf"

# ── Yazı tipi ve stiller (Sonuçlar.pdf ile aynı) ─────────────────────────────
F = "/System/Library/Fonts/Supplemental/"
for ad, dosya in [("Arial", "Arial.ttf"), ("Arial-Bold", "Arial Bold.ttf"), ("Arial-Italic", "Arial Italic.ttf"),
                  ("Arial-BoldItalic", "Arial Bold Italic.ttf")]:
    pdfmetrics.registerFont(TTFont(ad, F + dosya))
addMapping("Arial", 0, 0, "Arial")
addMapping("Arial", 1, 0, "Arial-Bold")
addMapping("Arial", 0, 1, "Arial-Italic")
addMapping("Arial", 1, 1, "Arial-BoldItalic")
INK1, INK2 = colors.HexColor("#191919"), colors.HexColor("#555555")
CIZGI, BASLIK_ZEMIN = colors.HexColor("#c2c2c2"), colors.HexColor("#f1f1f1")
MAVI, MAVI_ZEMIN = colors.HexColor("#257de0"), colors.HexColor("#f3f8fe")
S = {}
S["govde"] = ParagraphStyle("govde", fontName="Arial", fontSize=9.4, leading=13.2, textColor=INK1, spaceAfter=4.5)
S["baslik"] = ParagraphStyle("baslik", parent=S["govde"], fontName="Arial-Bold", fontSize=21, leading=25, spaceAfter=4)
S["altbaslik"] = ParagraphStyle("altbaslik", parent=S["govde"], fontSize=11.5, leading=15, spaceAfter=3)
S["kunye"] = ParagraphStyle("kunye", parent=S["govde"], fontSize=8, leading=11, textColor=INK2, spaceAfter=10)
S["h1"] = ParagraphStyle("h1", parent=S["govde"], fontName="Arial-Bold", fontSize=13.5, leading=17, spaceBefore=12,
                         spaceAfter=6, keepWithNext=1)
S["h2"] = ParagraphStyle("h2", parent=S["govde"], fontName="Arial-Bold", fontSize=10.5, leading=14, spaceBefore=8,
                         spaceAfter=3, keepWithNext=1)
S["madde"] = ParagraphStyle("madde", parent=S["govde"], leftIndent=12, bulletIndent=2, spaceAfter=2.5)
S["numara"] = ParagraphStyle("numara", parent=S["govde"], leftIndent=16, bulletIndent=2, spaceAfter=2.5)
S["tablo"] = ParagraphStyle("tablo", parent=S["govde"], fontSize=7.7, leading=9.8, spaceAfter=0)
S["tablo_b"] = ParagraphStyle("tablo_b", parent=S["tablo"], fontName="Arial-Bold")
S["alt_yazi"] = ParagraphStyle("alt_yazi", parent=S["govde"], fontSize=7.9, leading=10.6, textColor=INK2,
                               spaceBefore=3, spaceAfter=8)
S["kutu"] = ParagraphStyle("kutu", parent=S["govde"], fontSize=9.2, leading=12.8, leftIndent=11, bulletIndent=1,
                           spaceAfter=3)


def tr(x, d=1):
    return f"{x:.{d}f}".replace(".", ",")


def yuzde(p, d=0):
    return "%" + tr(100 * p, d)


def P(metin, stil="govde"):
    return Paragraph(metin, S[stil])


def madde(metin):
    return Paragraph(metin, S["madde"], bulletText="•")


def numara(i, metin):
    return Paragraph(metin, S["numara"], bulletText=f"{i}.")


def tablo(satirlar, genislik, ek_stil=(), baslik_satiri=True):
    veri = [[c if not isinstance(c, str) else Paragraph(c, S["tablo_b"] if (baslik_satiri and i == 0) else S["tablo"])
             for c in r] for i, r in enumerate(satirlar)]
    t = Table(veri, colWidths=genislik, repeatRows=1 if baslik_satiri else 0, hAlign="LEFT")
    st = [("GRID", (0, 0), (-1, -1), 0.4, CIZGI), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("LEFTPADDING", (0, 0), (-1, -1), 3.5), ("RIGHTPADDING", (0, 0), (-1, -1), 3.5),
          ("TOPPADDING", (0, 0), (-1, -1), 2.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    if baslik_satiri:
        st.append(("BACKGROUND", (0, 0), (-1, 0), BASLIK_ZEMIN))
    t.setStyle(TableStyle(st + list(ek_stil)))
    return t


def kutu(icerik, genislik=493):
    t = Table([[icerik]], colWidths=[genislik])
    t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.8, MAVI), ("BACKGROUND", (0, 0), (-1, -1), MAVI_ZEMIN),
                           ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                           ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return t


def sekil(dosya, genislik_pt=493):
    from reportlab.lib.utils import ImageReader
    w, h = ImageReader(str(dosya)).getSize()
    return Image(str(dosya), width=genislik_pt, height=genislik_pt * h / w)


def alt_bilgi(canvas, doc):
    canvas.saveState()
    canvas.setFont("Arial", 7.3)
    canvas.setFillColor(INK2)
    canvas.drawString(18 * mm, 10 * mm, "Koyun yününden keratin eldesi · Sonuçlar · 6 Aralık 2026 · gizli")
    canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"sayfa {doc.page}")
    canvas.restoreState()


# ── Sayılar ──────────────────────────────────────────────────────────────────
REF = {r["ad"]: r for r in J["referans"]}
ME, CY = REF["Önerilen: 2-ME"], REF["Önerilen: L-sistein"]
CY0 = REF["Önerilen: L-sistein, SDS'siz"]
AK, AK24 = REF["Akdağ 2026 tarifi (referans)"], REF["Akdağ tarifi, 24 sa"]
WG, WGS = REF["Wang 2016 / Bedir 2024 tarifi"], REF["Wang tarifi + SDS"]
TJ, ST = REF["Trojanowska 2022 sistein"], REF["2-ME, 70 °C 12 sa (süre testi)"]
PAR = J["parametreler"]
B = J["b_MAR"]
STRES = J["stres"]


def stres_P(senaryo, ad):
    return next(s["P_hedef50"] for s in STRES if s["senaryo"] == senaryo and s["ad"] == ad)


# Keratin ihtiyacı (KerMA planı: Sentez kaydı 24 sentez × 2,5 g; iki Bayesçi optimizasyon turu × 12 sentez; %10 yedek)
SENTEZ_G = 2.5
ILK_TUR = 24 * SENTEZ_G
BO_TUR = 2 * 12 * SENTEZ_G
TOPLAM = round((ILK_TUR + BO_TUR) * 1.10)
P10 = min(ME["verim_P10"], CY["verim_P10"])
YUN = TOPLAM / (P10 / 100)
YUN_YUVARLAK = 250 if YUN <= 250 else int(-(-YUN // 10) * 10)
V_L = YUN_YUVARLAK * 20 / 1000

h = []
# ── Başlık ve özet ───────────────────────────────────────────────────────────
h += [P("Sonuçlar", "baslik"),
      P("Koyun yününden en yüksek verimde keratin eldesi: önerilen ekstraksiyon koşulları, modelin dayanakları "
        "ve tek keratin partisi için laboratuvar planı", "altbaslik"),
      P("Model: keratin_model.py, Bayesçi mekanistik verim modeli (GitHub: alierdem1yilmaz/KerMA-Sentezi). Veri: "
        "keratin_veri/ekstraksiyon_literatur.csv (Akdağ 2026 ve 2016-2022 arası dört çalışma; ayrıntı Bölüm 4). "
        "Verim tanımı (ekip kararı): diyaliz ve liyofilizasyondan sonra elde edilen <b>saf kuru keratin ÷ yıkanmış "
        "kuru yün</b>. Bütün tahminler bu sürümün çıktısıdır; kendi ekstraksiyon sonuçlarınız eklendikçe değişecektir.",
        "kunye")]
ozet = [
    P("<b>Kısaca</b>"),
    Paragraph(f"Hedef olan <b>%50 verim iki yöntemle de ulaşılabilir görünüyor</b>. Model, ikisi için de ~%{ME['verim_ort']:.0f}'lik "
              f"bir tavan öngörüyor; iki yöntemin farkı (<b>{tr(abs(CY['verim_ort'] - ME['verim_ort']))} puan</b>) "
              f"belirsizliğin çok altında.", S["kutu"], bulletText="•"),
    Paragraph(f"<b>Önerilen koşul (2-ME yolu):</b> 65 °C, 24 sa, 7 M üre, 0,6 M 2-merkaptoetanol, SDS %3 (a/h), "
              f"yün:çözelti 1:20, pH 9,5-10. Beklenen verim %{ME['verim_ort']:.0f} (tek partinin %80 aralığı "
              f"%{ME['verim_P10']:.0f}-{ME['verim_P90']:.0f}); %50'yi geçme olasılığı {yuzde(ME['P_hedef50'])}, "
              f"temkinli {yuzde(ME['P_temkinli'])}.", S["kutu"], bulletText="•"),
    Paragraph(f"<b>Eşdeğer seçenek (L-sistein yolu):</b> 65 °C, 24 sa, 8 M üre, 0,165 M L-sistein, SDS %3, 1:20, "
              f"pH 10,5. Beklenen %{CY['verim_ort']:.0f}; olasılık {yuzde(CY['P_hedef50'])}, temkinli "
              f"{yuzde(CY['P_temkinli'])}.", S["kutu"], bulletText="•"),
    Paragraph(f"<b>En büyük üç kazanç:</b> (1) süre Akdağ tarifindeki 48 sa'ten 24 sa'e iniyor, verim düşmüyor; "
              f"(2) üreden gelen karbamilasyon maruziyeti (metakrilasyonun hedefi olan aminleri bloke eden yan tepkime) "
              f"Akdağ tarifinin %{100 * ME['karb_akdag_orani']:.0f}'ına iniyor; (3) L-sistein tarifine (Wang 2016 / "
              f"Bedir 2024) SDS eklemek tahmini verimi %{WG['verim_ort']:.0f}'den %{WGS['verim_ort']:.0f}'e, "
              f"süreyi 24 sa'e uzatmak %{CY['verim_ort']:.0f}'ye çıkarıyor.", S["kutu"], bulletText="•"),
    Paragraph(f"<b>İlk iş:</b> Akdağ 2026'daki %65'in nasıl hesaplandığını laboratuvara sorun. Bu değer saf kuru "
              f"keratin değil de çözünen yün yüzdesiyse, önerilen koşulların %50'yi geçme olasılığı "
              f"{yuzde(ME['P_akdag_cozunme'])}-{yuzde(CY['P_akdag_cozunme'])}'e düşer.", S["kutu"], bulletText="•"),
    Paragraph(f"<b>Tek parti için:</b> bütün KerMA planı (ilk tur + iki Bayesçi optimizasyon turu + %10 yedek) yaklaşık "
              f"<b>{TOPLAM} g keratin</b> ister. Bunun için ~{YUN_YUVARLAK} g yıkanmış kuru yün, aynı koşulla birkaç "
              f"alt partide işlenip <b>liyofilize tozlar birleştirilerek tek ana parti</b> yapılmalı (Bölüm 5).",
              S["kutu"], bulletText="•"),
]
h += [kutu(ozet), Spacer(1, 4)]

# ── 1. Neden bu çalışma ──────────────────────────────────────────────────────
h += [P("1. Amaç ve verimin tanımı", "h1"),
      P("KerMA sentez optimizasyonunda bütün deneyler <b>tek keratin partisiyle</b> yapılmalı; aksi halde model, partiler "
        "arasındaki farkı (serbest amin içeriği, zincir uzunluğu, kalıntı SDS) koşul etkisi sanır. Elinizdeki keratin bu "
        "plan için yetmediğinden, önce yünden en yüksek verimle keratin elde eden koşulu bulup tek ve büyük bir parti "
        "üretmek gerekiyor."),
      P("Verim makalelerde farklı tanımlanıyor: çözünen yün yüzdesi, liyofilize kütle ya da protein ölçümü (Bradford). "
        "Bu belgede tek tanım kullanılır: <b>verim = (liyofilize kütle × protein oranı) ÷ yıkanmış kuru yün × 100</b>. "
        "Protein oranı, tartıya giren bağlı SDS'yi ayıklamak içindir. Ölçülmezse, SDS'li ekstraksiyonlarda tartılan "
        "kütle saf keratinden biraz fazladır; model bu farkı ayrıca tahmin eder (Tablo 1'de \"tartılan kütle\").")]

# ── 2. Önerilen koşullar ─────────────────────────────────────────────────────
h += [P("2. Önerilen ekstraksiyon koşulları", "h1"),
      P("Tablo 1 iki yöntemin önerilen koşullarını ve beklenen sonuçlarını verir. İkisi de aynı sıcaklık, süre ve "
        "yün:çözelti oranını kullanır; fark indirgende ve pH'tadır. Önce iki koşulu küçük ölçekte deneyip (Bölüm 7) "
        "kazananla büyük partiyi üretmeniz önerilir.")]
r10m, r10c = ME["reaktif_10g"], CY["reaktif_10g"]
t1 = [
    ["Parametre", "2-ME yolu (önerilen)", "L-sistein yolu (eşdeğer)", "Gerekçe (ayrıntı Bölüm 3)"],
    ["Yün ön işlemi", "yıkama, etanolle yağ giderme, kurutma, ≤ 5 mm kesme", "aynı", "Mattiello 2022, Trojanowska 2022"],
    ["Yün : çözelti", "1 g : 20 mL", "1 g : 20 mL", "Wang, Trojanowska, Ramya; Akdağ 1:30"],
    ["Üre", "7 M", "8 M", "7 M, 8 M ile eşdeğer verim; üre bozunması ~%12 daha az"],
    ["İndirgen", "2-ME 0,6 M (12 mmol / g yün = 0,94 g/g)", "L-sistein 0,165 M (3,3 mmol/g = 0,40 g/g)",
     "Literatürde sınanmış dozlar; model ~2 mmol/g'da doygunluk görüyor"],
    ["SDS", "%3 a/h (0,6 g / g yün)", "%3 a/h (0,6 g / g yün)", "SDS'siz verim ~%36'ya düşüyor"],
    ["Başlangıç pH'ı", "9,5-10 (Akdağ)", "10,5, NaOH ile (Wang)", "tiyolat oluşumu; pH > 11'de zincir kopması"],
    ["Sıcaklık, süre", "65 °C, 24 sa, sürekli karıştırma, kapalı kap", "65 °C, 24 sa, sürekli karıştırma, kapalı kap",
     "eğri 24 sa'te düzleşiyor; 65 °C'de üre bozunması 70 °C'nin ~yarısı"],
    ["Ayırma ve saflaştırma", "süzme; 8000 rpm 15 dk 4 °C; 10-12 kDa diyaliz ≥ 3 gün; santrifüj; liyofilizasyon",
     "aynı (+ diyalizde çöken sistin santrifüjle ayrılır)", "Akdağ 2026; Trojanowska 2022"],
    ["Beklenen verim (saf)", f"%{ME['verim_ort']:.0f} (%80 aralık {ME['verim_P10']:.0f}-{ME['verim_P90']:.0f})",
     f"%{CY['verim_ort']:.0f} (%80 aralık {CY['verim_P10']:.0f}-{CY['verim_P90']:.0f})", "tek bir yeni parti için"],
    ["P(verim ≥ %50)", yuzde(ME["P_hedef50"], 1), yuzde(CY["P_hedef50"], 1), "hedef"],
    ["P(verim ≥ %65)", yuzde(ME["P_65"]), yuzde(CY["P_65"]), "Akdağ'ın bildirdiği düzey"],
    ["Temkinli P(≥ %50)", yuzde(ME["P_temkinli"]), yuzde(CY["P_temkinli"]),
     f"beş stres testinin en kötüsü ({ME['en_zayif_senaryo']})"],
    ["Akdağ'ın %65'i çözünme ise", yuzde(ME["P_akdag_cozunme"]), yuzde(CY["P_akdag_cozunme"]), "tanım sorusu (Bölüm 4.5)"],
    ["Beklenen çözünme", f"%{ME['cozunme_ort']:.0f}", f"%{CY['cozunme_ort']:.0f}", "çözünmeyen kalıntıdan ölçülür"],
    ["Tartılan kütle (SDS dahil)", f"%{ME['tartilan_ort']:.0f}", f"%{CY['tartilan_ort']:.0f}", "protein oranı ölçülmezse"],
    ["Karbamilasyon / Akdağ", tr(ME["karb_akdag_orani"], 2), tr(CY["karb_akdag_orani"], 2), "1 = Akdağ tarifi"],
]
h += [tablo(t1, [86, 132, 132, 143]),
      P("Tablo 1. Önerilen iki koşul. Tahminler sizin laboratuvarınız içindir (laboratuvar sapması Akdağ 2026'dan "
        "öğrenildi). %80 aralık: tek bir yeni ekstraksiyon partisinin %80 olasılıkla düşeceği aralık. Karbamilasyon "
        "oranı, üreden siyanat oluşumunun Akdağ tarifine göre bağıl miktarıdır (Bölüm 3.2).", "alt_yazi")]

h += [P("2.1 Reçete", "h2"),
      P("Hacimler son hacme tamamlanarak hazırlanır: üre çözünürken hacmi belirgin artırır, bu yüzden önce üreyi ve "
        "SDS'yi suyun bir kısmında çözüp sonra hacme tamamlayın. 2-ME çeker ocakta en son eklenir.")]
t2 = [["Bileşen", "2-ME yolu, 10 g yün", "2-ME yolu, 50 g yün", "L-sistein yolu, 10 g yün", "L-sistein yolu, 50 g yün"],
      ["Çözelti (son hacim)", f"{r10m['cozelti_mL']:.0f} mL", f"{5 * r10m['cozelti_mL'] / 1000:.0f} L",
       f"{r10c['cozelti_mL']:.0f} mL", f"{5 * r10c['cozelti_mL'] / 1000:.0f} L"],
      ["Üre", f"{tr(r10m['ure_g'])} g", f"{tr(5 * r10m['ure_g'], 0)} g", f"{tr(r10c['ure_g'])} g",
       f"{tr(5 * r10c['ure_g'], 0)} g"],
      ["SDS", f"{tr(r10m['sds_g'])} g", f"{tr(5 * r10m['sds_g'], 0)} g", f"{tr(r10c['sds_g'])} g",
       f"{tr(5 * r10c['sds_g'], 0)} g"],
      ["İndirgen", f"2-ME {tr(r10m['indirgen_g'], 2)} g = {tr(r10m['indirgen_mL'], 2)} mL",
       f"2-ME {tr(5 * r10m['indirgen_g'])} g = {tr(5 * r10m['indirgen_mL'])} mL",
       f"L-sistein {tr(r10c['indirgen_g'], 2)} g", f"L-sistein {tr(5 * r10c['indirgen_g'])} g"],
      ["pH ayarı", "9,5-10 (gerekirse NaOH)", "9,5-10", "10,5 (NaOH)", "10,5 (NaOH)"]]
h += [tablo(t2, [86, 102, 102, 102, 101]),
      P("Tablo 2. Reçete. Akdağ 2026 aynı yün miktarı için (10 g) 300 mL çözelti, 90 g üre, 9,6 g SDS ve 9,6 g 2-ME "
        "kullanıyordu. Önerilen 2-ME reçetesi yün başına aynı 2-ME'yi, ~%38 daha az SDS'yi ve üçte bir daha az "
        "çözeltiyi kullanır.", "alt_yazi")]

h += [P("2.2 Model sonuçları: süre, sıcaklık ve indirgen", "h2"),
      sekil(BURA / "sekil1_sure_sicaklik.png"),
      P("Şekil 1. Saf keratin veriminin süreyle değişimi; her çizgi bir sıcaklık (koyu = sıcak). Kesikli bölümlerde "
        "üre maruziyeti Akdağ tarifini aşar (öneri bölgesinin dışı). Boş işaretler literatür değerleridir ve bildirildiği "
        "gibi çizildi: başka laboratuvarlarda, bazen başka koşul ve tanımla ölçüldüler; model onları bu farkları "
        "hesaba katarak kullanır.", "alt_yazi"),
      sekil(BURA / "sekil2_sistein_sds.png"),
      P("Şekil 2. L-sistein dozu ve SDS. Verim ~2 mmol/g'dan sonra artmıyor; SDS'siz eğri ~25 puan aşağıda. Önerilen doz "
        "(3,3 mmol/g) doygunluğun iyice içinde kalır.", "alt_yazi"),
      sekil(BURA / "sekil3_karsilastirma.png"),
      P("Şekil 3. Bilinen tarifler ve önerilen koşullar, sizin laboratuvarınız için beklenen saf keratin verimi. "
        "Mavi: önerilen. Kesikli çizgi: %50 hedefi.", "alt_yazi")]

# ── 3. Neden bu değerler ─────────────────────────────────────────────────────
h += [P("3. Her parametre neden bu değerde", "h1"),
      P("3.1 Sıcaklık ve süre: 65 °C, 24 sa", "h2"),
      P(f"Çözünme hızı sıcaklıkla artar. Model, verinin desteğiyle, çözünmenin aktivasyon enerjisini ~"
        f"{PAR['Ea']['sonsal_medyan']:.0f} kJ/mol buldu: 65 °C'de eğri ~20-24 sa'te düzleşir. Daha uzun süre verim "
        f"getirmez (65 °C'de 48 sa: aynı düzey), yalnız üre bozunmasını ve zincir kırılmasını büyütür. 70 °C'de 24 sa "
        f"aynı verimi verir ama üre bozunması 65 °C'nin ~2 katıdır. 75 °C'ye çıkmak süreyi kısaltır, ancak 16 sa'ten "
        f"sonra Akdağ'ın üre maruziyetini aşar (Şekil 1'deki kesikli bölüm). 50 °C çok yavaştır (Ramya 2020: 12 sa'te "
        f"%26)."),
      P("3.2 Üre: 7-8 M ve karbamilasyon", "h2"),
      P(f"Üre lifi şişirip indirgenin disülfit bağlarına ulaşmasını kolaylaştırır. Ama sıcak üre yavaşça siyanata "
        f"bozunur; siyanat keratinin lizin aminlerine ve N-uçlarına bağlanır (karbamilasyon). Bu aminler metakrilasyonun "
        f"hedefidir; bloke olanlar MAA ile tepkimeye giremez. 8 M ürede amin karbamilasyonu proteomik örnek "
        f"hazırlığında bile gözlenmiş ve sıcaklıkla hızlandığı bildirilmiştir (PubMed kaydına göre Kollipara ve Zahedi "
        f"2013). Üreden siyanat oluşumunun aktivasyon enerjisi ~119-136 kJ/mol'dür; bu, 5 °C'lik artışın bozunmayı "
        f"~1,9 kat hızlandırması demektir. Model bu yüzden \"üre (M) × 70 °C'ye eşdeğer saat\" ölçüsünü kullanır ve "
        f"öneri bölgesini Akdağ tarifinin değeriyle (4,5 M × 48 sa = 216) sınırlar: Akdağ'ın keratini KerMA'ya "
        f"dönüştürülebildiğine göre, bu maruziyet en azından kabul edilebilir. Önerilen koşullar bunun "
        f"%{100 * ME['karb_akdag_orani']:.0f}-{100 * CY['karb_akdag_orani']:.0f}'ındadır. Bu bir hesaptır, ölçüm değildir: "
        f"ham keratinin serbest amin içeriği (TNBS) her partide ölçülmeli ve karşılaştırılmalı. Proteomikte amonyum içeren "
        f"tamponların üredeki karbamilasyonu azalttığı gösterilmiştir (PubMed kaydına göre Sun ve ark. 2014); keratin "
        f"ekstraksiyonunda sınanmadığı için öneriye eklenmedi."),
      P("3.3 İndirgen miktarı", "h2"),
      P(f"Yünde gram başına ~0,5 mmol disülfit bağı vardır. Model, eldeki verilerden indirgemenin ~2 mmol tiyol / g yün "
        f"civarında doyduğunu öğrendi (Trojanowska 2022'de yalnız 0,83 mmol/g sistein bile %56 verdi). Yine de "
        f"öneriler literatürde sınanmış dozların altına inmez: 2-ME için Akdağ'ın dozu (12 mmol/g), L-sistein için "
        f"Wang'ın dozu (3,3 mmol/g). Doz etkisi yalnız sistein verisinden öğrenildi. 2-ME'nin pKa'sı (9,6) sisteininkinden "
        f"(8,3) yüksektir; pH 9,5'te 2-ME'nin ancak yarısı, pH 10'da ~%70'i etkin tiyolat hâlindedir."),
      P("3.4 SDS: en büyük tek etki", "h2"),
      P(f"SDS çözünen keratini diyaliz sırasında çözeltide tutar, zincirlerin topaklanıp yeniden disülfit bağı kurmasını "
        f"engeller. Trojanowska 2022'de SDS verimi neredeyse iki katına çıkardı; model SDS'siz geri kazanımı "
        f"%{100 * PAR['s0']['sonsal_medyan']:.0f} olarak öğrendi. Bu yüzden Wang/Bedir tarifinin (SDS'siz) saf keratin "
        f"verimi yalnız %{WG['verim_ort']:.0f} öngörülüyor; o makaledeki %72 çözünen yündür, saf verim değil. Elinizde "
        f"yeterli keratin olmamasının bir nedeni bu olabilir (bir varsayım; laboratuvarın kullandığı tarif bilinmeli). "
        f"SDS'nin bedeli: keratine bağlı SDS tartıya girer (model ~%{100 * PAR['f_sds']['sonsal_medyan']:.0f}, en çok "
        f"~%{100 * PAR['f_sds']['sonsal_P90']:.0f} öngörüyor) ve hücre canlılığını etkileyebilir. Diyaliz uzun tutulmalı, "
        f"protein oranı ölçülmeli. Doz (0,6 g / g yün, %3 a/h) Akdağ'ın derişimine (%3,2) yakındır; doz-yanıt "
        f"modellenmedi."),
      P("3.5 pH, yün:çözelti oranı ve ön işlem", "h2"),
      P("Tiyoller yalnız tiyolat (-S<super>−</super>) hâlinde disülfiti kırar; bu yüzden pH 9,5-10,5 seçildi. pH 11-12'nin üstünde "
        "peptit bağları da kırılmaya başlar (Demiray 2025: pH 12-14'te 6-8 kDa); amin karbamilasyonu da bazik ortamda "
        "hızlanır. 1:20 oranı yaygın kullanılır ve aynı indirgen/yün oranını daha az çözeltiyle sağlar. Yağı alınmamış "
        "yünde reaktifler lifin içine zor girer ve tartı yanlış olur; yıkama, yağ giderme ve kesme modellenmedi ama "
        "önerilir. pH, oran ve ön işlem modelde değişken değildir: değerleri literatürden sabit alındı.")]

# ── 4. Model ─────────────────────────────────────────────────────────────────
h += [P("4. Hangi modeli eğittik?", "h1"),
      P("4.1 Kısaca", "h2"),
      P("Bu bir sinir ağı değil. KerMA modelindeki gibi bir Gauss süreci regresyonu (GSR) da tek başına kullanılamadı: "
        "iki yöntem için yalnız 6 literatür gözlemi var ve bunlar dört laboratuvardan geliyor. Bu kadar az veriyle "
        "serbest bir model ezber yapar. Bunun yerine <b>Bayesçi mekanistik model</b> eğitildi: kimyaya dayanan tek bir "
        "denklem ve onun 11 parametresi. Her parametre önce literatürden ve kimyadan gelen bir aralıkla başlar "
        "(<b>öncül</b>); veriler bu aralıkları daraltır (<b>sonsal</b>)."),
      P("<b>Denklem.</b> Saf verim = Dmax × (indirgeme tamlığı) × (çözünme kinetiği) × (uzun ısıtma kaybı) × "
        "(diyaliz geri kazanımı) × (SDS etkisi). Her terimin karşılığı:"),
      madde("<b>Dmax:</b> yünün çözünebilen en büyük kesri."),
      madde("<b>İndirgeme tamlığı:</b> 1 − e<super>−ρ/ρ0</super>; ρ = tiyol / disülfit oranı."),
      madde("<b>Çözünme kinetiği:</b> 1 − e<super>−k·t</super>; k sıcaklıkla Arrhenius yasasına göre, üreyle (üre/8)<super>β</super> "
            "oranında artar."),
      madde("<b>Kayıp:</b> e<super>−kd·t</super>; uzun ısıtmada kırılan zincirler diyalizde gider."),
      madde("<b>Geri kazanım:</b> q; çözünenin diyaliz ve liyofilizasyondan geçen kesri."),
      madde("<b>SDS etkisi:</b> SDS yoksa s0 ile çarpılır."),
      Paragraph("<b>Öğrenme (adım adım).</b>", ParagraphStyle("kwn", parent=S["govde"], keepWithNext=1)),
      numara(1, "Öncüllerden 150.000 parametre seti çekilir."),
      numara(2, "Her set, 6 gözlemi ne kadar iyi açıkladığına göre puanlanır (olabilirlik). Her laboratuvarın kendi "
                "sapması vardır ve bu sapma ayrı tutulur. Gözlemin türü (çözünme mi, kuru kütle mi; SDS tartıya giriyor "
                "mu) hesaba katılır."),
      numara(3, f"Puanlar üç turda uyarlanır (uyarlamalı önem örneklemesi); sonunda 4.000 akla yatkın set kalır. Etkin "
                f"örnek sayısı {J['ess']:,.0f}.".replace(",", ".")),
      numara(4, "Her koşulun verimi 4.000 setle ayrı ayrı hesaplanır. Bundan ortalama, %80 aralık ve %50'yi geçme "
                "olasılığı çıkar."),
      numara(5, f"Sizin laboratuvarınızın sapması Akdağ 2026'dan öğrenilir: {tr(B['ort'])} ± {tr(B['sd'])} puan."),
      numara(6, "Arama: yaklaşık 3.200 koşul (sıcaklık, süre, üre, indirgen, oran, SDS) taranır. Öneri bölgesi üç "
                "koşulla sınırlıdır: T ≤ 75 °C, süre ≤ 24 sa, üre maruziyeti ≤ Akdağ. Beklenen verimi en iyiye 1 "
                "puandan yakın koşullar eşdeğer sayılır; bunlardan karbamilasyonu en düşük, süresi en kısa ve reaktifi "
                "en az olan seçilir."),
      P("<b>Sizin verileriniz geldiğinde.</b> Aynı modele girerler. Sizin laboratuvarınızdan ve tanımı belli oldukları "
        "için laboratuvar sapmasını ve parametreleri doğrudan güncellerler. 4 satırdan sonra modelin açıklayamadığı "
        "kalan farkı bir GSR katmanı öğrenir. Sonraki deneyleri Bayesçi optimizasyon seçer (beklenen iyileşme). Bu, "
        "KerMA modelindeki döngünün aynısıdır (Bölüm 7).")]

t3 = [["Parametre", "Anlamı", "Öncül, medyan [P10-P90]", "Sonsal", "Daralma"]]
anlam = {"Dmax": "çözünebilen en büyük kesir", "q": "diyaliz + liyofilizasyon geri kazanımı", "s0": "SDS'siz çarpan",
         "rho0": "indirgeme doygunluk ölçeği (tiyol/disülfit)", "k70": "70 °C, 8 M'de çözünme hızı (1/sa)",
         "Ea": "çözünme aktivasyon enerjisi (kJ/mol)", "beta_u": "üre derişimi üssü",
         "kd70": "70 °C'de kayıp hızı (1/sa)", "Ea_d": "kayıp aktivasyon enerjisi (kJ/mol)",
         "f_sds": "tartıdaki bağlı SDS payı", "sig_lab": "laboratuvarlar arası fark (puan)"}


def g3(v):
    return f"{v:.3g}".replace(".", ",")


for k, d in PAR.items():
    t3.append([k, anlam[k], f"{g3(d['oncul_medyan'])} [{g3(d['oncul_P10'])}-{g3(d['oncul_P90'])}]",
               f"{g3(d['sonsal_medyan'])} [{g3(d['sonsal_P10'])}-{g3(d['sonsal_P90'])}]",
               f"%{max(0, 100 * d['daralma']):.0f}"])
h += [P("4.2 Veriler neyi öğretti, neyi öğretemedi", "h2"),
      tablo(t3, [50, 146, 108, 108, 81]),
      P("Tablo 3. Öncül ve sonsal. Daralma: %80 aralığın ne kadar küçüldüğü (%0 = veri bilgi vermedi). Veriler "
        "indirgeme doygunluğunu, çözünme hızını, aktivasyon enerjisini ve SDS etkisini öğretti. Dmax, kayıp aktivasyon "
        "enerjisi ve üre etkisi ise neredeyse yalnız öncüle dayanıyor; bunlar sizin deneylerinizle öğrenilecek. "
        "Öncüllerin gerekçeleri sonuclar_keratin/rapor.md dosyasındadır.", "alt_yazi")]

lit = {r["kod"]: r for r in J["literatur"]}
t4 = [["Kod", "Kaynak", "Yöntem ve koşul", "Ölçülen", "Okuma"]]
for kod in ["E01", "E02", "E03", "E04", "E05", "E07"]:
    r = lit[kod]
    yontem = "üre + SDS + 2-ME" if r["yontem"] == "2ME" else "üre + L-sistein"
    sds = "SDS'li" if float(r["sds"] or 0) > 0 else "SDS'siz"
    kosul = (f"{yontem}, {sds}; {tr(float(r['ure_M']), 1)} M üre, indirgen {tr(float(r['indirgen_mmol_g']), 1)} mmol/g; "
             f"{float(r['T_C']):.0f} °C, {float(r['t_sa']):g} sa")
    olc = {"kuru_bilinmeyen_tanim": "verim (tanım yazmıyor)", "kuru": "kuru kütle", "cozunme": "çözünme",
           "ust_sinir": "üst sınır"}[r["olcum"]]
    deger = (f"&lt; %{float(r['deger_yuzde']):.0f}" if r["olcum"] == "ust_sinir" else f"%{tr(float(r['deger_yuzde']))}")
    t4.append([kod, r["kaynak"], kosul, f"{deger} · {olc}", r["okuma"]])
h += [P("4.3 Eğitim verisi", "h2"),
      tablo(t4, [26, 100, 190, 92, 85]),
      P("Tablo 4. Modele giren altı gözlem. Trojanowska 2022'nin üç gözlemi aynı laboratuvardandır ve sapmayı paylaşır. "
        "E03'ün değeri şekil okunamadığı için metindeki \"neredeyse iki katı\" ifadesinden alındı (SD 5). E04 bir üst "
        "sınırdır: metne göre en yüksek verim sülfitolizdeydi (%63). Akdağ 2026'nın SD'si (6,7 puan) tanım "
        "belirsizliğini de içerir.", "alt_yazi")]
t5 = [["Kaynak", "Sonuç", "Neden modelde değil"]]
for kod in ["E06", "E08", "E09", "E10", "E11", "E12", "E13", "E14", "E15", "E16", "E17", "E18"]:
    r = lit[kod]
    yontem_adi = {"2ME": "üre + SDS + 2-ME", "LCYS": "L-sistein", "LCYS_uresiz": "üresiz L-sistein",
                  "LCYS+sülfit (su/etanol)": "L-sistein + sülfit (su/etanol)"}.get(r["yontem"], r["yontem"])
    t5.append([r["kaynak"], f"%{tr(float(r['deger_yuzde']))} · {yontem_adi}", r["neden"]])
h += [tablo(t5, [130, 130, 233]),
      P("Tablo 5. Modelde kullanılmayan çalışmalar (karşılaştırma için). Yamauchi 1996 yalnız stres testinde "
        "kullanıldı. Zhang 2022'nin verim/çözünme oranı (0,83) geri kazanım öncülüne (q) girdi.", "alt_yazi")]

t6 = [["Kod", "Kaynak", "Gözlenen", "Tahmin (o gözlem hariç)", "%80 aralık", "z", "%90 aralıkta mı"]]
for r in J["loo"]:
    t6.append([r["kod"], r["kaynak"], f"%{tr(r['gozlenen'])}", f"%{tr(r['tahmin_ort'])} ± {tr(r['tahmin_sd'])}",
               f"{r['P10']:.0f}-{r['P90']:.0f}", tr(r["z"], 2), "evet" if r["aralikta"] else "hayır"])
h += [P("4.4 Doğrulama: birini dışarıda bırak", "h2"),
      P("Her gözlem sırayla dışarıda bırakıldı; model geri kalanlarla yeniden eğitilip o gözlemi tahmin etti."),
      tablo(t6, [26, 112, 50, 100, 60, 40, 105]),
      P("Tablo 6. Beş gözlemin beşi de %90 aralıkta. Dördünde gözlenen değer tahminden yüksek (z &gt; 0): model hafifçe "
        "kötümser olabilir. Aralıklar geniş, çünkü her gözlem başka bir laboratuvardan geliyor ve dışarıda "
        "bırakıldığında o laboratuvarın sapması bilinmiyor.", "alt_yazi")]

senaryolar = ["Yamauchi dahil", "Akdağ yok", "SDS fazlası yüksek", "yavaş çözünme", "kayıp ×3", "Akdağ çözünme"]
acik = {s["senaryo"]: s["aciklama"] for s in STRES}
t7 = [["Senaryo", "Ne değişiyor", "2-ME", "L-sistein", "Akdağ tarifi"]]
t7.append(["Temel model", "", yuzde(ME["P_hedef50"]), yuzde(CY["P_hedef50"]), yuzde(AK["P_hedef50"])])
for s in senaryolar:
    t7.append([s, acik[s], yuzde(stres_P(s, ME["ad"])), yuzde(stres_P(s, CY["ad"])), yuzde(stres_P(s, AK["ad"]))])
h += [P("4.5 Stres testleri", "h2"),
      P("Bilinmeyenlerde temkinli olmak için model altı senaryoda yeniden eğitildi. Tablo 7, her senaryoda %50'yi geçme "
        "olasılığını gösterir. Temkinli güven, ilk beş senaryonun en düşüğüdür."),
      tablo(t7, [80, 248, 55, 55, 55]),
      P("Tablo 7. Stres testleri. Son satır ayrı tutuldu, çünkü bir tanım sorusudur ve laboratuvara sorularak hemen "
        "kapatılabilir. Akdağ 2026'nın %65'i çözünen yün yüzdesiyse sizin laboratuvarınızın sapması negatif olur ve "
        f"beklenen verim ~%{ME['verim_akdag_cozunme']:.0f}'ya iner. Bu durumda bile önerilen koşullar bilinen "
        "tariflerin en iyisi kalır.", "alt_yazi")]

# ── 5. Tek parti ─────────────────────────────────────────────────────────────
t8 = [["Kalem", "Hesap", "Miktar"],
      ["KerMA ilk tur", "deney kayıt dosyası: 24 sentez (5 koşul × 3, 3 sahte sentez, 6 isteğe bağlı) × 2,5 g",
       f"{ILK_TUR:.0f} g"],
      ["İki Bayesçi optimizasyon turu", "2 tur × 12 sentez (4 koşul × 3) × 2,5 g", f"{BO_TUR:.0f} g"],
      ["Analiz ve yedek", "%10", f"{TOPLAM - ILK_TUR - BO_TUR:.0f} g"],
      ["Toplam keratin", "", f"<b>{TOPLAM} g</b>"],
      ["Yıkanmış kuru yün", f"toplam ÷ kötümser verim (%{P10:.0f}, %80 aralığın alt ucu)", f"<b>~{YUN_YUVARLAK} g</b>"],
      ["Çözelti (1:20)", "", f"{tr(V_L)} L"],
      ["2-ME yolu reaktifleri", "7 M üre; 0,6 M 2-ME; SDS 0,6 g/g",
       f"üre {tr(V_L * 7 * 60.06 / 1000, 2)} kg; 2-ME {V_L * 0.6 * 78.13:.0f} g ({V_L * 0.6 * 78.13 / 1.114:.0f} mL); "
       f"SDS {0.6 * YUN_YUVARLAK:.0f} g"],
      ["L-sistein yolu reaktifleri", "8 M üre; 0,165 M L-sistein; SDS 0,6 g/g",
       f"üre {tr(V_L * 8 * 60.06 / 1000, 2)} kg; L-sistein {V_L * 0.165 * 121.16:.0f} g; SDS {0.6 * YUN_YUVARLAK:.0f} g"]]
h += [P("5. Tek keratin partisi: ne kadar, nasıl", "h1"),
      tablo(t8, [110, 250, 133]),
      P("Tablo 8. Keratin ihtiyacı. Yalnız ilk tur yapılacaksa 60 g keratin (~115 g yün) yeter; ama sonraki turlar başka "
        "bir partiyle yapılırsa parti farkı yeniden girer. Bu yüzden baştan bütün plan için üretmek önerilir. Ham "
        "(kirli) yünün önemli bir kısmı yağ, ter ve kirdir: yıkamadan sonra kuru kütleyi tartın.", "alt_yazi"),
      P(f"{YUN_YUVARLAK} g yün tek kapta işlenemez. Akdağ'ın ~1 L'lik düzeninde 1:20 oranıyla bir seferde ~45-50 g yün "
        f"işlenir, yani 5-6 alt parti gerekir. Bu alt partiler şöyle tek bir ana partiye dönüştürülür:"),
      numara(1, "Bütün alt partiler aynı koşul, aynı yün partisi ve aynı reaktif şişeleriyle, mümkünse iki hafta içinde "
                "üretilir."),
      numara(2, "Her alt partinin verimi, serbest amin içeriği (TNBS, mmol/g) ve SDS-PAGE deseni ölçülür. Amin içeriği "
                "ortalamadan %10'dan fazla sapan ya da farklı bant deseni veren alt parti ana partiye katılmaz."),
      numara(3, "Liyofilize tozlar tartılıp birleştirilir. Kapalı kapta iyice karıştırılır, gerekirse öğütülüp elenir."),
      numara(4, "Karışımın üç ayrı yerinden alınan örneklerde serbest amin ölçülür. Değişkenlik katsayısı %5'in "
                "altındaysa parti homojendir."),
      numara(5, "Ana partiye tek kod verilir (ör. KP-01). Deney kayıt dosyasındaki \"Keratin partisi\" ve \"serbest amin\" "
                "alanlarına bu değer yazılır. Küçük porsiyonlar hâlinde, −20 °C'de, nemden korunarak saklanır."),
      P("Bu yolla bütün KerMA deneyleri tek bir partiden yapılmış sayılır: model için önemli olan, her sentezin aynı "
        "malzemeyle başlamasıdır.")]

# ── 6. Protokol ──────────────────────────────────────────────────────────────
h += [P("6. Yünden liyofilize keratine protokol", "h1"),
      numara(1, "<b>Yıkama:</b> Ham yünü ılık su ve deterjanla (ya da %0,5 SDS'li suyla) yıkayın, bol suyla durulayın."),
      numara(2, "<b>Yağ giderme:</b> Etanolde 50 °C'de 2 sa (Mattiello 2022) ya da metanol:aseton 1:1'de bir gece "
                "(Trojanowska 2022). Sonra suyla durulayın."),
      numara(3, "<b>Kurutma ve kesme:</b> 50-60 °C'de sabit kütleye kadar kurutun, ≤ 5 mm kesin. <b>Bu kuru kütle verimin "
                "paydasıdır.</b>"),
      numara(4, "<b>Çözelti:</b> Üreyi ve SDS'yi suyun bir kısmında çözün (üre çözünürken soğutur; hafif ısıtın), son "
                "hacme tamamlayın. L-sistein yolunda L-sisteini ekleyip pH'ı NaOH ile 10,5'e getirin. 2-ME yolunda "
                "2-ME'yi çeker ocakta en son ekleyin, pH'ı 9,5-10'a getirin. Başlangıç pH'ını kaydedin."),
      numara(5, "<b>Ekstraksiyon:</b> Yünü çözeltiye ekleyin (1 g : 20 mL). Kapalı kapta, 65 °C'de, sürekli karıştırarak "
                "24 sa bekletin. Bitiş pH'ını kaydedin."),
      numara(6, "<b>Ayırma:</b> Tülbent ya da tel elekle (~40 mesh) süzün. Kalan yünü yıkayıp kurutun ve tartın "
                "(çözünme yüzdesi). Süzüntüyü 8000 rpm'de 15 dk, 4 °C'de santrifüjleyin (Akdağ 2026); üst fazı alın."),
      numara(7, "<b>Diyaliz:</b> 10-12 kDa zarla, en az 50 kat hacimde deiyonize suya karşı, en az 3 gün; ilk gün suyu sık "
                "değiştirin (Trojanowska 2022: 3 günde 6 değişim). SDS'nin ve L-sistein yolunda kalan sisteinin "
                "uzaklaşması için 4-5 gün daha güvenlidir. Sistein birincil amin taşır; kalırsa MAA'yı harcar ve TNBS "
                "ölçümünü bozar."),
      numara(8, "<b>Topak ayırma:</b> Diyalizden sonra 9000 rpm'de 20 dk, 4 °C'de santrifüjleyin (iki kez). Üre gidince "
                "çöken kısım ve L-sistein yolunda çöken sistin burada ayrılır. Çökeltiyi kurutup tartın (kayıp)."),
      numara(9, "<b>Liyofilizasyon:</b> Dondurun (−80 °C ya da −20 °C) ve sabit kütleye kadar liyofilize edin (en az "
                "48-72 sa)."),
      numara(10, "<b>Ölçümler:</b> liyofilize kütle; protein oranı (SDS ile uyumlu bir yöntem, ör. BCA, ya da azot "
                 "analizi; SDS Bradford ölçümünü bozar); serbest amin (TNBS, mmol/g); SDS-PAGE (40-60 kDa ana bantlar "
                 "beklenir); nem."),
      numara(11, "<b>Saklama:</b> −20 °C, kapalı ve nemden korunmuş kapta, küçük porsiyonlar."),
      P("Güvenlik: 2-ME toksiktir ve kokuludur; bütün adımlar çeker ocakta, eldivenle yapılmalı ve atıkları ayrı "
        "toplanmalıdır. 8 M üre çözeltisi bekletilince kendiliğinden siyanat oluşturur: çözeltiyi kullanacağınız gün "
        "taze hazırlayın.")]

# ── 7. Laboratuvar planı ve optimizasyon ─────────────────────────────────────
t9 = [["Kod", "Koşul", "Neden", "Model tahmini", "P(≥ %50)"]]
for kod, r, neden in [
        ("T1", AK, "Referans: laboratuvar sapmasını ve %65'in tanımını netleştirir"),
        ("T2", ME, "Önerilen 2-ME koşulu"),
        ("T3", CY, "Önerilen L-sistein koşulu"),
        ("T4", CY0, "SDS etkisini sınar (modelin en büyük iddiası); SDS'siz ürün hücre uyumu için cazip"),
        ("T5", ST, "Kinetiği sınar: 12 sa yetiyorsa üretim kısalır")]:
    kosul = (f"{'2-ME' if r['yontem'] == '2ME' else 'L-sistein'} {tr(r['indirgen_M'], 3 if r['indirgen_M'] < 0.2 else 2)} M; "
             f"{tr(r['ure_M'], 1)} M üre; 1:{r['flotte_mL_g']:.0f}; {'SDS' if r['sds'] else 'SDS yok'}; "
             f"{r['T_C']:.0f} °C, {r['t_sa']:g} sa")
    t9.append([kod, kosul, neden, f"%{r['verim_ort']:.0f} ({r['verim_P10']:.0f}-{r['verim_P90']:.0f})",
               yuzde(r["P_hedef50"])])
h += [P("7. Laboratuvar planı ve Bayesçi optimizasyon", "h1"),
      P("7.1 İlk tur: küçük ölçekte tarama", "h2"),
      P("Büyük partiden önce beş koşul küçük ölçekte denenir: her biri 2 g yünle, iki bağımsız tekrar (toplam 10 "
        "ekstraksiyon, ~20 g yün). Bu tur hem önerileri sınar hem de modelin en zayıf yerlerini (laboratuvar sapması, "
        "SDS etkisi, kinetik) ölçer."),
      tablo(t9, [24, 170, 165, 80, 54]),
      P("Tablo 9. İlk tarama. Model tahminleri, tek partinin %80 aralığıyla. T1 ile T2/T3'ün serbest amin içeriklerini de "
        "karşılaştırın: model, 24 sa'lik koşullarda karbamilasyonun Akdağ tarifinin yarısından az olduğunu öngörüyor.",
        "alt_yazi"),
      P("7.2 Kayıt ve modelin güncellenmesi", "h2"),
      P("Her ekstraksiyon bir satır olarak kendi_veri/keratin_ekstraksiyon_kayit.csv dosyasına yazılır (şablon: "
        "keratin_ekstraksiyon_sablon.csv). Sütunlar: kod, tarih, yöntem (2-ME yolu için 2ME, L-sistein yolu için LCYS yazın), yıkanmış kuru yün (g), üre (M), "
        "indirgen (M), yün:çözelti (mL/g), SDS (g/g yün), başlangıç pH'ı, sıcaklık, süre, çözünmeyen kalıntı (g), "
        "liyofilize kütle (g), protein oranı (0-1), parti, not. Başarısız ekstraksiyonlar da yazılmalı. Sonra "
        "<font name=\"Courier\">.venv/bin/python keratin_model.py</font> çalıştırılır."),
      sekil(BURA / "sekil4_dongu.png"),
      P("Şekil 4. Optimizasyon döngüsü. Kendi verileriniz modelin laboratuvar sapmasını ve parametrelerini günceller; "
        "4 satırdan sonra bir GSR katmanı eklenir; sonraki koşulları beklenen iyileşme seçer.", "alt_yazi"),
      P("7.3 Karar kuralları", "h2"),
      madde("T2 ya da T3 iki tekrarda da %50'yi geçerse ve SDS-PAGE'de 40-60 kDa bantları korunuyorsa, büyük parti o "
            "koşulla üretilir. İkisi de geçerse, serbest amin içeriği yüksek olan seçilir. Amin içerikleri de "
            "yakınsa 2-ME yolu seçilir, çünkü KerMA için önerilen beş MAA koşulu Akdağ'ın 2-ME keratinine göre "
            "hesaplandı."),
      madde("T4 (SDS'siz) %50'yi geçerse model yanılmış demektir: SDS'siz yol hem daha saf hem hücreler için daha "
            "güvenli olduğundan ciddiyetle değerlendirilmeli."),
      madde("Hiçbiri %50'yi geçmezse modeli sonuçlarla güncelleyin ve yeni önerileri deneyin (ikinci tur). Bu durumda "
            "yöntem dışı seçenekler de tartışılabilir: sülfitoliz (Trojanowska 2022: %63), üresiz L-sistein (Zhang "
            "2022: pH 12, 25 °C'de %56). Bunlar şu an modelin kapsamında değil."),
      madde("Büyük partiye geçmeden önce en az bir koşul iki tekrarda hedefi sağlamalı.")]

# ── 8. Sınırlılıklar ─────────────────────────────────────────────────────────
h += [P("8. Sınırlılıklar", "h1"),
      madde("<b>Az veri.</b> Model 6 literatür gözlemine dayanıyor ve bunlar dört laboratuvardan geliyor. Sizin "
            "laboratuvarınızdan tek nokta var (Akdağ 2026) ve onun verim tanımı bilinmiyor."),
      madde("<b>Tanım farkları.</b> Kaynaklar verimi farklı ölçüyor. Wang 2016 çözünme bildiriyor; SDS'li gravimetrik "
            "ölçümler bağlı SDS'yi de tartıyor. Model bunları ayrı terimlerle karşılıyor, ama terimlerin değerleri "
            "kısmen öncüle dayanıyor."),
      madde("<b>Veriden değil öncülden gelenler.</b> Dmax, uzun ısıtmadaki kaybın sıcaklık duyarlılığı ve üre derişiminin "
            "etkisi büyük ölçüde öncüle dayanıyor. 65 °C ile 70 °C arasındaki tercih verimden değil, üre bozunmasından "
            "geliyor."),
      madde("<b>Modellenmeyen değişkenler.</b> Yün ırkı ve lif çapı, yıkama kalitesi, karıştırma hızı, pH (yönteme göre "
            "sabit), SDS dozu (yalnız var/yok), diyaliz zarı ve süresi, hava ile oksidasyon."),
      madde("<b>Karbamilasyon bir hesap.</b> Ölçülen bir değer değil; serbest amin ölçümüyle doğrulanmalı."),
      madde("<b>Okunamayan kaynaklar.</b> Trojanowska 2022'nin şekil değerleri ile Wang 2016 ve Ramya 2020'nin tam metinleri "
            "okunamadı. Değerler metinden, özetten ya da derleme tablolarından alındı (Tablo 4, \"Okuma\" sütunu)."),
      madde("<b>Ürün kalitesi.</b> Tahminler yalnız verimle ilgili. Zincir uzunluğu, serbest amin ve kalıntı SDS "
            "ölçümle izlenmeli. KerMA için gereken asıl kalite bunlardır.")]

# ── 9. Sözlük ────────────────────────────────────────────────────────────────
sozluk = [
    ("Verim", "saf kuru keratin ÷ yıkanmış kuru yün × 100"),
    ("Çözünme", "ekstraksiyonda çözünen yün yüzdesi: (yün − kalıntı) ÷ yün × 100"),
    ("Yün:çözelti oranı (1:20)", "1 g yün için 20 mL çözelti"),
    ("İndirgen", "disülfit (S–S) bağlarını kıran tiyol: 2-merkaptoetanol (2-ME) ya da L-sistein"),
    ("Tiyolat", "tiyolün (-SH) proton vermiş, etkin hâli (-S<super>−</super>); bazik pH gerekir"),
    ("Karbamilasyon", "üreden oluşan siyanatın aminlere bağlanması; metakrilasyonun hedefi olan aminleri bloke eder"),
    ("Öncül / sonsal", "bir parametre için veriden önceki ve sonraki olası değerler aralığı"),
    ("Olabilirlik", "bir parametre setinin gözlenen verileri ne kadar iyi açıkladığının ölçüsü"),
    ("Önem örneklemesi", "çok sayıda parametre setini olabilirliğe göre ağırlıklandırıp yeniden örnekleme"),
    ("Laboratuvar sapması", "bir laboratuvarın (ve yününün) bütün koşullarda ortak, sabit farkı (puan)"),
    ("%80 aralık", "tek bir yeni partinin %80 olasılıkla düşeceği verim aralığı"),
    ("P(≥ %50)", "tek bir yeni partinin %50 verimi geçme olasılığı"),
    ("Temkinli güven", "beş stres testinde bulunan en düşük P(≥ %50)"),
    ("GSR", "Gauss süreci regresyonu: verideki, modelin açıklayamadığı kalan farkı öğrenen esnek model"),
    ("Bayesçi optimizasyon", "model güncellendikçe en çok bilgi ya da iyileşme getirecek deneyi seçen döngü"),
    ("Beklenen iyileşme", "bir koşulun şimdiye kadarki en iyi verimi ortalama ne kadar aşacağı"),
]
h += [P("9. Sözlük", "h1"), tablo([["Terim", "Anlamı"]] + [[a, b] for a, b in sozluk], [120, 373])]

# ── 10. Kaynaklar ────────────────────────────────────────────────────────────
kaynaklar = [
    "Akdağ ve ark. 2026, Materials Letters 405:139713. doi:10.1016/j.matlet.2025.139713",
    "Trojanowska D, Suarato G, Braccia C, Armirotti A, Fiorentini F, Athanassiou A. 2022, ACS Applied Nano Materials "
    "5:15272-15287. doi:10.1021/acsanm.2c03116 (tam metin PubMed Central'dan)",
    "Wang K, Li R, Ma J, Jian Y, Che J. 2016, Green Chemistry 18:476-481. doi:10.1039/c5gc01254f",
    "Ramya K, Thangam R, Madhan B. 2020, Process Biochemistry 90:223-232. doi:10.1016/j.procbio.2019.11.015",
    "Zhang N, Wu Z, Jiang Z ve ark. 2022, Journal of Polymers and the Environment 30:2714-2726. "
    "doi:10.1007/s10924-022-02383-8",
    "Yamauchi K ve ark. 1996, Journal of Biomedical Materials Research 31:439-444. "
    "doi:10.1002/(SICI)1097-4636(199608)31:4&lt;439::AID-JBM1&gt;3.0.CO;2-M",
    "Shavandi A, Bekhit AEA, Carne A, Bekhit A. 2017, Journal of Bioactive and Compatible Polymers 32:163-177. "
    "doi:10.1177/0883911516662069",
    "He J, Xu D, Li J ve ark. 2020, Textile Research Journal 90:1084-1093. doi:10.1177/0040517519885022",
    "Yalçın D, Top A. 2024, Brazilian Archives of Biology and Technology 67:e24231028. doi:10.1590/1678-4324-2024231028",
    "Mattiello ve ark. 2022, Polymers 15:181. doi:10.3390/polym15010181",
    "Bayanmunkh ve ark. 2023, ACS Omega 8:12327-12333. doi:10.1021/acsomega.3c00028",
    "Demiray ve ark. 2025, Macromolecular Bioscience 25:e2400362. doi:10.1002/mabi.202400362",
    "Perța-Crișan S ve ark. 2021, Polymers 13:1896 (derleme; Tablo 3-4). doi:10.3390/polym13111896",
    "Banasaz S, Ferraro V. 2024, Polymers 16:1999 (derleme). doi:10.3390/polym16141999",
    "Reynolds JA, Tanford C. 1970, PNAS 66:1002-1007 (SDS'nin proteinlere bağlanması). doi:10.1073/pnas.66.3.1002",
    "Kollipara L, Zahedi RP. 2013, Proteomics 13:941-944 (üreyle karbamilasyon). doi:10.1002/pmic.201200452",
    "Sun S, Zhou JY, Yang W, Zhang H. 2014, Analytical Biochemistry 446:76-81 (amonyum tamponlarıyla karbamilasyonun "
    "önlenmesi). doi:10.1016/j.ab.2013.10.024",
    "Üreden siyanat oluşumunun aktivasyon enerjisi (28,4-32,4 kcal/mol): PubMed Central PMC2995377.",
]
h += [P("10. Kaynaklar", "h1"),
      P("Trojanowska 2022, Kollipara 2013 ve Sun 2014 bilgileri PubMed ve PubMed Central kayıtlarından alınmıştır. "
        "Künyeler Crossref kayıtlarıyla doğrulandı. Literatür taramasının tamamı: literatur_keratin_ekstraksiyon.md.",
        "alt_yazi")]
h += [numara(i, k) for i, k in enumerate(kaynaklar, 1)]

doc = SimpleDocTemplate(str(CIKTI), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm,
                        bottomMargin=18 * mm, title="Sonuçlar: koyun yününden maksimum verimde keratin eldesi",
                        author="KerMA-Sentezi")
doc.build(h, onFirstPage=alt_bilgi, onLaterPages=alt_bilgi)
print("PDF:", CIKTI)
