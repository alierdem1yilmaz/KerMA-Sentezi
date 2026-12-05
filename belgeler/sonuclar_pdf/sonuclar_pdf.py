"""Sonuçlar.pdf: KerMA model tahminleri, koşulların tartılması ve laboratuvar planı.
Sayılar sonuc_verileri.json'dan (kerma_model.py çıktısı) okunur; reçete değerleri yuvarlak MAA miktarlarından hesaplanır.
Sıra: (1) .venv/bin/python sonuc_verileri.py  (2) .venv/bin/python sekiller.py (matplotlib)
      (3) reportlab kurulu bir python ile: python sonuclar_pdf.py  → repo kökünde Sonuçlar.pdf
Yazı tipi: macOS Arial (Türkçe karakterler için).
"""
import json
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

BURA = Path(__file__).parent
V = json.loads((BURA / "sonuc_verileri.json").read_text())
CIKTI = Path(sys.argv[1]) if len(sys.argv) > 1 else BURA.parents[1] / "Sonuçlar.pdf"

# ── Yazı tipi ve renkler ──────────────────────────────────────────────────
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
S["baslik"] = ParagraphStyle("baslik", parent=S["govde"], fontName="Arial-Bold", fontSize=22, leading=26, spaceAfter=4)
S["altbaslik"] = ParagraphStyle("altbaslik", parent=S["govde"], fontSize=11.5, leading=15, textColor=INK1, spaceAfter=3)
S["kunye"] = ParagraphStyle("kunye", parent=S["govde"], fontSize=8, leading=11, textColor=INK2, spaceAfter=10)
S["h1"] = ParagraphStyle("h1", parent=S["govde"], fontName="Arial-Bold", fontSize=13.5, leading=17, spaceBefore=12,
                         spaceAfter=6)
S["h2"] = ParagraphStyle("h2", parent=S["govde"], fontName="Arial-Bold", fontSize=10.5, leading=14, spaceBefore=8,
                         spaceAfter=3)
S["h1"].keepWithNext = 1
S["h2"].keepWithNext = 1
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


def yuzde(p, d=1):
    return "%" + tr(100 * p, d)


def P(metin, stil="govde"):
    return Paragraph(metin, S[stil])


def madde(metin, stil="madde"):
    return Paragraph(metin, S[stil], bulletText="•")


def numara(i, metin):
    return Paragraph(metin, S["numara"], bulletText=f"{i}.")


