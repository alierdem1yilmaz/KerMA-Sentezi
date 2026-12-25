"""Araştırma raporunu PDF olarak üretir (TÜBİTAK proje raporu biçimi).

Biçim: A4, 2,5 cm kenar boşluğu, Times New Roman 12 punto, tek satır aralığı, iki yana yaslı.
Girdi: rapor_verileri.json (veriler.py) ve sekiller/ (sekiller.py).

Çalıştırma (proje kökünden):
    .venv/bin/python belgeler/tubitak_rapor/rapor_pdf.py
"""
from __future__ import annotations

import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping
from reportlab.platypus import (BaseDocTemplate, Frame, Image, KeepTogether, NextPageTemplate, PageBreak,
                                PageTemplate, Paragraph, Spacer, Table, TableStyle)

from ortak import GERCEK_KOSULLAR, PDF_ADI, SURE_SA, Yollar, tr
import yorum as Y

# ── Yazı tipi: Times New Roman (TÜBİTAK şablonu) ─────────────────────────────
F = "/System/Library/Fonts/Supplemental/"
for ad, dosya in [("TNR", "Times New Roman.ttf"), ("TNR-Bold", "Times New Roman Bold.ttf"),
                  ("TNR-Italic", "Times New Roman Italic.ttf"),
                  ("TNR-BoldItalic", "Times New Roman Bold Italic.ttf")]:
    pdfmetrics.registerFont(TTFont(ad, F + dosya))
addMapping("TNR", 0, 0, "TNR")
addMapping("TNR", 1, 0, "TNR-Bold")
addMapping("TNR", 0, 1, "TNR-Italic")
addMapping("TNR", 1, 1, "TNR-BoldItalic")

INK, INK2, CIZGI, VURGU, UYARI = colors.HexColor("#191919"), colors.HexColor("#555555"), \
    colors.HexColor("#c2c2c2"), colors.HexColor("#257de0"), colors.HexColor("#b03030")
KENAR = 2.5 * cm
GENISLIK = A4[0] - 2 * KENAR

S = {}
S["govde"] = ParagraphStyle("govde", fontName="TNR", fontSize=12, leading=14.4, textColor=INK,
                            alignment=TA_JUSTIFY, spaceAfter=6)
S["h1"] = ParagraphStyle("h1", parent=S["govde"], fontName="TNR-Bold", fontSize=14, leading=17,
                         spaceBefore=16, spaceAfter=7, alignment=TA_LEFT, keepWithNext=1)
S["h2"] = ParagraphStyle("h2", parent=S["govde"], fontName="TNR-Bold", fontSize=12.5, leading=15,
                         spaceBefore=11, spaceAfter=5, alignment=TA_LEFT, keepWithNext=1)
S["h3"] = ParagraphStyle("h3", parent=S["govde"], fontName="TNR-Italic", fontSize=12, leading=14.4,
                         spaceBefore=8, spaceAfter=4, alignment=TA_LEFT, keepWithNext=1)
S["baslik"] = ParagraphStyle("baslik", parent=S["govde"], fontName="TNR-Bold", fontSize=18, leading=22,
                             alignment=TA_CENTER, spaceAfter=10)
S["altbaslik"] = ParagraphStyle("altbaslik", parent=S["govde"], fontSize=12.5, leading=15.5,
                                alignment=TA_CENTER, spaceAfter=14, textColor=INK2)
S["madde"] = ParagraphStyle("madde", parent=S["govde"], leftIndent=16, bulletIndent=4, spaceAfter=3,
                            bulletFontName="TNR", bulletFontSize=12)
S["tablo"] = ParagraphStyle("tablo", parent=S["govde"], fontSize=9, leading=11, alignment=TA_LEFT, spaceAfter=0)
S["tablo_b"] = ParagraphStyle("tablo_b", parent=S["tablo"], fontName="TNR-Bold")
S["altyazi"] = ParagraphStyle("altyazi", parent=S["govde"], fontSize=10, leading=12.4, textColor=INK2,
                              spaceBefore=4, spaceAfter=10)
S["kunye"] = ParagraphStyle("kunye", parent=S["govde"], fontSize=10, leading=13, textColor=INK2,
                            alignment=TA_CENTER, spaceAfter=4)
S["icindekiler"] = ParagraphStyle("ic", parent=S["govde"], spaceAfter=2, alignment=TA_LEFT)
S["kaynak"] = ParagraphStyle("kaynak", parent=S["govde"], fontSize=11, leading=13.5, leftIndent=18,
                             firstLineIndent=-18, spaceAfter=5)


def P(metin, stil="govde"):
    return Paragraph(metin, S[stil])


def madde(metin, isaret="•"):
    return Paragraph(metin, S["madde"], bulletText=isaret)


def eksik(ne: str) -> str:
    """Tamamlanacak bilgiler belgede görünür biçimde işaretlenir (asla tahminle doldurulmaz)."""
    return f'<font color="#b03030"><b>[Tamamlanacak: {ne}]</b></font>'


def tablo(satirlar, genislikler, basliklar=None, hiza=None, kucuk=False):
    veri = []
    if basliklar:
        veri.append([Paragraph(b, S["tablo_b"]) for b in basliklar])
    for r in satirlar:
        veri.append([x if isinstance(x, Paragraph) else Paragraph(str(x), S["tablo"]) for x in r])
    t = Table(veri, colWidths=genislikler, repeatRows=1 if basliklar else 0, hAlign="LEFT")
    stil = [("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LINEBELOW", (0, 0), (-1, 0 if basliklar else -1), 0.8, CIZGI),
            ("LINEABOVE", (0, 0), (-1, 0), 0.8, CIZGI),
            ("LINEBELOW", (0, -1), (-1, -1), 0.8, CIZGI),
            ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4)]
    if basliklar:
        stil.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f4f4f4")))
    t.setStyle(TableStyle(stil))
    return t


SEKIL_KLASORU = Path(__file__).resolve().parent / "sekiller"   # uret() çalıştırma klasörüne göre günceller


def sekil(no, sekiller, oran=1.0):
    """Şekli altyazısıyla birlikte, sayfada bölünmeden yerleştirir."""
    s = sekiller[str(no)]
    yol = Path(s["dosya"])
    if not yol.is_absolute():
        yol = SEKIL_KLASORU / yol
    from PIL import Image as PILImage  # matplotlib ile birlikte gelir
    with PILImage.open(yol) as im:
        w, h = im.size
    g = GENISLIK * oran
    img = Image(str(yol), width=g, height=g * h / w)
    alt = P(f"<b>Şekil {no}.</b> {s['baslik']}. {s['altyazi']} <i>Nasıl okunur:</i> {s['nasil']}", "altyazi")
    return KeepTogether([img, alt])


def tablo_altyazi(no, metin):
    return P(f"<b>Tablo {no}.</b> {metin}", "altyazi")


def alt_bilgi(canvas, doc):
    canvas.saveState()
    canvas.setFont("TNR", 9)
    canvas.setFillColor(INK2)
    canvas.drawString(KENAR, 1.4 * cm, "KerMA sentezi ve keratin ekstraksiyonu optimizasyonu · araştırma raporu")
    canvas.drawRightString(A4[0] - KENAR, 1.4 * cm, f"{canvas.getPageNumber()}")
    canvas.setStrokeColor(CIZGI)
    canvas.setLineWidth(0.5)
    canvas.line(KENAR, 1.75 * cm, A4[0] - KENAR, 1.75 * cm)
    canvas.restoreState()


