"""Rapor giriş dosyası (kendi_veri/rapor_girdileri.xlsx): oluşturma ve okuma.

Giriş dosyasında iki sayfa doldurulur:
  "NMR sonuçları"  : 20 Aralık 2026 sentezinin üç koşulu için ¹H NMR derecesi ve diğer ölçümler
  "Eksik bilgiler" : keratin ekstraksiyonu ve saflaştırma ayrıntıları (hoca / ekip tamamlar)

Bu betik:
  1. Giriş dosyası yoksa boş şablonu oluşturur (var olanın üzerine asla yazmaz).
  2. Dolu NMR satırlarını kendi_veri/KerMA_L_satirlari.csv dosyasına L satırı olarak yazar
     (yalnız bu betiğin satırları güncellenir; başka L satırlarına dokunulmaz).
  3. Yün miktarı KESİN olarak girildiyse ilk keratin ekstraksiyon satırını
     kendi_veri/keratin_ekstraksiyon_kayit.csv dosyasına yazar.
Boş hücre hiçbir zaman tahminle doldurulmaz.

Çalıştırma (proje kökünden):
    .venv/bin/python belgeler/tubitak_rapor/girdileri_isle.py
"""
from __future__ import annotations

import argparse
import datetime as dt
from pathlib import Path

import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

from ortak import (EKSTRAKSIYON_PROTOKOL as PR, GERCEK_KOSULLAR, KENDI_EKSTRAKSIYON, KERATIN_G,
                   KERATIN_KOD, L_ID_ONEKI, SENTEZ_TARIHI, SURE_SA, UYGULANAN_YUN_G, Yollar)
import kerma_model as km  # noqa: E402  (ortak.py proje kökünü yola ekler)

NMR_SAYFA = "NMR sonuçları"
EKSIK_SAYFA = "Eksik bilgiler"
NASIL_SAYFA = "Nasıl doldurulur"

NMR_SUTUNLAR = [  # (anahtar, başlık, genişlik)
    ("kod", "Kod", 6),
    ("kosul", "Koşul", 12),
    ("maa_ml_g", "MAA (mL / g keratin), gerçekleşen", 16),
    ("nmr_derece", "Metakrilasyon derecesi, ¹H NMR (%)", 18),
    ("nmr_n", "Teknik tekrar sayısı (n)", 12),
    ("nmr_sd", "Tekrarların SD'si (puan)", 12),
    ("nmr_tarih", "NMR ölçüm tarihi (GG.AA.YYYY)", 15),
    ("ftir", "FTIR: metakrilat bandı görüldü mü? (evet / hayır)", 18),
    ("ftir_not", "FTIR notu", 22),
    ("dsc_not", "DSC notu", 22),
    ("kuru_kerma_g", "Kuru KerMA kütlesi (g)", 13),
    ("not", "Not", 30),
]

