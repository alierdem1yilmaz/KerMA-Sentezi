"""Proje raporunun YÖNTEM bölümü: ayrı, kısaltılmış belge.

TÜBİTAK'ın yönergesine göre dört başlık altında düzenlenir: araştırma yöntemi, veri toplama araçları,
deney ve gözlem düzenekleri, verilerin analiz yöntemi. Ayrıntılı kaynak belgedeki (33 sayfa) Yöntem
bölümünün kısaltılmış hâlidir; 14 şekilden 8'i seçilmiştir.

Çalıştırma (proje kökünden):
    .venv/bin/python belgeler/tubitak_rapor/yontem_pdf.py
"""
from __future__ import annotations

import json
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.platypus import BaseDocTemplate, Frame, Image, KeepTogether, PageBreak, PageTemplate, Spacer

from ortak import GERCEK_KOSULLAR, SURE_SA, Yollar, tr
from rapor_pdf import CIZGI, GENISLIK, INK, INK2, KENAR, P, S, eksik, madde, tablo

YONTEM_PDF = "Yöntem bölümü - KerMA sentezi ve keratin ekstraksiyonu.pdf"
# (yeni no, kaynak belgedeki no) — kaynak belgeyle izlenebilirlik için eşleme Ek olarak yazılır
SEKIL_ESLEME = [(1, 1), (2, 7), (3, 13), (4, 14), (5, 8), (6, 12), (7, 9), (8, 15)]


def alt_bilgi(canvas, doc):
    canvas.saveState()
    canvas.setFont("TNR", 9)
    canvas.setFillColor(INK2)
    canvas.drawString(KENAR, 1.4 * cm, "KerMA sentezi ve keratin ekstraksiyonu · yöntem")
    canvas.drawRightString(A4[0] - KENAR, 1.4 * cm, f"{canvas.getPageNumber()}")
    canvas.setStrokeColor(CIZGI)
    canvas.setLineWidth(0.5)
    canvas.line(KENAR, 1.75 * cm, A4[0] - KENAR, 1.75 * cm)
    canvas.restoreState()


def sekil(yeni_no, sekiller, klasor, oran=1.0):
    eski_no = dict(SEKIL_ESLEME)[yeni_no]
    s = sekiller[str(eski_no)]
    yol = klasor / Path(s["dosya"]).name
    from PIL import Image as PILImage
    with PILImage.open(yol) as im:
        w, h = im.size
    g = GENISLIK * oran
    img = Image(str(yol), width=g, height=g * h / w)
    alt = P(f"<b>Şekil {yeni_no}.</b> {s['baslik']}. {s['altyazi']} <i>Nasıl okunur:</i> {s['nasil']}",
            "altyazi")
    return KeepTogether([img, alt])


def tablo_altyazi(no, metin):
    return P(f"<b>Tablo {no}.</b> {metin}", "altyazi")


