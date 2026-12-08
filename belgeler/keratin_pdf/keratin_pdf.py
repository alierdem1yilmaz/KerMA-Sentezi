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


# Türkçe ek uyumu: ek, sayının okunuşunun son kelimesine göre seçilir (%26'sı, %70'i, %53'e, %32'de ...).
_BIRLER = {1: "bir", 2: "iki", 3: "üç", 4: "dört", 5: "beş", 6: "altı", 7: "yedi", 8: "sekiz", 9: "dokuz"}
_ONLAR = {1: "on", 2: "yirmi", 3: "otuz", 4: "kırk", 5: "elli", 6: "altmış", 7: "yetmiş", 8: "seksen", 9: "doksan"}


def _son_kelime(metin):
    metin = metin.replace("%", "").replace("~", "").strip()
    n = int(metin.split(",")[1]) if "," in metin and int(metin.split(",")[1]) else int(metin.split(",")[0])
    if n == 0:
        return "sıfır"
    if n % 10:
        return _BIRLER[n % 10]
    if n % 100:
        return _ONLAR[(n % 100) // 10]
    return "yüz" if n % 1000 else "bin"


def n0(x):
    return f"{x:.0f}"


def ek(metin, tur):
    """metin: yazılan sayı ('26', '1,46'); tur: 'i' (iyelik), 'e' (yönelme), 'de' (bulunma), 'den' (ayrılma),
    'lik'. Sayıyla birlikte döner: ek('26', 'i') → "26'sı"."""
    k = _son_kelime(metin)
    unlu = [c for c in k if c in "aeıioöuü"][-1]
    ince, yuvarlak = unlu in "eiöü", unlu in "ouöü"
    A = "e" if ince else "a"
    I = {(False, False): "ı", (True, False): "i", (False, True): "u", (True, True): "ü"}[(ince, yuvarlak)]
    unluyle_biter, sert = k[-1] in "aeıioöuü", k[-1] in "pçtkfhsş"
    D = "t" if sert else "d"
    son = {"i": ("s" if unluyle_biter else "") + I, "e": ("y" if unluyle_biter else "") + A, "de": D + A,
           "den": D + A + "n", "lik": "l" + I + "k"}[tur]
    return f"{metin}'{son}"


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
    canvas.drawString(18 * mm, 10 * mm, "Koyun yününden keratin eldesi · Sonuçlar · 2. sürüm, 8 Aralık 2026 · gizli")
    canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"sayfa {doc.page}")
    canvas.restoreState()


# ── Sayılar ──────────────────────────────────────────────────────────────────
REF = {r["ad"]: r for r in J["referans"]}
ME, CY = REF["Önerilen: 2-ME"], REF["Önerilen: L-sistein"]
CY0 = REF["Önerilen: L-sistein, SDS'siz"]
AK, AK48 = REF["Akdağ tarifi, 16 sa (şimdiki)"], REF["Akdağ tarifi, 48 sa (makaledeki)"]
WG, WGS = REF["Wang 2016 / Bedir 2024 tarifi"], REF["Wang tarifi + SDS"]
TJ, ST = REF["Trojanowska 2022 sistein"], REF["Akdağ tarifi, 8 sa (süre testi)"]
PAR = J["parametreler"]
B = J["b_MAR"]
STRES = J["stres"]
CI_AK = J["CI_akdag"]


def stres_P(senaryo, ad):
    return next(s["P_hedef50"] for s in STRES if s["senaryo"] == senaryo and s["ad"] == ad)


def g(v):
    """Sayıyı gereksiz sıfırsız, virgülle yazar (8 → 8; 0,165 → 0,165)."""
    return f"{v:g}".replace(".", ",")


def arr(T, Ea):
    """70 °C'ye göre Arrhenius çarpanı."""
    import math
    return math.exp(-Ea / 8.314e-3 * (1 / (T + 273.15) - 1 / 343.15))


def ozet_kosul(r, indirgen):
    return (f"{r['T_C']:.0f} °C, {r['t_sa']:.0f} sa, {g(r['ure_M'])} M üre, {indirgen}, SDS %3 (a/h), "
            f"yün:çözelti 1:{r['flotte_mL_g']:.0f}")


ME_KOSUL = ozet_kosul(ME, f"{g(ME['indirgen_M'])} M 2-merkaptoetanol")
UREBOZ_60 = arr(ME["T_C"], 127.0)                     # önerilen sıcaklıkta üre bozunması / 70 °C
KAZANC_60_70 = 1 / arr(ME["T_C"], PAR["Ea"]["sonsal_medyan"])  # 70 °C çözünme hızı / önerilen sıcaklıktaki
URE_HIZ = (8 / 4.5) ** PAR["beta_u"]["sonsal_medyan"]   # 8 M / 4,5 M üre: çözünme hızı oranı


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
        "keratin_veri/ekstraksiyon_literatur.csv (Akdağ 2026, laboratuvarın 7 Aralık 2026 yanıtı ve 2016-2022 arası "
        "dört çalışma; ayrıntı Bölüm 4). Verim tanımı (ekip kararı, laboratuvarın kullandığıyla aynı): diyaliz ve "
        "liyofilizasyondan sonra elde edilen <b>saf kuru keratin ÷ yıkanmış kuru yün</b>. Bütün tahminler bu sürümün "
        "çıktısıdır; kendi ekstraksiyon sonuçlarınız eklendikçe değişecektir.",
        "kunye")]