EKSIK_ALANLAR = [  # (anahtar, bilgi, birim, ön değer, açıklama)
    ("ekstraksiyon_tarihi", "Keratin ekstraksiyonunun tarihi", "GG.AA.YYYY", None, "Aralık 2026'nın ortası"),
    ("yun_g", "Yıkanmış ve kurutulmuş yün", "g", UYGULANAN_YUN_G, "6,5 ± 0,01 g (bildirildi)"),
    ("keratin_g", "Elde edilen kuru keratin", "g", KERATIN_G, "Diyaliz + liyofilizasyon sonrası"),
    ("cozelti_ml", "Ekstraksiyon çözeltisi", "mL", round(UYGULANAN_YUN_G * PR["olcek_yun_g"] * 0 +
                                                         UYGULANAN_YUN_G * 20, 0),
     "Yün:çözelti 1:20 varsayıldı; farklıysa düzeltin"),
    ("ure_M", "Üre derişimi", "M", PR["ure_M"], "Belgedeki yöntem: 8 M"),
    ("lsistein_M", "L-sistein derişimi", "M", PR["lsistein_M"], "Belgedeki yöntem: 0,165 M"),
    ("lsistein_g", "L-sistein (tartılan)", "g", None, "Biliniyorsa yazın; boşsa derişimden hesaplanır"),
    ("ekstraksiyon_pH", "Başlangıç pH'ı", "", PR["pH"], f"{PR['pH_ayar']} ile ayarlanır"),
    ("ekstraksiyon_T_C", "Ekstraksiyon sıcaklığı", "°C", PR["T_uygulanan"], PR["T_gerekce"]),
    ("ekstraksiyon_sure_sa", "Ekstraksiyon süresi", "sa", 16, "Gece boyu; saat olarak biliniyorsa düzeltin"),
    ("keratin_diyaliz_gun", "Keratinin diyaliz süresi", "gün", 6, "Günde 4 kez su değişimi"),
    ("keratin_liyofilizasyon", "Keratinin liyofilizasyon süresi", "sa", 48, "Öncesinde 24 sa −80 °C"),
    ("kerma_liyofilizasyon", "KerMA liyofilizasyonu (başlangıç → bitiş)", "tarih", None,
     "Excel'de 26 Aralık, protokol metninde 25 Aralık yazıyordu"),
    ("nmr_cihaz", "NMR cihazı ve çözücü", "", None, "Örn. 400 MHz, D₂O"),
    ("kosul5_durum", "Koşul 5: kurtarılan kısım diyalize girdi mi?", "", None, ""),
    ("kosul1_1138", "Koşul 1, 11:38: pipetten bir damladan fazla kaçtı mı?", "", None,
     "pH 8,74 → 10,80 sıçraması; tampon eğrisi 300-530 µL'ye işaret ediyor"),
    ("kosul2_1507", "Koşul 2, 15:07: 5,94 ölçülürken prob nerede/nasıldı?", "", None,
     "Bu değer kendi NaOH kaydıyla açıklanamıyor"),
]

KOYU = Font(name="Calibri", bold=True)
BASLIK = Font(name="Calibri", bold=True, size=13)
GRI = Font(name="Calibri", color="666666", italic=True)
DOLDUR = PatternFill("solid", fgColor="FFF7D6")     # doldurulacak hücreler
KILITLI = PatternFill("solid", fgColor="EFEFEF")    # değiştirilmeyecek hücreler
INCE = Side(style="thin", color="C2C2C2")
KENAR = Border(left=INCE, right=INCE, top=INCE, bottom=INCE)