def icerik(V, sekiller) -> list:
    """Raporun bütün akışı. Her sayı V'den (rapor_verileri.json) gelir."""
    g = V["gsr_oncesi"]
    ker = V["keratin"]
    ph = V["ph"]
    ger = V["gerceklesen"]
    bes = g["bes_kosul_4sa"]
    eks = V["girdiler"]["eksik"]
    nmr_satir = Y.kosul_satirlari(V)
    olculen_var = any(s["olculen"] is not None for s in nmr_satir)
    akdag = next(r for r in ker["J"]["referans"] if r["ad"].startswith("Akdağ tarifi, 16"))
    kendi = ker["kendi"]
    e = []
    E = e.append

    def bilgi(anahtar, ne, birim=""):
        v = eks.get(anahtar)
        if v in (None, ""):
            return eksik(ne)
        if isinstance(v, float):
            return f"{tr(v, 2 if v < 10 else 0)}{birim}"
        return f"{v}{birim}"

    # ── Kapak ────────────────────────────────────────────────────────────────
    E(Spacer(1, 1.2 * cm))
    E(P("Koyun yünü keratininden KerMA sentezinin Bayesçi modelleme ve "
        "Gauss süreci regresyonuyla optimizasyonu", "baslik"))
    E(P("Üç modelin kurulması, deney öncesi koşul önerileri, laboratuvar kısıtları nedeniyle yapılan "
        "uyarlamalar ve 20 Aralık 2026 sentezinin sonuçları", "altbaslik"))
    E(P("Araştırma raporu · kaynak belge", "kunye"))
    E(P("Bu belge, proje raporunun yazımında kullanılmak üzere hazırlanmış ayrıntılı bir kaynaktır. "
        "Bütün sayılar projenin kendi kodundan ve ölçüm kayıtlarından üretilmiştir.", "kunye"))
    E(Spacer(1, 0.5 * cm))
    E(sekil(1, sekiller, 0.98))
    E(Spacer(1, 0.2 * cm))
    E(P("<b>İçindekiler</b>", "h2"))
    for satir in ["0. Yapay zekâ kullanımı ve ekibin katkısı",
                  "1. Özet", "2. Amaç", "3. Giriş", "4. Yöntem",
                  "5. Bulgular", "6. Sonuç ve tartışma", "7. Öneriler", "8. Kaynaklar", "9. Ekler"]:
        E(P(satir, "icindekiler"))
    E(PageBreak())

    # ── 0. Yapay zekâ ve ekip katkısı ────────────────────────────────────────
    E(P("0. Yapay zekâ kullanımı ve ekibin katkısı", "h1"))
    E(P("Bu bölüm en başta yer alıyor, çünkü TÜBİTAK'ın Destek Süreçlerinde Üretken Yapay Zekânın Sorumlu ve "
        "Güvenilir Kullanımı Rehberi, proje hazırlığında üretken yapay zekâdan önemli ölçüde yararlanılması "
        "durumunda bunun şeffaf biçimde beyan edilmesini zorunlu tutuyor. Rehbere göre kod üretimi, veri "
        "analizi ve görsel oluşturma «önemli ölçüde kullanım» sayılıyor; bu çalışmada üçü de yapıldı."))

    E(P("0.1. Yapay zekânın yaptığı işler", "h2"))
    E(P("Kullanılan araç: Anthropic'in Claude modeli (Claude Code arayüzü; Opus 5 ve Opus 5.5 sürümleri), "
        "Aralık 2026 boyunca. Yaptığı işler:"))
    for m in ["üç modelin Python kodunun yazılması (<i>kerma_model.py</i>, <i>keratin_model.py</i> ve "
              "analiz betikleri);",
              "literatür taramasında ekiple birlikte çalışılması: makalelerin bulunması, okunamayan "
              "değerlerin işaretlenmesi, eğitim veri dosyasının tablolara dönüştürülmesi;",
              "pH, tampon ve asit-baz hesaplarının yapılması;",
              "bu belgedeki bütün şekillerin çizilmesi;",
              "bu raporun ve daha önceki iki Sonuçlar belgesinin metin taslaklarının yazılması."]:
        E(madde(m))
    E(P("Modellerin ürettiği hiçbir sayı doğrudan sonuç olarak alınmadı: her model, bilinen literatür "
        "değerleriyle sınandı (bölüm 4.4) ve bütün çıktılar ekip tarafından kontrol edildi. Deney verileri "
        "yalnız laboratuvar kayıtlarından gelir; yapay zekâ hiçbir ölçüm değeri üretmedi."))

    E(P("0.2. Ekibin katkısı", "h2"))
    E(tablo([
        ["Problemin ve yöntemin belirlenmesi",
         "Konunun seçilmesi, KerMA sentezinin optimize edilecek problem olarak tanımlanması ve bu işin "
         "modellemeyle yapılmasına karar verilmesi"],
        ["Başarı ölçütleri",
         "Beş ölçütün (H-1…H-5) ve eşiklerinin belirlenmesi; H-4 için 7. günde kalan kütle ≥ %50 eşiği "
         "ekip kararıdır; H-1 ve H-2'nin zorunlu sayılması"],
        ["Veri derleme",
         "Literatür taramasının birlikte yapılması; ekibin elindeki ve farklı laboratuvarlardan gelen "
         "makalelerin sağlanması; üniversite derlemesinin (<i>kerma_ai.xlsx</i>) eklenmesi; keratin "
         "modeli için 11 makalenin seçilip gönderilmesi"],
        ["Model kararları",
         "Öncül stratejisinin seçilmesi; doğrulanamayan Jiang 2026 değerinin öncülden çıkarılması; "
         "destekleyici satırlara ek sapma verilmesi; Q1/Q2 testlerinin ayrılması; güvenin etiket yerine "
         "yüzde olarak istenmesi; ekstraksiyonda yalnız iki yöntemin kapsanması; verim tanımının "
         "sabitlenmesi"],
        ["Laboratuvar bilgisi",
         "Akdağ 2026'daki %65'in tanımının ve gerçek sürenin (gece boyu ~16 sa) öğrenilmesi; yünün "
         "tamamen çözündüğünün bildirilmesi; NaOH damla hacmi tahmini (30–40 µL) ve 1 M NaOH önerisi"],
        ["Deney tasarımı",
         "Malzeme ve zaman kısıtlarının konulması; dört koşulun birer kez denenmesine karar verilmesi; "
         "koşul başına 0,625 g keratin ve 12,5 mL tampon ölçeğinin seçilmesi; diyaliz düzeninin "
         "belirlenmesi; derecenin ¹H NMR ile ölçülmesi"],
        ["Deneyler",
         "Keratin ekstraksiyonu; 20 Aralık 2026'da dört sentezin yapılması; ekleme sırasında 30 pH "
         "ölçümü ve 49 damla NaOH ile pH kontrolü; durdurma, diyaliz ve liyofilizasyon"],
        ["Kayıt",
         "Sentez kayıt dosyasının doldurulması; pH, saat, NaOH ve tartım kayıtlarının tutulması"],
        ["Ölçüm ve model güncellemesi",
         "¹H NMR, FTIR ve DSC ölçümleri; sonuçların giriş dosyasına girilip modelin ekip tarafından "
         "yeniden çalıştırılması (Ek 5)"],
    ], [4.6 * cm, GENISLIK - 4.6 * cm], ["Aşama", "Ekibin yaptığı"]))
    E(tablo_altyazi(1, "Ekibin çalışmadaki katkısı."))

    E(P("0.3. Başvuru formu için beyan taslağı", "h2"))
    E(P("Aşağıdaki metin, başvuru sistemindeki yapay zekâ kullanım beyanı alanına uyarlanabilir."))
    E(tablo([
        ["Kullanılan araç ve sürüm", "Anthropic Claude (Claude Code arayüzü), Opus 5 ve Opus 5.5 sürümleri"],
        ["Hangi aşamalarda", "Literatür taraması ve özetleme; modellerin Python kodunun yazılması; veri "
         "analizi ve istatistiksel hesaplar; şekillerin üretilmesi; rapor metinlerinin taslaklandırılması"],
        ["Kullanımın niteliği", "Kod üretimi, veri analizi, görselleştirme ve ilk taslak oluşturma. Araştırma "
         "sorusu, yöntem seçimi, başarı ölçütleri ve bütün deneyler proje ekibine aittir."],
        ["Doğrulama", "Modellerin çıktıları bilinen literatür değerleriyle ve birini dışarıda bırak "
         "sınamalarıyla kontrol edildi; kaynaklar özgün metinlerden doğrulandı; ölçüm verileri yalnız "
         "laboratuvar kayıtlarından alındı."],
    ], [4.6 * cm, GENISLIK - 4.6 * cm]))
    E(PageBreak())

    # ── 1. Özet ──────────────────────────────────────────────────────────────
    E(P("1. Özet", "h1"))
    E(P(f"Keratin metakrilat (KerMA), koyun yünü keratininden elde edilen ve ışıkla çapraz bağlanabilen bir "
        f"biyomalzemedir. Sentezinde metakrilik anhidrit (MAA) miktarı, pH ve süre gibi koşullar "
        f"metakrilasyon derecesini belirler; ancak literatürde KerMA için kullanılabilir yalnız iki ölçüm "
        f"vardır. Bu çalışmada, az veriyle çalışabilen üç model kuruldu: koyun yününden keratin verimini "
        f"tahmin eden Bayesçi mekanistik bir model, sentez koşullarından metakrilasyon derecesini "
        f"belirsizliğiyle birlikte tahmin eden bir Gauss süreci regresyonu ve sıradaki deneyi seçen bir "
        f"Bayesçi optimizasyon döngüsü. Modeller, dört laboratuvarın yayımlanmış verileri ve kendi "
        f"laboratuvarımızın kayıtlarıyla eğitildi. Keratin modelinin L-sistein önerisi uygulandı ve "
        f"{tr(ker['kendi']['yun_g'] or 0, 2)} g yünden {tr(ker['kendi']['keratin_g'], 1)} g keratin elde "
        f"edildi; verim %{tr(ker['kendi']['tartilan_yuzde'], 1)}. Bu, modelin aynı koşul için beklediğinin "
        f"{tr(abs(ker['kendi']['fark']), 0)} puan üstündedir ve modelin SDS hakkındaki varsayımının bu "
        f"koşullarda geçerli olmadığını gösterir. "
        f"KerMA modeli, iki zorunlu ölçütü %95 güvenle sağlayan beş koşul önerdi "
        f"({tr(bes[0]['reaktif_ml_g'], 2)}–{tr(bes[-1]['reaktif_ml_g'], 2)} mL MAA / g keratin). Zaman ve "
        f"malzeme kısıtları nedeniyle bu koşulların dördü birer kez denendi; biri döküldüğü için üç sentez "
        f"tamamlandı. Sentezlerde pH, her MAA porsiyonundan sonra ölçülüp düzeltildi; bu kayıtlardan "
        f"tampon eğrisi çıkarıldı ve bir damla NaOH'un hacmi bağımsız olarak {tr(ph['toplu_ul'], 0)} µL "
        f"bulundu. {Y.ozet_cumle(V)}"))
    E(P("<b>Anahtar kelimeler:</b> keratin metakrilat, Gauss süreci regresyonu, Bayesçi optimizasyon, "
        "metakrilasyon derecesi, deney tasarımı"))

    # ── 2. Amaç ──────────────────────────────────────────────────────────────
    E(P("2. Amaç", "h1"))
    E(P("Bu çalışmanın amacı, KerMA sentezinde hedeflenen metakrilasyon derecesini en az MAA ile ve "
        "güvenilir biçimde veren koşulları, çok sayıda deneme yapmadan bulmaktır. Somut hedefler:"))
    for m in ["koyun yününden keratini en yüksek verimle elde eden ekstraksiyon koşulunu belirlemek, çünkü "
              "bütün KerMA denemeleri tek bir keratin partisiyle yapılmalıdır;",
              "sentez koşullarından metakrilasyon derecesini, belirsizliğiyle birlikte tahmin eden bir model "
              "kurmak;",
              "bu modelle denenmeye değer koşulları seçmek ve deney sayısını en aza indirmek;",
              "deney sonuçlarını modele geri vererek tahminleri kendi laboratuvarımızın verisiyle "
              "düzeltmek."]:
        E(madde(m))
    E(P("Projenin beş başarı ölçütü vardır. İlk ikisi zorunludur: H-1, metakrilasyon derecesinin her partide "
        "en az %55 olması; H-2, hidrojelin basma modülünün en az 15 kPa olması. H-3 (şişme %300–600), H-4 "
        "(yedinci günde kalan kütle ≥ %50) ve H-5 (hücre canlılığı ≥ %70) ikincil ölçütlerdir. Bu rapor "
        "ağırlıklı olarak H-1 ile ilgilidir, çünkü sentez koşullarının doğrudan belirlediği ölçüt odur."))

    # ── 3. Giriş ─────────────────────────────────────────────────────────────
    E(P("3. Giriş", "h1"))
    E(P("Keratin, yün ve saçın temel proteinidir ve kesim atığı olan yün, büyük ölçüde değerlendirilmeyen bir "
        "kaynaktır. Keratinin biyomalzeme olarak kullanılabilmesi için önce yünden çıkarılması, sonra "
        "ışıkla sertleşebilir hâle getirilmesi gerekir. Yünü bir arada tutan iki tür bağ vardır: sistin "
        "kalıntıları arasındaki disülfit köprüleri ve hidrojen bağlarıyla hidrofobik etkileşimler. "
        "Disülfitleri bir indirgen (L-sistein ya da 2-merkaptoetanol) kırar; üre ise hidrojen bağlarını "
        "çözerek lifi şişirir ve kopan zincirleri çözeltide tutar. İkisi birlikte gerekir."))
    E(P("Metakrilasyon, proteinin lizin yan zincirlerindeki ve N-uçlarındaki serbest amin gruplarına "
        "metakrilik anhidrit eklenmesidir. Tepkime yalnız yüksüz amin grubuyla yürür, bu yüzden bazik pH "
        "gerekir; ancak MAA hem amine eklenirken hem de suda hidroliz olurken asit üretir ve pH düşer. "
        "Jelatin için bu kimya iyi çalışılmıştır: Shirahama ve ark. (2016) karbonat tamponunun fosfattan "
        "çok daha verimli olduğunu, Lee ve ark. (2015) ise pH'ın tepkime boyunca yeniden ayarlanmasının "
        "dereceyi %76'dan %97'ye çıkardığını göstermiştir. Keratinde ise durum farklıdır: yünde lizin "
        "oranı düşüktür (amino asitlerin yaklaşık %3'ü), bu yüzden aynı dereceye ulaşmak için çok daha "
        "fazla MAA gerekir."))
    E(P("Literatürdeki boşluk şudur: KerMA için koşul–derece ilişkisini kuracak veri neredeyse yoktur. "
        "Yaptığımız taramada, kendi protokolümüzle karşılaştırılabilir ve sayısal derecesi bildirilmiş "
        "yalnız iki KerMA noktası bulunabildi; üçüncü bir değer, kaynağına kadar izlendiğinde "
        "doğrulanamadı ve modelden çıkarıldı (bölüm 4.2). Bu yüzden klasik deneme-yanılma ya da çok "
        "sayıda deneyle yapılan yüzey tasarımı yöntemleri bu problem için uygun değildir: elde o kadar "
        "deney yapacak keratin de, zaman da yoktur."))
    E(P("Bu çalışmanın literatürdeki benzer çalışmalardan ayrılan yönü, az veriyle çalışmak üzere kurulmuş "
        "iki yaklaşımı birlikte kullanmasıdır. Birincisi, kimyasal mekanizmayı bir denklem olarak yazıp "
        "parametrelerini Bayesçi çıkarımla öğrenmek; ikincisi, jelatin gibi iyi çalışılmış bir proteinden "
        "eğri biçimini aktarıp üzerine Gauss süreci regresyonu koymak. Her iki yaklaşım da tahminle "
        "birlikte belirsizlik verir, bu da hangi deneyin yapılmaya değer olduğunu hesaplamayı mümkün kılar."))

    # ── 4. Yöntem ────────────────────────────────────────────────────────────
    E(P("4. Yöntem", "h1"))
    E(P("4.1. İzlenen yol", "h2"))
    E(P("Çalışma, Şekil 1'deki döngüyü izledi. Önce literatür ve ekip verisi derlendi; bu veriyle iki model "
        "eğitildi. Keratin modeli ekstraksiyon koşulunu, KerMA modeli sentez koşullarını önerdi. Öneriler "
        "laboratuvar kısıtlarına göre uyarlanıp uygulandı; ölçüm sonuçları modele geri verilecek ve "
        "Bayesçi optimizasyon bir sonraki turu seçecek. Aralık 2026 takvimi:"))
    E(tablo([
        ["2 Aralık", "Eğitim veri dosyasının derlenmesi; KerMA modelinin ilk sürümü"],
        ["3–4 Aralık", "Literatür öncüllerinin eklenmesi; doğrulanamayan satırın çıkarılması; beş ölçütün "
         "ve stres testlerinin modele girmesi"],
        ["5 Aralık", "Beş koşullu öneri ve protokol belgesinin hazırlanması"],
        ["6–8 Aralık", "Keratin ekstraksiyon modelinin kurulması; laboratuvarın yanıtıyla güncellenmesi"],
        [f"~{bilgi('ekstraksiyon_tarihi', 'ekstraksiyon tarihi')}",
         f"Keratin ekstraksiyonu (Akdağ tarifi); {tr(kendi['keratin_g'], 1)} g keratin elde edildi"],
        ["19 Aralık", "Malzeme kısıtı nedeniyle dört koşullu plana geçilmesi; tasarımın simülasyonla seçilmesi"],
        ["20 Aralık", "Dört sentez; üçünün tamamlanması; diyalizin başlaması"],
        ["23 Aralık", "Diyalizin bitmesi"],
        [bilgi("kerma_liyofilizasyon", "liyofilizasyon tarihleri"), "Liyofilizasyon"],
        [bilgi("nmr_tarih", "NMR tarihi") if eks.get("nmr_tarih") else eksik("NMR ölçüm tarihi"),
         "¹H NMR ile metakrilasyon derecesinin ölçülmesi"],
    ], [3.6 * cm, GENISLIK - 3.6 * cm], ["Tarih", "Yapılan iş"]))
    E(tablo_altyazi(2, "Çalışmanın takvimi."))

    E(P("4.2. Veri derleme", "h2"))
    s1 = sum(1 for r in g["harita"] if r["sistem"] == "S1")
    E(P(f"İki ayrı veri kümesi derlendi. KerMA tarafındaki tabloda {s1} KerMA satırı, karbonat tamponunda "
        f"TNBS ile ölçülmüş 6 jelatin satırı ve PBS'te NMR ile ölçülmüş 24 jelatin satırı var; ayrıca "
        f"yöntemi ya da girdileri uymadığı için kullanılmayan satırlar da kayıtta tutuldu. KerMA "
        f"satırlarının yalnız ikisi modelin başlangıç eğrisini kurabilecek nitelikte: diğerlerinin ya MAA "
        f"miktarı bilinmiyor ya da ölçüm yöntemi farklı. Keratin tarafında 19 ekstraksiyon çalışması "
        f"tarandı; bunların 7'si modele girdi, 12'si yöntem ya da tanım farkı nedeniyle yalnız "
        f"karşılaştırmada kullanıldı."))
    E(P("Veri derlemede üç kural uygulandı. Birincisi, okunamayan hiçbir değer tahminle doldurulmadı; eksik "
        "alan eksik bırakıldı. İkincisi, her satırın kaynağı, DOI'si ve nasıl okunduğu (tam metin, özet, "
        "derleme tablosu) kaydedildi. Üçüncüsü, farklı yöntemlerle ölçülmüş dereceler birleştirilmedi; "
        "TNBS ve NMR ayrı sütunlarda tutuldu."))
    E(P("Bu kuralların önemli bir sonucu oldu. Jiang ve ark. (2026) KerMA için %80'lik bir derece bildiriyor "
        "ve bunu Bedir ve ark. (2024)'e dayandırıyordu. Bedir'in yayımlanmış metni incelendiğinde o "
        "makalenin KerMA derecesi bildirmediği, aktarılan değerin başka bir çalışmanın jelatin sonucu "
        "olduğu görüldü. Bu yüzden söz konusu satır modelden çıkarıldı. Çıkarılmasaydı model çok daha "
        "iyimser olurdu: aynı koşul için %71,5 yerine %74,1 tahmin ediyor ve güveni %95 yerine %99 "
        "gösteriyordu."))
    E(sekil(7, sekiller))

    E(P("4.3. Model 1: keratin ekstraksiyon verimi", "h2"))
    E(P("Elde yalnız 7 gözlem ve dört farklı laboratuvar olduğu için serbest bir model ezber yapardı. Bunun "
        "yerine kimyaya dayanan tek bir denklem yazıldı ve parametreleri Bayesçi çıkarımla öğrenildi:"))
    E(P("<i>Saf verim = D<sub>max</sub> × (indirgeme tamlığı) × (çözünme kinetiği) × (uzun ısıtma kaybı) × "
        "(diyaliz geri kazanımı) × (SDS etkisi)</i>", "govde"))
    E(P("Buradaki çözünme hızı sıcaklıkla Arrhenius yasasına göre, üre derişimiyle de (üre/8)<sup>β</sup> "
        "oranında artar. Gözlenen değer, modelin tahminine laboratuvar sapması ve ölçüm hatası "
        "eklenerek elde edilir; SDS'li gravimetrik ölçümlerde keratine bağlı kalan SDS de tartıya "
        "girdiği için ayrı bir terimle hesaba katılır."))
    n_oncul = f"{ker['J']['n_oncul']:,}".replace(",", ".")
    E(P(f"Eğitim şöyle yapıldı: 11 parametrenin her biri için literatürden ve kimyadan gelen bir başlangıç "
        f"aralığı (öncül) belirlendi. Bu aralıklardan {n_oncul} parametre seti çekildi ve her set, 7 gözlemi "
        f"ne kadar iyi açıkladığına göre ağırlıklandırıldı. Uyarlamalı önem örneklemesiyle geriye akla "
        f"yatkın 4 000 set kaldı. Şekil 3 hangi parametrenin veriden ne kadar öğrenildiğini gösteriyor."))
    E(sekil(2, sekiller))
    E(sekil(3, sekiller))

    E(P("4.4. Model 2: KerMA metakrilasyon derecesi", "h2"))
    E(P("KerMA tarafında kullanılabilir yalnız iki ölçüm olduğu için modelin iki katmanı var. Alt katman, "
        "literatürden kurulmuş bir başlangıç eğrisidir: bir doygunluk (Hill) eğrisi, süre kinetiği ve pH "
        "cezasının çarpımı. Eğrinin biçimi jelatin verilerinden ortak uydurmayla bulunur; konumu ise iki "
        "KerMA noktasından gelir. pH cezası, pH korunmadığında MAA'nın etkisini azaltan bir çarpandır ve "
        "jelatin ölçümleriyle kalibre edilmiştir."))
    E(P(f"Üst katman bir Gauss süreci regresyonudur (Matérn 5/2 çekirdeği). Bu katman, başlangıç eğrisinin "
        f"açıklayamadığı farkı veriden öğrenir. Uzunluk ölçekleri jelatin verisinden aktarıldı; partiden "
        f"partiye farkın standart sapması {tr(g['oncul']['sigma'], 0)} puan alındı. Başlangıç eğrisinin "
        f"parametrelerindeki belirsizlik de modelin kovaryansına ekleniyor, böylece veriden uzak "
        f"bölgelerde belirsizlik kendiliğinden büyüyor."))
    E(P(f"Modelin bulduğu önemli bir sonuç şudur: keratin, aynı dereceye ulaşmak için jelatinden "
        f"{tr(g['oncul']['K_orani'])} kat fazla MAA istiyor. Bu oran, eğitim veri dosyasındaki bağımsız "
        f"hesapla (yaklaşık 6 kat) uyumludur."))
    E(sekil(8, sekiller))

    E(P("4.5. Model 3: sıradaki deneyin seçilmesi", "h2"))
    E(P("Amaç en az MAA ile ölçütleri sağlamak olduğu için, her aday koşula bir edinim puanı verilir:"))
    E(P("<i>edinim = (MAA tasarrufu) × P(derece ≥ %55) × P(basma modülü ≥ 15 kPa)</i>"))
    E(P("Bu, kısıtlı beklenen iyileşme ölçüsüdür. Yüksek MAA'da başarı şansı yüksektir ama tasarruf yoktur; "
        "düşük MAA'da tersi geçerlidir. Çarpımın tepe noktası ikisini birden gözeten koşuldur. Bir turda "
        "üç koşul önerilirken, seçilen her koşulun sonucu tahmin edildiği kadar çıkmış gibi varsayılır ve "
        "sonraki seçim buna göre yapılır; böylece öneriler birbirini tekrarlamaz. Durma kuralı: art arda "
        "üç turda beklenen iyileşme 2 puanın altında kalır ve ölçütleri sağlama olasılığı %95'i aşarsa "
        "optimizasyon durur."))
    E(sekil(12, sekiller))

    E(P("4.6. Kullanılan doğrulama testleri", "h2"))
    E(P("Modeller, tahmin ürettikleri için değil, sınandıkları için güvenilir sayılabilir. Üç tür test "
        "uygulandı."))
    E(P("<b>Birini dışarıda bırak.</b> Her gözlem sırayla veri kümesinden çıkarılır, model kalan verilerle "
        "yeniden eğitilir ve çıkarılan gözlemi tahmin etmesi istenir. Keratin modelinde beş gözlemin beşi "
        "de modelin %90 aralığına düştü (Şekil 4). KerMA tarafında jelatin verisiyle yapılan aynı test, "
        f"ortalama {tr(g['s3_ozet']['RMSE'], 2)} puanlık bir hata verdi; aynı veride yalnız doygunluk "
        f"eğrisi kullanılsaydı hata {tr(g['s3_ozet']['hill_rmse'], 2)}, verilerin ortalaması söylenseydi "
        f"{tr(g['s3_ozet']['sabit_rmse'], 2)} puan olurdu (Şekil 9)."))
    E(P("<b>Stres testleri.</b> Modelin bilmediği konular kötü çıkarsa ne olacağı hesaplanır. KerMA "
        "modelinde beş senaryo var: keratinin jelatinden dört kat yavaş tepkimeye girmesi, partiden "
        "partiye farkın daha büyük olması, doğrulanmamış literatür noktasına daha az güvenilmesi, eğri "
        "biçiminin iki kat belirsiz olması ve hidrojel ölçümünün iki kat değişken olması. Bu "
        "senaryolardaki en düşük güven, «temkinli güven» olarak raporlanır (Şekil 11)."))
    E(P("<b>Ön-sonsal tasarım testi.</b> Hangi koşulların deneneceğine karar vermek için, modelin kendi "
        "öncülünden 20 000 «gerçek» eğri simüle edildi. Her aday tasarım için bu eğriler üzerinde bütün "
        "süreç tekrarlandı: deneyler yapılmış gibi veri üretildi, model güncellendi ve önerisinin doğru "
        "olup olmadığına bakıldı (Şekil 13)."))
    E(sekil(4, sekiller))
    E(sekil(9, sekiller))

    E(P("4.7. Deney öncesi önerilen koşullar", "h2"))
    E(P("Modeller eğitildikten sonra, deneylerden önce iki öneri kümesi üretildi."))
    E(P(f"<b>Keratin ekstraksiyonu.</b> Model, laboratuvarın dayandığı Akdağ tarifinden (70 °C, ~16 sa, "
        f"4,5 M üre, SDS'li) daha yüksek verimli bir koşul bulamadı. Önerilen koşul (60 °C, 24 sa, 8 M üre) "
        f"ile şimdiki tarifin beklenen verimi arasında 1 puandan az fark var: ikisi de yaklaşık "
        f"%{tr(akdag['verim_ort'], 0)} saf keratin. Önerilenin tek üstünlüğü üre maruziyetinin daha düşük "
        f"olmasıydı (Akdağ tarifinin 0,70 katı), bu da karbamilasyon denen yan tepkimeyi azaltır. "
        f"Karbamilasyon, metakrilasyonun hedefi olan amin gruplarını bloke ettiği için önemlidir."))
    E(P("Modelin L-sistein yolu için önerisi: 60 °C, 24 saat, 8 M üre, 0,165 M L-sistein, yün:çözelti 1:20, "
        "SDS'li, pH 10,5. L-sistein 2-merkaptoetanolden çok daha az zehirlidir; model iki indirgeni yalnız "
        "doz üzerinden ayırdığı (yöntemin adı denkleme girmez) ve indirgeme yaklaşık 1,2 mmol/g'ın üstünde "
        "doyduğu için ikisinin beklenen verimi aynı çıkıyordu. Laboratuvar bu öneriyi uyguladı; sonucu ve "
        "modelin bu koşulda nerede yanıldığı bölüm 5.1'dedir."))
    E(sekil(5, sekiller))
    E(sekil(6, sekiller))
    E(P("<b>KerMA sentezi.</b> Model, iki zorunlu ölçütü %95 güvenle sağlayan beş koşul önerdi. Beşinde de "
        "keratin derişimi, tampon, pH, sıcaklık, süre ve saflaştırma aynıdır; yalnız MAA miktarı değişir."))
    E(KeepTogether([
        tablo([[f"{i}", tr(r["reaktif_ml_g"], 2), f"%{tr(r['mu'])}",
                f"%{tr(r['alt_%95'], 0)}–{tr(r['ust_%95'], 0)}", f"%{tr(100 * r['P_derece_esik'])}",
                f"%{tr(100 * r['P_temkinli'])}"] for i, r in enumerate(bes, start=1)],
              [1.4 * cm, 2.6 * cm, 2.9 * cm, 3.6 * cm, 2.4 * cm, GENISLIK - 12.9 * cm],
              ["Koşul", "MAA (mL/g)", "Beklenen derece", "Bir partinin %95 aralığı", "P(≥ %55)",
               "Temkinli güven"]),
        tablo_altyazi(3, "Deney öncesi önerilen beş koşul. Ortak koşullar: %5 (a/h) keratin, 0,25 M "
                         "NaHCO<sub>3</sub> tamponu, başlangıç pH 9,0, 50 °C, 4 saat, MAA altı porsiyonda "
                         "ve her porsiyondan sonra pH yeniden ayarlanarak.")]))
    E(sekil(10, sekiller))
    E(sekil(11, sekiller))

    E(P("4.8. Kısıtlar ve koşulların uyarlanması", "h2"))
    E(P("Önerilen plan, her koşulun üç kez tekrarlanmasını öngörüyordu (toplam 15 sentez). Üç kısıt bunu "
        "imkânsız kıldı:"))
    for m in [f"<b>Malzeme.</b> Elde tek bir ekstraksiyon partisinden {tr(kendi['keratin_g'], 1)} g keratin "
              f"vardı. Önerilen plan yaklaşık 132 g keratin isterdi.",
              "<b>Zaman.</b> Sonuçların 4 Ocak 2027'ye yetişmesi gerekiyordu; diyaliz ve liyofilizasyon tek "
              "başına bir haftaya yakın sürüyor.",
              "<b>Ölçüm kapasitesi.</b> Derece TNBS yerine ¹H NMR ile ölçülüyor ve cihaz sırası sınırlı."]:
        E(madde(m))
    E(P("Bu yüzden beş koşuldan dördü birer kez denenmeye karar verildi. Hangi dördü olacağı rastgele "
        "seçilmedi: simülasyonla sınandı (Şekil 13). Sonuç, iki ucun (en düşük ve en yüksek MAA) mutlaka "
        "korunması, ortadaki üç koşuldan birinin düşürülmesinin ise neredeyse hiç bilgi kaybettirmemesi "
        "oldu. Bir koşulu düşürmenin bedeli yarım puandan azdır."))
    E(sekil(13, sekiller))
    E(P("Aşağıdaki tablo, önerilen koşullarla uygulananları karşılaştırıyor. Modelin etkisi hesaplanabilen "
        "sapmalarda sayı verildi; hesaplanamayanlar risk olarak işaretlendi."))
    E(tablo([
        ["Tekrar sayısı", "Koşul başına 3 sentez", "Koşul başına 1 sentez",
         "Malzeme ve zaman", "Parti farkı ölçülemiyor; belirsizlik ±10 puanda kalıyor"],
        ["Koşul sayısı", "5 koşul", "4 koşul (biri döküldü, 3 kaldı)",
         "Malzeme", "Simülasyonla sınandı: 0,3–0,5 puan bilgi kaybı"],
        ["MAA ekleme düzeni", "6 porsiyon, 30 dk arayla",
         "8–9 porsiyon, ~2 dk arayla, 16 dakikada",
         "Uygulama kolaylığı", "Modelin «pH korunmuş» düzeniyle aynı sayılır: her porsiyondan sonra pH "
         "ölçülüp düzeltildi"],
        [f"Tepkime süresi", "4 saat", f"{tr(SURE_SA)} saat",
         "Günün zamanı", "Modelle hesaplandı: tahmini 0,3 puan düşürüyor"],
        ["Derece ölçümü", "TNBS", "¹H NMR", "Cihaz erişimi",
         "Aynı örnekte iki yöntem arasında ~1 puan fark beklenir (Zhu ve ark., 2019)"],
        ["Diyaliz", "En az 7 gün", "3 gün, su saat başı 2–3 kat hacimde",
         "4 Ocak hedefi", "<b>Risk:</b> modelde değişken değil. Kalan MAA NMR'de dereceyi yüksek "
         "gösterebilir; kalan asit H-5'i düşürebilir. Saatlik su değişimi riski azaltır"],
        ["Karıştırma", "≥ 500 rpm", "300 rpm", "Cihaz",
         "Modelde değişken değil; çözünme sorunu olmadıysa etkisiz"],
        ["Başlangıç pH'ı", "9,5", "9,20–9,36", "Uygulama",
         "Karbonat rezervi daha düşük başladı; tampon daha erken tükendi"],
    ], [2.6 * cm, 2.5 * cm, 3.5 * cm, 2.2 * cm, GENISLIK - 10.8 * cm],
        ["Konu", "Önerilen", "Uygulanan", "Neden", "Etkisi"]))
    E(tablo_altyazi(4, "Önerilen koşullardan sapmalar ve gerekçeleri."))
    E(P("Modele sadık kalınan noktalar daha fazladır ve bunlar sentez kimyasını doğrudan ilgilendirir: MAA "
        "miktarları önerilen değerlerin %2'si içinde uygulandı, keratin derişimi (%5 a/h), tampon (0,25 M "
        "NaHCO<sub>3</sub>), sıcaklık (50 °C), pH'ın her porsiyondan sonra düzeltilmesi ve durdurma pH'ı (7,4) "
        "önerildiği gibi uygulandı."))

    E(P("4.9. Deneyler", "h2"))
    E(P("<b>Keratin ekstraksiyonu.</b> Üre + L-sistein yöntemi uygulandı; ayrıntılı protokol ve miktarlar "
        "bölüm 5.1'de (Tablo 7). Yün önce yıkandı, yağı alındı ve kurutuldu; <b>bu partide SDS hiç "
        "kullanılmadı, yıkamada da.</b> Üre ultra saf suda çözüldükten sonra pH 10,5'e "
        "ayarlandı, L-sistein eklendi ve yün yavaş yavaş ilave edildi. Karışım gece boyu 60 °C'de tutuldu. "
        "Çözünmeden sonra iki kez kaba filtrasyon ve MN617 filtresiyle süzüldü, 6 gün diyaliz edildi, 3 gün "
        "liyofilize edildi. Elde edilen keratin 20 Aralık 2026 KerMA sentezlerinde kullanıldı."))
    E(P("<b>KerMA sentezi.</b> 20 Aralık 2026'da dört sentez peş peşe yapıldı (11:32–12:39). Her koşulda "
        "keratin 0,25 M NaHCO<sub>3</sub> içinde %5 (a/h) çözüldü (0,625 g / 12,5 mL), 50 °C'ye ısıtıldı ve pH "
        "ayarlandı. MAA eşit porsiyonlara bölünüp yaklaşık iki dakika arayla eklendi; her porsiyondan "
        "sonra pH ölçülüp 5 M NaOH ile düzeltildi. Ekleme bittikten üç saat sonra tepkime durduruldu ve "
        "pH 7,4'e ayarlandı."))
    E(tablo([
        ["Koşul 1", "11:32–11:48", "3 × 18 + 6 × 36 µL", "270", "0,432", "4 + kaydedilmemiş bir düzeltme",
         "9,20", "8,74", "8,36"],
        ["Koşul 2", "11:51–12:07", "7 × 40 + 26 µL", "306", "0,490", "18", "9,26", "7,56", "5,94"],
        ["Koşul 4", "12:11–12:27", "7 × 50 + 19 µL", "369", "0,590", "20", "9,30", "8,17", "8,00"],
        ["Koşul 5", "12:31–12:39", "5 × 56 µL (döküldü)", "280", "—", "7", "9,36", "7,64", "—"],
    ], [1.6 * cm, 2.2 * cm, 2.9 * cm, 1.4 * cm, 1.4 * cm, 2.3 * cm, 1.4 * cm, 1.4 * cm,
        GENISLIK - 14.6 * cm],
        ["Koşul", "Ekleme", "Porsiyon düzeni", "MAA (µL)", "mL/g", "NaOH (damla)", "Başl. pH", "En düşük pH",
         "3 sa sonra"]))
    E(tablo_altyazi(5, "20 Aralık 2026 sentez kaydı. Koşul 5 beşinci porsiyondan sonra döküldü; planlanan "
                       "413 µL'nin 280 µL'si eklenmişti."))
    E(sekil(14, sekiller))
    E(P("Üç olay ayrıca kaydedildi. Koşul 1'de 11:38'de kayda «1 damla» yazılmasına rağmen pH 8,74'ten "
        "10,80'e sıçradı; tampon eğrisine göre bu sıçrama yaklaşık 530 µL NaOH ister, yani pipetten bir "
        "damladan fazlası kaçmış olmalıdır. Koşul 2'de tek bir 40 µL porsiyondan sonra pH 9,12'den 7,56'ya "
        "indi; bu düşüş, o porsiyonun tek başına verebileceği asitten fazlasını gerektirir. Koşul 4 en "
        "düzenli sentez oldu: sekiz düzeltmenin sekizi de hedef bandı tutturdu."))

    E(P("4.10. pH ve tampon analizi", "h2"))
    E(P("Sentez sırasında NaOH mikropipetle değil damlalıkla eklendiği için kayıtlarda hacim yerine damla "
        "sayısı var. Bir damlanın kaç mikrolitre olduğunu belirlemek için, sentez ortamının kendi "
        "titrasyon eğrisi hesaplandı: 12,5 mL 0,25 M NaHCO<sub>3</sub>, 50 °C, iyonik şiddet düzeltmesiyle. Bu "
        f"koşullarda ikinci asitlik sabiti pKa<sub>2</sub>′ ≈ {tr(ph['pKa2'], 2)} olur."))
    E(sekil(15, sekiller))
    E(P(f"Eğri, her pH düzeltmesi için gereken NaOH miktarını verir. Bunu kaydedilen damla sayısına bölmek, "
        f"o düzeltmedeki damla hacmini verir. {int(sum(r['naoh_damla'] for r in ph['duzeltmeler'] if not r['aykiri']))} "
        f"damlalık 19 düzeltmeden elde edilen toplu değer {tr(ph['toplu_ul'], 0)} µL'dir (ortanca "
        f"{tr(ph['ortanca_ul'], 0)} µL). Bu, laboratuvarın bağımsız tahminiyle (30–40 µL) uyuşuyor. En "
        f"tutarlı kayıt Koşul 4'tür: 20 damla, damla başına {tr(ph['kosul_toplu_ul']['K4'], 0)} µL. "
        f"İyonik şiddet düzeltmesi bu hesapta belirleyicidir: düzeltme yapılmasaydı aynı kayıtlar damla "
        f"başına yaklaşık 19 µL verir ve tahminle çelişirdi."))
    E(sekil(16, sekiller))
    E(P("Damla hacmi belirlenince asit-baz dengesi kurulabildi. Her MAA molekülü sonunda yaklaşık iki proton "
        "verir: suda hidroliz olursa iki metakrilik asit, amine eklenirse bir asit artı amonyumun bıraktığı "
        "proton. Bu yüzden üretilen asit miktarı, hangi yolun ağır bastığından bağımsızdır; aynı nedenle "
        "NaOH kaydı tek başına dereceyi ölçemez."))
    E(sekil(17, sekiller))
    E(P("Koşul 2 ve Koşul 4'te MAA'nın verebileceği asidin %64–88'i ekleme sırasında nötrlendi. Geri kalan "
        "asit, NaOH kesildikten sonraki üç saatte pH'ı düşürdü. Bu, modelin pH cezası açısından iyi "
        "haberdir: ekleme bittiğinde kalan asit yükü, modelin ceza uyguladığı eşiğin çoğunlukla altındadır."))

    E(P("4.11. Ölçüm yöntemleri", "h2"))
    E(P("Metakrilasyon derecesi ¹H NMR ile ölçülüyor: lizin sinyalindeki azalma ve metakrilat sinyallerinin "
        "ortaya çıkışı üzerinden. FTIR ve DSC doğrulama amacıyla kullanılıyor. Hidrojel ölçütleri (H-2…H-5) "
        "bu raporun kapsamı dışındadır; onlar hidrojel testlerinde değerlendirilecek."))
    E(P("Modelin NMR kipinde bir kusur vardı ve NMR sonuçları girilmeden önce düzeltildi: öncülden "
        "çıkarılmış olan Jiang 2026 satırı, NMR kipinde eğitim verisine geri sızıyordu. Düzeltmeden sonra "
        "iki kip, kendi verimiz gelene kadar aynı tahmini veriyor."))

    E(P("4.12. Yazılım", "h2"))
    E(P("Bütün hesaplar Python 3.14 ile yapıldı: NumPy, pandas, SciPy, scikit-learn (Gauss süreci "
        "regresyonu) ve Matplotlib (şekiller). Modeller ve analiz betikleri projenin kod deposundadır. "
        "Bu belgedeki her sayı, Ek 4'teki betikler çalıştırılarak yeniden üretilebilir; üretim sırasında "
        f"{len(V['kontroller'])} değer, daha önce yayımlanmış sonuçlarla otomatik olarak karşılaştırılır ve "
        f"biri tutmazsa belge üretilmez."))
    E(PageBreak())

    # ── 5. Bulgular ──────────────────────────────────────────────────────────
    E(P("5. Bulgular", "h1"))
    E(P("5.1. Keratin ekstraksiyonu: verim hedefin üstünde, model kötümser çıktı", "h2"))
    ind, pr, ko = ker["indirgen"], ker["protokol"], ker["kosul"]
    olcek = pr["olcek_yun_g"]
    E(P(f"Ekstraksiyon, laboratuvarın güncel yöntemiyle yapıldı: {tr(ko['ure_M'], 0)} M üre ve "
        f"{tr(ind['M'], 3)} M L-sistein ({tr(ind['mmol_g'], 2)} mmol / g yün) içeren, pH {tr(pr['pH'], 1)}'e "
        f"({pr['pH_ayar']}) ayarlanmış çözelti. Bu yöntem, laboratuvarın daha önce kullandığı "
        f"2-merkaptoetanollü Akdağ tarifinin yerine geçmiştir ve modelin L-sistein yolu için önerdiği "
        f"koşullara ({tr(ko['ure_M'], 0)} M üre, {tr(ind['M'], 3)} M L-sistein, 60 °C) birebir yakındır."))
    E(P(f"<b>Sıcaklık, belgedeki {pr['T_belge']} °C yerine {pr['T_uygulanan']} °C uygulandı.</b> Gerekçe "
        f"pratiktir: {pr['T_gerekce']}. Karışım {pr['sure_uygulanan']} bu sıcaklıkta tutuldu. Modelin "
        f"tahmini bu değişiklikten az etkilenir, çünkü düşük sıcaklığın yavaşlattığı çözünmeyi uzayan süre "
        f"telafi eder."))
    E(P("<b>Bu yöntemde SDS hiç kullanılmaz: ne ekstraksiyon çözeltisinde, ne de yün yıkamasında.</b> "
        "Yağ giderme aseton/etanol karışımıyla yapılır. Bu ayrıntı önemlidir, çünkü modelde SDS'nin işi "
        "çözünen keratini diyaliz sırasında çözeltide tutmaktır ve model SDS'siz yolların verimini "
        "belirgin biçimde düşük öngörür."))
    E(tablo([
        ["Hammadde", pr["yun"]],
        ["Ön yıkama", pr["on_yikama"]],
        ["Yağ giderme", pr["yag_giderme"]],
        ["Ekstraksiyon çözeltisi", f"{tr(pr['ure_M'], 0)} M üre + {tr(pr['lsistein_M'], 3)} M L-sistein, "
                                   f"pH {tr(pr['pH'], 1)} ({pr['pH_ayar']}); SDS yok"],
        ["Sıcaklık ve süre", f"belgede {pr['T_belge']} °C / {pr['sure_belge']}; "
                             f"uygulanan {pr['T_uygulanan']} °C / {pr['sure_uygulanan']}"],
        ["Ayırma", pr["filtrasyon"]],
        ["Diyaliz", pr["diyaliz"]],
        ["Dondurma ve liyofilizasyon", f"{pr['dondurma']}, ardından {pr['liyofilizasyon']}"],
        ["Bu çalışmadaki ölçek", f"{tr(kendi['yun_g'], 2)} g yün" + (
            f" (belgedeki ölçek {tr(olcek, 0)} g)" if kendi["yun_g"] else "")],
    ], [4.6 * cm, GENISLIK - 4.6 * cm]))
    E(tablo_altyazi(7, "Laboratuvarın güncel keratin ekstraksiyon yöntemi. Akdağ ve ark. (2026)'nın 2-merkaptoetanollü tarifi bu yönteme çevrilmiştir."))
    yun_metin = (f"{tr(kendi['yun_g'], 2)} g (± 0,01 g) yünden" if kendi["durum"] == "kesin"
                 else eksik("yün kütlesi") + " yünden")
    E(P(f"<b>Sonuç: {yun_metin} {tr(kendi['keratin_g'], 1)} g kuru keratin elde edildi; verim "
        f"%{tr(kendi['tartilan_yuzde'], 1)}.</b> Bu, projenin %50 hedefinin üstündedir. SDS "
        f"kullanılmadığı için tartılan toz doğrudan keratindir; başka çalışmalarda tartıya karışan bağlı "
        f"SDS burada yok, yani değer olduğu gibi okunabilir."))
    E(P(f"Modelin bu koşul için beklentisi %{tr(ker['akdag_once']['saf']['ort'])} idi (%80 aralık: "
        f"%{tr(ker['akdag_once']['saf']['P10'], 0)}–{tr(ker['akdag_once']['saf']['P90'], 0)}). Ölçülen "
        f"değer bu aralığın {'içinde' if kendi['aralikta'] else '<b>üstünde</b>'} kaldı: "
        f"{'+' if kendi['fark'] >= 0 else '−'}{tr(abs(kendi['fark']))} puan. Yani model yanıldı, ama "
        f"<b>kötümser yönde</b> yanıldı: gerçek verim beklenenden iyi çıktı. Aynı koşul için, çözeltide "
        f"SDS olsaydı modelin tahmini %{tr(ker['sdsli']['saf']['ort'])} olurdu, yani ölçülen değere "
        f"neredeyse birebir ({'+' if kendi['sdsli_fark'] >= 0 else '−'}"
        f"{tr(abs(kendi['sdsli_fark']))} puan). Sapmanın kaynağı tek bir varsayımda toplanıyor: SDS."))
    E(P("<b>Bu ne demek?</b> Model, SDS'siz ekstraksiyonun verimini SDS'linin yaklaşık 0,57 katı olarak "
        "öğrenmişti ve bu çarpan tek bir çalışmanın (Trojanowska ve ark., 2022) tek bir karşılaştırmasından "
        "geliyordu. Sonucumuz, o çarpanın en azından bizim koşullarımızda geçerli olmadığını gösteriyor. "
        "Akla gelen ilk açıklama, yünün SDS'li yıkamasından kalan SDS'nin ekstraksiyona taşınmış olmasıydı; "
        "ancak bu partide yün SDS ile yıkanmadı, yani sistemde hiç SDS yok. Geriye daha ilginç bir "
        f"açıklama kalıyor: yüksek üre ({tr(ko['ure_M'], 0)} M) ve pH {tr(pr['pH'], 1)}'te zincirler zaten "
        "yeterince çözünür kalıyor "
        "olabilir. Bu doğruysa, SDS'nin katkısı Trojanowska'nın daha düşük üreli koşullarına özgüdür ve "
        "bizim yöntemimizde SDS'ye gerek yoktur. Bu, pratikte de avantajdır: SDS'siz üründe hücre "
        "canlılığını düşürebilecek kalıntı deterjan bulunmaz ve diyaliz yükü azalır."))
    E(P("Bu sonuç modele eklendiğinde SDS çarpanı doğrudan güncellenecek ve model SDS'siz yolları artık bu "
        "kadar olumsuz görmeyecektir. Bir modelin nerede ve neden yanıldığının gösterilip düzeltilmesi, "
        "ilk seferde doğru çıkmasından daha değerli bir sonuçtur; bu çalışmanın en net bulgusu da budur."))
    E(P("<b>Modelin ikinci açığı.</b> Keratin modelinin laboratuvarımıza ait tek sayısal verim verisi, "
        "Akdağ ve ark. (2026)'nın yayımlanmış 2-merkaptoetanol tarifiydi. Laboratuvarın o tarifi "
        "geliştirerek ulaştığı güncel yöntem (üre + L-sistein, SDS'siz) modele bir veri satırı olarak "
        "girmemişti; model bu yöntemi yalnız başka laboratuvarların sonuçlarından tanıyordu ve onların "
        "hepsi SDS'siz oldukları için düşük görünüyordu. Yukarıdaki sonuç bu açığı kapatan ilk kayıttır: "
        "artık modelde, kendi laboratuvarımızın güncel yöntemiyle ölçülmüş bir verim satırı var."))

    E(P("5.2. Modelin deney öncesi tahminleri", "h2"))
    E(P(f"KerMA modeli, önerdiği beş koşul için %{tr(bes[0]['mu'])} ile %{tr(bes[-1]['mu'])} arasında "
        f"derece bekliyordu; iki zorunlu ölçütü birlikte sağlama olasılığı %{tr(100 * bes[0]['P_toplam'])}–"
        f"{tr(100 * bes[-1]['P_toplam'])} idi. En kötü senaryoda bile bu olasılık "
        f"%{tr(100 * min(r['P_temkinli'] for r in bes))}'in altına inmiyordu."))
    E(P("Modelin belirsizliği nereden geliyor? Tek bir partinin belirsizliğinin yarısından fazlası "
        f"(%{tr(100 * g['bilesen']['oncul'], 0)}) başlangıç eğrisinin parametrelerinden, "
        f"%{tr(100 * g['bilesen']['parti'], 0)}'i partiden partiye farktan, "
        f"%{tr(100 * g['bilesen']['artik'], 0)}'i ise KerMA'nın eğriden sapma payından kaynaklanıyor. "
        "İlk kendi ölçümlerimiz, en büyük parçayı doğrudan küçültecek olan paydır."))

    E(P("5.3. Gerçekleşen koşullar için beklenti", "h2"))
    E(P("Sentezler bittikten sonra model, gerçekleşen MAA miktarları ve süreyle yeniden çalıştırıldı. Üç "
        "senaryo hesaplandı: pH ekleme boyunca korunmuş (P), pH yalnız başta ayarlanmış (B) ve NaOH "
        "kaydına göre (modelin pH cezası, yalnız ekleme bittiğinde nötrlenmemiş kalan asit yüküne "
        "uygulanır)."))
    E(tablo([[s["ad"], tr(s["maa"], 3), f"%{tr(s['beklenen'])}",
              f"%{tr(s['alt'], 0)}–{tr(s['ust'], 0)}", f"%{tr(s['alt_sinir'])}",
              (f"%{tr(s['olculen'])}" if s["olculen"] is not None else "<i>ölçüm bekleniyor</i>")]
             for s in nmr_satir],
            [2.3 * cm, 2.1 * cm, 3.0 * cm, 3.4 * cm, 2.6 * cm, GENISLIK - 13.4 * cm],
            ["Koşul", "MAA (mL/g)", "Beklenen (pH korunmuş)", "Tek sentezin %95 aralığı",
             "Alt sınır (pH korunmamış)", "Ölçülen (¹H NMR)"]))
    E(tablo_altyazi(6, "Gerçekleşen üç koşul için modelin beklentisi ve ölçüm sonuçları."))
    E(sekil(18, sekiller))
    E(P("<b>Bu deneyin asıl sınadığı şey.</b> Koşullar arasında modelin beklediği fark yaklaşık 4 puandır; "
        "tek bir sentezin belirsizliği ise ±10 puan. Yani bu deney, koşulları birbirinden ayırt etmek için "
        "değil, genel seviyeyi sınamak için yapılmıştır: derece %70 civarında mı, yoksa %55'in altında mı? "
        "Model keratin için yalnız iki literatür noktasından kurulduğu için bu, seviyenin ilk gerçek "
        "sınavıdır."))

    E(P("5.4. Ölçüm sonuçları ve yorumu", "h2"))
    if not olculen_var:
        E(P(f'<i>{Y.BEKLENIYOR}</i>'))
    for c in Y.cumleler(V):
        if c != Y.BEKLENIYOR:
            E(P(c))
    E(sekil(19, sekiller))
    E(PageBreak())

    # ── 6. Sonuç ve tartışma ─────────────────────────────────────────────────
    E(P("6. Sonuç ve tartışma", "h1"))
    E(P("Bu çalışma, çok az veriyle çalışmak zorunda olan bir optimizasyon probleminde modellemenin neye "
        "yarayıp neye yaramadığını gösteriyor."))
    E(P("<b>Modelin yaptığı iş.</b> Elde yalnız iki kullanılabilir KerMA ölçümü varken, model jelatin "
        "verisinden eğri biçimini aktararak ve kimyasal mekanizmayı denkleme yazarak denenmeye değer bir "
        "MAA aralığı önerdi. Daha önemlisi, her tahminle birlikte belirsizlik verdiği için hangi deneyin "
        "bilgi katacağını hesaplamak mümkün oldu. Malzeme kısıtı yüzünden beş koşuldan dördüne inmek "
        "gerektiğinde, bu karar tahmin yürüterek değil simülasyonla verildi."))
    E(P("<b>Modele sadık kalınan ve kalınamayan noktalar.</b> Sentez kimyasını doğrudan ilgilendiren "
        "parametrelerin hepsinde modelin önerisine uyuldu. Sapmaların çoğu uygulama ayrıntısıydı ve "
        "etkileri hesaplanabildi: sürenin kısalması tahmini 0,3 puan, koşul sayısının azalması ise 0,3–0,5 "
        "puan değiştiriyor. İki sapma hesaplanamadı ve risk olarak duruyor: diyalizin üç günde bitmesi ve "
        "tepkime süresince pH'ın izlenmemesi."))
    E(P(f"<b>Keratin modelinin sınavı.</b> Model, uyguladığımız SDS'siz koşul için "
        f"%{tr(ker['akdag_once']['saf']['ort'], 0)} bekliyordu; %{tr(kendi['tartilan_yuzde'], 1)} elde "
        f"edildi, yani hedefin üstünde. Model kötümser yönde yanıldı ve yanılgının kaynağı belli: SDS "
        f"çarpanı tek bir literatür karşılaştırmasına dayanıyordu. Ayrıca modelin laboratuvarımıza ait "
        f"tek verisi yayımlanmış 2-ME tarifiydi; geliştirilen güncel yöntem modele henüz girmemişti. "
        f"Her iki açık da kendi verimizle kapanacak. Bir modelin nerede yanıldığının bilinmesi, doğru "
        f"tahmin etmesinden daha öğreticidir."))
    E(P("<b>Sınırlılıklar.</b>"))
    for m in ["KerMA tarafında model hâlâ iki literatür noktasına dayanıyor; 0,2 mL/g'nin üstündeki her "
              "tahmin bir uzatmadır.",
              "Koşul başına tek sentez yapıldığı için partiden partiye fark ölçülemedi; bu belirsizlik "
              "modelde varsayım olarak duruyor.",
              "Eğri biçimi, süre etkisi ve pH kontrolünün etkisi jelatinden aktarıldı; keratinde "
              "ölçülmedi.",
              "Sıcaklık, pH değeri ve keratin derişiminin keratindeki etkisi bilinmiyor; model bu "
              "değişkenlerde fark göremiyor.",
              "Keratin modelinde uzun ısıtmadaki kayıp hızı ve onun sıcaklık duyarlılığı veriden hiç "
              "öğrenilemedi; bunlar yalnız literatür tahminine dayanıyor.",
              "SDS'nin etkisi tek bir literatür karşılaştırmasından öğrenilmişti ve kendi sonucumuzla "
              "çeliştiği görüldü; bu çarpan yeniden ölçülmeli (bölüm 5.1).",
              "Modelin laboratuvarımıza ait tek verisi yayımlanmış 2-ME tarifidir; laboratuvarın "
              "geliştirdiği güncel üre + L-sistein yöntemi modele henüz veri satırı olarak girmemiştir.",
              "Koşul 2'nin durdurmadaki pH değeri (5,94) kendi NaOH kaydıyla açıklanamıyor; bu ölçüm açık "
              "bir soru olarak duruyor.",
              "Güven yüzdeleri, modelin varsayımları doğruysa geçerli olasılıklardır; temkinli güven "
              "seçilmiş kötü senaryoların en düşüğüdür, bir garanti değildir."]:
        E(madde(m))

    # ── 7. Öneriler ──────────────────────────────────────────────────────────
    E(P("7. Öneriler", "h1"))
    E(P("Benzer bir çalışma yapacaklara ve bu çalışmanın devamı için:"))
    for m in ["<b>Ölçüm biriminden şaşmayın.</b> NaOH'u damlalıkla değil mikropipetle ekleyip hacmi "
              "mikrolitre olarak kaydetmek, bu raporun en uzun analizini (damla hacminin geri "
              "hesaplanması) gereksiz kılardı.",
              "<b>pH'ı yalnız ekleme sırasında değil, tepkime boyunca izleyin.</b> Bu sentezlerde ekleme "
              "bitince NaOH kesildi ve üç saatlik tepkimede pH kendi hâline bırakıldı; Koşul 2'de 5,94'e "
              "kadar düştü.",
              "<b>Daha seyreltik baz kullanmayı düşünün.</b> 1 M NaOH'un bir damlası beş kat az baz taşır "
              "ve pH 8,0'da bile ancak 0,15 puan yükseltir; 10,80 gibi bir aşım olmaz. Bedeli hacimdir: "
              "keratin derişimi %5'ten yaklaşık %3,8'e iner.",
              "<b>Tek sentezle sıralama aramayın.</b> Koşullar arası fark belirsizlikten küçükse, sonuç "
              "ne çıkarsa çıksın sıralama hakkında bir şey söylenemez. Bu durumda deneyi genel seviyeyi "
              "sınamak için kurgulamak daha doğrudur.",
              "<b>Diyalizi kısaltmayın.</b> Tepkimeye girmemiş MAA kalırsa NMR'de ölçülen derece "
              "olduğundan yüksek çıkar; bu, modeli yanlış yönde eğitir.",
              "<b>Modelin kullandığı her literatür değerini kaynağına kadar izleyin.</b> Bu çalışmada bir "
              "değer üç makale geriye izlendiğinde başka bir proteine ait çıktı.",
              "<b>Bir maddenin nerede kullanıldığını kaydedin, yalnız kullanılıp kullanılmadığını değil.</b> "
              "SDS'nin yıkamada mı yoksa ekstraksiyon çözeltisinde mi olduğu, modelin tahminini 22 puan "
              "değiştiriyor; bu ayrım kayda geçmezse model yanlış koşulu hesaplar.",
              "<b>Laboratuvarın kendi geliştirdiği yöntemi modele yazılı bir veri satırı olarak verin.</b> "
              "Yayımlanmış bir tarif, o tarifin laboratuvarda geliştirilmiş hâlinin yerini tutmaz.",
              "<b>Modelin en çok güvendiği varsayımı sınayın.</b> SDS'li ve SDS'siz bir çift ekstraksiyon, "
              "bu modeldeki en büyük belirsizliği tek bir deneyde kapatır."]:
        E(madde(m))
    E(P("Çalışmanın devamı için sıradaki adımlar: ölçüm sonuçlarının modele girilmesi (Ek 5), modelin "
        "önerdiği yeni koşullarla ikinci turun yapılması ve H-1'i geçen partilerle hidrojel testlerine "
        "(Q1 ve Q2) geçilmesi."))
    E(PageBreak())
    return e