ozet = [
    P("<b>Kısaca</b>"),
    Paragraph(f"<b>Laboratuvarınızın şimdiki tarifi hedefi zaten geçiyor.</b> Laboratuvar, Akdağ 2026'daki %65'in "
              f"diyaliz ve liyofilizasyon sonrası kuru tozun yıkanmış kuru yüne oranı olduğunu ve yünün overnight "
              f"(~16 sa) tamamen çözündüğünü doğruladı. Model bu tarif (70 °C, 16 sa, 4,5 M üre) için "
              f"%{AK['verim_ort']:.0f} saf keratin (tartılan toz, bağlı SDS dahil, ~%{AK['tartilan_ort']:.0f}) ve "
              f"%50'yi geçme olasılığı {yuzde(AK['P_hedef50'])} öngörüyor.", S["kutu"], bulletText="•"),
    Paragraph(f"<b>Model daha yüksek verimli bir koşul bulamadı.</b> İki yöntemde de en iyi koşullar ~%"
              f"{ek(n0(ME['verim_ort']), 'lik')} bir tavanda toplanıyor; Akdağ tarifi bu tavana 1 puandan yakın. Önerilen "
              f"koşulların kazancı verim değil, üre maruziyeti: Akdağ tarifinin {tr(ME['karb_akdag_orani'], 2)} katı "
              f"(karbamilasyon, metakrilasyonun hedefi olan aminleri bloke eden yan tepkime; Bölüm 3.3).",
              S["kutu"], bulletText="•"),
    Paragraph(f"<b>Önerilen koşul (2-ME yolu):</b> {ME_KOSUL}, pH 9,5-10. Beklenen %{ME['verim_ort']:.0f} (tek partinin %80 aralığı "
              f"%{ME['verim_P10']:.0f}-{ME['verim_P90']:.0f}); %50'yi geçme olasılığı {yuzde(ME['P_hedef50'])}, "
              f"temkinli {yuzde(ME['P_temkinli'])}. <b>Eşdeğeri (L-sistein yolu):</b> aynı koşul, "
              f"{g(CY['indirgen_M'])} M L-sistein, pH 10,5; %{CY['verim_ort']:.0f}, olasılık {yuzde(CY['P_hedef50'])}. "
              f"L-sistein 2-ME'den çok daha az zehirlidir.", S["kutu"], bulletText="•"),
    Paragraph(f"<b>Süreyi uzatmayın, SDS'yi çıkarmayın.</b> Makalede yazan 48 sa beklenen verimi "
              f"%{ek(n0(AK48['verim_ort']), 'e')} düşürür ve üre maruziyetini {AK48['karb_akdag_orani']:.0f} katına çıkarır. "
              f"SDS'siz L-sistein tarifi (Wang 2016 / Bedir 2024) ~%{ek(n0(WG['verim_ort']), 'de')} kalır.",
              S["kutu"], bulletText="•"),
    Paragraph("<b>Üre ne yapar?</b> Disülfit bağlarını kesmez (o işi 2-ME ya da L-sistein yapar); hidrojen bağlarını "
              "çözerek lifi şişirir, indirgeni lifin içine ulaştırır ve kopan zincirleri çözeltide tutar. Bedeli "
              "karbamilasyondur (Bölüm 3.2-3.3).", S["kutu"], bulletText="•"),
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
        "kütle saf keratinden biraz fazladır; model bu farkı ayrıca tahmin eder (Tablo 1'de \"tartılan kütle\")."),
      P("<b>Laboratuvarın yanıtı (7 Aralık 2026).</b> Akdağ 2026'daki %65 aynı tanımla hesaplanmış: diyaliz ve "
        "liyofilizasyondan sonraki kuru toz ÷ başlangıçtaki yıkanmış ve kurutulmuş yün. Protein oranı ölçülmediği için "
        "bu değer tartılan kütledir; içinde keratine bağlı kalan SDS de vardır. Ekstraksiyon overnight sürüyor (~16 sa; "
        "makalede 48 sa yazıyor) ve yün bu sürede tamamen çözünüyor. Önceki sürümün en büyük açık sorusu (\"%65 çözünen "
        "yün yüzdesi olabilir mi?\") böylece kapandı. Model bu üç bilgiyi de kullanır (Bölüm 4.3).")]

# ── 2. Önerilen koşullar ─────────────────────────────────────────────────────
h += [P("2. Önerilen ekstraksiyon koşulları", "h1"),
      P("Tablo 1 iki yöntemin önerilen koşullarını, karşılaştırma için de laboratuvarınızın şimdiki tarifini (Akdağ "
        "2026, 16 sa) verir. Önerilen iki koşul aynı sıcaklık, süre ve yün:çözelti oranını kullanır; fark indirgende ve "
        "pH'tadır. Üçü de aynı verim tavanındadır; aralarındaki seçim verime değil üre maruziyetine, süreye ve "
        "güvenliğe dayanır. Önce üçünü küçük ölçekte deneyip (Bölüm 7) kazananla büyük partiyi üretmeniz önerilir.")]
r10m, r10c = ME["reaktif_10g"], CY["reaktif_10g"]
t1 = [
    ["Parametre", "2-ME yolu (önerilen)", "L-sistein yolu (eşdeğer)", "Akdağ tarifi (şimdiki)", "Gerekçe (Bölüm 3)"],
    ["Yün ön işlemi", "yıkama, yağ giderme, kurutma, ≤ 5 mm kesme", "aynı", "yıkanmış, kurutulmuş",
     "Mattiello 2022, Trojanowska 2022"],
    ["Yün : çözelti", f"1 g : {ME['flotte_mL_g']:.0f} mL", f"1 g : {CY['flotte_mL_g']:.0f} mL", "1 g : 30 mL",
     "1:20 aynı indirgen/yün oranını daha az çözeltiyle verir"],
    ["Üre", f"{g(ME['ure_M'])} M", f"{g(CY['ure_M'])} M", "4,5 M (270 g / 900 mL su)",
     f"4,5-8 M arası hızı az değiştirir (8 M ~{tr(URE_HIZ, 2).rstrip('0').rstrip(',')} kat); "
     f"{ME['T_C']:.0f} °C'de yavaşlayan çözünmeyi telafi eder"],
    ["İndirgen", f"2-ME {g(ME['indirgen_M'])} M (12 mmol/g yün = 0,94 g/g)",
     f"L-sistein {g(CY['indirgen_M'])} M (3,3 mmol/g = 0,40 g/g)", "2-ME 0,41 M (12,3 mmol/g)",
     "sınanmış dozlar; model ~2 mmol/g'da doygunluk görüyor"],
    ["SDS", "%3 a/h (0,6 g / g yün)", "%3 a/h (0,6 g / g yün)", "0,96 g / g yün",
     f"SDS'siz verim ~%{ek(n0(CY0['verim_ort']), 'e')} düşüyor"],
    ["Başlangıç pH'ı", "9,5-10", "10,5, NaOH ile (Wang)", "9-10", "tiyolat oluşumu; pH > 11'de zincir kopması"],
    ["Sıcaklık, süre", f"{ME['T_C']:.0f} °C, {ME['t_sa']:.0f} sa, karıştırarak, kapalı kap",
     f"{CY['T_C']:.0f} °C, {CY['t_sa']:.0f} sa, karıştırarak, kapalı kap", "70 °C, overnight (~16 sa)",
     f"{ME['T_C']:.0f} °C'de üre bozunması 70 °C'nin ~%{ek(n0(100 * UREBOZ_60), 'i')}; çözünme ~{tr(KAZANC_60_70)} kat yavaş"],
    ["Ayırma ve saflaştırma", "süzme; 8000 rpm 15 dk 4 °C; 10-12 kDa diyaliz ≥ 3 gün; santrifüj; liyofilizasyon",
     "aynı (+ diyalizde çöken sistin santrifüjle ayrılır)", "aynı (Akdağ 2026)", "Akdağ 2026; Trojanowska 2022"],
    ["Beklenen verim (saf)", f"%{ME['verim_ort']:.0f} ({ME['verim_P10']:.0f}-{ME['verim_P90']:.0f})",
     f"%{CY['verim_ort']:.0f} ({CY['verim_P10']:.0f}-{CY['verim_P90']:.0f})",
     f"%{AK['verim_ort']:.0f} ({AK['verim_P10']:.0f}-{AK['verim_P90']:.0f})", "tek bir yeni parti; parantez: %80 aralık"],
    ["P(verim ≥ %50)", yuzde(ME["P_hedef50"], 1), yuzde(CY["P_hedef50"], 1), yuzde(AK["P_hedef50"], 1), "hedef"],
    ["P(verim ≥ %65)", yuzde(ME["P_65"]), yuzde(CY["P_65"]), yuzde(AK["P_65"]), "saf keratin olarak %65"],
    ["Temkinli P(≥ %50)", yuzde(ME["P_temkinli"]), yuzde(CY["P_temkinli"]), yuzde(AK["P_temkinli"]),
     f"yedi stres testinin en kötüsü (\"{ME['en_zayif_senaryo']}\", Bölüm 4.5)"],
    ["Beklenen çözünme", f"%{ME['cozunme_ort']:.0f}", f"%{CY['cozunme_ort']:.0f}", f"%{AK['cozunme_ort']:.0f}",
     "çözünmeyen kalıntıdan ölçülür"],
    ["Tartılan kütle (SDS dahil)", f"%{ME['tartilan_ort']:.0f}", f"%{CY['tartilan_ort']:.0f}",
     f"%{AK['tartilan_ort']:.0f} (bildirilen %65)", "protein oranı ölçülmezse tartıda görülen"],
    ["Üre maruziyeti / Akdağ", tr(ME["karb_akdag_orani"], 2), tr(CY["karb_akdag_orani"], 2), "1,00",
     "karbamilasyon için bağıl ölçü (Bölüm 3.3)"],
]
h += [tablo(t1, [74, 104, 104, 92, 119]),
      P("Tablo 1. Önerilen iki koşul ve şimdiki tarif. Tahminler sizin laboratuvarınız içindir (laboratuvar sapması "
        "Akdağ 2026'dan öğrenildi). %80 aralık: tek bir yeni ekstraksiyon partisinin %80 olasılıkla düşeceği aralık. "
        "Üre maruziyeti, üreden siyanat oluşumunun Akdağ tarifine göre bağıl miktarıdır (Bölüm 3.3).", "alt_yazi")]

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
      P(f"Tablo 2. Reçete. Akdağ 2026 aynı yün miktarı için (10 g) 300 mL çözelti, 90 g üre, 9,6 g SDS ve 9,6 g 2-ME "
        f"kullanıyordu. Önerilen 2-ME reçetesi yün başına aynı 2-ME'yi, ~%{100 * (1 - r10m['sds_g'] / 9.6):.0f} daha az "
        f"SDS'yi, üçte bir daha az çözeltiyi ve yaklaşık aynı üreyi ({tr(r10m['ure_g'], 0)} g) kullanır: çözelti az "
        f"olduğu için 8 M'lik çözelti bile toplamda Akdağ'ın 4,5 M'lik çözeltisi kadar üre içerir.", "alt_yazi")]