def tablo(satirlar, genislik, baslik_satiri=True, ek_stil=(), stil="tablo"):
    veri = [[c if not isinstance(c, str) else Paragraph(c, S["tablo_b"] if (baslik_satiri and i == 0) else S[stil])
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


def sekil(dosya, genislik_pt):
    from reportlab.lib.utils import ImageReader
    w, h = ImageReader(str(dosya)).getSize()
    return Image(str(dosya), width=genislik_pt, height=genislik_pt * h / w)


def alt_bilgi(canvas, doc):
    canvas.saveState()
    canvas.setFont("Arial", 7.3)
    canvas.setFillColor(INK2)
    canvas.drawString(18 * mm, 10 * mm, "KerMA sentez optimizasyonu · Sonuçlar · 5 Aralık 2026 · gizli")
    canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"sayfa {doc.page}")
    canvas.restoreState()


# ── Sayılar ───────────────────────────────────────────────────────────────
K5 = V["bes_kosul_4sa"]            # model ızgarası: 0,442 / 0,488 / 0,538 / 0,594 / 0,656 mL/g, porsiyonlu, 4 sa
MAA = [0.44, 0.49, 0.54, 0.59, 0.66]   # laboratuvar için yuvarlak değerler
MMOL = 6.714                        # mmol MAA / mL (PDF Bölüm 2)
M = V["model"]
k1 = K5[0]
ek = {(round(r["reaktif_ml_g"], 3), r["ph_kontrol_kod"], r["sure_saat"]): r for r in V["ek_kosullar"]}
a01_tekrar = ek[(0.2, "B", 4.0)]
k1_bas = ek[(round(K5[0]["reaktif_ml_g"], 3), "B", 4.0)]
sure = {r["sure_saat"]: r for r in V["sure_karsilastirma"]}
stres_ad = ["yavaş tepkime", "parti farkı σ 7", "A06'ya az güven", "eğri biçimi ×2", "basma değişkenliği ×2"]
ikincil = {r["kod"]: r for r in M["ikincil"]}

h = []
# ── Başlık ve özet ────────────────────────────────────────────────────────
h += [P("Sonuçlar", "baslik"),
      P("KerMA (keratin metakrilat) sentezi: model tahminleri, önerilen koşulların veri ve makalelere göre "
        "tartılması ve laboratuvar planı", "altbaslik"),
      P("Model: kerma_model.py, Gauss süreci regresyonu (GSR) ve Bayesçi optimizasyon (GitHub: "
        "alierdem1yilmaz/KerMA-Sentezi, commit 12cf6ad). Veri: KerMA_egitim_verisi_v3 (PDF ve CSV tabloları), "
        "KerMA_literatur_v1, kerma_ai.xlsx. Bütün tahminler bu sürümün çıktısıdır; yeni deney sonuçları "
        "eklendikçe değişecektir.", "kunye")]

ozet = [P("<b>Kısaca</b>", "govde"),
        Paragraph(f"Model, iki zorunlu kriteri (H-1: derece ≥ %55; H-2: basma modülü ≥ 15 kPa) %95 güvenle sağlayan "
                  f"<b>beş koşul</b> öneriyor. Beşinde de keratin, tampon, pH, sıcaklık, süre ve saflaştırma aynı; "
                  f"yalnız MAA miktarı değişiyor (0,44-0,66 mL / g keratin).", S["kutu"], bulletText="•"),
        Paragraph(f"<b>Üretim için önerilen koşul: 1. koşul</b>, 0,44 mL MAA / g keratin, porsiyonlu pH ayarıyla "
                  f"4 saat. Beklenen derece {yuzde(k1['mu']/100)} ± {tr(k1['sd_parti'])} puan; güven "
                  f"{yuzde(k1['P_toplam'])}; temkinli güven {yuzde(k1['P_temkinli'])}.", S["kutu"], bulletText="•"),
        Paragraph("Bu tahminler henüz laboratuvarınızda sınanmadı. Sizin protokolünüzle ölçülmüş tek KerMA noktası "
                  "0,2 mL/g'deki Akdağ 2026 sonucu (%57). Beş koşulun sonuçları, modelin ilk gerçek eğitim verisi "
                  "olacak.", S["kutu"], bulletText="•"),
        Paragraph("<b>Önerilen plan:</b> her koşul 3 bağımsız sentez (toplam 15), üç günlük bloklar halinde; TNBS ile "
                  "derece ölçümü; H-1'i geçen partilerle hidrojel testleri. Sonuçlar modele eklenince Bayesçi "
                  "optimizasyon yeni öneriler üretir (bölüm 6-7).", S["kutu"], bulletText="•")]
h += [kutu(ozet), Spacer(1, 6)]

# ── 1. Önerilen beş koşul ─────────────────────────────────────────────────
h += [P("1. Önerilen beş koşul ve bütün parametreleri", "h1"),
      P("Tablo 1 her koşulun reçetesini verir. Üst bölüm koşula göre değişen değerleri, alt bölüm beş koşulda da "
        "aynı olan parametreleri gösterir. Hacimler, Akdağ 2026'nın ölçeği olan 50 mL tepkime (2,5 g keratin) "
        "içindir; başka ölçekte keratin kütlesiyle orantılı değiştirin.")]
hacim = [Decimal(str(m)) * Decimal("2.5") for m in MAA]   # tam ondalık: 0,59 × 2,5 = 1,475
degisen = [
    ["Parametre"] + [f"Koşul {i}" for i in range(1, 6)],
    ["MAA miktarı (mL / g keratin)"] + [tr(m, 2) for m in MAA],
    ["MAA (mmol / g keratin)"] + [tr(m * MMOL, 2) for m in MAA],
    ["MAA hacmi, 50 mL tepkimede (mL)"] + [str(v.quantize(Decimal("0.01"), ROUND_HALF_UP)).replace(".", ",") for v in hacim],
    ["Porsiyon başına MAA, 50 mL'de (µL)"] + [str((v * 1000 / 6).quantize(Decimal("1"), ROUND_HALF_UP)) for v in hacim],
    ["Tepkimedeki MAA (% h/h)"] + [tr(m * 5, 2) for m in MAA],
    ["MAA derişimi (mM)"] + [f"{m * 5 * 10 * MMOL:.0f}" for m in MAA],
    ["Asit yükü oranı (MAA asidi / tampon)"] + [tr(2 * m * 5 * 10 * MMOL / 250, 2) for m in MAA],
]
ortak = [
    ("Keratin", "Koyun yünü keratini; bütün sentezlerde tek ekstraksiyon partisi; %5 (a/h), yani 50 mL'de 2,5 g"),
    ("Tampon", "0,25 M NaHCO<sub>3</sub> (karbonat-bikarbonat)"),
    ("Başlangıç pH", "9,0; 50 °C'de ayarlanır"),
    ("pH kontrolü", "MAA 6 eşit porsiyonda, 30 dk arayla eklenir; her porsiyondan sonra pH 9,0-9,5'e yeniden "
                    "ayarlanır; her ölçüm kaydedilir"),
    ("Sıcaklık", "50 °C"),
    ("Süre", "4 saat (ilk porsiyondan itibaren)"),
    ("Karıştırma", "≥ 500 rpm, ışıktan korunarak"),
    ("Durdurma", "pH 7,4'e ayarlama ve seyreltme"),
    ("Diyaliz", "12-14 kDa membran, suya karşı en az 7 gün (Akdağ 2026: 10 gün)"),
    ("Kurutma ve saklama", "Liyofilizasyon; ışıktan korunarak saklama"),
    ("Kontrol", "Aynı gün, aynı keratinle MAA'sız \"sahte\" sentez (TNBS referansı)"),
]
satirlar = degisen + [["<b>Beş koşulda ortak</b>", "", "", "", "", ""]] + [[a, b, "", "", "", ""] for a, b in ortak]
n0 = len(degisen)
ek_stil = [("SPAN", (0, n0), (-1, n0)), ("BACKGROUND", (0, n0), (-1, n0), BASLIK_ZEMIN)]
ek_stil += [("SPAN", (1, r), (-1, r)) for r in range(n0 + 1, n0 + 1 + len(ortak))]
h += [tablo(satirlar, [150] + [68.6] * 5, ek_stil=ek_stil),
      P("Tablo 1. Beş koşulun reçetesi. Model tahminleri 0,442 / 0,488 / 0,538 / 0,594 / 0,656 mL/g ızgara "
        "noktalarında hesaplandı; yuvarlak değerlerle fark 0,1 puandan azdır. Modelin listesinde 5. koşul 3 saatti; "
        "4 saatte tahmin aynıdır (temkinli güven her ikisinde %87,5), bu yüzden deney serisinin tek değişkenli "
        "olması (yalnız MAA değişsin) için beş koşulda da 4 saat önerilir. Asit yükü oranı = 2 × MAA (mM) / "
        "tampon (mM); 1'in üstünde MAA'nın ürettiği asit tamponun kapasitesini aşar.", "alt_yazi")]

# ── 2. Tahminler ──────────────────────────────────────────────────────────
h += [P("2. Model tahminleri", "h1"),
      P("Tablo 2, her koşul için modelin beklediği derecenin ortalamasını ve bir partinin belirsizliğini verir. "
        "<b>Güven</b>, bir partinin iki zorunlu kriteri birlikte sağlama olasılığıdır: P(derece ≥ %55) × "
        "P(basma modülü ≥ 15 kPa). <b>Temkinli güven</b>, modelin bilmediği konular kötü çıkarsa (bölüm 3.3) "
        "hesaplanan en düşük güvendir. Son sütun, bir partinin derecesinin PDF'teki tercih bandına (%70-80, K20) "
        "düşme olasılığıdır.")]
t2 = [["Koşul", "Beklenen derece (ort. ± σ parti)", "Bir partinin %95 aralığı", "P(derece ≥ %55)",
       "P(E<sub>Q1</sub> ≥ 15 kPa)", "Güven", "Temkinli güven", "En zayıf senaryo", "P(%70-80)"]]
for i, r in enumerate(K5, 1):
    ust = min(r["ust_%95"], 100)
    t2.append([f"{i} ({tr(MAA[i-1], 2)})", f"%{tr(r['mu'])} ± {tr(r['sd_parti'])}",
               f"%{r['alt_%95']:.0f}-{ust:.0f}" + ("*" if r["ust_%95"] > 100 else ""), yuzde(r["P_derece_esik"]),
               yuzde(r["P_basma_15"], 2), yuzde(r["P_toplam"]), f"<b>{yuzde(r['P_temkinli'])}</b>",
               r["en_zayif_senaryo"], yuzde(r["P_bant"])])
h += [tablo(t2, [40, 64, 52, 50, 54, 40, 50, 80, 46]),
      P("Tablo 2. Tahminler (TNBS derecesi; porsiyonlu pH ayarı, 4 sa, 50 °C, pH 9,0, %5 keratin). σ parti: tek "
        "bir yeni partinin belirsizliği (± puan). *Üst sınır %100'ü aşıyor; derece %100'ü geçemeyeceği için 100 "
        "yazıldı. Bu, modelin normal dağılım varsaymasından gelir.", "alt_yazi"),
      KeepTogether([sekil(BURA / "sekil1_egri.png", 480),
                    P("Şekil 1. Modelin derece-MAA eğrisi. Mavi: porsiyonlu pH ayarı (açık mavi bant: bir partinin "
                      "%95 aralığı); turuncu: pH yalnız başta ayarlanırsa. Kesikli çizgi H-1 eşiği, gri bant K20 "
                      "tercih bandı. İçi boş işaretler, eğrinin dayandığı iki literatür KerMA noktası: A01 sizin "
                      "protokolünüzle ölçülmüş tek nokta; A06 PBS'te ve bilinmeyen bir yöntemle ölçülmüş. 0,2 mL/g'nin "
                      "üstündeki her tahmin bir uzatmadır; bandın sağa doğru genişlemesi bunu gösterir.", "alt_yazi")])]

# ── 3. Tartı ──────────────────────────────────────────────────────────────
h += [P("3. Koşulların tartılması: veri tablolarına ve makalelere göre", "h1"),
      P("Beş koşulun on bir parametresi ortak, yalnız MAA miktarı değişiyor. Tablo 3 her parametrenin dayanağını "
        "ve kanıtın gücünü gösterir. Kanıt dört türdür: <b>KerMA'da ölçülmüş</b>, <b>MAR protokolü</b> (sizin "
        "laboratuvarınızın yayımlanmış uygulaması), <b>jelatinden aktarılmış</b> ve <b>varsayım</b>. Kodlar "
        "(A01, B03, K17…) eğitim veri dosyasındaki satır ve kural numaralarıdır.")]
t3 = [["Parametre", "Seçilen", "Dayanak (veri ve makaleler)", "Kanıtın gücü", "Risk / dikkat"],
      ["MAA miktarı", "0,44-0,66 mL/g",
       "A01 (Akdağ 2026): 0,2 mL/g'de %57 ± 2,5 (TNBS; sizin protokolünüz), yani sınırda. A06 (Yu 2022): 0,58 mL/g'de "
       "%75 (PBS, 1 sa, yöntem bilinmiyor). Jelatin karbonat tamponunda ~0,1 mL/g'de doyar (Shirahama 2016); keratin "
       "aynı derece için ~6 kat MAA ister (PDF B2, K16), yani ~0,6 mL/g. Model bu oranı bağımsız olarak "
       f"{tr(M['oran_K'])} kat buluyor.",
       "Orta-zayıf: KerMA'da 2 nokta", "0,2 mL/g'nin üstü uzatma; belirsizliğin en büyük kaynağı"],
      ["pH kontrolü", "Porsiyonlu: 6 porsiyon, 30 dk ara, her porsiyon sonrası pH 9,0-9,5",
       "Lee 2015 (jelatin, 0,1 mL/g): karbonat tamponunda yeniden ayar yokken %76,2, her porsiyonda pH 9'a ayarla "
       "%97,2. MAR GelMA uygulaması aynıdır (Bedir 2024). Asit yükü 1'i aşınca porsiyonlu ayar beklenir (K17); "
       "0,44 mL/g'de 1,18, 0,66'da 1,77.",
       "Orta: jelatinde güçlü, keratinde ölçülmedi",
       "MAR jelatininde yalnız başta ayarla da yüksek derece alınmış (B01 %75,4; B02 %92,1; NMR). Etki deneyle "
       "ölçülmeli (bölüm 6, ek koşul b)."],
      ["Başlangıç pH", "9,0",
       "Başlangıç pH 9 en yüksek dereceyi verir, tepe 8,8 (Shirahama 2016). A01 ve Bedir 2024 pH 9.",
       "Orta: jelatin + MAR", "Keratinde pH taraması yok. pH 7,4'te sürekli kontrolle %60-63 (Balters 2026; "
                              "farklı tampon ve keratin kaynağı)."],
      ["Tampon", "0,25 M NaHCO<sub>3</sub>",
       "Karbonat tamponu fosfattan çok daha az MAA ile aynı dereceye ulaşır; optimum 0,25 M, 0,5 M'nin üstünde "
       "derece düşer (Shirahama 2016; K2). A01 ve Bedir 2024 aynı tamponu kullanır.",
       "Güçlü: jelatin + MAR", "-"],
      ["Keratin derişimi", "%5 (a/h)",
       "Akdağ'ın beş formülasyonunun en iyisi %5 (A01); Bedir 2024 de %5. Jelatinde %1'de MAA ayrı damlacıklar "
       "oluşturur, %10'un üstünde derece doygundur (K6).",
       "Orta: MAR", "Derişimin keratindeki etkisi modelde bilinmiyor; tam çözünmezse kaydedin."],
      ["Sıcaklık", "50 °C",
       "Karbonat tamponunda 35-50 °C arasında anlamlı fark yok (Shirahama 2016); oda sıcaklığında bile 1 sa'te "
       "%73-91 (Grijalva Garces 2023). 60 °C'nin üstünde zincir bozunması riski. Bütün KerMA protokolleri 50 °C "
       "(A01, A06, Bedir 2024).",
       "Güçlü: jelatin + KerMA protokolleri", "Model 40-55 °C arasında fark göremiyor; bu 'etkisiz' değil "
                                              "'bilinmiyor' demektir."],
      ["Süre", "4 sa",
       "Jelatin karbonat tamponunda 30 dk-1 sa'te büyük ölçüde tamamlanır (Shirahama 2016); PBS'te yavaştır "
       "(Aljaber 2025: 1 sa %30, 6 sa %75). KerMA: Bedir 2024 3 sa, A06 1 sa, Balters 2,5-4 sa; Akdağ bildirmemiş. "
       "Porsiyonlu eklemede son porsiyon 2,5. saatte girer; 4 saatle ona 1,5 sa kalır.",
       "Zayıf: keratinde ölçülmedi",
       f"Keratin 4 kat yavaş tepkimeye girerse 1. koşulun güveni 2 sa'te {yuzde(sure[2.0]['P_stres|yavaş tepkime'])}, "
       f"3 sa'te {yuzde(sure[3.0]['P_stres|yavaş tepkime'])}, 4 sa'te {yuzde(sure[4.0]['P_stres|yavaş tepkime'])}. MAA hidrolizi "
       "tepkime boyunca sürer (K5)."],
      ["Karıştırma", "≥ 500 rpm", "MAA suda çözünmez; Zhu 2019 500 rpm kullanmıştır (K6).", "Orta: jelatin", "-"],
      ["Durdurma", "pH 7,4 + seyreltme", "A01: pH 7,4; Bedir 2024: pH 7,0; PDF Bölüm 13'te sabit.", "Güçlü: MAR", "-"],
      ["Diyaliz", "12-14 kDa, ≥ 7 gün",
       "Hong 2021 (GMA'lı ipek): diyalizsiz canlılık %64,8 (H-5'in altında), 1 gün %87, 7 gün %98,4; kalıntı "
       "reaktif 7. günde saptanmıyor (K10). KerMA protokolleri 2-12 gün (A01: 10 gün).",
       "Orta: ipek + MAR", "Kısa diyaliz H-5 (canlılık) riskini artırır."],
      ["Liyofilizasyon, saklama", "Işıktan korunarak",
       "A01'de liyofilizasyon; MAR jelatin protokollerinde 3-4 gün (B01, P03). Işıktan koruma PDF Bölüm 13'te "
       "sabit.", "Protokol", "Saklama sıcaklığı kaynaklarda yok; laboratuvar uygulamanızı kaydedin."]]
h += [tablo(t3, [56, 70, 197, 62, 108]),
      P("Tablo 3. Ortak parametrelerin ve MAA aralığının kanıt tartısı.", "alt_yazi")]

h += [P("3.1 Koşul koşul değerlendirme", "h2"),
      madde(f"<b>Koşul 1 (0,44 mL/g):</b> En az MAA ve en düşük asit yükü (1,18). Güven {yuzde(K5[0]['P_toplam'])}, "
            f"temkinli güven {yuzde(K5[0]['P_temkinli'])}. Beklenen derece (%{tr(K5[0]['mu'])}) tercih bandının alt "
            "ucunda; bozunma (H-4) açısından beş koşulun en düşük derecesi. <b>Üretim için önerilen koşul.</b>"),
      madde("<b>Koşul 2 ve 3 (0,49 ve 0,54 mL/g):</b> Güvenleri 1. koşuldan 1 puandan az yüksek, yani model "
            "açısından eşdeğerler. Deneyde eğrinin bu aralıkta doymaya başlayıp başlamadığını gösterirler."),
      madde("<b>Koşul 4 (0,59 mL/g):</b> MAA miktarı A06'nınkine (0,58) neredeyse eşit. Modelin en zayıf "
            "varsayımını (A06'nın değeri) sizin protokolünüzle doğrudan sınar."),
      madde(f"<b>Koşul 5 (0,66 mL/g):</b> En yüksek beklenen derece (%{tr(K5[4]['mu'])}) ve en büyük belirsizlik. "
            "Asit yükü 1,77, yani en çok pH düzeltmesi bu koşulda gerekir. Yüksek derece bozunmayı "
            "yavaşlattığı için (K20; Zhu 2019'un enzimatik testinde derece %60'tan %100'e çıkınca bozunma yarı ömrü 5,1 kat uzar) "
            "H-4 açısından en umut verici koşul.")]
h += [P("3.2 Bağımsız sağlamalar", "h2"),
      madde("Ekibin paylaştığı değerlendirme tablosundaki öneri (MAA'yı 0,4-0,6 mL/g'ye çıkarıp ortalamayı ≥ %65 "
            "tutmak) aynı bölgeyi gösteriyor."),
      madde(f"Model, keratinin jelatinden {tr(M['oran_K'])} kat fazla MAA istediğini buluyor; PDF'in bağımsız "
            "hesabı yaklaşık 6 kat (TNBS'de 6,3; NMR'de 6,0)."),
      madde("A06'nın %75'i ile 4. koşulun tahmini (%75,3) yakın, ama bu bağımsız bir sağlama değildir: A06 "
            "modelin girdisidir.")]
stres_satir = [["Senaryo", "Ne varsayılıyor", "1. koşulun güveni"],
               ["Taban model", "Bölüm 0'daki değerler", yuzde(k1["P_stres|taban"])]]
aciklama = {"yavaş tepkime": "Keratin jelatinden 4 kat yavaş tepkimeye girer (τ: 15 dk → 1 sa)",
            "parti farkı σ 7": "Partiden partiye fark 5 yerine 7 puan (KerMA tekrar SD'si 2,5-8; K8)",
            "A06'ya az güven": "A06'nın ek sapması 8 → 15 puan (doğrulanmamış, PBS, yöntem bilinmiyor)",
            "eğri biçimi ×2": "Jelatinden aktarılan eğri biçiminin belirsizliği ±%30 → ±%60",
            "basma değişkenliği ×2": "Q1 basma modülünün parti değişkenliği (log-SD) 0,5 → 1,0"}
for ad in stres_ad:
    deger = yuzde(k1[f"P_stres|{ad}"])
    stres_satir.append([ad, aciklama[ad], f"<b>{deger}</b>" if ad == k1["en_zayif_senaryo"] else deger])
h += [KeepTogether([P("3.3 Bu tahminlere ne kadar güvenmeli", "h2"),
                    P("Model, bilmediği konular kötü çıkarsa ne olacağını beş stres senaryosuyla sınıyor. 1. koşul "
                      "için sonuçlar aşağıda. En büyük risk A06: eğrinin yüksek MAA ucu bu tek, doğrulanmamış "
                      "noktaya dayanıyor."),
                    tablo(stres_satir, [100, 300, 93])]),
      Spacer(1, 6),
      P("1. koşulda bir partinin belirsizliği (±10 puan) üç kaynaktan gelir: başlangıç eğrisinin parametreleri "
        "(az KerMA verisi) %55, KerMA'nın eğriden sapma payı %20, partiden partiye fark %25. İlk deney sonuçları en "
        "büyük parçayı, yani başlangıç eğrisi payını doğrudan küçültür.")]

# ── 4. Beş kriter ─────────────────────────────────────────────────────────
t4 = [["Kriter", "Eşik", "Bu koşullarda beklenti", "Dayanak"],
      ["H-1 Metakrilasyon derecesi (zorunlu)", "≥ %55, her parti",
       f"{yuzde(K5[0]['P_derece_esik'])}-{yuzde(K5[4]['P_derece_esik'])} olasılıkla; temkinli "
       f"{yuzde(K5[4]['P_temkinli'])}-{yuzde(K5[0]['P_temkinli'])}", "Model (bölüm 2-3)"],
      ["H-2 Basma modülü (zorunlu)", "≥ 15 kPa, Q1 testinde (GelMA/KerMA 32/8)",
       f"{yuzde(M['P_basma'], 2)}; bilinen ölçüm 15 kPa'nın 6 katı. Q1'de GelMA polimerin %80'i olduğu için "
       "neredeyse sentezden bağımsız.", "Bedir 2024 (H04): 90 ± 10 kPa"],
      ["H-3 Şişme", "%300-600, Q1",
       "Bilinen tek ölçüm geçiyor (%537,7; dengeye 40 dakikada ulaşıyor). Derece "
       "arttıkça şişme azalır; %70-80 bandı güvenli tarafta. Derece %80'i aşarsa alt sınıra dikkat.",
       "H04; Peyret 2023; K13, K20"],
      ["H-4 Bozunma", "7. günde kalan kütle ≥ %50, Q1 (eşik: ekip kararı)",
       "Bilinen tek ölçüm geçmiyor (5 günde %100 kütle kaybı). Sentez yalnız dereceyi yükselterek katkı yapabilir; "
       "ışık dozu, polimer derişimi ve kaplama asıl kaldıraçlar (kaplama kaybı %85,5'e indirmiş).",
       "H04; Zhu 2019; K19, K20"],
      ["H-5 Hücre canlılığı", "≥ %70, kontrole göre",
       "En az 7 gün diyalizle beklenir; H04'te %84,2-101,1.", "Hong 2021; H04; K10"]]
h += [P("4. Beş kriter açısından durum", "h1"),
      P("PDF Bölüm 1'e göre ilk aşamada H-1 ve H-2 zorunlu, H-3, H-4 ve H-5 ikincildir. Güven yalnız ilk ikisinden "
        "hesaplanır; ikinciller derece bandı (K20) ve saflaştırma kuralıyla (K10) izlenir. Kriterler Q1 testinde "
        "(GelMA %32 + KerMA %8) değerlendirilir; derece ile özellikler arasındaki ilişki Q2 testinden (yalnız KerMA "
        "%20) öğrenilir."),
      tablo(t4, [96, 92, 205, 100]),
      P("Tablo 4. Kriterlerin durumu. Hidrojel tarafındaki kanıt şimdilik tek bir yayımlanmış hidrojele "
        "(Bedir 2024, H04) dayanıyor ve o hidrojeldeki KerMA'nın derecesi bilinmiyor.", "alt_yazi")]

# ── 5. Protokol ───────────────────────────────────────────────────────────
h += [P("5. Yünden KerMA'ya: bütün aşamalar", "h1"),
      P("Aşağıdaki akış, beş koşulun doğru ve tekrarlanabilir biçimde denenmesi için gereken bütün adımları verir. "
        "Kaynaklarda sayısal değeri olmayan adımlar açıkça belirtildi; bunlarda laboratuvarınızın uygulamasını "
        "aynen tekrarlayıp kaydedin. Modelin öğrenebilmesi için en önemli kural: <b>kaydedilmeyen hiçbir değer "
        "sonradan tahminle doldurulmaz</b> (Kural 3).")]
h += [P("5.1 Yünün hazırlanması", "h2"),
      madde("Bütün çalışma için tek bir yün partisi kullanın ve kaynağını kaydedin (Akdağ 2026 ve Bedir 2024: koyun "
            "yünü)."),
      madde("Yıkama, yağ giderme ve kurutma kaynaklarda ayrıntılı verilmemiş; laboratuvarınızın uygulamasını "
            "(yöntem, çözücü, süre) aynen tekrarlayın ve kaydedin.")]
h += [P("5.2 Keratin ekstraksiyonu", "h2"),
      madde("<b>MAR uygulaması (Akdağ 2026):</b> 30 g yün + 270 g üre (~5 M) + 28,8 g SDS + 28,8 g 2-merkaptoetanol, "
            "900 mL su; pH 9-10; 70 °C; 48 saat. Ardından 10-12 kDa diyaliz. Bildirilen verim %65."),
      madde("<b>Alternatif MAR uygulaması (Bedir 2024):</b> 8 M üre + 0,165 M L-sistein, pH 10,5, 75 °C, en az 5 saat."),
      madde("<b>Kritik:</b> Bütün sentezler tek bir ekstraksiyon partisinden yapılmalı (K11). Yöntem modelde sabit "
            "kabul ediliyor; değişirse yeni parti olarak kaydedin."),
      madde("<b>Gereken miktar:</b> 50 mL ölçekte her sentez 2,5 g keratin ister. 15 sentez + 3 sahte sentez için "
            "yaklaşık 45 g keratin gerekir, %65 verimle yaklaşık 70 g yün demektir. 20 mL ölçekte (1 g keratin) "
            "yaklaşık 18 g keratin ve 28 g yün yeter; bu, Akdağ'ın tek ekstraksiyon ölçeğine (30 g yün) yakındır. "
            "İsteğe bağlı iki ek koşul (bölüm 6.1) 6 sentez daha ekler; %10-20 yedek ekleyin. Hidrojel testleri için yeterli KerMA kalacak ölçeği seçin: Q2, 1 mL jel için "
            "0,2 g KerMA ister.")]
h += [P("5.3 Ekstraktın saflaştırılması ve kurutulması", "h2"),
      madde("Diyaliz (Akdağ 2026: 10-12 kDa), çözünmeyen kısmın ayrılması (Balters 2026: santrifüj), "
            "liyofilizasyon. Sonuç: kuru keratin tozu."),
      madde("Verimi (%) hesaplayın ve kaydedin. Keratin için liyofilizasyon süresi ve sıcaklığı kaynaklarda "
            "yok (MAR jelatin protokollerinde 3-4 gün); kullandığınız değerleri yazın.")]
h += [P("5.4 Keratinin karakterizasyonu (metakrilasyondan önce)", "h2"),
      madde("<b>Serbest amin içeriği</b> (mmol/g, TNBS) her ekstraksiyon partisinde ölçülür (K16). Bu, MAA:amin "
            "molar oranını hesaplamayı ve sonuçları jelatin verisiyle karşılaştırmayı sağlar (Zhu 2019'daki "
            "jelatin: 0,318 mmol/g)."),
      madde("Yün amino asitlerinin yaklaşık %10'u sisteindir; indirgeyici ekstraksiyon serbest tiyol üretir (K11). "
            "Tiyoller MAA ile yan tepkimeye girebilir; Yu 2022 tiyolleri iyodoasetik asitle bloklamış. Akdağ "
            "2026 blokaj kullanmadığı için bu belgede de önerilmiyor; yalnız kaydedin.")]
adimlar = [
    "Liyofilize keratini 0,25 M NaHCO<sub>3</sub> içinde %5 (a/h) çözün (50 mL'de 2,5 g). 50 °C'ye ısıtın; en az "
    "500 rpm karıştırın; ışıktan koruyun. Tam çözünmezse kaydedin.",
    "pH'ı 50 °C'de 9,0'a ayarlayın (Akdağ 2026: tampon pH 9,5 hazırlanmış, 50 °C'de 9,00'a ayarlanmış).",
    "Koşulun toplam MAA'sını 6 eşit porsiyonda, 30 dakika arayla ekleyin (porsiyon hacmi Tablo 1'de). Her "
    "porsiyondan sonra pH'ı 9,0-9,5'e yeniden ayarlayın (genellikle NaOH ile; kullandığınız baz ve hacmini "
    "kaydedin). Bu uygulama MAR'ın GelMA protokolüyle aynıdır (Bedir 2024).",
    "pH'ı her porsiyondan önce ve sonra kaydedin; en az başta, ortada ve sonda (K17). pH tutulamadıysa not edin: "
    "model, porsiyonlu ayarın etkisini bu kayıtlardan öğrenecek.",
    "Tepkimeyi ilk porsiyondan itibaren toplam 4 saat sürdürün.",
    "Aynı gün, aynı keratinle, MAA eklenmeyen bir <b>sahte sentez</b> yapın (aynı süre ve sıcaklık). TNBS'nin "
    "referansı ham keratin değil bu kontroldür (PDF Bölüm 12).",
    "Gerçek tartım ve hacimleri (g, mL) kaydedin; mL/g ve diğer oranlar bunlardan hesaplanır.",
]
h += [P("5.5 Metakrilasyon (beş koşul)", "h2")] + [numara(i, a) for i, a in enumerate(adimlar, 1)]
h += [P("5.6 Durdurma, diyaliz ve kurutma", "h2"),
      madde("pH'ı 7,4'e ayarlayıp seyreltin (Akdağ 2026: pH 7,4; Bedir 2024: pH 7,0)."),
      madde("12-14 kDa membranla suya karşı en az 7 gün diyaliz yapın (Akdağ 2026: 10 gün). Suyu düzenli "
            "değiştirin (Hong 2021: günde 3 kez). Balters 2026 diyalizi oda sıcaklığında yapmış; MAR jelatin "
            "protokollerindeki 40 °C, jelatinin jelleşmesini önlemek içindir."),
      madde("Liyofilize edin; ışıktan korunarak saklayın; KerMA verimini kaydedin.")]
h += [P("5.7 Metakrilasyon derecesinin ölçümü", "h2"),
      madde("<b>Ana yöntem TNBS</b> (serbest amin kaybı): derece (%) = (1 − KerMA'daki serbest amin / sahte "
            "sentezdeki serbest amin) × 100; iki örnek aynı protein derişiminde ölçülür. Her örnek en az 3 teknik tekrarla "
            "ölçülür."),
      madde("Örnek koşullar (Balters 2026): 0,2 mg/mL örnek, %0,01 TNBSA, 2 saat, 335 nm; kalibrasyon eğrisi "
            "(Balters'ta sistein ile)."),
      madde("<b>NMR alt kümede</b> çapraz kontrol için (öneri: 1. ve 5. koşuldan birer parti). Lizin sinyalinde "
            "(≈ 2,9-3,2 ppm) azalma, metakrilat sinyalleri ≈ 5,3-5,8 ve 1,9 ppm (Bedir 2024'te nitel olarak "
            "gözlenmiş). İki yöntemin sonuçları birleştirilmez, ayrı sütunlara yazılır (K7). Aynı örneklerde "
            "NMR ile TNBS arasında yaklaşık 1 puan fark beklenir (Zhu 2019).")]
h += [P("5.8 Hidrojel testleri (yalnız H-1'i geçen partilerle)", "h2"),
      madde("<b>Q1 (kriter testi):</b> GelMA %32 + KerMA %8 (a/h), LAP %0,25, 405 nm, 12 mW/cm², 90 s (Bedir 2024 "
            "koşulları). Basma modülü (H-2), şişme (H-3), 7. gün kalan kütle (H-4), canlılık (H-5)."),
      madde("<b>Q2 (öğrenme testi):</b> yalnız KerMA %20, LAP %0,25, 405 nm, 12 mW/cm², 90 s. Önce jelleşme "
            "denenmeli (K18). Aynı ölçümler; model derece → özellik ilişkisini bunlardan öğrenir."),
      madde("<b>Yöntemler:</b> basma için 8 mm × 6 mm silindir, 1 mm/dk, %0-20 gerinim doğrusal bölgesi (MAR "
            "yöntemi). Şişme = (ıslak − kuru) / kuru × 100, PBS, 37 °C. Bozunma: PBS, 37 °C, 7. günde kalan kütle. "
            "Canlılık: MTT, MTS veya CCK-8, kontrole göre."),
      madde("Bütün Q testlerinde aynı GelMA partisi, LAP partisi, ışık kaynağı ve numune geometrisi kullanılır. "
            "GelMA içeren jeller 37 °C'nin üstünde hazırlanır (K13).")]
h += [P("5.9 Kayıt", "h2"),
      madde("Sentezler <b>L satırı</b> olarak (kendi_veri/KerMA_L_sablon.csv): parti no, serbest amin (mmol/g), "
            "tarih, uygulayıcı, keratin %, MAA mL/g, tampon M, pH, pH kontrol biçimi, sıcaklık, süre, TNBS derecesi "
            "ve SD, NMR derecesi ve SD, tekrar sayısı, pH kayıtları, not."),
      madde("Hidrojel testleri <b>Q satırı</b> olarak (kendi_veri/KerMA_Q_sablon.csv); her satır ilgili L partisine "
            "bağlanır, test Q1 veya Q2."),
      madde("Başarısız denemeler de yazılır (ör. 'jel oluşmadı', 'çökelti'); satır silinmez. Model, nereden uzak "
            "durması gerektiğini bunlardan öğrenir. Sonuçlar Excel, CSV ya da fotoğraf olarak gönderilebilir.")]

# ── 6. Deney planı ────────────────────────────────────────────────────────
plan = [["Gün", "Sentezler (gün içinde rastgele sırayla)", "Neden"],
        ["1", "Koşul 1, 2, 3, 4, 5 + 1 sahte sentez", "Her gün bütün koşulların birer tekrarı yapılır (blok)."],
        ["2", "Koşul 1, 2, 3, 4, 5 + 1 sahte sentez", "Günler arası fark koşul farkına karışmaz."],
        ["3", "Koşul 1, 2, 3, 4, 5 + 1 sahte sentez", "Her koşul 3 bağımsız sentez: parti farkı ölçülür."]]
h += [P("6. Deney planı: beş koşulun laboratuvarda denenmesi", "h1"),
      P("PDF'in kuralına göre her koşul en az 3 bağımsız sentezle üretilir ve her derece en az 3 teknik tekrarla "
        "ölçülür. Önerilen düzen, her gün bütün koşulların birer tekrarını yapmaktır:"),
      tablo(plan, [32, 210, 251]),
      P("Tablo 5. Üç günlük blok düzeni: toplam 15 sentez + 3 sahte sentez.", "alt_yazi"),
      madde("<b>Kapasite sınırlıysa</b> 1, 3 ve 5. koşullar (9 sentez + 3 sahte) aralığın tamamını yine kapsar."),
      madde("<b>Ölçüm:</b> bütün partiler TNBS; 1. ve 5. koşuldan en az birer parti NMR."),
      madde("<b>Hidrojel:</b> en az 1. ve 5. koşul (en düşük ve en yüksek derece) Q1 ve Q2 testlerinden geçer. Bu, "
            "derecenin bozunmaya (H-4) ve şişmeye (H-3) etkisini ilk kez KerMA'da gösterir."),
      P("6.1 İsteğe bağlı iki ek koşul (en çok bilgi katanlar)", "h2"),
      madde(f"<b>(a) 0,2 mL/g, pH yalnız başta</b> (Akdağ 2026 koşulunun tekrarı): yayımlanmış %57'yi kendi elinizde "
            f"tekrarlar ve modelin tek KerMA dayanağını sınar. Model beklentisi %{tr(a01_tekrar['mu'])} ± "
            f"{tr(a01_tekrar['sd_parti'])} (P(≥ %55) = {yuzde(a01_tekrar['P_derece_esik'])}). Laboratuvar "
            "kayıtlarında Akdağ'ın tepkime süresi varsa onu kullanın ve yazın; yoksa 4 saat."),
      madde(f"<b>(b) 0,44 mL/g, pH yalnız başta</b> (1. koşulun porsiyonsuz hali): porsiyonlu pH ayarının "
            f"keratindeki etkisini doğrudan ölçer. Model porsiyonlu için %{tr(K5[0]['mu'])}, porsiyonsuz için "
            f"%{tr(k1_bas['mu'])} bekliyor; bu fark jelatinden aktarıldı ve henüz keratinde görülmedi."),
      P("6.2 Sonuçlar gelince karar kuralları", "h2"),
      madde("Bir koşul <b>geçti</b> sayılır: üç partinin hepsi ≥ %55 ve ortalama − 1,645 × SD ≥ %55 (K15; SD, üç "
            "partiden hesaplanır)."),
      madde("Geçen koşullardan en az MAA'lı olanı üretim koşulu olur; hidrojel testleri bu koşulla sürdürülür."),
      madde("Hiçbiri geçmezse: pH kayıtları (pH korunabildi mi?) ve süre kontrol edilir; sonuçlar modele girer ve "
            "model daha yüksek MAA ya da başka bir değişiklik önerir."),
      madde("Ortalama derece %80'i aşarsa şişmenin alt sınırına (%300) dikkat edilir (K20); daha az MAA "
            "denenebilir."),
      madde("H-4 (bozunma) Q1'de geçmezse ayrı bir formülasyon çalışması gerekir: ışık dozu (K19), polimer "
            "derişimi, kaplama. Bu değişkenler sentez modelinin dışındadır.")]

# ── 7. Bayesçi optimizasyon ───────────────────────────────────────────────
sonraki = V["sonraki"]
h += [P("7. Sonuçlar gelince: Bayesçi optimizasyon döngüsü", "h1"),
      P("Modelin iki parçası var. <b>Gauss süreci regresyonu (GSR)</b>, denenmemiş her koşul için iki sayı verir: "
        "beklenen derece ve bu beklentinin belirsizliği. <b>Bayesçi optimizasyon</b> ise bu iki sayıyı kullanarak "
        "sıradaki deneyleri seçer ve her yeni sonuçla kendini günceller."),
      P("7.1 'Bayesçi' ne demek", "h2"),
      P("Model başlangıçta literatürden kurulmuş bir inanç taşır: bir eğri ve onun çevresinde bir belirsizlik bandı "
        "(Şekil 1). Her yeni ölçüm bu inancı günceller. Ölçülen koşulun çevresinde tahmin ölçüme yaklaşır ve bant "
        "daralır; uzak koşullarda değişim azdır. Örneğin 1. koşulda 3 parti ölçüldüğünde, eğrinin 0,44 mL/g "
        "civarındaki belirsizliğinin büyük kısmı kalkar ve modelin 2-5. koşullar için tahmini de buna göre kayar."),
      P("7.2 Sıradaki deney nasıl seçilir", "h2"),
      P("Model her aday koşula bir <b>edinim puanı</b> verir: edinim = (en iyi uygun koşula göre MAA tasarrufu) × "
        "P(derece ≥ %55) × P(basma ≥ 15 kPa). Bu, PDF Bölüm 13'teki kısıtlı beklenen iyileşmedir; amaç en az MAA "
        "olduğu için iyileşme, MAA tasarrufu olarak ölçülür. Puan, hem kriteri "
        "sağlaması muhtemel hem de daha az MAA ile çalışabilecek koşulları öne çıkarır. Belirsiz ama umut verici "
        "koşullar da yüksek puan alabilir; buna <b>keşif</b> denir. Her turda üç koşul önerilir: ilki seçildikten "
        "sonra sonucu tahmin kadar çıkmış gibi varsayılır ve ikincisi buna göre seçilir (kriging believer), böylece "
        "öneriler birbirini tekrarlamaz."),
      P("Bu yüzden her raporda iki liste vardır. <b>En güvenilir koşullar</b> üretim içindir (bu belgedeki beş "
        "koşul). <b>Sonraki deneyler</b> öğrenmek içindir ve bilerek kriter sınırına yakındır; amaç, %55'i güvenle "
        "sağlayan en az MAA'yı bulmaktır. Şu anki öğrenme önerileri: " + "; ".join(
            f"{tr(r['reaktif_ml_g'], 2)} mL/g porsiyonlu {r['sure_saat']:.0f} sa (P(≥ %55) = "
            f"{yuzde(r['P_derece_esik'])})" for r in sonraki) + ". Beş koşulun sonuçları geldikten sonra bu liste "
        "yeniden hesaplanacak."),
      KeepTogether([sekil(BURA / "sekil2_dongu.png", 480),
                    P("Şekil 2. Bayesçi optimizasyon döngüsü. Her tur bir öneri, deney, ölçüm, veri girişi ve "
                      "model güncellemesinden oluşur.", "alt_yazi")]),
      P("7.3 Veri biriktikçe model neler kazanır", "h2"),
      madde("<b>İlk sonuç:</b> başlangıç eğrisi ilk kez sizin KerMA'nızla sınanır."),
      madde("<b>3 sonuç:</b> KerMA için birini dışarıda bırak doğrulaması başlar; modelin hatası ilk kez ölçülür."),
      madde("<b>Aynı koşulda tekrarlar:</b> partiden partiye fark varsayım olmaktan çıkar, ölçülür."),
      madde("<b>10 sonuç:</b> modelin benzerlik ölçekleri (ör. kaç °C'nin 'yakın' sayıldığı) veriden öğrenilir."),
      madde("<b>8 Q2 sonucu:</b> derece → basma modülü, şişme ve kalan kütle modelleri kurulur (Aşama B)."),
      P("7.4 Ne zaman durulur", "h2"),
      P("PDF Bölüm 13'e göre, art arda 3 öneri turunda beklenen iyileşme 2 puanın altında kalır ve kısıtları "
        "sağlama olasılığı ≥ %95 olursa optimizasyon durur. Bulunan en iyi koşul en az 3 bağımsız sentezle "
        "doğrulanır."),
      P("7.5 Veriyi modele vermek", "h2"),
      P("Sonuçlar L ve Q satırları olarak kendi_veri/ klasörüne eklenir ve tek komutla model yeniden çalıştırılır: "
        "<font name='Courier'>.venv/bin/python kerma_model.py</font>. Yeni tahminler ve öneriler "
        "sonuclar/rapor.md dosyasına yazılır.")]

# ── 8. D1-D6 ──────────────────────────────────────────────────────────────
dpl = [["Ad", "MAA mL/g", "pH kontrolü", "Model beklentisi", "P(≥ %55)"]]
for ad, r in zip(["D1", "D2", "D3", "D4", "D5", "D6"], V["d_plani"]):
    dpl.append([ad, tr(r["reaktif_ml_g"], 1), "porsiyonlu" if r["ph_kontrol_kod"] == "P" else "yalnız başta",
                f"%{tr(r['mu'])} ± {tr(r['sd_parti'])}", yuzde(r["P_derece_esik"])])
h += [KeepTogether([P("8. D1-D6 ne demek?", "h1"),
                    P("D1-D6, eğitim veri dosyasının (KerMA_egitim_verisi_v3.pdf) Bölüm 13'ünde önerilen <b>ilk deney "
                      "planının</b> altı koşulunun kısa adlarıdır. Plan, iki etkiyi ölçmek için MAA miktarını (0,2 / 0,4 "
                      "/ 0,6 mL/g) ve pH kontrol biçimini (yalnız başta / porsiyonlu) birlikte değiştirir; hepsi 3 saat, "
                      "pH 9,0, 50 °C, %5 keratin. D1, Akdağ koşulunun tekrarıdır."),
                    tablo(dpl, [40, 70, 110, 130, 80]),
                    P("Tablo 6. PDF'teki ilk deney planı ve modelin beklentileri.", "alt_yazi")]),
      P("Bu belgedeki beş koşul doğrudan üretime yöneliktir ve D planının porsiyonlu kolunun (D4, D6) yakınındadır. "
        "Bölüm 6.1'deki isteğe bağlı ek koşullar D1 ve D3'e karşılık gelir. Yani beş koşul ve iki ek koşul "
        "denenirse, D planının amacı (MAA ve pH kontrolünün etkisini ayırmak) da büyük ölçüde karşılanır.")]

# ── 9. Sınırlılıklar ──────────────────────────────────────────────────────
h += [P("9. Sınırlılıklar", "h1"),
      madde("Kurallara uyan (A/B kalitesinde, TNBS, girdileri tam) KerMA eğitim satırı yok. Başlangıç eğrisi iki "
            "literatür noktasına dayanıyor (A01, A06); 0,2 mL/g'nin üstü uzatma."),
      madde("Eğri biçimi, süre etkisi ve pH kontrolünün etkisi jelatinden aktarıldı; keratinde ölçülmedi."),
      madde("Sıcaklık, pH değeri ve keratin derişiminin keratindeki etkisi bilinmiyor; model bunlarda fark "
            "göremiyor."),
      madde("Hidrojel kriterleri tek bir yayımlanmış hidrojele (Bedir 2024, H04) dayanıyor; o hidrojeldeki KerMA'nın "
            "derecesi bilinmiyor."),
      madde("Güven yüzdeleri, modelin varsayımları doğruysa geçerli olasılıklardır. Temkinli güven beş seçilmiş kötü "
            "senaryonun en düşüğüdür; bir garanti değildir."),
      madde("Bazı eksikler deney yapılmadan, laboratuvar kayıtlarından tamamlanabilir: Akdağ 2026'nın tepkime "
            "süresi ve diğer dört formülasyonunun koşulları (keratin %, MAA, derece); Bedir 2024'te kullanılan MAA "
            "miktarı ve KerMA'nın derecesi. Bunlar modelin KerMA noktalarını 2'den 6-7'ye çıkarır.")]

# ── 10. Sözlük ────────────────────────────────────────────────────────────
soz = [["Terim", "Anlamı"],
       ["GSR (Gauss süreci regresyonu)", "Az veriyle çalışan, her tahminle birlikte belirsizliğini de veren "
                                         "regresyon yöntemi. Sinir ağı değildir."],
       ["Başlangıç eğrisi (öncül)", "Veri gelmeden önce literatürden kurulan derece-MAA eğrisi; model onun "
                                    "üstüne öğrenir."],
       ["Bayesçi optimizasyon", "GSR'nin tahmin ve belirsizliğini kullanarak sıradaki deneyleri seçen ve her "
                                "sonuçla güncellenen döngü."],
       ["Edinim fonksiyonu", "Bir aday koşulun denenmeye ne kadar değer olduğunu puanlayan formül."],
       ["Güven", "Bir partinin H-1 ve H-2'yi birlikte sağlama olasılığı."],
       ["Temkinli güven", "Beş stres senaryosunda (taban dahil) hesaplanan en düşük güven."],
       ["σ parti, %95 aralık", "Tek bir yeni partinin belirsizliği; partilerin %95'inin düşmesi beklenen aralık."],
       ["TNBS", "Serbest amin gruplarını ölçen renk testi; derece, sahte sentezdeki aminlere göre kayıptan "
                "hesaplanır."],
       ["NMR (<super>1</super>H-NMR)", "Lizin ve metakrilat sinyallerinden dereceyi ölçen spektroskopi; çapraz "
                                       "kontrol için."],
       ["Asit yükü oranı", "MAA'nın ürettiği asidin tampon kapasitesine oranı; 1'in üstünde pH düşer."],
       ["Porsiyonlu pH ayarı (P)", "MAA'nın porsiyonlarla eklenip her porsiyondan sonra pH'ın yeniden ayarlanması. "
                                   "'Yalnız başta' (B): pH yalnız başlangıçta ayarlanır."],
       ["Sahte sentez", "MAA eklenmeden aynı işlemlerden geçirilen keratin; TNBS referansı."],
       ["Q1, Q2", "Standart hidrojel testleri: Q1 = GelMA %32 + KerMA %8 (kriter testi); Q2 = yalnız KerMA %20 "
                  "(öğrenme testi)."],
       ["H-1…H-5", "Projenin beş kriteri: derece, basma modülü, şişme, bozunma, canlılık."],
       ["L ve Q satırları", "Kendi sentez (L) ve hidrojel (Q) sonuçlarınızın modele girdiği satırlar."],
       ["A01, B03, K17 …", "Eğitim veri dosyasındaki veri satırları (A: KerMA, B: jelatin, H: hidrojel) ve alan "
                           "bilgisi kuralları (K)."]]
h += [P("10. Sözlük", "h1"), tablo(soz, [150, 343])]

# ── 11. Kaynaklar ─────────────────────────────────────────────────────────
kay = [
    "Akdag Z, Izgordu MS, Ayran M ve ark. Methacrylated keratin biopolymer with tunable properties for advanced "
    "biomedical applications. Materials Letters 2026;405:139713. doi:10.1016/j.matlet.2025.139713",
    "Aljaber MB, Alageel O, Chau DYS, Knowles JC. Gels 2025;11:945.",
    "Balters L, Reichl S. Development of a human-derived bioink based on keratin methacrylate for corneal "
    "bioprinting. J Appl Biomater Funct Mater 2026. doi:10.1177/22808000261453778",
    "Bedir T, Baykara D, Yildirim R ve ark. Three-dimensional-printed GelMA-KerMA composite patches as an innovative "
    "platform for potential tissue engineering of tympanic membrane perforations. Nanomaterials 2024;14(7):563. "
    "doi:10.3390/nano14070563",
    "Grijalva Garces D ve ark. 2023 (jelatin kaynağının GelMA sentezine etkisi). PMC10742808.",
    "Hong H, Lee OJ, Lee YJ ve ark. Cytocompatibility of modified silk fibroin with glycidyl methacrylate for tissue "
    "engineering and biomedical applications. Biomolecules 2021;11:35. doi:10.3390/biom11010035",
    "Jiang D, Li J, Hu J ve ark. Materials Today Bio 2026;41:103791 (A04; değer doğrulanamadığı için öncülden "
    "çıkarıldı).",
    "Lee BH, Shirahama H, Cho N-J, Tan LP. RSC Adv 2015;5:106094-106097. doi:10.1039/C5RA22028A",
    "Peyret C, Elkhoury K, Bouguet-Bonnet S ve ark. Int J Mol Sci 2023;24(17):13359. doi:10.3390/ijms241713359",
    "Shirahama H, Lee BH, Tan LP, Cho N-J. Precise tuning of facile one-pot gelatin methacryloyl (GelMA) synthesis. "
    "Sci Rep 2016;6:31036. doi:10.1038/srep31036",
    "Yu K-F, Lu T-Y, Li Y-CE ve ark. Design and synthesis of stem cell-laden keratin/glycol chitosan methacrylate "
    "bioinks for 3D bioprinting. Biomacromolecules 2022;23(7):2814-2826. doi:10.1021/acs.biomac.2c00191",
    "Zhu M, Wang Y, Ferracci G ve ark. Gelatin methacryloyl and its hydrogels with an exceptional degree of "
    "controllability and batch-to-batch consistency. Sci Rep 2019;9:6863. doi:10.1038/s41598-019-42186-x",
]
h += [P("11. Kaynaklar", "h1"),
      P("<b>Veri ve model:</b> KerMA_egitim_verisi_v3.pdf (sürüm 3.0, 2 Aralık 2026) ve CSV tabloları "
        "(KerMA_sentez_v3, KerMA_hidrojel_v3, KerMA_hedefler_v3); KerMA_literatur_v1.csv ve literatur_taramasi.md; "
        "kerma_ai.xlsx (üniversite derlemesi; iki sayfası da veri tablolarında var); kerma_model.py ve "
        "sonuclar/rapor.md.")]
h += [madde(k) for k in kay]

doc = SimpleDocTemplate(str(CIKTI), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm,
                        bottomMargin=17 * mm, title="Sonuçlar", author="KerMA sentez optimizasyonu",
                        subject="KerMA model tahminleri ve laboratuvar planı")
doc.build(h, onFirstPage=alt_bilgi, onLaterPages=alt_bilgi)
print("yazıldı:", CIKTI)
