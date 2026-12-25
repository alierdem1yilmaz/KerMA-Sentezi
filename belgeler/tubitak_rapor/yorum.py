"""NMR sonuçları girilince raporun yorum cümlelerini üretir.

Kurallar önceden yazılıdır (rapor, Yöntem bölümü "NMR gelince uygulanacak testler"); ölçüm yokken
hiçbir şey uydurulmaz, yalnız "ölçüm bekleniyor" denir.

Testler:
  1. %95 aralık   : z = (ölçülen − μ) / σ_parti; ölçülen değer modelin tek sentez aralığında mı?
  2. H-1          : ölçülen ≥ %55 mi? (tek sentez olduğu için K15'in "ortalama − 1,645·SD" kuralı uygulanamaz)
  3. Seviye       : üç ölçümün ortalaması, modelin beklediği ortalamaya göre nerede?
  4. Sıralama     : beklenen fark ~4 puan, tek sentez belirsizliği ~±10 puan → sıralama sınanamaz
  5. Özel kontrol : Koşul 2 belirgin düşükse pH düşüşü gerçek; Koşul 1 düşükse 10,80 olayı ilk şüpheli
  6. Güncelleme   : modelin kendi verimizle güncellenmesi ve yeni öneriler
"""
from __future__ import annotations

import numpy as np

from ortak import GERCEK_KOSULLAR, tr

BEKLENIYOR = "Ölçüm bekleniyor: ¹H NMR sonuçları girildiğinde bu bölüm kendiliğinden dolar."
BELIRGIN = 8.0        # "belirgin düşük" sayılması için puan farkı (tek sentez belirsizliğinin altında kalmaz)


def _p(V, kod):
    """Koşulun model beklentisi (P senaryosu) ve tek sentez aralığı."""
    ad = next(a for k, a, *_ in GERCEK_KOSULLAR if k == kod)
    r = next(x for x in V["gerceklesen"]["senaryolar"] if x["kosul"] == ad and x["senaryo"] == "P")
    b = next(x for x in V["gerceklesen"]["senaryolar"] if x["kosul"] == ad and x["senaryo"] == "B")
    return ad, r, b


def kosul_satirlari(V) -> list[dict]:
    """Her koşul için tablo satırı: ölçülen, beklenen, fark, aralıkta mı, H-1."""
    out = []
    for kod, ad, maa, *_ in GERCEK_KOSULLAR:
        d = V["girdiler"]["nmr"].get(kod, {})
        _, P, B = _p(V, kod)
        olculen = d.get("nmr_derece")
        satir = {"kod": kod, "ad": ad, "maa": maa, "beklenen": P["mu"], "alt": P["alt_%95"], "ust": P["ust_%95"],
                 "alt_sinir": B["mu"], "sd_parti": P["sd_parti"], "olculen": olculen, "n": d.get("nmr_n"),
                 "sd": d.get("nmr_sd"), "tarih": d.get("nmr_tarih"), "ftir": d.get("ftir"),
                 "kuru_kerma_g": d.get("kuru_kerma_g"), "not": d.get("not")}
        if olculen is not None:
            satir["fark"] = olculen - P["mu"]
            satir["z"] = (olculen - P["mu"]) / P["sd_parti"]
            satir["aralikta"] = P["alt_%95"] <= olculen <= P["ust_%95"]
            satir["h1"] = olculen >= 55.0
        out.append(satir)
    return out