h += [P("2.2 Model sonuçları: süre, sıcaklık ve indirgen", "h2"),
      sekil(BURA / "sekil1_sure_sicaklik.png"),
      P("Şekil 1. Saf keratin veriminin süreyle değişimi; her çizgi bir sıcaklık (koyu = sıcak). Kesikli bölümlerde "
        "üre maruziyeti Akdağ tarifini (4,5 M, 70 °C, 16 sa) aşar (öneri bölgesinin dışı). Sıcak eğriler erken yükselir "
        "ama uzun ısıtmada düşer: kırılan zincirler diyalizde kaybolur. Boş işaretler literatür değerleridir ve "
        "bildirildiği gibi çizildi: başka laboratuvarlarda, bazen başka koşul ve tanımla ölçüldüler; model onları bu "
        "farkları hesaba katarak kullanır. Akdağ noktası tartılan tozdur (bağlı SDS dahil); saf keratin olarak modelin "
        "tahmini ~%" + f"{AK['verim_ort']:.0f}" + ".", "alt_yazi"),
      sekil(BURA / "sekil2_sistein_sds.png"),
      P("Şekil 2. L-sistein dozu ve SDS. Verim ~2 mmol/g'dan sonra artmıyor; SDS'siz eğri ~25 puan aşağıda. Önerilen doz "
        "(3,3 mmol/g) doygunluğun iyice içinde kalır.", "alt_yazi"),
      sekil(BURA / "sekil3_karsilastirma.png"),
      P("Şekil 3. Bilinen tarifler ve önerilen koşullar, sizin laboratuvarınız için beklenen saf keratin verimi. "
        "Mavi: önerilen. Kesikli çizgi: %50 hedefi. Laboratuvarınızın şimdiki tarifi (Akdağ, 16 sa) önerilenlerle "
        "aynı düzeyde; aynı tarifin 48 ve 8 saatlik hâlleri daha düşük.", "alt_yazi")]


def egri(m, T, t):
    e = next(e for e in J["egriler"] if e["yontem"] == m and e["T_C"] == T)
    return e["ort"][e["t"].index(float(t))]