def sablon_olustur(yol: Path) -> bool:
    """Giriş dosyasını oluşturur. Dosya zaten varsa dokunmaz ve False döner."""
    if yol.exists():
        return False
    wb = Workbook()
    ws = wb.active
    ws.title = NMR_SAYFA
    ws["A1"] = "20 Aralık 2026 sentezi: ölçüm sonuçları"
    ws["A1"].font = BASLIK
    ws["A2"] = ("Sarı hücreleri doldurun. Ölçülmeyen değeri BOŞ bırakın; tahminle doldurmayın. "
                "Ondalık için virgül kullanabilirsiniz (ör. 71,5).")
    ws["A2"].font = GRI
    for j, (_, baslik, gen) in enumerate(NMR_SUTUNLAR, start=1):
        h = ws.cell(row=4, column=j, value=baslik)
        h.font, h.alignment, h.border = KOYU, Alignment(wrap_text=True, vertical="top"), KENAR
        ws.column_dimensions[h.column_letter].width = gen
    ws.row_dimensions[4].height = 48
    for i, (kod, ad, maa, *_rest) in enumerate(GERCEK_KOSULLAR, start=5):
        for j, (anahtar, _, _) in enumerate(NMR_SUTUNLAR, start=1):
            c = ws.cell(row=i, column=j)
            c.border = KENAR
            if anahtar == "kod":
                c.value, c.fill = kod, KILITLI
            elif anahtar == "kosul":
                c.value, c.fill = ad, KILITLI
            elif anahtar == "maa_ml_g":
                c.value, c.fill, c.number_format = maa, KILITLI, "0.000"
            else:
                c.fill = DOLDUR
    r5 = 5 + len(GERCEK_KOSULLAR)
    ws.cell(row=r5, column=1, value="K5").fill = KILITLI
    ws.cell(row=r5, column=2, value="Koşul 5").fill = KILITLI
    ws.cell(row=r5, column=12, value="Ekleme sırasında döküldü (280/413 µL eklenmişti); modele girmez.").font = GRI
    dv = DataValidation(type="decimal", operator="between", formula1="0", formula2="100", allow_blank=True,
                        showErrorMessage=True, errorTitle="Geçersiz değer", error="Derece 0 ile 100 arasında olmalı.")
    ws.add_data_validation(dv)
    dv.add(f"D5:D{4 + len(GERCEK_KOSULLAR)}")
    ws.freeze_panes = "C5"

    we = wb.create_sheet(EKSIK_SAYFA)
    we["A1"] = "Eksik bilgiler (hoca / ekip tamamlar)"
    we["A1"].font = BASLIK
    we["A2"] = ("Bilinmeyeni BOŞ bırakın; rapor o yeri '[Tamamlanacak]' diye işaretler. "
                "Ön değerli satırları gerekirse düzeltin.")
    we["A2"].font = GRI
    for j, (b, g) in enumerate([("Anahtar (değiştirmeyin)", 22), ("Bilgi", 52), ("Değer", 18), ("Birim", 10),
                                ("Açıklama", 60)], start=1):
        h = we.cell(row=4, column=j, value=b)
        h.font, h.border = KOYU, KENAR
        we.column_dimensions[h.column_letter].width = g
    for i, (anahtar, bilgi, birim, on, aciklama) in enumerate(EKSIK_ALANLAR, start=5):
        for j, v in enumerate([anahtar, bilgi, on, birim, aciklama], start=1):
            c = we.cell(row=i, column=j, value=v)
            c.border = KENAR
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.fill = DOLDUR if j == 3 else KILITLI
        we.cell(row=i, column=1).font = GRI

    wn = wb.create_sheet(NASIL_SAYFA)
    satirlar = [
        "Bu dosya nasıl doldurulur?",
        "",
        "1. 'NMR sonuçları' sayfası: her koşul için ¹H NMR ile ölçülen metakrilasyon derecesini (%) yazın.",
        "   Birden fazla teknik ölçüm yaptıysanız ortalamayı, tekrar sayısını ve SD'yi yazın.",
        "   FTIR'de metakrilat bandı (≈1630 ve ≈1720 cm⁻¹ civarı) görüldüyse 'evet' yazın; ayrıntıyı nota ekleyin.",
        "2. 'Eksik bilgiler' sayfası: bilinen bilgileri 'Değer' sütununa yazın. Bilinmeyeni boş bırakın.",
        "   Yün miktarı kesin değilse 'en az' ve 'en çok' satırlarını doldurun; rapor verimi aralık olarak verir.",
        "3. Dosyayı kaydedip kapatın (Excel açıkken okunamayabilir).",
        "4. Proje klasöründe sırayla çalıştırın (ayrıntı: raporun 'Modeli kendi verinizle güncelleme' eki):",
        "   .venv/bin/python belgeler/tubitak_rapor/girdileri_isle.py",
        "   .venv/bin/python kerma_model.py --yontem NMR",
        "   .venv/bin/python belgeler/tubitak_rapor/rapor_uret.py",
        "",
        "Kural: ölçülmeyen hiçbir değer tahminle doldurulmaz. Boş hücre 'ölçüm yok' demektir.",
    ]
    for i, s in enumerate(satirlar, start=1):
        wn.cell(row=i, column=1, value=s).font = BASLIK if i == 1 else Font(name="Calibri")
    wn.column_dimensions["A"].width = 120
    wb.move_sheet(NASIL_SAYFA, offset=-2)
    wb.active = 1
    yol.parent.mkdir(parents=True, exist_ok=True)
    wb.save(yol)
    return True


def _sayi(v):
    """Hücre değerini sayıya çevirir; boş veya sayı olmayan → None (asla tahmin yok)."""
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip().replace(" ", "").replace(",", ".")
    if s in ("", "-", "—"):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def _metin(v):
    if v is None:
        return None
    if isinstance(v, (dt.date, dt.datetime)):
        return v.strftime("%d.%m.%Y")
    s = str(v).strip()
    return s or None