def icerik(V, sekiller, klasor) -> list:
    g, ker, ph = V["gsr_oncesi"], V["keratin"], V["ph"]
    bes, kendi, ind, pr, ko = g["bes_kosul_4sa"], ker["kendi"], ker["indirgen"], ker["protokol"], ker["kosul"]
    eks = V["girdiler"]["eksik"]
    e = []
    E = e.append

    E(P("Yöntem", "baslik"))
    E(P("KerMA sentezinde metakrilasyon derecesinin modellenmesi ve deneysel sınanması", "altbaslik"))

    # ── 1. Araştırma yöntemi ─────────────────────────────────────────────────
    E(P("1. Araştırma yöntemi", "h1"))
    E(P("Bu çalışmada, çok sayıda deney yapmadan iyi sentez koşullarını bulmayı amaçlayan bir yaklaşım "
        "izlenmiştir. Elimizde KerMA için yalnız iki kullanılabilir literatür ölçümü, tek bir keratin "
        "partisi ve sınırlı süre olduğu için, her koşulu deneyerek ilerleyen klasik yöntemler "
        "uygulanamazdı. Bunun yerine, tahminle birlikte o tahminin belirsizliğini de veren modeller "
        "kuruldu; belirsizliğin sayı olarak bilinmesi, hangi deneyin yapılmaya değer olduğunu "
        "hesaplamayı mümkün kılar."))
    E(P("Üç model kuruldu ve birbirini besleyecek biçimde bağlandı:"))
    for m in ["<b>Model 1 — keratin ekstraksiyon verimi.</b> Yünden en yüksek verimle keratin elde eden "
              "koşulu bulur. Kimyaya dayanan tek bir denklemin parametreleri Bayesçi çıkarımla öğrenilir.",
              "<b>Model 2 — metakrilasyon derecesi.</b> Sentez koşullarından dereceyi, belirsizliğiyle "
              "birlikte tahmin eder. Literatürden kurulmuş bir başlangıç eğrisinin üzerine Gauss süreci "
              "regresyonu konur.",
              "<b>Model 3 — sıradaki deneyin seçilmesi.</b> Model 2'nin tahmin ve belirsizliğini kullanarak "
              "denenmeye en değer koşulları puanlar (Bayesçi optimizasyon)."]:
        E(madde(m))
    E(P("Çalışmanın akışı şöyledir: literatür ve laboratuvar verisi derlenir, veriyle eğitilen iki model "
        "(Model 1 ve Model 2) kurulur, önerilen koşullar laboratuvar kısıtlarına göre uyarlanıp uygulanır, "
        "ölçüm sonuçları Model 2'ye geri verilir ve Model 3 bir sonraki turda denenecek koşulları seçer. "
        "Model 3'ün kendi eğitim verisi yoktur; Model 2'nin tahmin ve belirsizliğini kullanır."))
    E(sekil(1, sekiller, klasor, 0.96))

    # ── 2. Veri toplama araçları ─────────────────────────────────────────────
    E(P("2. Veri toplama araçları", "h1"))
    E(P("2.1. Literatür taraması", "h2"))
    s1 = sum(1 for r in g["harita"] if r["sistem"] == "S1")
    E(P(f"İki ayrı veri kümesi derlendi. KerMA tarafında {s1} KerMA satırı toplandı, ancak bunların "
        f"yalnız ikisi modelin başlangıç eğrisini kurabilecek nitelikteydi: diğerlerinin ya MAA miktarı "
        f"bilinmiyor ya da ölçüm yöntemi farklıydı. Bu boşluğu doldurmak için karbonat tamponunda TNBS "
        f"ile ölçülmüş 6 jelatin satırı ve PBS'te NMR ile ölçülmüş 24 jelatin satırı eklendi. Keratin "
        f"tarafında 19 ekstraksiyon çalışması tarandı; 7'si modele girdi, 12'si yöntem ya da tanım farkı "
        f"nedeniyle yalnız karşılaştırmada kullanıldı. Veriler tablo hâline getirilirken üç kural "
        f"uygulandı:"))
    for m in ["okunamayan hiçbir değer tahminle doldurulmadı, eksik alan eksik bırakıldı;",
              "her satırın kaynağı, DOI'si ve nasıl okunduğu (tam metin, özet, derleme tablosu) kaydedildi;",
              "farklı yöntemlerle ölçülmüş dereceler birleştirilmedi, TNBS ve NMR ayrı sütunlarda tutuldu."]:
        E(madde(m))
    E(P("Bu kuralların önemli bir sonucu oldu: literatürde sık alıntılanan bir KerMA derecesi "
        "(Jiang ve ark., 2026; ≈%80) kaynağına kadar izlendiğinde doğrulanamadı. Değerin dayandırıldığı "
        "çalışma KerMA derecesi bildirmiyordu; aktarılan sayı başka bir çalışmanın jelatin sonucuna aitti. "
        "Bu satır veri kümesinden çıkarıldı."))
    E(sekil(2, sekiller, klasor))

    E(P("2.2. Laboratuvar kayıt araçları", "h2"))
    E(P("Deney verileri için önceden hazırlanmış elektronik kayıt dosyaları kullanıldı. Sentez kayıt "
        "dosyası reçete, sentez, saflaştırma, ölçüm ve hidrojel sayfalarından oluşur; formüller tartım ve "
        "hacim girildiğinde oranları kendiliğinden hesaplar. pH kontrol kaydı, her MAA porsiyonu için saat, "
        "ölçülen pH, eklenen NaOH ve ayar sonrası pH alanlarını içerir. Ölçüm sonuçları ayrı bir giriş "
        "dosyasına girilir; bu dosya modele ve belgeye tek komutla aktarılır (bölüm 4.6). Başarısız "
        "denemeler de kaydedilir, satır silinmez."))

    # ── 3. Deney ve gözlem düzenekleri ───────────────────────────────────────
    E(P("3. Deney ve gözlem düzenekleri", "h1"))
    E(P("3.1. Denenecek koşulların seçilmesi", "h2"))
    E(P("Model, iki zorunlu ölçütü (derece ≥ %55 ve basma modülü ≥ 15 kPa) %95 güvenle sağlayan beş koşul "
        "önerdi. Beşinde de keratin derişimi, tampon, pH, sıcaklık, süre ve saflaştırma aynıdır; yalnız "
        "metakrilik anhidrit (MAA) miktarı değişir."))
    E(KeepTogether([
        tablo([[f"{i}", tr(r["reaktif_ml_g"], 2), f"%{tr(r['mu'])}",
                f"%{tr(r['alt_%95'], 0)}–{tr(r['ust_%95'], 0)}", f"%{tr(100 * r['P_derece_esik'])}"]
               for i, r in enumerate(bes, start=1)],
              [1.6 * cm, 3.0 * cm, 3.4 * cm, 4.2 * cm, GENISLIK - 12.2 * cm],
              ["Koşul", "MAA (mL/g)", "Beklenen derece", "Bir partinin %95 aralığı", "P(≥ %55)"]),
        tablo_altyazi(1, "Modelin önerdiği beş koşul. Ortak koşullar: %5 (a/h) keratin, 0,25 M NaHCO"
                         "<sub>3</sub> tamponu, başlangıç pH 9,0, 50 °C, 4 saat, MAA altı porsiyonda ve "
                         "her porsiyondan sonra pH yeniden ayarlanarak.")]))
    E(P("Malzeme ve zaman kısıtı nedeniyle beş koşuldan dördü birer kez denenebildi. Hangi dördünün "
        "seçileceği tahminle değil benzetimle kararlaştırıldı: modelin kendi başlangıç bilgisinden 20 000 "
        "«gerçek» eğri üretildi ve her aday tasarım için bütün süreç tekrarlandı (deney yapılmış gibi veri "
        "üretildi, model güncellendi, önerisinin doğru olup olmadığına bakıldı). Sonuç, iki ucun mutlaka "
        "korunması, ortadaki üç koşuldan birinin düşürülmesinin ise yarım puandan az bilgi kaybettirmesi "
        "oldu."))
    E(sekil(3, sekiller, klasor))

    E(P("3.2. Kısıtlar nedeniyle yapılan uyarlamalar", "h2"))
    E(P("Önerilen plan her koşulun üç kez tekrarlanmasını öngörüyordu (toplam 15 sentez). Elde tek bir "
        f"ekstraksiyon partisinden {tr(kendi['keratin_g'], 1)} g keratin olması, sonuçların belirli bir "
        f"tarihe yetişmesi gerekmesi ve ölçüm cihazına erişimin sınırlı olması planı değiştirdi. "
        f"Aşağıdaki tabloda her sapma, gerekçesi ve modelle hesaplanabilen etkisi verilmiştir."))
    E(KeepTogether([
        tablo([
            ["Tekrar sayısı", "3 sentez", "1 sentez", "Parti farkı ölçülemiyor; belirsizlik ±10 puanda kalıyor"],
            ["Koşul sayısı", "5", "4 (biri döküldü, 3 kaldı)", "Benzetimle sınandı: 0,3–0,5 puan bilgi kaybı"],
            ["MAA ekleme", "6 porsiyon, 30 dk ara", "8–9 porsiyon, ~2 dk ara",
             "Modelin «pH korunmuş» düzeniyle aynı sayılır"],
            ["Tepkime süresi", "4 saat", f"{tr(SURE_SA)} saat", "Hesaplandı: tahmini 0,3 puan düşürür"],
            ["Derece ölçümü", "TNBS", "¹H NMR", "İki yöntem arasında ~1 puan fark beklenir"],
            ["Diyaliz", "en az 7 gün", "3 gün, su saat başı", "<b>Risk:</b> modelde değişken değil"],
            ["Karıştırma", "≥ 500 rpm", "300 rpm", "Modelde değişken değil"],
        ], [2.8 * cm, 2.3 * cm, 3.4 * cm, GENISLIK - 8.5 * cm],
            ["Konu", "Önerilen", "Uygulanan", "Etkisi"]),
        tablo_altyazi(2, "Önerilen koşullardan sapmalar. Sentez kimyasını doğrudan ilgilendiren "
                         "parametrelerin hepsinde modelin önerisine uyuldu: MAA miktarları önerilen "
                         "değerlerin %2'si içinde, keratin derişimi, tampon, sıcaklık, pH düzeltme düzeni "
                         "ve durdurma pH'ı önerildiği gibi uygulandı.")]))

    E(P("3.3. Keratin ekstraksiyonu", "h2"))
    E(P(f"Ekstraksiyon, laboratuvarın güncel yöntemiyle yapıldı: {tr(ko['ure_M'], 0)} M üre ve "
        f"{tr(ind['M'], 3)} M L-sistein içeren, pH {tr(pr['pH'], 1)}'e ayarlanmış çözelti. Bu yöntemde SDS "
        f"hiç kullanılmaz; yağ giderme aseton/etanol karışımıyla yapılır. Belgede {pr['T_belge']} °C ve en "
        f"az 5 saat öngörülür. Uygulamada sıcaklık {pr['T_uygulanan']} °C'ye indirilmiştir: "
        f"{pr['T_belge']} °C'de ısıtıcı zaman zaman 5-10 derece sıçradığı için karışım gece boyunca daha "
        f"düşük sıcaklıkta bırakılmaktadır. Düşük sıcaklığın yavaşlattığı çözünmeyi uzayan süre telafi "
        f"eder."))
    E(KeepTogether([
        tablo([
            ["Hammadde ve ön işlem", f"{pr['yun']}; {pr['on_yikama']}; {pr['yag_giderme']}"],
            ["Ekstraksiyon çözeltisi", f"{tr(pr['ure_M'], 0)} M üre + {tr(pr['lsistein_M'], 3)} M L-sistein, "
                                       f"pH {tr(pr['pH'], 1)} ({pr['pH_ayar']}); SDS yok"],
            ["Sıcaklık ve süre", f"{pr['T_uygulanan']} °C, {pr['sure_uygulanan']}"],
            ["Ayırma", pr["filtrasyon"]],
            ["Saflaştırma", f"{pr['diyaliz']}; {pr['dondurma']}, {pr['liyofilizasyon']} liyofilizasyon"],
            ["Bu çalışmadaki ölçek", f"{tr(kendi['yun_g'], 2)} g yün" if kendi["yun_g"] else eksik("yün")],
        ], [4.4 * cm, GENISLIK - 4.4 * cm]),
        tablo_altyazi(3, "Keratin ekstraksiyon düzeneği ve koşulları.")]))

    E(P("3.4. KerMA sentezi ve pH izleme", "h2"))
    E(P("Her koşulda keratin 0,25 M NaHCO<sub>3</sub> içinde %5 (a/h) çözüldü (0,625 g / 12,5 mL), 50 °C'ye "
        "ısıtıldı ve pH ayarlandı. MAA eşit porsiyonlara bölünüp yaklaşık iki dakika arayla eklendi. "
        "<b>pH metre tepkime kabının içinde tutuldu;</b> her porsiyondan sonra pH ölçülüp 5 M NaOH ile "
        "hedef banda (9,0–9,5) geri çekildi ve her ölçüm kaydedildi. Ekleme bittikten üç saat sonra tepkime "
        "durduruldu ve pH 7,4'e ayarlandı. Dört sentez aynı gün, peş peşe yapıldı."))
    E(KeepTogether([
        tablo([
            ["Koşul 1", "11:32–11:48", "3 × 18 + 6 × 36 µL", "270", "0,432", "9,20", "8,74", "8,36"],
            ["Koşul 2", "11:51–12:07", "7 × 40 + 26 µL", "306", "0,490", "9,26", "7,56", "5,94"],
            ["Koşul 4", "12:11–12:27", "7 × 50 + 19 µL", "369", "0,590", "9,30", "8,17", "8,00"],
            ["Koşul 5", "12:31–12:39", "5 × 56 µL (döküldü)", "280", "—", "9,36", "7,64", "—"],
        ], [1.7 * cm, 2.3 * cm, 3.0 * cm, 1.5 * cm, 1.5 * cm, 1.5 * cm, 1.6 * cm, GENISLIK - 13.1 * cm],
            ["Koşul", "Ekleme", "Porsiyon düzeni", "MAA (µL)", "mL/g", "Başl. pH", "En düşük pH",
             "3 sa sonra"]),
        tablo_altyazi(4, "Sentez kaydı. Koşul 5 beşinci porsiyondan sonra döküldü; planlanan 413 µL'nin "
                         "280 µL'si eklenmişti. NaOH damlalıkla eklendiği için kayıtlarda hacim yerine "
                         "damla sayısı vardır; damla hacmi sonradan hesaplanmıştır (bölüm 4.5).")]))
    E(sekil(4, sekiller, klasor))

    E(P("3.5. Saflaştırma ve ölçüm", "h2"))
    E(P("Tepkime durdurulduktan sonra ürün diyaliz edildi; su saat başı, normalin iki-üç katı hacimde "
        "değiştirildi. Diyalizin amacı tepkimeye girmemiş MAA'yı ve açığa çıkan metakrilik asidi "
        "uzaklaştırmaktır. Ardından liyofilizasyon yapıldı. Metakrilasyon derecesi ¹H NMR ile ölçülmektedir: "
        "lizin sinyalindeki azalma ve metakrilat sinyallerinin ortaya çıkışı üzerinden. FTIR ve DSC "
        "doğrulama amacıyla kullanılmaktadır."))

    # ── 4. Verilerin analiz yöntemi ──────────────────────────────────────────
    E(P("4. Verilerin analiz yöntemi", "h1"))
    E(P("4.1. Model 1: keratin ekstraksiyon verimi", "h2"))
    E(P("Elde yalnız 7 gözlem ve dört farklı laboratuvar olduğu için serbest bir model ezber yapardı. Bunun "
        "yerine kimyaya dayanan tek bir denklem yazıldı: saf verim, çözünebilen en büyük kesir ile "
        "indirgeme tamlığı, çözünme kinetiği, uzun ısıtmadaki kayıp, diyaliz geri kazanımı ve SDS etkisinin "
        "çarpımıdır. Çözünme hızı sıcaklıkla Arrhenius yasasına, üre derişimiyle de bir üs yasasına göre "
        "artar."))
    n_oncul = f"{ker['J']['n_oncul']:,}".replace(",", ".")
    E(P(f"Denklemin 11 parametresinin her biri için literatürden ve kimyadan gelen bir başlangıç aralığı "
        f"belirlendi. Bu aralıklardan {n_oncul} parametre seti çekildi, her set 7 gözlemi ne kadar iyi "
        f"açıkladığına göre ağırlıklandırıldı ve uyarlamalı örnekleme ile geriye akla yatkın 4 000 set "
        f"kaldı. Her laboratuvarın kendi sistematik farkı ayrı bir terimle tutulur, böylece bir "
        f"laboratuvarın yüksek ya da düşük ölçmesi modelin geneline karışmaz."))

    E(P("4.2. Model 2: metakrilasyon derecesi", "h2"))
    E(P(f"KerMA tarafında kullanılabilir yalnız iki ölçüm olduğu için modelin iki katmanı vardır. Alt "
        f"katman literatürden kurulmuş bir başlangıç eğrisidir: bir doygunluk eğrisi, süre kinetiği ve pH "
        f"cezasının çarpımı. Eğrinin biçimi jelatin verilerinden, konumu ise KerMA noktalarından gelir. "
        f"Modelin buradan çıkardığı bir sonuç, keratinin aynı dereceye ulaşmak için jelatinden "
        f"{tr(g['oncul']['K_orani'])} kat fazla MAA istediğidir; bu oran bağımsız bir hesapla (yaklaşık "
        f"6 kat) uyumludur."))
    E(P(f"Üst katman bir Gauss süreci regresyonudur. Bu katman, başlangıç eğrisinin açıklayamadığı farkı "
        f"veriden öğrenir. Partiden partiye farkın standart sapması {tr(g['oncul']['sigma'], 0)} puan "
        f"alınmıştır. Başlangıç eğrisinin parametrelerindeki belirsizlik de modele eklenir; böylece veri "
        f"bulunan bölgede bant daralır, veriden uzaklaştıkça kendiliğinden genişler."))
    E(sekil(5, sekiller, klasor))

    E(P("4.3. Model 3: sıradaki deneyin seçilmesi", "h2"))
    E(P("Amaç en az MAA ile ölçütleri sağlamak olduğundan, her aday koşula bir edinim puanı verilir: "
        "MAA tasarrufu ile başarı olasılıklarının çarpımı. Yüksek MAA'da başarı şansı yüksektir ama "
        "tasarruf yoktur; düşük MAA'da tersi geçerlidir. Çarpımın tepe noktası ikisini birden gözeten "
        "koşuldur. Bir turda üç koşul önerilirken, seçilen her koşulun sonucu tahmin edildiği kadar çıkmış "
        "gibi varsayılır ve sonraki seçim buna göre yapılır; böylece öneriler birbirini tekrarlamaz. "
        "Durma kuralı: art arda üç turda beklenen iyileşme 2 puanın altında kalır ve ölçütleri sağlama "
        "olasılığı %95'i aşarsa optimizasyon durur."))
    E(sekil(6, sekiller, klasor))

    E(P("4.4. Modellerin sınanması", "h2"))
    E(P("Modeller, tahmin ürettikleri için değil sınandıkları için kullanılmıştır. Üç tür test uygulandı."))
    E(P(f"<b>Birini dışarıda bırak.</b> Her gözlem sırayla veri kümesinden çıkarılır, model kalan verilerle "
        f"yeniden eğitilir ve çıkarılan gözlemi tahmin etmesi istenir. Keratin modelinde beş gözlemin beşi "
        f"de modelin %90 aralığına düştü. KerMA tarafında jelatin verisiyle yapılan aynı test "
        f"{tr(g['s3_ozet']['RMSE'], 2)} puanlık ortalama hata verdi; aynı veride yalnız doygunluk eğrisi "
        f"kullanılsaydı hata {tr(g['s3_ozet']['hill_rmse'], 2)}, verilerin ortalaması söylenseydi "
        f"{tr(g['s3_ozet']['sabit_rmse'], 2)} puan olurdu."))
    E(P("<b>Stres testleri.</b> Modelin bilmediği konular kötü çıkarsa ne olacağı hesaplanır: keratinin "
        "jelatinden dört kat yavaş tepkimeye girmesi, partiden partiye farkın daha büyük olması, "
        "doğrulanmamış bir literatür noktasına daha az güvenilmesi, eğri biçiminin iki kat belirsiz olması "
        "ve hidrojel ölçümünün iki kat değişken olması. Bu senaryolardaki en düşük güven «temkinli güven» "
        "olarak raporlanır."))
    E(P("<b>Ön-sonsal tasarım testi.</b> Hangi koşulların deneneceğine karar vermek için kullanılan "
        "benzetim (bölüm 3.1); modelin önerisinin ne sıklıkla doğru çıktığını ölçer."))
    E(sekil(7, sekiller, klasor, 0.62))

    E(P("4.5. pH, tampon ve asit-baz hesapları", "h2"))
    E(P(f"NaOH damlalıkla eklendiği için kayıtlarda hacim yerine damla sayısı vardır. Bir damlanın kaç "
        f"mikrolitre olduğunu belirlemek için sentez ortamının kendi titrasyon eğrisi hesaplandı: 12,5 mL "
        f"0,25 M NaHCO<sub>3</sub>, 50 °C, iyonik şiddet düzeltmesiyle. Eğri, her pH düzeltmesi için gereken "
        f"NaOH miktarını verir; bu, kaydedilen damla sayısına bölününce damla hacmi bulunur. "
        f"{int(sum(r['naoh_damla'] for r in ph['duzeltmeler'] if not r['aykiri']))} damlalık 19 düzeltmeden "
        f"elde edilen toplu değer {tr(ph['toplu_ul'], 0)} µL'dir ve laboratuvarın bağımsız tahminiyle "
        f"(30–40 µL) uyuşmaktadır. İyonik şiddet düzeltmesi belirleyicidir: düzeltme yapılmasaydı aynı "
        f"kayıtlar yaklaşık 19 µL verir ve tahminle çelişirdi."))
    E(P("Damla hacmi belirlenince asit-baz dengesi kurulabildi. Her MAA molekülü sonunda yaklaşık iki "
        "proton verir: suda hidroliz olursa iki metakrilik asit, amine eklenirse bir asit artı amonyumun "
        "bıraktığı proton. Bu yüzden üretilen asit miktarı hangi yolun ağır bastığından bağımsızdır; aynı "
        "nedenle NaOH kaydı tek başına dereceyi ölçemez. Bu hesapla, ekleme sırasında asidin ne kadarının "
        "nötrlendiği ve kapta ne kadar kaldığı bulunur."))
    E(sekil(8, sekiller, klasor))

    E(P("4.6. Yazılım ve yeniden üretilebilirlik", "h2"))
    E(P(f"Bütün hesaplar Python 3.14 ile yapıldı: NumPy, pandas, SciPy, scikit-learn (Gauss süreci "
        f"regresyonu) ve Matplotlib (şekiller). Modeller ve analiz betikleri projenin kod deposundadır. "
        f"Ölçüm sonuçları bir giriş dosyasına girildikten sonra tek komutla model yeniden eğitilir, "
        f"şekiller çizilir ve belge üretilir. Üretim sırasında {len(V['kontroller'])} değer, daha önce "
        f"yayımlanmış sonuçlarla otomatik karşılaştırılır; biri tutmazsa belge üretilmez. Böylece "
        f"modellerde bir değişiklik olduğunda belge sessizce eski sayılarla üretilemez."))

    # ── Ek: şekil eşlemesi ───────────────────────────────────────────────────
    E(P("Ek: şekillerin ayrıntılı belgedeki karşılıkları", "h2"))
    E(P("Bu bölüm, 33 sayfalık ayrıntılı kaynak belgenin Yöntem bölümünün kısaltılmış hâlidir. Oradaki 14 "
        "şekilden 8'i seçilmiştir; numaraların karşılığı aşağıdadır."))
    E(tablo([[f"Şekil {y}", f"Şekil {e_}", sekiller[str(e_)]["baslik"]] for y, e_ in SEKIL_ESLEME],
            [2.2 * cm, 3.4 * cm, GENISLIK - 5.6 * cm],
            ["Bu belgede", "Kaynak belgede", "Başlık"]))
    return e


def uret(y: Yollar) -> Path:
    V = json.loads(y.veri_json.read_text())
    sekiller = json.loads((y.sekil_klasoru / "sekiller.json").read_text())
    pdf = y.pdf.parent / YONTEM_PDF
    doc = BaseDocTemplate(str(pdf), pagesize=A4, leftMargin=KENAR, rightMargin=KENAR,
                          topMargin=KENAR, bottomMargin=KENAR,
                          title="Yöntem — KerMA sentezi ve keratin ekstraksiyonu", author="Proje ekibi")
    cerceve = Frame(KENAR, KENAR, GENISLIK, A4[1] - 2 * KENAR, id="govde",
                    leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="sayfa", frames=[cerceve], onPage=alt_bilgi)])
    doc.build(icerik(V, sekiller, y.sekil_klasoru))
    return pdf


if __name__ == "__main__":
    print("→", uret(Yollar()))