# ── 3. Neden bu değerler ─────────────────────────────────────────────────────
import math as _m
KD = PAR["kd70"]["sonsal_medyan"]
BU = PAR["beta_u"]
ESD_65 = next((r for r in J["ilk15"]["2ME"] if r["T_C"] == 65 and r["ure_M"] == 4.5 and r["esdeger"]), None)
h += [P("3. Her parametre neden bu değerde", "h1"),
      P(f"3.1 Sıcaklık ve süre: {ME['T_C']:.0f} °C, {ME['t_sa']:.0f} sa (ya da 70 °C, 16 sa)", "h2"),
      P(f"Çözünme hızı sıcaklıkla artar. Model, verinin desteğiyle, çözünmenin aktivasyon enerjisini ~"
        f"{PAR['Ea']['sonsal_medyan']:.0f} kJ/mol buldu: {ME['T_C']:.0f} °C'den 70 °C'ye çıkmak çözünmeyi "
        f"~{tr(KAZANC_60_70)} kat hızlandırır. 70 °C'de yün ~16 sa'te çözünür; laboratuvarınızın gözlemi de bu "
        f"(önerilen reçeteyle 70 °C, 16 sa: %{egri('2ME', 70, 16):.0f}). <b>Daha uzun ısıtma verim getirmez, "
        f"kaybettirir:</b> kırılan zincirler diyalizde gider. Model bu kaybı 70 °C'de saatte ~%{tr(100 * KD)} olarak "
        f"öğrendi; aynı reçeteyle 48 sa'te verim %{ek(n0(egri('2ME', 70, 48)), 'e')} iner. Bu yüzden makalede yazan 48 sa "
        f"önerilmez. {ME['T_C']:.0f} °C'de aynı tavana ~{ME['t_sa']:.0f} sa'te ulaşılır "
        f"(%{egri('2ME', ME['T_C'], ME['t_sa']):.0f}); bu sıcaklıkta üre bozunması 70 °C'nin ~%{ek(n0(100 * UREBOZ_60), 'i')} "
        f"olduğundan, süre uzasa da toplam üre maruziyeti Akdağ tarifinin {tr(ME['karb_akdag_orani'], 2)} katına "
        f"iner. 75 °C süreyi kısaltır, ama hem kayıp hem üre bozunması hızlanır (aynı reçeteyle 24 sa'te "
        f"%{egri('2ME', 75, 24):.0f}). 50 °C çok yavaştır (Ramya 2020: 12 sa'te %26; model 24 sa'te "
        f"%{egri('2ME', 50, 24):.0f})."),
      P("3.2 Üre ne işe yarar?", "h2"),
      P("Yünü bir arada tutan iki tür bağ vardır. <b>Disülfit köprüleri</b> (sistin, kovalent) zincirleri birbirine "
        "kilitler; bunları indirgen (2-ME ya da L-sistein) keser. <b>Hidrojen bağları ve hidrofobik etkileşimler</b> "
        "(kovalent olmayan) sarmalları ve zincirlerin sıkı paketini korur; bunları üre çözer. Üre disülfit bağlarını "
        "kesmez. İkisi birlikte gerekir: yalnız üreyle yün pek çözünmez, çünkü S–S kilitleri durur; yalnız indirgenle "
        "tepkime lifin yüzeyinde kalır ve kesilen zincirler topaklanır. 6-8 M üre üç iş görür:"),
      madde("<b>Lifi şişirir, indirgene yol açar.</b> Hidrojen bağları kopunca sıkı paketli lif gevşer; su ve indirgen "
            "lifin içindeki disülfitlere ulaşır. Modelde bu, çözünme hızının üre derişimine bağlı olmasıyla temsil "
            "edilir: hız, (üre/8)<super>β</super> ile orantılıdır."),
      madde("<b>Zincirleri açık ve çözünmüş tutar (denatüran).</b> Disülfitler kesilince zincirlerin su sevmeyen "
            "bölgeleri açığa çıkar; üre olmasa zincirler birbirine yapışıp çöker. Üre hem protein omurgasıyla hidrojen "
            "bağı kurar hem de su sevmeyen yan zincirleri sudan daha iyi sarar."),
      madde("<b>Yeniden birleşmeyi zorlaştırır.</b> Zincirler ayrık kaldığı için serbest tiyoller (–SH) yeniden "
            "disülfit kurmak üzere kolay buluşamaz. Asıl koruma yine indirgen fazlasından gelir."),
      P("<b>SDS</b> bu işi tamamlar: zincirlere eksi yük verir, zincirler birbirini iter; diyalizde üre uzaklaşırken de "
        "keratini çözeltide tutar (Bölüm 3.5). <b>Yüksek pH</b> ürenin işini kısmen görebilir, çünkü lifi kendisi "
        "şişirir: Yalçın ve Top 2024'te Na<sub>2</sub>S ile (pH ~11) 8 M üre eklemek verimi artırmadı (%44 → %42); "
        "Zhang 2022'de üresiz L-sistein pH 12'de %56 verdi. Ama pH 12-14 zincirleri parçalar (Demiray 2025: 6-8 kDa); "
        "KerMA için uygun değil. Bu belgedeki pH 9,5-10,5 yollarında üre gereklidir."),
      P(f"<b>Ne kadar üre?</b> Literatür çalışmalarının hemen hepsi 8 M kullandığı için önceki sürümde ürenin hıza "
        f"etkisi (β) neredeyse yalnız varsayıma dayanıyordu. Laboratuvarınızın \"yün 4,5 M ürede, 70 °C'de 16 sa'te "
        f"tamamen çözünüyor\" bilgisi bunu değiştirdi: β'nın %80 aralığı {tr(BU['oncul_P10'], 2)}-"
        f"{ek(tr(BU['oncul_P90'], 2), 'den')} {tr(BU['sonsal_P10'], 2)}-{ek(tr(BU['sonsal_P90'], 2), 'e')} indi (medyan "
        f"{tr(BU['sonsal_medyan'], 2)}). Yani derişim hızı sanıldığından az etkiliyor: 8 M, 4,5 M'den yalnız "
        f"~{tr(URE_HIZ, 2)} kat hızlı çözer. Önerilen koşulda 8 M'nin seçilmesinin nedeni, {ME['T_C']:.0f} °C'de "
        f"yavaşlayan çözünmeyi biraz telafi etmesidir."
        + (f" 65 °C, 24 sa, 4,5 M üre de eşdeğer sonuç verir (%{ESD_65['verim_ort']:.0f}; üre maruziyeti "
           f"{tr(ESD_65['karb_akdag_orani'], 2)}). Yalnız üre maruziyeti biraz daha yüksek olduğu için ikinci sıradadır."
           if ESD_65 else "")),
      P("<b>Pratik notlar.</b>"),
      madde("Üre çözeltisini kullanacağınız gün taze hazırlayın: bekleyen ya da önceden ısıtılmış çözeltide siyanat "
            "birikir."),
      madde("Derişimi son hacme göre ayarlayın. 8 M için litrede ~480 g üre gerekir ve üre çözünürken hacmi belirgin "
            "artırır (çözelti de soğur). Akdağ tarifindeki 270 g üre / 900 mL su, son hacimde ~4,1 M eder (suya göre "
            "5,0 mol/kg); modelde ikisinin ortası, 4,5 M alındı."),
      madde(f"Diyalizde üre uzaklaştıkça keratinin bir kısmı torbada çökebilir. Bu, modeldeki geri kazanım kaybının "
            f"(q: çözünenin ~%{ek(n0(100 * (1 - PAR['q']['sonsal_medyan'])), 'i')} diyaliz ve liyofilizasyonda kaybolur) bir "
            f"parçasıdır; 10-12 kDa zardan geçen küçük matris proteinleri de buna girer."),
      P("3.3 Ürenin bedeli: karbamilasyon", "h2"),
      P(f"Isıtılan üre yavaşça amonyum siyanata bozunur. Siyanat keratinin lizin aminlerine ve N-uçlarına bağlanır "
        f"(karbamilasyon). Bu aminler metakrilasyonun hedefidir; bloke olanlar MAA ile tepkimeye giremez. Yünde lizin "
        f"zaten azdır (amino asitlerin yaklaşık %3'ü), bu yüzden her kayıp önemlidir. 8 M ürede amin karbamilasyonu "
        f"proteomik örnek hazırlığında bile gözlenmiş ve sıcaklıkla hızlandığı bildirilmiştir (PubMed kaydına göre "
        f"Kollipara ve Zahedi 2013). Üreden siyanat oluşumunun aktivasyon enerjisi ~119-136 kJ/mol'dür: 5 °C'lik artış "
        f"bozunmayı ~1,9 kat, 10 °C'lik artış ~3,8 kat hızlandırır."),
      P(f"Model bu yüzden bir <b>üre maruziyeti</b> ölçüsü kullanır: üre (M) × süre (sa) × sıcaklık çarpanı (70 °C = 1). "
        f"Öneri bölgesi laboratuvarınızın tarifiyle sınırlıdır: 4,5 M × 16 sa × 1 = {CI_AK:.0f}. Akdağ'ın keratini "
        f"KerMA'ya dönüştürülebildiğine göre bu maruziyet en azından kabul edilebilir. Önerilen koşulların "
        f"maruziyeti bunun {tr(ME['karb_akdag_orani'], 2)} katıdır; makalede yazan 48 sa ise {AK48['karb_akdag_orani']:.0f} katıdır. "
        f"Bu bir hesaptır, ölçüm değildir: ham keratinin serbest amin içeriği (TNBS) her partide ölçülmeli ve "
        f"karşılaştırılmalı (Bölüm 7). Proteomikte amonyum içeren tamponların üredeki karbamilasyonu azalttığı "
        f"gösterilmiştir (PubMed kaydına göre Sun ve ark. 2014); keratin ekstraksiyonunda sınanmadığı için öneriye "
        f"eklenmedi."),
      P("3.4 İndirgen miktarı", "h2"),
      P(f"Yünde gram başına ~0,5 mmol disülfit bağı vardır. Model, eldeki verilerden indirgemenin ~2 mmol tiyol / g yün "
        f"civarında doyduğunu öğrendi (Trojanowska 2022'de yalnız 0,83 mmol/g sistein bile %56 verdi). Yine de "
        f"öneriler literatürde sınanmış dozların altına inmez: 2-ME için Akdağ'ın dozu (12 mmol/g), L-sistein için "
        f"Wang'ın dozu (3,3 mmol/g). Doz etkisi yalnız sistein verisinden öğrenildi. 2-ME'nin pKa'sı (9,6) sisteininkinden "
        f"(8,3) yüksektir; pH 9,5'te 2-ME'nin ancak yarısı, pH 10'da ~%70'i etkin tiyolat hâlindedir. Model iki "
        f"indirgeni yalnız doz üzerinden ayırır; dozlar doygunlukta olduğu için iki yolun tahmini aynı çıkar."),
      P("3.5 SDS: en büyük tek etki", "h2"),
      P(f"SDS çözünen keratini diyaliz sırasında çözeltide tutar, zincirlerin topaklanıp yeniden disülfit bağı kurmasını "
        f"engeller. Trojanowska 2022'de SDS verimi neredeyse iki katına çıkardı; model SDS'siz geri kazanımı "
        f"%{100 * PAR['s0']['sonsal_medyan']:.0f} olarak öğrendi. Bu yüzden Wang/Bedir tarifinin (SDS'siz) saf keratin "
        f"verimi yalnız %{WG['verim_ort']:.0f} öngörülüyor; o makaledeki %72 çözünen yündür, saf verim değil. "
        f"SDS'nin bedeli: keratine bağlı SDS tartıya girer (model: saf keratin kütlesine oranla ~%{100 * PAR['f_sds']['sonsal_medyan']:.0f}, "
        f"en çok ~%{100 * PAR['f_sds']['sonsal_P90']:.0f}) ve hücre canlılığını etkileyebilir. Diyaliz uzun "
        f"tutulmalı, protein oranı ölçülmeli. Doz (0,6 g / g yün, %3 a/h) Akdağ'ın derişimine (%3,2) yakındır; doz-yanıt "
        f"modellenmedi."),
      P("3.6 pH, yün:çözelti oranı ve ön işlem", "h2"),
      P("Tiyoller yalnız tiyolat (-S<super>−</super>) hâlinde disülfiti kırar; bu yüzden pH 9,5-10,5 seçildi. pH 11-12'nin üstünde "
        "peptit bağları da kırılmaya başlar (Demiray 2025: pH 12-14'te 6-8 kDa); amin karbamilasyonu da bazik ortamda "
        "hızlanır. 1:20 oranı yaygın kullanılır ve aynı indirgen/yün oranını daha az çözeltiyle sağlar. Yağı alınmamış "
        "yünde reaktifler lifin içine zor girer ve tartı yanlış olur; yıkama, yağ giderme ve kesme modellenmedi ama "
        "önerilir. pH, oran ve ön işlem modelde değişken değildir: değerleri literatürden sabit alındı.")]