def oku(yol: Path) -> dict:
    """Giriş dosyasını okur: {'nmr': {kod: {...}}, 'eksik': {anahtar: değer}}."""
    wb = load_workbook(yol, data_only=True)
    ws = wb[NMR_SAYFA]
    anahtarlar = [a for a, _, _ in NMR_SUTUNLAR]
    nmr = {}
    for satir in ws.iter_rows(min_row=5, values_only=True):
        kod = _metin(satir[0])
        if kod not in {k for k, *_ in GERCEK_KOSULLAR}:
            continue
        d = dict(zip(anahtarlar, satir))
        nmr[kod] = {
            "nmr_derece": _sayi(d["nmr_derece"]), "nmr_n": _sayi(d["nmr_n"]), "nmr_sd": _sayi(d["nmr_sd"]),
            "nmr_tarih": _metin(d["nmr_tarih"]), "ftir": _metin(d["ftir"]), "ftir_not": _metin(d["ftir_not"]),
            "dsc_not": _metin(d["dsc_not"]), "kuru_kerma_g": _sayi(d["kuru_kerma_g"]), "not": _metin(d["not"]),
        }
    we = wb[EKSIK_SAYFA]
    eksik = {}
    for satir in we.iter_rows(min_row=5, values_only=True):
        anahtar = _metin(satir[0])
        if anahtar:
            eksik[anahtar] = satir[2] if isinstance(satir[2], (int, float)) else _metin(satir[2])
    for k in ("yun_g", "yun_g_min", "yun_g_max", "keratin_g", "lsistein_g", "lsistein_M", "ure_M",
              "cozelti_ml", "ekstraksiyon_T_C", "ekstraksiyon_sure_sa", "ekstraksiyon_pH",
              "keratin_diyaliz_gun", "keratin_liyofilizasyon"):
        if k in eksik and eksik[k] is not None:
            eksik[k] = _sayi(eksik[k]) if _sayi(eksik[k]) is not None else eksik[k]
    return {"nmr": nmr, "eksik": eksik}


def l_satirlari_yaz(nmr: dict, hedef: Path) -> pd.DataFrame:
    """Dolu NMR satırlarını L satırı olarak yazar. Yalnız bu betiğin satırları (L_ID_ONEKI) yenilenir."""
    yeni = []
    for kod, ad, maa, _, ph0, _ in GERCEK_KOSULLAR:
        d = nmr.get(kod, {})
        if d.get("nmr_derece") is None:
            continue
        yeni.append({
            "id": L_ID_ONEKI + kod, "parti_no": "ekstraksiyon-1", "amin_mmol_g": None, "tarih": SENTEZ_TARIHI,
            "uygulayici": None, "protein_yuzde": 5.0, "reaktif_ml_g": maa, "tampon_M": 0.25, "ph": ph0,
            "ph_kontrol_kod": "P", "sicaklik_c": 50.0, "sure_saat": SURE_SA,
            "derece_tnbs": None, "derece_tnbs_sd": None,
            "derece_nmr": d["nmr_derece"], "derece_nmr_sd": d.get("nmr_sd"), "n_tekrar": d.get("nmr_n"),
            "ph_kayit": "kendi_veri/sentez_2026-12-20_ph_kaydi.csv",
            "not": f"{ad}: porsiyonlu MAA + 5 M NaOH ile pH düzeltme; 3 sa tepkime; diyaliz 3 gün",
        })
    yeni = pd.DataFrame(yeni, columns=km.L_SABLON_SUTUNLARI)
    if hedef.exists():
        eski = pd.read_csv(hedef, na_values=["NA"], keep_default_na=True)
        eski = eski[~eski["id"].astype(str).str.startswith(L_ID_ONEKI)]
    else:
        eski = pd.DataFrame(columns=km.L_SABLON_SUTUNLARI)
    if not len(yeni) and not hedef.exists():
        return yeni                        # yazılacak bir şey yok; dosya oluşturulmaz
    birlesik = pd.concat([eski, yeni], ignore_index=True) if len(eski) else yeni
    hedef.parent.mkdir(parents=True, exist_ok=True)
    birlesik.to_csv(hedef, index=False)
    return yeni


M_LSISTEIN = 121.16      # g/mol


def lsistein_molarite(eksik: dict, yun_g: float | None) -> float | None:
    """L-sistein derişimi (M): doğrudan girilmişse o, yoksa gram + yün:çözelti oranından hesaplanır."""
    m = eksik.get("lsistein_M")
    if isinstance(m, float) and m > 0:
        return m
    g = eksik.get("lsistein_g")
    if isinstance(g, float) and g > 0 and yun_g:
        litre = yun_g * KENDI_EKSTRAKSIYON["flotte_mL_g"] / 1000.0   # yün:çözelti 1:20
        return g / M_LSISTEIN / litre if litre else None
    return None