def kaynaklar() -> list:
    """APA biçiminde; künyeler Crossref kayıtlarıyla doğrulandı."""
    kayitlar = [
        "Akdağ, Z., İzgördü, M. S., Ayran, M., ve ark. (2026). Methacrylated keratin biopolymer with tunable "
        "properties for advanced biomedical applications. <i>Materials Letters, 405</i>, 139713. "
        "https://doi.org/10.1016/j.matlet.2025.139713",
        "Aljaber, M. B., Alageel, O., Chau, D. Y. S., ve Knowles, J. C. (2025). <i>Gels, 11</i>, 945.",
        "Balters, L., ve Reichl, S. (2026). Development of a human-derived bioink based on keratin "
        "methacrylate for corneal bioprinting. <i>Journal of Applied Biomaterials &amp; Functional "
        "Materials</i>. https://doi.org/10.1177/22808000261453778",
        "Banasaz, S., ve Ferraro, V. (2024). <i>Polymers, 16</i>, 1999. https://doi.org/10.3390/polym16141999",
        "Bayanmunkh, B., ve ark. (2023). <i>ACS Omega, 8</i>, 12327–12333. "
        "https://doi.org/10.1021/acsomega.3c00028",
        "Bedir, T., Baykara, D., Yildirim, R., ve ark. (2024). Three-dimensional-printed GelMA-KerMA "
        "composite patches as an innovative platform for potential tissue engineering of tympanic membrane "
        "perforations. <i>Nanomaterials, 14</i>(7), 563. https://doi.org/10.3390/nano14070563",
        "Demiray, Y., ve ark. (2025). <i>Macromolecular Bioscience, 25</i>, e2400362. "
        "https://doi.org/10.1002/mabi.202400362",
        "Grijalva Garces, D., ve ark. (2023). Gelatin kaynağının GelMA sentezine etkisi. PMC10742808.",
        "He, J., Xu, D., Li, J., ve ark. (2020). <i>Textile Research Journal, 90</i>, 1084–1093. "
        "https://doi.org/10.1177/0040517519885022",
        "Hong, H., Lee, O. J., Lee, Y. J., ve ark. (2021). Cytocompatibility of modified silk fibroin with "
        "glycidyl methacrylate for tissue engineering and biomedical applications. <i>Biomolecules, 11</i>, "
        "35. https://doi.org/10.3390/biom11010035",
        "Jiang, D., Li, J., Hu, J., ve ark. (2026). <i>Materials Today Bio, 41</i>, 103791. "
        "(Bildirilen KerMA derecesi doğrulanamadığı için modelden çıkarıldı.)",
        "Kollipara, L., ve Zahedi, R. P. (2013). Protein carbamylation: in vivo modification or in vitro "
        "artefact? <i>Proteomics, 13</i>, 941–944. https://doi.org/10.1002/pmic.201200452",
        "Lee, B. H., Shirahama, H., Cho, N.-J., ve Tan, L. P. (2015). Efficient and controllable synthesis "
        "of highly substituted gelatin methacrylamide for mechanically stiff hydrogels. <i>RSC Advances, "
        "5</i>, 106094–106097. https://doi.org/10.1039/C5RA22028A",
        "Mattiello, S., ve ark. (2022). <i>Polymers, 15</i>, 181. https://doi.org/10.3390/polym15010181",
        "Okoro, O. V., ve ark. (2022). Keratin extraction with deep eutectic solvents. "
        "<i>Journal of Chemical Technology</i>.",
        "Peyret, C., Elkhoury, K., Bouguet-Bonnet, S., ve ark. (2023). <i>International Journal of "
        "Molecular Sciences, 24</i>(17), 13359. https://doi.org/10.3390/ijms241713359",
        "Ramya, K., Thangam, R., ve Madhan, B. (2020). <i>Process Biochemistry, 90</i>, 223–232. "
        "https://doi.org/10.1016/j.procbio.2019.11.015",
        "Reynolds, J. A., ve Tanford, C. (1970). The gross conformation of protein-sodium dodecyl sulfate "
        "complexes. <i>PNAS, 66</i>, 1002–1007. https://doi.org/10.1073/pnas.66.3.1002",
        "Shavandi, A., Bekhit, A. E. A., Carne, A., ve Bekhit, A. (2017). <i>Journal of Bioactive and "
        "Compatible Polymers, 32</i>, 163–177. https://doi.org/10.1177/0883911516662069",
        "Shirahama, H., Lee, B. H., Tan, L. P., ve Cho, N.-J. (2016). Precise tuning of facile one-pot "
        "gelatin methacryloyl (GelMA) synthesis. <i>Scientific Reports, 6</i>, 31036. "
        "https://doi.org/10.1038/srep31036",
        "Sun, S., Zhou, J. Y., Yang, W., ve Zhang, H. (2014). Inhibition of protein carbamylation in urea "
        "solution using ammonium-containing buffers. <i>Analytical Biochemistry, 446</i>, 76–81. "
        "https://doi.org/10.1016/j.ab.2013.10.024",
        "Trojanowska, D., Suarato, G., Braccia, C., Armirotti, A., Fiorentini, F., ve Athanassiou, A. "
        "(2022). <i>ACS Applied Nano Materials, 5</i>, 15272–15287. https://doi.org/10.1021/acsanm.2c03116",
        "Verdnik, D., ve ark. (2021). Keratin recovery with subcritical water. <i>Polymers</i>.",
        "Wang, K., Li, R., Ma, J., Jian, Y., ve Che, J. (2016). Extracting keratin from wool by using "
        "L-cysteine. <i>Green Chemistry, 18</i>, 476–481. https://doi.org/10.1039/C5GC01254F",
        "Yalçın, D., ve Top, A. (2024). <i>Brazilian Archives of Biology and Technology, 67</i>, e24231028. "
        "https://doi.org/10.1590/1678-4324-2024231028",
        "Yamauchi, K., Yamauchi, A., Kusunoki, T., Kohda, A., ve Konishi, Y. (1996). Preparation of stable "
        "aqueous solution of keratins, and physiochemical and biodegradational properties of films. "
        "<i>Journal of Biomedical Materials Research, 31</i>, 439–444.",
        "Yu, K.-F., Lu, T.-Y., Li, Y.-C. E., ve ark. (2022). Design and synthesis of stem cell-laden "
        "keratin/glycol chitosan methacrylate bioinks for 3D bioprinting. <i>Biomacromolecules, 23</i>(7), "
        "2814–2826. https://doi.org/10.1021/acs.biomac.2c00191",
        "Zhang, N., Wu, Z., Jiang, Z., ve ark. (2022). <i>Journal of Polymers and the Environment, 30</i>, "
        "2714–2726. https://doi.org/10.1007/s10924-022-02383-8",
        "Zhu, M., Wang, Y., Ferracci, G., ve ark. (2019). Gelatin methacryloyl and its hydrogels with an "
        "exceptional degree of controllability and batch-to-batch consistency. <i>Scientific Reports, 9</i>, "
        "6863. https://doi.org/10.1038/s41598-019-42186-x",
    ]
    e = [P("8. Kaynaklar", "h1"),
         P("TÜBİTAK. (2026). <i>Destek süreçlerinde üretken yapay zekânın (ÜYZ) sorumlu ve güvenilir "
           "kullanımı rehberi</i>. https://tubitak.gov.tr/tr/kurumsal/hakkimizda/uretken-yapay-zeka-rehberi",
           "kaynak")]
    for k in kayitlar:
        e.append(P(k, "kaynak"))
    return e