# ── 4. Model ─────────────────────────────────────────────────────────────────
h += [P("4. Hangi modeli eğittik?", "h1"),
      P("4.1 Kısaca", "h2"),
      P("Bu bir sinir ağı değil. KerMA modelindeki gibi bir Gauss süreci regresyonu (GSR) da tek başına kullanılamadı: "
        "iki yöntem için yalnız 7 gözlem var (6'sı yayımlanmış, 1'i laboratuvarınızın yanıtı) ve bunlar dört "
        "laboratuvardan geliyor. Bu kadar az veriyle "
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
      numara(2, "Her set, 7 gözlemi ne kadar iyi açıkladığına göre puanlanır (olabilirlik). Her laboratuvarın kendi "
                "sapması vardır ve bu sapma ayrı tutulur. Gözlemin türü (çözünme mi, kuru kütle mi; SDS tartıya giriyor "
                "mu; bir sayı mı yoksa yalnız bir sınır mı) hesaba katılır."),
      numara(3, f"Puanlar üç turda uyarlanır (uyarlamalı önem örneklemesi); sonunda 4.000 akla yatkın set kalır. Etkin "
                f"örnek sayısı {J['ess']:,.0f}.".replace(",", ".")),
      numara(4, "Her koşulun verimi 4.000 setle ayrı ayrı hesaplanır. Bundan ortalama, %80 aralık ve %50'yi geçme "
                "olasılığı çıkar."),
      numara(5, f"Sizin laboratuvarınızın sapması Akdağ 2026'dan öğrenilir: {tr(B['ort'])} ± {tr(B['sd'])} puan "
                f"(küçük: laboratuvarınız literatürün tahmin ettiği düzeyde çalışıyor)."),
      numara(6, f"Arama: yaklaşık 3.600 koşul (sıcaklık, süre, üre, indirgen, oran, SDS) taranır. Öneri bölgesi dört "
                f"koşulla sınırlıdır: T ≤ 75 °C, süre ≤ 24 sa, üre maruziyeti ≤ Akdağ tarifi ({CI_AK:.0f}), indirgen "
                f"≥ sınanmış doz. Beklenen verimi en iyiye 1 puandan yakın koşullar eşdeğer sayılır; bunlardan üre "
                f"maruziyeti en düşük, süresi en kısa ve reaktifi en az olan seçilir."),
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
    t3.append([{"rho0": "ρ0", "beta_u": "β", "sig_lab": "σ_lab", "f_sds": "f_SDS"}.get(k, k), anlam[k], f"{g3(d['oncul_medyan'])} [{g3(d['oncul_P10'])}-{g3(d['oncul_P90'])}]",
               f"{g3(d['sonsal_medyan'])} [{g3(d['sonsal_P10'])}-{g3(d['sonsal_P90'])}]",
               f"%{max(0, 100 * d['daralma']):.0f}"])
h += [P("4.2 Veriler neyi öğretti, neyi öğretemedi", "h2"),
      tablo(t3, [50, 146, 108, 108, 81]),
      P("Tablo 3. Öncül ve sonsal. Daralma: %80 aralığın ne kadar küçüldüğü (%0 = veri bilgi vermedi). Veriler "
        "indirgeme doygunluğunu, çözünme hızını, aktivasyon enerjisini, SDS etkisini ve (laboratuvarınızın tam "
        "çözünme bilgisiyle) üre etkisini kısmen öğretti. Dmax ile uzun ısıtmadaki kaybın hızı ve sıcaklık duyarlılığı "
        "ise neredeyse yalnız öncüle dayanıyor; bunlar sizin deneylerinizle öğrenilecek.", "alt_yazi"),
      P("<b>Parametrelerin anlamı ve öncüllerin gerekçesi.</b> Her parametre için: ne anlama geldiği, neden o "
        "öncülle başladığı ve verinin ne söylediği.")]


def pa(k, d=2):
    p = PAR[k]
    return f"{tr(p['oncul_medyan'], d)} → {tr(p['sonsal_medyan'], d)} [%80: {tr(p['sonsal_P10'], d)}-{tr(p['sonsal_P90'], d)}]"


_kd = PAR["kd70"]["sonsal_medyan"]
_fs = PAR["f_sds"]["sonsal_medyan"]
h += [
    madde(f"<b>Dmax, çözünebilen en büyük kesir</b> ({pa('Dmax')}). Yünün ~%95'i keratindir (Banasaz 2024), ama "
          f"kütikül ve hücre zarı kısmı zor çözünür; çok güçlü yöntemler (DES, alt kritik su) bile %90-94 çözüyor "
          f"(Okoro 2022, Verdnik 2021). Veri çok az bilgi verdi."),
    madde(f"<b>q, diyaliz ve liyofilizasyon geri kazanımı</b> ({pa('q')}). Çözünen keratinin saflaştırmadan sağ çıkan "
          f"kesri. Öncül Zhang 2022'den: verim / çözünme = 56 / 67,8 = 0,83. Kayıplar: 10-12 kDa zardan geçen küçük "
          f"proteinler, diyalizde çöken keratin, santrifüj artıkları."),
    madde(f"<b>s0, SDS'siz geri kazanım çarpanı</b> ({pa('s0')}). SDS yoksa verim bu sayıyla çarpılır. Öncül "
          f"Trojanowska 2022'den: SDS verimi \"neredeyse iki katına\" çıkardı."),
    madde(f"<b>ρ0, indirgeme doygunluk ölçeği</b> ({pa('rho0')}). Tiyol / disülfit oranı bunun ~3 katına çıkınca "
          f"indirgeme %95 tamamlanır. Öncül 2: tiyol-disülfit değişimi en az 2:1 ister. Veri bunu en çok daraltan "
          f"parametredir: indirgeme ~2 mmol tiyol / g yünde doyuyor."),
    madde(f"<b>k70, çözünme hızı</b> (70 °C, 8 M üre; 1/sa; {pa('k70')}). 1/k70 saatte çözünebilir kısmın ~%63'ü "
          f"çözünür. Öncül 0,2 (~5 sa). Veriden sonra ~{1 / PAR['k70']['sonsal_medyan']:.0f} sa."),
    madde(f"<b>Ea, çözünmenin aktivasyon enerjisi</b> (kJ/mol; {pa('Ea', 0)}). Sıcaklık duyarlılığı. Öncül 70 ± 25: "
          f"yünün DTT ile indirgenmesinde difüzyon denetiminde ~56, kimyasal denetimde ~105 kJ/mol ölçülmüş. "
          f"Sonsal: 60 °C'den 70 °C'ye çıkmak çözünmeyi ~{tr(KAZANC_60_70)} kat hızlandırır."),
    madde(f"<b>β, üre derişiminin etkisi</b> ({pa('beta_u')}). Hız, (üre/8)<super>β</super> ile orantılıdır. Öncül geniş tutuldu "
          f"(0,8 ± 0,5, 0'ın altı yok): Yalçın ve Top 2024'te Na<sub>2</sub>S ile üre etkisizdi. Laboratuvarınızın "
          f"tam çözünme bilgisi β'yı küçülttü (Bölüm 3.2)."),
    madde(f"<b>kd70, uzun ısıtmada kayıp hızı</b> (70 °C, 1/sa; {pa('kd70', 4)}). Zincirlerin kırılıp diyalizde "
          f"kaybolma hızı. Öncül 0,003 (48 sa'te ~%13 kayıp). Sonsal: 70 °C'de 16 sa'te ~%{100 * (1 - _m.exp(-_kd * 16)):.0f}, "
          f"48 sa'te ~%{100 * (1 - _m.exp(-_kd * 48)):.0f} kayıp. Veri az bilgi verdi."),
    madde(f"<b>Ea_d, kaybın aktivasyon enerjisi</b> (kJ/mol; {pa('Ea_d', 0)}). Öncül 100 ± 20 (peptit bağı "
          f"hidrolizi düzeyi). Veri bilgi vermedi."),
    madde(f"<b>f_SDS, tartıdaki bağlı SDS</b> ({pa('f_sds')}). Tartılan toz = saf keratin × (1 + f_SDS). Denatüre "
          f"proteinler gram başına 1,4 g'a kadar SDS bağlar (Reynolds ve Tanford 1970); diyaliz serbest SDS'yi alır, "
          f"bağlıyı tam alamaz. Sonsal: tartılan tozun ~%{ek(n0(100 * _fs / (1 + _fs)), 'i')} SDS."),
    madde(f"<b>σ_lab, laboratuvarlar arası fark</b> (puan; {pa('sig_lab', 1)}). Aynı koşulda bile laboratuvarlar ve "
          f"yünler arasında beklenen tipik fark. Sizin laboratuvarınızın kendi farkı (b_MAR) bundan ayrı öğrenilir: "
          f"{tr(B['ort'])} ± {tr(B['sd'])} puan."),
]

lit = {r["kod"]: r for r in J["literatur"]}
t4 = [["Kod", "Kaynak", "Yöntem ve koşul", "Ölçülen", "Okuma"]]
for kod in ["E01", "E01b", "E02", "E03", "E04", "E05", "E07"]:
    r = lit[kod]
    yontem = "üre + SDS + 2-ME" if r["yontem"] == "2ME" else "üre + L-sistein"
    sds = "SDS'li" if float(r["sds"] or 0) > 0 else "SDS'siz"
    kosul = (f"{yontem}, {sds}; {tr(float(r['ure_M']), 1)} M üre, indirgen {tr(float(r['indirgen_mmol_g']), 1)} mmol/g; "
             f"{float(r['T_C']):.0f} °C, {float(r['t_sa']):g} sa")
    olc = {"kuru": "kuru kütle", "cozunme": "çözünme", "cozunme_alt": "çözünme, alt sınır",
           "ust_sinir": "üst sınır"}[r["olcum"]]
    deger = {"ust_sinir": f"&lt; %{float(r['deger_yuzde']):.0f}", "cozunme_alt": f"≥ %{float(r['deger_yuzde']):.0f}"}.get(
        r["olcum"], f"%{tr(float(r['deger_yuzde']))}")
    t4.append([kod, r["kaynak"], kosul, f"{deger} · {olc}", r["okuma"]])
h += [P("4.3 Eğitim verisi", "h2"),
      tablo(t4, [26, 100, 190, 92, 85]),
      P("Tablo 4. Modele giren yedi gözlem. E01'in tanımı ve süresi laboratuvarın 7 Aralık 2026 yanıtından: kuru toz ÷ "
        "yıkanmış kuru yün, overnight (~16 sa; makalede 48 sa yazıyor, bu bir stres testidir). E01b, laboratuvarın "
        "\"yün tamamen çözünüyor\" bilgisidir: gözle görülen tam çözünme, kütikül kalıntısı santrifüjde ayrıldığı için "
        "\"çözünen yün ≥ %85\" alt sınırı olarak girdi (yumuşak sınır, SD 5). Trojanowska 2022'nin üç gözlemi aynı "
        "laboratuvardandır ve sapmayı paylaşır. E03'ün değeri şekil okunamadığı için metindeki \"neredeyse iki katı\" "
        "ifadesinden alındı (SD 5). E04 bir üst sınırdır: metne göre en yüksek verim sülfitolizdeydi (%63).",
        "alt_yazi")]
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
      P(f"Tablo 6. {sum(r['aralikta'] for r in J['loo'])} / {len(J['loo'])} gözlem %90 aralıkta. Sapmaların yönü karışık "
        f"({sum(r['z'] > 0 for r in J['loo'])} gözlem tahminden yüksek, {sum(r['z'] < 0 for r in J['loo'])} gözlem düşük): "
        f"sistematik bir eğilim görünmüyor. Aralıklar geniş, çünkü her gözlem başka bir laboratuvardan geliyor ve "
        f"dışarıda bırakıldığında o laboratuvarın sapması bilinmiyor. Sınır gözlemleri (E01b, E04) sayı olmadığı için "
        f"bu testte yok.", "alt_yazi")]

senaryolar = ["Yamauchi dahil", "Akdağ 48 sa", "Tam çözünme bilgisi yok", "Akdağ yok", "SDS fazlası yüksek",
              "yavaş çözünme", "kayıp ×3"]
acik = {s["senaryo"]: s["aciklama"] for s in STRES}
t7 = [["Senaryo", "Ne değişiyor", "2-ME", "L-sistein", "Akdağ tarifi (16 sa)"]]
t7.append(["Temel model", "", yuzde(ME["P_hedef50"]), yuzde(CY["P_hedef50"]), yuzde(AK["P_hedef50"])])
for s in senaryolar:
    t7.append([s, acik[s], yuzde(stres_P(s, ME["ad"])), yuzde(stres_P(s, CY["ad"])), yuzde(stres_P(s, AK["ad"]))])
h += [P("4.5 Stres testleri", "h2"),
      P("Bilinmeyenlerde temkinli olmak için model yedi senaryoda yeniden eğitildi. Tablo 7, her senaryoda %50'yi geçme "
        "olasılığını gösterir. Temkinli güven, hepsinin en düşüğüdür."),
      tablo(t7, [80, 248, 55, 55, 55]),
      P(f"Tablo 7. Stres testleri. Önceki sürümdeki \"Akdağ'ın %65'i çözünme yüzdesi olabilir\" senaryosu "
        f"laboratuvarın yanıtıyla kapandı ve çıkarıldı (o senaryoda olasılık ~%40'a düşüyordu). En zayıf senaryo "
        f"\"{ME['en_zayif_senaryo']}\": laboratuvarınızın iki bilgisi hiç kullanılmasa bile önerilen koşulların "
        f"olasılığı {yuzde(ME['P_temkinli'])}. Laboratuvarınızın verileri en değerli bilgidir; ilk taramayla (Bölüm 7) "
        f"bu fark kapanır.", "alt_yazi")]

# ── 5. Tek parti ─────────────────────────────────────────────────────────────
t8 = [["Kalem", "Hesap", "Miktar"],
      ["KerMA ilk tur", "deney kayıt dosyası: 24 sentez (5 koşul × 3, 3 sahte sentez, 6 isteğe bağlı) × 2,5 g",
       f"{ILK_TUR:.0f} g"],
      ["İki Bayesçi optimizasyon turu", "2 tur × 12 sentez (4 koşul × 3) × 2,5 g", f"{BO_TUR:.0f} g"],
      ["Analiz ve yedek", "%10", f"{TOPLAM - ILK_TUR - BO_TUR:.0f} g"],
      ["Toplam keratin", "", f"<b>{TOPLAM} g</b>"],
      ["Yıkanmış kuru yün", f"toplam ÷ kötümser verim (%{P10:.0f}, %80 aralığın alt ucu)", f"<b>~{YUN_YUVARLAK} g</b>"],
      ["Çözelti (1:20)", "", f"{tr(V_L)} L"],
      ["2-ME yolu reaktifleri", f"{g(ME['ure_M'])} M üre; {g(ME['indirgen_M'])} M 2-ME; SDS 0,6 g/g",
       f"üre {tr(V_L * ME['ure_M'] * 60.06 / 1000, 2)} kg; 2-ME {V_L * ME['indirgen_M'] * 78.13:.0f} g "
       f"({V_L * ME['indirgen_M'] * 78.13 / 1.114:.0f} mL); SDS {0.6 * YUN_YUVARLAK:.0f} g"],
      ["L-sistein yolu reaktifleri", f"{g(CY['ure_M'])} M üre; {g(CY['indirgen_M'])} M L-sistein; SDS 0,6 g/g",
       f"üre {tr(V_L * CY['ure_M'] * 60.06 / 1000, 2)} kg; L-sistein {V_L * CY['indirgen_M'] * 121.16:.0f} g; "
       f"SDS {0.6 * YUN_YUVARLAK:.0f} g"],
      ["Akdağ tarifiyle yapılırsa", "4,5 M üre; 0,41 M 2-ME; SDS 0,96 g/g; 1:30, 70 °C, 16 sa",
       f"çözelti {tr(YUN_YUVARLAK * 30 / 1000)} L; üre {tr(YUN_YUVARLAK * 9 / 1000, 2)} kg; "
       f"2-ME {0.96 * YUN_YUVARLAK:.0f} g; SDS {0.96 * YUN_YUVARLAK:.0f} g"]]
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
      numara(5, f"<b>Ekstraksiyon:</b> Yünü çözeltiye ekleyin (1 g : {ME['flotte_mL_g']:.0f} mL). Kapalı kapta, "
                f"{ME['T_C']:.0f} °C'de, sürekli karıştırarak {ME['t_sa']:.0f} sa bekletin (Akdağ tarifinde 70 °C, "
                f"~16 sa). Süreyi uzatmayın: uzun ısıtmada verim düşer. Bitiş pH'ını kaydedin."),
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
        ("T1", AK, "Laboratuvarınızın şimdiki tarifi: tekrarlanabilirliği ve laboratuvar sapmasını ölçer"),
        ("T2", ME, "Önerilen 2-ME koşulu"),
        ("T3", CY, "Önerilen L-sistein koşulu"),
        ("T4", CY0, "SDS etkisini sınar (modelin en büyük iddiası); SDS'siz ürün hücre uyumu için cazip"),
        ("T5", ST, "Kinetiği sınar: T1'le yalnız süre farklı. 8 sa yetiyorsa üretim ve üre maruziyeti yarıya iner")]:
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
      P(f"Tablo 9. İlk tarama. Model tahminleri, tek partinin %80 aralığıyla. T1, T2 ve T3'ün serbest amin "
        f"içeriklerini (TNBS) de karşılaştırın: model, T2/T3'te üre maruziyetinin T1'in "
        f"{tr(ME['karb_akdag_orani'], 2)} katı, T5'te {tr(ST['karb_akdag_orani'], 2)} katı olduğunu hesaplıyor. "
        f"Bu fark ölçülebilir bir amin farkına dönüşüyor mu, tarama bunu gösterecek.", "alt_yazi"),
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
      madde("T1, T2 ve T3'ten iki tekrarda da %50'yi geçen ve SDS-PAGE'de 40-60 kDa bantlarını koruyanlar aday olur. "
            "Adaylardan serbest amin içeriği en yüksek olan seçilir."),
      madde("Amin içerikleri yakınsa (fark %10'dan az), <b>T1 (şimdiki tarif) seçilir</b>: kanıtlanmış tariftir, 16 sa "
            "ile en kısa olanıdır ve KerMA için önerilen beş MAA koşulu Akdağ'ın 2-ME keratinine göre hesaplandı. "
            "T2/T3'ün üstünlüğü yalnız amin içeriği belirgin yüksekse gerçektir."),
      madde("T5 (8 sa) da %50'yi geçer ve amin içeriği T1'den yüksekse, büyük parti 8 saatle üretilebilir."),
      madde("T4 (SDS'siz) %50'yi geçerse model yanılmış demektir: SDS'siz yol hem daha saf hem hücreler için daha "
            "güvenli olduğundan ciddiyetle değerlendirilmeli."),
      madde("Hiçbiri %50'yi geçmezse modeli sonuçlarla güncelleyin ve yeni önerileri deneyin (ikinci tur). Bu durumda "
            "yöntem dışı seçenekler de tartışılabilir: sülfitoliz (Trojanowska 2022: %63), üresiz L-sistein (Zhang "
            "2022: pH 12, 25 °C'de %56). Bunlar şu an modelin kapsamında değil."),
      madde("Büyük partiye geçmeden önce en az bir koşul iki tekrarda hedefi sağlamalı.")]

