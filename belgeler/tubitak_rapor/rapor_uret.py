"""Araştırma raporunu baştan sona üretir: girdiler → veriler → şekiller → PDF.

Çalıştırma (proje kökünden):
    .venv/bin/python belgeler/tubitak_rapor/rapor_uret.py

Deneme çalıştırması (repodaki dosyalara dokunmadan):
    .venv/bin/python belgeler/tubitak_rapor/rapor_uret.py --girdi <kopya.xlsx> --cikti <klasör>
"""
from __future__ import annotations

import argparse
import time
from pathlib import Path

from ortak import PDF_ADI, Yollar
import girdileri_isle as gi
import veriler as vr
import sekiller as sk
import rapor_pdf as rp


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--girdi", default=None, help="giriş dosyası (varsayılan: kendi_veri/rapor_girdileri.xlsx)")
    ap.add_argument("--cikti", default=None,
                    help="çıktı klasörü (veri, şekiller ve PDF buraya; varsayılan: repo)")
    a = ap.parse_args(argv)
    y = Yollar()
    if a.girdi:
        y.girdi = Path(a.girdi)
    if a.cikti:                      # deneme: repodaki hiçbir dosyaya dokunulmaz
        k = Path(a.cikti)
        k.mkdir(parents=True, exist_ok=True)
        y.cikti = k
        y.pdf = k / PDF_ADI
        y.l_csv = k / "KerMA_L_satirlari.csv"
        y.keratin_csv = k / "keratin_ekstraksiyon_kayit.csv"

    t0 = time.time()
    print("1/4  Girdiler okunuyor …")
    girdiler = gi.isle(y)
    for n in y.notlar:
        print("     " + n)
    dolu = [k for k, d in girdiler["nmr"].items() if d["nmr_derece"] is not None]
    print(f"     NMR derecesi girilmiş koşul: {', '.join(dolu) if dolu else 'yok (şekiller ölçüm bekliyor)'}")

    print("2/4  Modeller çalıştırılıyor …")
    vr.topla(y, girdiler)

    print("3/4  Şekiller çiziliyor …")
    sek = sk.uret(y)
    print(f"     {len(sek)} şekil → {y.sekil_klasoru}")

    print("4/4  PDF üretiliyor …")
    pdf = rp.uret(y)
    print(f"\nBitti ({time.time() - t0:.0f} sn): {pdf}")
    return pdf


if __name__ == "__main__":
    main()