def ekler(V, sekiller) -> list:
    g = V["gsr_oncesi"]
    ker = V["keratin"]
    e = [PageBreak(), P("9. Ekler", "h1")]
    E = e.append

    E(P("Ek 1. Model denklemleri ve parametreler", "h2"))
    E(P("<b>Keratin modeli.</b> Saf verim = D<sub>max</sub> · (1 − e<sup>−ρ/ρ₀</sup>) · (1 − e<sup>−k·t</sup>) "
        "· e<sup>−k_d·t</sup> · q · s. Burada ρ tiyol/disülfit oranı, k çözünme hızı (sıcaklıkla Arrhenius, "
        "üreyle (üre/8)<sup>β</sup>), k_d uzun ısıtmadaki kayıp hızı, q diyaliz ve liyofilizasyon geri "
        "kazanımı, s ise SDS yoksa uygulanan çarpandır."))
    par = ker["J"]["parametreler"]
    E(tablo([[k, f"{tr(p['oncul_medyan'], 3)} [{tr(p['oncul_P10'], 3)}–{tr(p['oncul_P90'], 3)}]",
              f"{tr(p['sonsal_medyan'], 3)} [{tr(p['sonsal_P10'], 3)}–{tr(p['sonsal_P90'], 3)}]",
              f"%{tr(100 * max(p['daralma'], 0), 0)}"] for k, p in par.items()],
            [3.0 * cm, 5.2 * cm, 5.2 * cm, GENISLIK - 13.4 * cm],
            ["Parametre", "Öncül: medyan [%80 aralık]", "Sonsal: medyan [%80 aralık]", "Daralma"]))
    E(tablo_altyazi(8, "Keratin modelinin parametreleri."))
    E(P(f"<b>KerMA modeli.</b> derece(x) = m(x) + f(x) + ε. Burada m(x) mekanistik öncüldür: "
        f"Hill(x<sub>etkin</sub>) · (1 − e<sup>−t/τ</sup>); Hill eğrisinin biçimi jelatin görevlerinden "
        f"(n = {tr(g['oncul']['n'], 2)} ± {tr(g['oncul']['n_sd'], 2)}), konumu KerMA noktalarından "
        f"(D<sub>max</sub> = {tr(g['oncul']['Dmax'])}, K = {tr(g['oncul']['K'], 3)} mL/g) gelir. "
        f"pH korunmadığında x<sub>etkin</sub> = x / (1 + c · max(asit yükü − 0,5; 0)); "
        f"c = {tr(g['c'], 2)} ± {tr(g['c_sd'], 2)}. f(x) Matérn 5/2 çekirdekli GSR "
        f"(genlik {tr(g['oncul']['genlik'], 2)} puan), ε ise parti gürültüsüdür "
        f"(σ = {tr(g['oncul']['sigma'], 1)} puan)."))

    E(P("Ek 2. Eğitim verisi", "h2"))
    E(P("<b>KerMA ve jelatin verisi.</b>"))
    sayim = g["kategori_sayim"]
    E(tablo([[k, str(v)] for k, v in sorted(sayim.items(), key=lambda x: -x[1])],
            [10.0 * cm, GENISLIK - 10.0 * cm], ["Kategori", "Satır"]))
    E(P("<b>Keratin ekstraksiyon verisi.</b>"))
    E(tablo([[r["kod"], r["kaynak"], r["yontem"] or "—",
              f"{tr(r['T_C'], 0)} °C, {tr(r['t_sa'], 0)} sa" if isinstance(r.get("T_C"), float) else "—",
              f"%{tr(r['deger_yuzde'])}" if isinstance(r.get("deger_yuzde"), float) else "—",
              "evet" if str(r["modelde"]).startswith("evet") else "hayır"]
             for r in ker["J"]["literatur"]],
            [1.4 * cm, 4.9 * cm, 2.1 * cm, 2.9 * cm, 1.7 * cm, GENISLIK - 13.0 * cm],
            ["Kod", "Kaynak", "Yöntem", "Koşul", "Değer", "Modelde"], kucuk=True))
    E(tablo_altyazi(9, "Keratin modelinin veri tabanı. «Modelde: hayır» olanlar yöntem ya da tanım farkı "
                       "nedeniyle yalnız karşılaştırmada kullanıldı."))

    E(P("Ek 3. Şekillerin kaynağı", "h2"))
    E(tablo([[str(no), s["baslik"], Path(s["dosya"]).name] for no, s in sorted(sekiller.items(),
                                                                              key=lambda x: int(x[0]))],
            [1.4 * cm, 7.4 * cm, GENISLIK - 8.8 * cm], ["Şekil", "Başlık", "Dosya"]))
    E(P("Bütün şekiller <i>belgeler/tubitak_rapor/sekiller.py</i> ile, yalnız "
        "<i>rapor_verileri.json</i> içindeki sayılardan çizilir."))

    E(P("Ek 4. Belgenin yeniden üretilmesi", "h2"))
    E(P("Proje klasöründe sırayla:"))
    for k in [".venv/bin/python belgeler/tubitak_rapor/girdileri_isle.py",
              ".venv/bin/python belgeler/tubitak_rapor/veriler.py",
              ".venv/bin/python belgeler/tubitak_rapor/sekiller.py",
              ".venv/bin/python belgeler/tubitak_rapor/rapor_pdf.py"]:
        E(P(f"<font face='Courier' size='10'>{k}</font>", "madde"))
    E(P("Ya da tek komutla: <font face='Courier' size='10'>.venv/bin/python "
        "belgeler/tubitak_rapor/rapor_uret.py</font>"))

    E(P("Ek 5. Modeli kendi verinizle güncelleme", "h2"))
    E(P("Bu adımlar ölçüm sonuçlarını modele girer ve modeli yeniden eğitir. Model kendi bilgisayarınızda "
        "çalışır; dışarıya hiçbir veri gönderilmez."))
    for i, (bas, aciklama) in enumerate([
        ("Giriş dosyasını doldurun",
         "<i>kendi_veri/rapor_girdileri.xlsx</i> dosyasını açın. «NMR sonuçları» sayfasına her koşulun "
         "ölçülen derecesini, tekrar sayısını ve standart sapmasını yazın. «Eksik bilgiler» sayfasına "
         "ekstraksiyon ayrıntılarını girin. Ölçülmeyen hücreyi boş bırakın."),
        ("Girdileri işleyin",
         "<font face='Courier' size='10'>.venv/bin/python belgeler/tubitak_rapor/girdileri_isle.py</font> "
         "komutu, girilen dereceleri modelin anladığı biçime çevirir ve "
         "<i>kendi_veri/KerMA_L_satirlari.csv</i> dosyasına yazar. Yün miktarını kesin olarak girdiyseniz "
         "keratin modeline de ilk kendi satırınızı ekler."),
        ("Modeli yeniden eğitin",
         "<font face='Courier' size='10'>.venv/bin/python kerma_model.py --yontem NMR</font> komutu modeli "
         "kendi verinizle yeniden kurar. Çıktılar <i>sonuclar/</i> klasörüne yazılır: "
         "<i>guvenilir_oneriler.csv</i> üretim için en güvenilir koşulları, <i>sonraki_deneyler.csv</i> "
         "ise bir sonraki turda denenmesi önerilen koşulları verir. Keratin modeli için: "
         "<font face='Courier' size='10'>.venv/bin/python keratin_model.py --kendi "
         "kendi_veri/keratin_ekstraksiyon_kayit.csv</font>"),
        ("Raporu yenileyin",
         "<font face='Courier' size='10'>.venv/bin/python belgeler/tubitak_rapor/rapor_uret.py</font> "
         "komutu şekilleri ve bu belgeyi yeniden üretir. Şekil 18 ve 19 ölçülen değerlerle, bölüm 5.4 ise "
         "yorum cümleleriyle dolar."),
        ("Çıktıda nelere bakın",
         "Ölçülen değer modelin %95 aralığının içinde mi? H-1 ölçütü (≥ %55) sağlandı mı? Üç ölçümün "
         "ortalaması modelin beklediği seviyeye yakın mı? <i>sonuclar/rapor.md</i> dosyasındaki «GSR "
         "eğitim satırı» sayısı arttı mı? Dördüncü satırdan sonra model, sizin verinizdeki örüntüleri de "
         "öğrenmeye başlar."),
    ], start=1):
        E(P(f"<b>{i}. {bas}.</b> {aciklama}", "madde", ))
    return e


def uret(y: Yollar) -> Path:
    global SEKIL_KLASORU
    SEKIL_KLASORU = y.sekil_klasoru          # deneme çalıştırmasında şekiller oradan okunur
    V = json.loads(y.veri_json.read_text())
    sekiller = json.loads((y.sekil_klasoru / "sekiller.json").read_text())
    doc = BaseDocTemplate(str(y.pdf), pagesize=A4, leftMargin=KENAR, rightMargin=KENAR,
                          topMargin=KENAR, bottomMargin=KENAR,
                          title="KerMA sentezi ve keratin ekstraksiyonu optimizasyonu — araştırma raporu",
                          author="Proje ekibi")
    cerceve = Frame(KENAR, KENAR, GENISLIK, A4[1] - 2 * KENAR, id="govde",
                    leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="sayfa", frames=[cerceve], onPage=alt_bilgi)])
    akis = icerik(V, sekiller) + kaynaklar() + ekler(V, sekiller)
    doc.build(akis)
    return y.pdf


if __name__ == "__main__":
    y = Yollar()
    p = uret(y)
    print(f"→ {p}")