# ── 8. Sınırlılıklar ─────────────────────────────────────────────────────────
h += [P("8. Sınırlılıklar", "h1"),
      madde("<b>Az veri.</b> Model 7 gözleme dayanıyor ve bunlar dört laboratuvardan geliyor. Sizin laboratuvarınızdan "
            "tek verim noktası (Akdağ 2026, %65) ve bir çözünme bilgisi var; tanımları laboratuvarın yanıtıyla "
            "netleşti."),
      madde("<b>Süre çelişkisi.</b> Makalede 48 sa, laboratuvarın yanıtında overnight (~16 sa) yazıyor. Model "
            "laboratuvarın yanıtını kullanıyor; \"overnight\" 14-18 sa arası olabilir. 48 sa bir stres testi olarak "
            "hesaplandı (Tablo 7). İlk taramada süreleri saatiyle kaydedin."),
      madde("<b>Tanım farkları.</b> Kaynaklar verimi farklı ölçüyor. Wang 2016 çözünme bildiriyor; SDS'li gravimetrik "
            "ölçümler bağlı SDS'yi de tartıyor. Model bunları ayrı terimlerle karşılıyor, ama terimlerin değerleri "
            "kısmen öncüle dayanıyor."),
      madde("<b>Veriden değil öncülden gelenler.</b> Dmax, uzun ısıtmadaki kaybın hızı ve sıcaklık duyarlılığı büyük "
            "ölçüde öncüle dayanıyor; üre derişiminin etkisi kısmen öğrenildi. Önerilen koşul ile Akdağ tarifi "
            "arasındaki tercih verimden değil, üre maruziyetinden geliyor; bunun pratikte önemli olup olmadığını "
            "serbest amin ölçümü gösterecek."),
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
    ("Denatüran (kaotrop)", "üre gibi, proteinin kovalent olmayan bağlarını (hidrojen bağı, hidrofobik etkileşim) "
                            "çözerek zincirleri açan madde; kovalent disülfit bağlarını kesmez"),
    ("Disülfit köprüsü", "iki sistein arasındaki S–S bağı; keratin zincirlerini birbirine kilitler"),
    ("Siyanat", "ısıtılan ürenin yavaşça bozunmasıyla oluşan iyon (OCN<super>−</super>); karbamilasyonun nedeni"),
    ("Karbamilasyon", "siyanatın aminlere bağlanması; metakrilasyonun hedefi olan aminleri bloke eder"),
    ("Üre maruziyeti", "üre (M) × süre (sa) × sıcaklık çarpanı (70 °C = 1); Akdağ tarifi = " + f"{CI_AK:.0f}"),
    ("Öncül / sonsal", "bir parametre için veriden önceki ve sonraki olası değerler aralığı"),
    ("Olabilirlik", "bir parametre setinin gözlenen verileri ne kadar iyi açıkladığının ölçüsü"),
    ("Önem örneklemesi", "çok sayıda parametre setini olabilirliğe göre ağırlıklandırıp yeniden örnekleme"),
    ("Laboratuvar sapması", "bir laboratuvarın (ve yününün) bütün koşullarda ortak, sabit farkı (puan)"),
    ("%80 aralık", "tek bir yeni partinin %80 olasılıkla düşeceği verim aralığı"),
    ("P(≥ %50)", "tek bir yeni partinin %50 verimi geçme olasılığı"),
    ("Temkinli güven", "yedi stres testinde bulunan en düşük P(≥ %50)"),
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