def keratin_satiri_yaz(eksik: dict, hedef: Path) -> dict | None:
    """Yün KESİN girildiyse ilk kendi ekstraksiyon satırını yazar (Türkçe CSV: ';' ve ondalık virgül;
    keratin_model.kendi_verisini_oku bu biçimi okur). Aralık yetmez: model tek bir sayı ister."""
    yun = eksik.get("yun_g")
    keratin = eksik.get("keratin_g")
    if not isinstance(yun, float) or not isinstance(keratin, float):
        return None
    K = KENDI_EKSTRAKSIYON
    indirgen_M = lsistein_molarite(eksik, yun)
    if indirgen_M is None:
        return None                      # indirgen dozu olmadan satır yazılmaz (model dozu ister)
    T = eksik.get("ekstraksiyon_T_C") if isinstance(eksik.get("ekstraksiyon_T_C"), float) else K["T_C"]
    t = eksik.get("ekstraksiyon_sure_sa") if isinstance(eksik.get("ekstraksiyon_sure_sa"), float) else K["t_sa"]
    satir = {"kod": KERATIN_KOD, "tarih": eksik.get("ekstraksiyon_tarihi") or "", "yontem": K["yontem"],
             "yun_g": yun, "ure_M": eksik.get("ure_M") or K["ure_M"], "indirgen_M": indirgen_M,
             "flotte_mL_g": K["flotte_mL_g"], "sds_g_g": K["sds_g_g"],
             "pH_baslangic": eksik.get("ekstraksiyon_pH") or "",
             "T_C": T, "t_sa": t, "cozunmeyen_kalinti_g": "", "liyofilize_g": keratin, "protein_orani": "",
             "parti": "ekstraksiyon-1",
             "not": "Laboratuvarın güncel yöntemi: üre + L-sistein, pH 10,5, SDS yok; 65 °C gece boyu"}
    df = pd.DataFrame([satir])
    if hedef.exists():
        eski = pd.read_csv(hedef, sep=None, engine="python", decimal=",", dtype=str)
        eski = eski[eski["kod"] != KERATIN_KOD]
        df = pd.concat([eski, df.astype(str)], ignore_index=True)
    hedef.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(hedef, sep=";", decimal=",", index=False)
    return satir


def isle(y: Yollar) -> dict:
    if sablon_olustur(y.girdi):
        y.notlar.append(f"Giriş dosyası oluşturuldu: {y.girdi}")
    g = oku(y.girdi)
    yazilan = l_satirlari_yaz(g["nmr"], y.l_csv)
    g["l_satirlari"] = yazilan.to_dict("records")
    g["keratin_satiri"] = keratin_satiri_yaz(g["eksik"], y.keratin_csv)
    return g


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--girdi", default=None, help="giriş dosyası (varsayılan: kendi_veri/rapor_girdileri.xlsx)")
    ap.add_argument("--l-csv", default=None, help="L satırlarının yazılacağı CSV")
    ap.add_argument("--keratin-csv", default=None, help="keratin satırının yazılacağı CSV")
    a = ap.parse_args(argv)
    y = Yollar()
    if a.girdi:
        y.girdi = Path(a.girdi)
    if a.l_csv:
        y.l_csv = Path(a.l_csv)
    if a.keratin_csv:
        y.keratin_csv = Path(a.keratin_csv)
    g = isle(y)
    for n in y.notlar:
        print(n)
    dolu = [k for k, d in g["nmr"].items() if d["nmr_derece"] is not None]
    print(f"NMR derecesi girilmiş koşul: {', '.join(dolu) if dolu else 'yok'}")
    print(f"L satırı yazıldı: {len(g['l_satirlari'])} → {y.l_csv if g['l_satirlari'] else '(dosyaya dokunulmadı)'}")
    print("Keratin satırı:", f"yazıldı → {y.keratin_csv}" if g["keratin_satiri"]
          else "yazılmadı (yün kütlesi ve L-sistein dozu gerekir)")


if __name__ == "__main__":
    main()