def cumleler(V) -> list[str]:
    """Raporun 'Bulgular' bölümündeki yorum paragrafları."""
    satir = kosul_satirlari(V)
    olculen = [s for s in satir if s["olculen"] is not None]
    if not olculen:
        return [BEKLENIYOR,
                "Sonuçlar girildiğinde şu altı test kendiliğinden uygulanır: ölçülen değerin modelin %95 "
                "aralığına düşüp düşmediği, H-1 ölçütü (≥ %55), üç ölçümün genel seviyesi, sıralamanın "
                "sınanabilirliği, Koşul 1 ve Koşul 2'ye özel kontroller ve modelin kendi verimizle "
                "güncellenmesi."]
    c = []

    # 1-2. Koşul koşul: aralık ve H-1
    for s in olculen:
        parca = [f"{s['ad']} ({tr(s['maa'], 3)} mL/g) için ölçülen derece %{tr(s['olculen'])}; "
                 f"modelin beklentisi %{tr(s['beklenen'])} idi (fark {'+' if s['fark'] >= 0 else '−'}"
                 f"{tr(abs(s['fark']))} puan)."]
        parca.append(f"Bu değer modelin tek sentez için verdiği %{tr(s['alt'], 0)}–%{tr(s['ust'], 0)} aralığının "
                     + ("içinde kaldı." if s["aralikta"] else "DIŞINDA kaldı."))
        parca.append("H-1 ölçütü (derece ≥ %55) " + ("sağlandı." if s["h1"] else "SAĞLANMADI."))
        c.append(" ".join(parca))

    # 3. Seviye testi
    ort_olculen = float(np.mean([s["olculen"] for s in olculen]))
    ort_beklenen = float(np.mean([s["beklenen"] for s in olculen]))
    fark = ort_olculen - ort_beklenen
    alt_sinir_ort = float(np.mean([s["alt_sinir"] for s in olculen]))
    if abs(fark) <= 5:
        seviye = ("Modelin kurduğu genel seviye doğrulandı: ölçülen ortalama, beklenenin "
                  f"{tr(abs(fark))} puan {'üstünde' if fark >= 0 else 'altında'} kaldı; bu fark tek bir "
                  "sentezin belirsizliğinin (±10 puan) oldukça içindedir.")
    elif fark < 0:
        seviye = (f"Ölçülen ortalama beklenenin {tr(abs(fark))} puan altında kaldı. "
                  + (f"Değerler pH'ın hiç korunmadığı alt sınıra (%{tr(alt_sinir_ort)}) yakın: ekleme "
                     "sırasında pH düzeltmelerinin beklendiği kadar etkili olmadığı düşünülebilir."
                     if ort_olculen <= alt_sinir_ort + 3 else
                     "Modelin keratin için kurduğu seviye aşağı çekilmelidir."))
    else:
        seviye = (f"Ölçülen ortalama beklenenin {tr(fark)} puan üstünde çıktı. Diyalizin dört gün yerine üç "
                  "gün sürmesi akla ilk gelen açıklamadır: tepkimeye girmemiş MAA kaldıysa NMR'de ölçülen "
                  "derece olduğundan yüksek görünür.")
    c.append(f"Üç ölçümün ortalaması %{tr(ort_olculen)}, modelin beklediği ortalama %{tr(ort_beklenen)}. "
             + seviye)

    # 4. Sıralama uyarısı
    if len(olculen) >= 2:
        artan = all(a["olculen"] <= b["olculen"] for a, b in zip(olculen, olculen[1:]))
        c.append("Sıralama bu deneyle sınanamaz: modelin koşullar arasında beklediği fark yaklaşık 4 puan, "
                 "tek bir sentezin belirsizliği ise ±10 puandır. "
                 + ("Ölçülen dereceler yine de MAA ile birlikte arttı; bu beklenen yöndedir ama tek başına "
                    "kanıt sayılmaz." if artan else
                    "Ölçülen derecelerin MAA ile birlikte artmaması modelin yanlış olduğu anlamına gelmez; "
                    "bu kadar küçük bir farkı ayırt etmek için koşul başına en az üç sentez gerekir."))

    # 5. Özel kontroller
    s2 = next((s for s in olculen if s["kod"] == "K2"), None)
    digerleri = [s["olculen"] for s in olculen if s["kod"] != "K2"]
    if s2 and digerleri and (float(np.mean(digerleri)) - s2["olculen"]) >= BELIRGIN:
        c.append(f"Koşul 2 diğerlerinden {tr(float(np.mean(digerleri)) - s2['olculen'])} puan düşük çıktı. "
                 "Bu, sentez sırasında gözlenen derin pH düşüşünün (ekleme sırasında 7,56, durdurmada 5,94) "
                 "gerçek olduğunu ve tepkimeyi yavaşlattığını destekler: düşük pH'ta keratindeki amin "
                 "grupları protonlanır ve MAA ile tepkimeye giremez.")
    s1 = next((s for s in olculen if s["kod"] == "K1"), None)
    if s1 and s1.get("fark", 0) <= -BELIRGIN:
        c.append(f"Koşul 1 beklenenin {tr(abs(s1['fark']))} puan altında kaldı. İlk şüpheli, eklemenin "
                 "ortasında pH'ın yanlışlıkla 10,80'e çıkmasıdır: pH 9,5'in üstünde geçen yaklaşık dört "
                 "dakikada MAA'nın bir kısmı metakrilasyon yerine hidrolize gitmiş olabilir. Modelde pH'ın "
                 "bandı yukarı aşması cezalandırılmıyor, bu yüzden bu etki tahminde yoktu.")

    # 6. Model güncellemesi
    g = V.get("gsr_sonrasi")
    if g:
        oneri = ", ".join(tr(r["reaktif_ml_g"], 3) for r in g["sonraki"])
        ek = (f" Modelin bir sonraki tur için önerdiği koşullar: {oneri} mL/g."
              if g.get("sonraki") else "")
        loo = g.get("loo")
        ek2 = ""
        if loo and loo.get("ozet"):
            ek2 = (f" KerMA tarafında birini dışarıda bırak doğrulaması ilk kez yapılabildi: ortalama hata "
                   f"{tr(loo['ozet']['RMSE'], 2)} puan.")
        c.append("Bu dereceler modele L satırı olarak girildi ve model yeniden çalıştırıldı; Şekil 19 "
                 "güncellenmiş eğriyi gösteriyor. Ölçüm yaptığımız bölgede belirsizlik bandının daralması, "
                 "modelin kendi verimizden öğrendiğinin göstergesidir." + ek + ek2)

    # Eksikler
    eksik = [s["ad"] for s in satir if s["olculen"] is None]
    if eksik:
        c.append("Henüz ölçülmemiş koşul: " + ", ".join(eksik) + ". Bu koşullar için tabloda ve şekillerde "
                 "yalnız modelin beklentisi yer alıyor.")
    return c


def ozet_cumle(V) -> str:
    """Özet bölümü için tek cümle."""
    satir = [s for s in kosul_satirlari(V) if s["olculen"] is not None]
    if not satir:
        return ("Metakrilasyon dereceleri ¹H NMR ile ölçülecek; sonuçlar girildiğinde model kendi verimizle "
                "güncellenecektir.")
    ort = float(np.mean([s["olculen"] for s in satir]))
    gecen = sum(1 for s in satir if s["h1"])
    icinde = sum(1 for s in satir if s["aralikta"])
    return (f"Ölçülen metakrilasyon dereceleri ortalama %{tr(ort)} oldu; {len(satir)} koşulun {gecen} tanesi "
            f"H-1 ölçütünü (≥ %55) sağladı ve {icinde} tanesi modelin tek sentez için verdiği %95 aralığının "
            "içinde kaldı.")
