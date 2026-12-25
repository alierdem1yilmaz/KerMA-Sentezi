"""Araştırma raporunun 19 şekli → belgeler/tubitak_rapor/sekiller/*.png

Girdi: rapor_verileri.json (veriler.py). Hiçbir sayı burada hesaplanmaz, yalnız çizilir.
Çalıştırma (proje kökünden):
    .venv/bin/python belgeler/tubitak_rapor/sekiller.py
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch

from ortak import GERCEK_KOSULLAR, Yollar
from sekil_ortak import (BANT, BANT2, EKSEN, GRI_DOLGU, GRI_KOYU, INK1, INK2, IZGARA, RAMPA, SERI1, SERI2, SERI3,
                         YUZEY, baslik, eksen, it, kaydet, log_eksen, nokta, referans_cizgi, ts, virgul)

SEKILLER: dict[int, dict] = {}     # no → {"dosya", "baslik", "altyazi", "nasil"}


def kayit(no, dosya, bas, altyazi, nasil):
    SEKILLER[no] = {"dosya": dosya, "baslik": bas, "altyazi": altyazi, "nasil": nasil}


# ══════════════════════════════════════════════════════════════════════════════
def sekil1_akis(V, kl):
    fig, ax = plt.subplots(figsize=(6.9, 3.4))
    ax.set_xlim(0, 10.0)
    ax.set_ylim(0, 4.35)
    ax.axis("off")
    G, Y = 2.25, 1.26                       # kutu genişliği ve yüksekliği
    kutular = [
        (0.0, 2.85, "Literatür + ekip verisi", "19 ekstraksiyon kaydı\n57 sentez satırı\n16 hidrojel satırı", GRI_DOLGU),
        (2.6, 2.85, "Model 1: keratin", "Bayesçi mekanistik\nverim modeli", BANT),
        (5.2, 2.85, "Ekstraksiyon", "Akdağ tarifi\n3,5 g keratin", YUZEY),
        (0.0, 0.95, "Model 2: KerMA", "Gauss süreci\nregresyonu (GSR)", BANT),
        (2.6, 0.95, "4 koşullu sentez", "20 Aralık 2026\npH ve NaOH kaydı", YUZEY),
        (5.2, 0.95, "Ölçüm", "$^1$H NMR derecesi\nFTIR, DSC", YUZEY),
        (7.75, 0.95, "Model 3: Bayesçi\noptimizasyon", "sıradaki deneyleri\nseçer", BANT),
    ]
    for x, y, bas, govde, renk in kutular:
        ax.add_patch(FancyBboxPatch((x, y), G, Y, boxstyle="round,pad=0.015,rounding_size=0.09",
                                    fc=renk, ec=EKSEN, lw=0.8))
        cift = "\n" in bas
        ax.text(x + 0.14, y + Y - 0.16, bas, fontsize=8.4, fontweight="bold", color=INK1, va="top",
                linespacing=1.3)
        ax.text(x + 0.14, y + Y - (0.72 if cift else 0.48), govde, fontsize=7.4, color=INK2, va="top",
                linespacing=1.45)
    ok = dict(arrowstyle="-|>", color=GRI_KOYU, lw=1.0, mutation_scale=9, shrinkA=2, shrinkB=2)
    for a, b in [((G, 3.48), (2.6, 3.48)), ((2.6 + G, 3.48), (5.2, 3.48)),         # üst satır
                 ((5.2 + G / 2, 2.85), (5.2 + G / 2, 2.21)),                       # ekstraksiyon → ölçüm
                 ((G, 1.58), (2.6, 1.58)), ((2.6 + G, 1.58), (5.2, 1.58)),         # alt satır
                 ((5.2 + G, 1.58), (7.75, 1.58))]:                                 # ölçüm → model 3
        ax.add_patch(FancyArrowPatch(a, b, **ok))
    duz = dict(color=GRI_KOYU, lw=1.0, zorder=2)
    ax.plot([7.75 + G / 2, 7.75 + G / 2], [0.95, 0.42], **duz)                     # geri besleme: alttan
    ax.plot([7.75 + G / 2, 1.12], [0.42, 0.42], **duz)
    ax.add_patch(FancyArrowPatch((1.12, 0.42), (1.12, 0.95), **ok))
    ax.text(4.9, 0.50, "yeni öneriler: model güncellenir ve sıradaki koşulları seçer", fontsize=7.4,
            color=INK2, ha="center", va="bottom")
    ax.add_patch(FancyArrowPatch((1.12, 2.85), (1.12, 0.95 + Y), **ok))             # veri → Model 2
    ax.text(1.26, 2.52, "koşul önerileri", fontsize=7.4, color=INK2, va="center")
    fig.text(0.012, 0.995, "Üç modelin ve deneylerin birbirini beslemesi", fontsize=9.5, color=INK1, va="top")
    kayit(1, kaydet(fig, kl, "sekil_01_is_akisi.png"), "Çalışmanın akışı",
          "Üç model, deneyler ve geri besleme döngüsü.",
          "Oklar bilginin yönünü gösterir. Sağdan sola dönen ok, ölçüm sonuçlarının modeli güncelleyip "
          "yeni deney önerileri üretmesidir: döngü böyle kapanır.")


def sekil2_keratin_veri(V, kl):
    lit = V["keratin"]["J"]["literatur"]
    fig, ax = plt.subplots(figsize=(6.9, 3.3))
    eksen(ax)
    bicim = {"2ME": (SERI1, "o"), "LCYS": (SERI2, "s")}
    say = lambda v: float(v) if isinstance(v, (int, float)) else None
    gorulen = set()
    for r in lit:
        r = {**r, "t_sa": say(r["t_sa"]), "deger_yuzde": say(r["deger_yuzde"])}
        if r["t_sa"] is None or r["deger_yuzde"] is None:
            continue
        egitimde = str(r["modelde"]).startswith("evet")
        renk, isaret = bicim.get(r["yontem"], (GRI_KOYU, "^"))
        sds = (r.get("sds") or 0) > 0
        ax.scatter(r["t_sa"], r["deger_yuzde"], marker=isaret, s=54,
                   facecolor=renk if egitimde else "none", edgecolor=renk if egitimde else GRI_KOYU,
                   linewidth=1.4 if egitimde else 1.1, zorder=5, alpha=1.0 if sds else 0.95)
        if not sds and egitimde:
            ax.scatter(r["t_sa"], r["deger_yuzde"], marker=isaret, s=12, color=YUZEY, zorder=6)
        yer = {"E01": (0, 9, "center"), "E01b": (9, 2, "left"), "E02": (7, 4, "left"),
               "E03": (7, -2, "left"), "E05": (0, -11, "center"), "E07": (0, 9, "center")}
        if r["kod"] in yer:
            dx, dy, ha = yer[r["kod"]]
            ad = r["kaynak"].split(" ve ")[0].split(",")[0].replace("MAR laboratuvarı", "MAR lab.")
            ax.annotate(f"{r['kod']} · {ad}", (r["t_sa"], r["deger_yuzde"]), xytext=(dx, dy),
                        textcoords="offset points", fontsize=7.1, color=INK2, ha=ha,
                        va="bottom" if dy > 0 else "top")
        gorulen.add(r["yontem"])
    referans_cizgi(ax, 50, "hedef: %50", x=0.6)
    ax.set_xlabel("Ekstraksiyon süresi (sa)", color=INK1, fontsize=8.6)
    ax.set_ylabel("Bildirilen verim (%)", color=INK1, fontsize=8.6)
    ax.set_xlim(-1, 50)
    ax.set_ylim(0, 103)
    ax.set_xticks([0, 10, 20, 30, 40, 50])
    baslik(ax, "Keratin modelinin eğitim verisi: yedi gözlem, dört laboratuvar",
           "Dolu işaret: modele giren gözlem. İçi boş: yalnız karşılaştırma. İçinde beyaz nokta: SDS'siz.")
    ax.legend(handles=[Line2D([], [], marker="o", ls="none", color=SERI1, label="üre + SDS + 2-ME"),
                       Line2D([], [], marker="s", ls="none", color=SERI2, label="üre + L-sistein"),
                       Line2D([], [], marker="^", ls="none", mfc="none", mec=GRI_KOYU, color=GRI_KOYU,
                              label="başka yöntem (karşılaştırma)")],
              loc="lower right", fontsize=7.6, frameon=False, labelcolor=INK2, handletextpad=0.4)
    kayit(2, kaydet(fig, kl, "sekil_02_keratin_egitim_verisi.png"), "Keratin modelinin eğitim verisi",
          "Literatürden ve laboratuvar yazışmasından gelen verim değerleri, süreye göre.",
          "Her nokta bir yayının bildirdiği verimdir. Dolu noktalar modele girdi; içi boş olanlar yöntem ya da "
          "tanım farkı yüzünden yalnız karşılaştırmada kaldı. Noktaların azlığı, modelin neden kimyaya dayanan "
          "bir denkleme ihtiyaç duyduğunu gösterir.")


def sekil3_oncul_sonsal(V, kl):
    par = V["keratin"]["J"]["parametreler"]
    adlar = {"Dmax": "$D_{max}$: çözünebilen en büyük kesir", "q": "$q$: diyaliz + liyofilizasyon geri kazanımı",
             "s0": "$s_0$: SDS'siz çarpan", "rho0": "$\\rho_0$: indirgeme doygunluk ölçeği",
             "k70": "$k_{70}$: çözünme hızı (1/sa)", "Ea": "$E_a$: çözünme aktivasyon enerjisi (kJ/mol)",
             "beta_u": "$\\beta$: üre derişimi üssü", "kd70": "$k_{d70}$: kayıp hızı (1/sa)",
             "Ea_d": "$E_{a,d}$: kayıp aktivasyon enerjisi (kJ/mol)", "f_sds": "$f_{SDS}$: tartıdaki bağlı SDS payı",
             "sig_lab": "$\\sigma_{lab}$: laboratuvarlar arası fark (puan)"}
    sira = sorted(par, key=lambda k: -par[k]["daralma"])
    fig, ax = plt.subplots(figsize=(6.9, 4.4))
    for i, k in enumerate(sira):
        p = par[k]
        y = len(sira) - i
        genislik = max(p["oncul_P90"] - p["oncul_P10"], 1e-12)
        o10, o90 = 0.0, 1.0
        s10 = (p["sonsal_P10"] - p["oncul_P10"]) / genislik
        s90 = (p["sonsal_P90"] - p["oncul_P10"]) / genislik
        ax.plot([o10, o90], [y + 0.16] * 2, color=GRI_KOYU, lw=4.5, solid_capstyle="round", zorder=3)
        ax.plot([s10, s90], [y - 0.16] * 2, color=SERI1, lw=4.5, solid_capstyle="round", zorder=4)
        ax.scatter([(p["oncul_medyan"] - p["oncul_P10"]) / genislik], [y + 0.16], s=16, color=YUZEY,
                   edgecolor=GRI_KOYU, zorder=5, linewidth=1.0)
        ax.scatter([(p["sonsal_medyan"] - p["oncul_P10"]) / genislik], [y - 0.16], s=16, color=YUZEY,
                   edgecolor=SERI1, zorder=5, linewidth=1.0)
        ax.text(-0.04, y, adlar.get(k, k), ha="right", va="center", fontsize=8, color=INK1)
        dar = max(p["daralma"], 0.0)
        ax.text(1.5, y, f"%{dar * 100:.0f}", ha="right", va="center", fontsize=8,
                color=INK1 if dar > 0.3 else INK2)
        ax.text(1.03, y + 0.16, f"{ts(p['oncul_P10'], 2)}–{ts(p['oncul_P90'], 2)}", fontsize=6.9, color=INK2,
                va="center")
        ax.text(1.03, y - 0.16, f"{ts(p['sonsal_P10'], 2)}–{ts(p['sonsal_P90'], 2)}", fontsize=6.9, color=INK2,
                va="center")
    ax.set_xlim(-0.02, 1.56)
    ax.set_ylim(0.25, len(sira) + 1.5)
    ax.axis("off")
    ax.text(1.5, len(sira) + 0.70, "daralma", ha="right", fontsize=7.6, color=INK2)
    ax.text(1.03, len(sira) + 0.70, "%80 aralık", fontsize=7.6, color=INK2)
    ax.legend(handles=[Patch(fc=GRI_KOYU, label="eğitimden önce (öncül)"),
                       Patch(fc=SERI1, label="eğitimden sonra (sonsal)")],
              loc="upper left", bbox_to_anchor=(0.0, 1.005), ncol=2, fontsize=7.8, frameon=False,
              labelcolor=INK2, handlelength=1.4, columnspacing=1.6)
    ax.text(-0.04, len(sira) + 1.46, "Model verilerden ne öğrendi: 11 parametrenin daralması", fontsize=9.5,
            color=INK1, va="top")
    ax.text(-0.04, len(sira) + 1.10, "Çubuklar her parametrenin kendi öncül genişliğine göre ölçeklendi.",
            fontsize=8, color=INK2, va="top")
    kayit(3, kaydet(fig, kl, "sekil_03_oncul_sonsal.png"), "Keratin modeli: eğitimden önce ve sonra",
          "11 parametrenin %80 aralığı; çubuklar her parametrenin kendi öncül genişliğine göre ölçeklendi.",
          "Mavi çubuk gri çubuktan kısaysa model o parametreyi veriden öğrenmiş demektir. Sağdaki yüzde, "
          "aralığın ne kadar daraldığını verir. Daralması %0 olanlar (kayıp hızı ve onun sıcaklık duyarlılığı) "
          "hâlâ yalnız literatür tahminine dayanıyor; onları ancak kendi deneyleriniz öğretebilir.")


def sekil4_keratin_loo(V, kl):
    loo = V["keratin"]["J"]["loo"]
    fig, ax = plt.subplots(figsize=(6.9, 3.0))
    eksen(ax, y_izgara=False, x_izgara=True)
    for i, r in enumerate(loo):
        y = len(loo) - i
        ax.plot([r["P10"], r["P90"]], [y, y], color=SERI1, lw=4.5, solid_capstyle="round", zorder=3, alpha=0.85)
        ax.scatter([r["tahmin_ort"]], [y], s=18, color=YUZEY, edgecolor=SERI1, linewidth=1.1, zorder=4)
        ax.scatter([r["gozlenen"]], [y], marker="*", s=130, color=INK1, edgecolor=YUZEY, linewidth=0.8, zorder=6)
        ax.text(2, y, f"{r['kod']} · {r['kaynak'].split(' ve ')[0]}", fontsize=7.6, color=INK1, va="center")
    ax.set_yticks([])
    ax.set_ylim(0.4, len(loo) + 0.6)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Verim (%)", color=INK1, fontsize=8.6)
    baslik(ax, "Birini dışarıda bırak: model, görmediği gözlemi tahmin edebiliyor mu?",
           "5 gözlemin 5'i de modelin %90 aralığının içinde kaldı.", pad=18)
    ax.legend(handles=[Line2D([], [], color=SERI1, lw=4.5, label="o gözlem olmadan tahmin (%80 aralık)"),
                       Line2D([], [], marker="*", ls="none", color=INK1, markersize=10, label="gerçek değer")],
              loc="lower right", bbox_to_anchor=(1.0, 1.0), ncol=2, fontsize=7.6, frameon=False,
              labelcolor=INK2, handletextpad=0.5, columnspacing=1.6)
    kayit(4, kaydet(fig, kl, "sekil_04_keratin_dogrulama.png"), "Keratin modelinin doğrulaması",
          "Her gözlem sırayla çıkarılıp kalan verilerle yeniden tahmin edildi.",
          "Yıldız mavi çubuğun içindeyse model, o sonucu hiç görmeden doğru aralıkta tahmin etmiş demektir. "
          "Çubukların genişliği, az veriyle çalışan bir modelin belirsizliğini gösterir.")


def sekil5_sure_sicaklik(V, kl):
    egriler = V["keratin"]["akdag_egri"]
    kendi = V["keratin"]["kendi"]
    once = V["keratin"]["akdag_once"]
    fig, ax = plt.subplots(figsize=(6.9, 3.6))
    eksen(ax)
    ci_akdag = V["keratin"]["J"]["CI_akdag"]
    for e, renk in zip(egriler, RAMPA):
        t, y, karb = np.array(e["t"]), np.array(e["ort"]), np.array(e["karb"])
        ic = karb <= ci_akdag                      # üre maruziyeti laboratuvarın tarifini aşmıyor
        ax.plot(t[ic], y[ic], color=renk, lw=2.0, zorder=4, solid_capstyle="round")
        if (~ic).any():                            # aşan bölüm kesikli; düz bölümle birleşsin diye son nokta ortak
            k = max(int(np.argmax(~ic)) - 1, 0)
            ax.plot(t[k:], y[k:], color=renk, lw=2.0, ls=(0, (3, 2.5)), zorder=3)
        if e["T_C"] == 60:
            ax.fill_between(t, e["P10"], e["P90"], color=BANT, alpha=0.55, lw=0, zorder=1)
    ys = it([e["ort"][-1] for e in egriler], 3.2)
    for e, renk, y in zip(egriler, RAMPA, ys):
        ax.text(48.9, y, f"{e['T_C']} °C", color=renk, fontsize=8, va="center", fontweight="bold")
    i16 = egriler[0]["t"].index(16)
    uyg_y = egriler[0]["ort"][i16]
    nokta(ax, [16], [uyg_y], SERI1, 60, marker="D")
    ax.annotate(f"modelin beklentisi:\n%{ts(uyg_y)}", (16, uyg_y), xytext=(26.5, 20), fontsize=7.6,
                color=INK1, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8), ha="center",
                linespacing=1.4)
    # Kendi sonucumuz: tartılan toz
    y_kendi = kendi["tartilan_yuzde"]
    ax.scatter([16], [y_kendi], marker="*", s=180, color=SERI2, edgecolor=YUZEY, linewidth=1.0, zorder=7)
    saf = once["saf"]
    ax.plot([16, 16], [saf["P10"], saf["P90"]], color=GRI_KOYU, lw=2.4, zorder=5, solid_capstyle="round",
            alpha=0.9)
    ax.annotate(f"modelin %80 aralığı: %{ts(saf['P10'], 0)}–{ts(saf['P90'], 0)}", (16, saf["P90"]),
                xytext=(24, 44), fontsize=7.4, color=INK2, ha="left",
                arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
    ax.annotate(f"ÖLÇÜLEN: %{ts(y_kendi, 1)}\n(modelin {ts(kendi['fark'], 0)} puan üstünde)", (16, y_kendi),
                xytext=(23, 78), fontsize=8, color=SERI2, arrowprops=dict(arrowstyle="-", color=SERI2,
                lw=1.0), linespacing=1.4, fontweight="bold")
    sdsli = V["keratin"]["sdsli"]["saf"]["ort"]
    ax.plot([13.0, 19.0], [sdsli, sdsli], color=SERI3, lw=2.0, zorder=6)
    ax.annotate(f"ekstraksiyonda SDS olsaydı model %{ts(sdsli, 0)} derdi", (19.0, sdsli), xytext=(6, 11),
                textcoords="offset points", fontsize=7.4, color=SERI3, va="center")
    referans_cizgi(ax, 50, "hedef: %50", x=0.6, va="top")
    ax.set_xlim(0, 54)
    ax.set_ylim(0, 100)
    ax.set_xlabel("Ekstraksiyon süresi (sa)", color=INK1, fontsize=8.6)
    ax.set_ylabel("Verim: keratin / yıkanmış kuru yün (%)", color=INK1, fontsize=8.6)
    ind, ko = V["keratin"]["indirgen"], V["keratin"]["kosul"]
    baslik(ax, f"Verimin süre ve sıcaklıkla değişimi (uygulanan koşul: {ts(ko['ure_M'], 1)} M üre, "
               f"{ts(ind['M'], 3)} M L-sistein, 1:{ts(ko['flotte_mL_g'], 0)}, SDS yok)",
           "Düz çizgi öneri bölgesi; kesikli bölümde üre maruziyeti Akdağ tarifini aşar. Bant: 60 °C'de "
           "tek partinin %80 aralığı.")
    kayit(5, kaydet(fig, kl, "sekil_05_sure_sicaklik.png"), "Verim, süre ve sıcaklık",
          "Modelin uyguladığımız koşul için verim eğrileri ve ölçtüğümüz değer.",
          "Her eğri bir sıcaklıktır; koyu renk daha sıcak. Sıcak eğrilerin önce yükselip sonra düşmesinin "
          "nedeni, uzun ısıtmada kırılan zincirlerin diyalizde kaybolmasıdır. Turuncu yıldız ölçtüğümüz "
          "verimdir ve modelin %80 aralığının çok üstündedir; yeşil çizgi, ekstraksiyon çözeltisinde SDS "
          "olsaydı modelin ne diyeceğini gösterir. Aradaki fark modelin SDS varsayımından gelir.")


def sekil6_tarif(V, kl):
    ref = V["keratin"]["J"]["referans"]
    kendi = V["keratin"]["kendi"]
    sira = sorted(ref, key=lambda r: r["verim_ort"])
    fig, ax = plt.subplots(figsize=(6.9, 3.9))
    eksen(ax, y_izgara=False, x_izgara=True)
    for i, r in enumerate(sira):
        onerilen = r["ad"].startswith("Önerilen")
        akdag16 = r["ad"].startswith("Akdağ tarifi, 16")
        renk = SERI1 if onerilen else (SERI2 if akdag16 else GRI_KOYU)
        ax.barh(i, r["verim_ort"], height=0.52, color=renk, zorder=3,
                alpha=1.0 if (onerilen or akdag16) else 0.55)
        ax.plot([r["verim_P10"], r["verim_P90"]], [i, i], color=INK1, lw=1.1, zorder=5, alpha=0.75)
        for v in (r["verim_P10"], r["verim_P90"]):
            ax.plot([v, v], [i - 0.12, i + 0.12], color=INK1, lw=1.1, zorder=5, alpha=0.75)
        ax.text(r["verim_P90"] + 1.6, i, f"%{ts(r['verim_ort'], 0)}", va="center", fontsize=7.8, color=INK1)
        ax.text(102, i, f"P(≥%50) = %{ts(100 * r['P_hedef50'], 0)}", va="center", fontsize=7.4, color=INK2)
    # Uygulanan koşul Akdağ'ın 2-ME tarifi değil (indirgen L-sistein): kendi sonucumuz ayrı satırda
    y_kendi = len(sira) - 0.08
    once = V["keratin"]["akdag_once"]
    ax.barh(y_kendi, once["saf"]["ort"], height=0.52, color=SERI3, zorder=3)
    ax.plot([once["saf"]["P10"], once["saf"]["P90"]], [y_kendi] * 2, color=INK1, lw=1.1, zorder=5,
            alpha=0.75)
    ax.scatter([kendi["tartilan_yuzde"]], [y_kendi], marker="*", s=200, color=SERI2, edgecolor=YUZEY,
               linewidth=0.9, zorder=7)
    ax.annotate(f"ÖLÇÜLEN: %{ts(kendi['tartilan_yuzde'], 1)}", (kendi["tartilan_yuzde"], y_kendi),
                xytext=(12, 13), textcoords="offset points", fontsize=7.8, color=SERI2,
                fontweight="bold", arrowprops=dict(arrowstyle="-", color=SERI2, lw=1.0))
    ax.text(once["saf"]["P90"] + 1.6, y_kendi, f"model: %{ts(once['saf']['ort'], 0)}", va="center",
            fontsize=7.8, color=INK1)
    ax.set_yticks(list(range(len(sira))) + [y_kendi])
    ax.set_yticklabels([r["ad"] for r in sira] + ["UYGULANAN: L-sistein, SDS'siz"], fontsize=7.8,
                       color=INK1)
    ax.axvline(50, color=INK2, lw=1.1, ls=(0, (6, 4)), zorder=2)
    ax.text(49.2, -0.78, "hedef %50", fontsize=7.6, color=INK2, ha="right")
    ax.set_xlim(0, 100)
    ax.set_ylim(-1.0, len(sira) + 0.75)
    ax.set_xlabel("Beklenen saf keratin verimi (%); çizgi: tek partinin %80 aralığı", color=INK1, fontsize=8.6)
    baslik(ax, "Ölçülen verim hedefin de, modelin SDS'siz yollar için beklentisinin de üstünde",
           "Yeşil çubuk: modelin uyguladığımız koşul için beklentisi. Yıldız: ölçülen değer.")
    ax.legend(handles=[Patch(fc=SERI3, label="uyguladığımız koşul (model)"),
                       Line2D([], [], marker="*", ls="none", color=SERI2, markersize=10, label="ölçülen"),
                       Patch(fc=SERI1, label="modelin önerisi"), Patch(fc=SERI2, label="Akdağ tarifi (2-ME)"),
                       Patch(fc=GRI_KOYU, alpha=0.55, label="karşılaştırma")],
              loc="lower right", fontsize=7.4, frameon=False, labelcolor=INK2, bbox_to_anchor=(1.0, 0.02))
    kayit(6, kaydet(fig, kl, "sekil_06_tarif_karsilastirma.png"), "Tariflerin karşılaştırması",
          "Modelin her tarif için beklediği saf keratin verimi.",
          "Çubuk beklenen verimi, ince çizgi tek bir partinin %80 aralığını verir. En üstteki yeşil çubuk "
          "modelin bizim koşulumuz için beklentisidir; turuncu yıldız ise ölçtüğümüz değer. İkisi "
          "arasındaki büyük fark, modelin SDS'siz yolları olduğundan kötü görmesinden kaynaklanıyor: "
          "SDS'siz iki literatür tarifi de (en alttaki iki çubuk) aynı nedenle düşük görünüyor.")


def sekil7_harita(V, kl):
    h = [r for r in V["gsr_oncesi"]["harita"] if r["ml_g"] and r["derece"]]
    fig, ax = plt.subplots(figsize=(6.9, 3.5))
    eksen(ax)
    log_eksen(ax, [0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0])
    grup = {"S2": (SERI3, "o", "jelatin, karbonat tamponu, TNBS (S2)"),
            "S3": (GRI_KOYU, "o", "jelatin, PBS, NMR (S3)")}
    for sis, (renk, isaret, etiket) in grup.items():
        xs = [r["ml_g"] for r in h if r["sistem"] == sis]
        ys = [r["derece"] for r in h if r["sistem"] == sis]
        ax.scatter(xs, ys, marker=isaret, s=30, color=renk, alpha=0.75, zorder=4, linewidth=0, label=etiket)
    for r in h:
        if r["sistem"] != "S1":
            continue
        cikarildi = r["kategori"].startswith("dışarıda")
        ax.scatter([r["ml_g"]], [r["derece"]], marker="X" if cikarildi else "D", s=70,
                   color=GRI_KOYU if cikarildi else SERI1, edgecolor=YUZEY, linewidth=1.2, zorder=6)
        if r["sd"]:
            ax.plot([r["ml_g"]] * 2, [r["derece"] - r["sd"], r["derece"] + r["sd"]], color=SERI1, lw=1.1, zorder=5)
        ad = {"A01": "A01 · Akdağ 2026\n(laboratuvarımız, TNBS)", "A06": "A06 · Yu 2022\n(PBS, yöntem bilinmiyor)",
              "A04": "A04 · Jiang 2026\n(doğrulanamadı, çıkarıldı)"}[r["id"]]
        dy = {"A01": (-0.052, -16), "A06": (-0.085, 20), "A04": (0.115, -26)}[r["id"]]
        ax.annotate(ad, (r["ml_g"], r["derece"]), xytext=(dy[0] * 300, dy[1]), textcoords="offset points",
                    fontsize=7.2, color=INK1, ha="center", arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
    ax.set_xlim(0.018, 2.4)
    ax.set_ylim(20, 108)
    ax.set_xlabel("MAA miktarı (mL / g protein, logaritmik ölçek)", color=INK1, fontsize=8.6)
    ax.set_ylabel("Metakrilasyon derecesi (%)", color=INK1, fontsize=8.6)
    baslik(ax, "GSR'nin eğitim verisi: 30 jelatin noktası, 2 kullanılabilir KerMA noktası",
           "KerMA noktaları jelatininkinden çok daha sağda: keratin aynı derece için kat kat fazla MAA istiyor.")
    ax.legend(handles=[Line2D([], [], marker="o", ls="none", color=SERI3, label="jelatin, karbonat, TNBS (6)"),
                       Line2D([], [], marker="o", ls="none", color=GRI_KOYU, label="jelatin, PBS, NMR (24)"),
                       Line2D([], [], marker="D", ls="none", color=SERI1, label="KerMA (öncülü kuran)"),
                       Line2D([], [], marker="X", ls="none", color=GRI_KOYU, label="KerMA (çıkarıldı)")],
              loc="lower right", fontsize=7.4, frameon=False, labelcolor=INK2, handletextpad=0.4)
    kayit(7, kaydet(fig, kl, "sekil_07_gsr_egitim_verisi.png"), "GSR'nin eğitim verisi",
          "Jelatin ve KerMA verilerinin MAA-derece haritası.",
          "Yatay eksen logaritmiktir. Jelatin noktaları solda toplanır, KerMA noktaları sağdadır: keratinde "
          "aynı dereceye ulaşmak için yaklaşık beş kat daha fazla MAA gerekir. Modelin eğriyi jelatinden "
          "aktarması, elde yalnız iki KerMA noktası olmasındandır.")


def sekil8_oncul_kurulus(V, kl):
    g = V["gsr_oncesi"]
    bicim, onc = g["bicim"], g["oncul"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.9, 3.2), gridspec_kw={"width_ratios": [1.25, 1]})
    eksen(ax1)
    log_eksen(ax1, [0.01, 0.1, 1.0])
    xs = np.geomspace(0.01, 2.0, 200)
    hill = lambda x, D, K, n: D / (1 + (K / x) ** n)
    for ad, renk, etiket in [("S2 jelatin/KB/TNBS", SERI3, "jelatin (karbonat, TNBS)"),
                             ("S3 jelatin/DPBS/NMR", GRI_KOYU, "jelatin (PBS, NMR)")]:
        p = bicim["gorevler"][ad]
        ax1.plot(xs, hill(xs, p["Dmax"], p["K_ml_g"], bicim["n"]), color=renk, lw=1.6, zorder=3,
                 label=etiket, alpha=0.85)
    ax1.plot(xs, hill(xs, onc["Dmax"], onc["K"], onc["n"]), color=SERI1, lw=2.2, zorder=4, label="KerMA (öncül)")
    for ad, p, renk in [("S2", bicim["gorevler"]["S2 jelatin/KB/TNBS"], SERI3),
                        ("KerMA", {"K_ml_g": onc["K"]}, SERI1)]:
        ax1.axvline(p["K_ml_g"], color=renk, lw=0.9, ls=(0, (2, 2)), zorder=2, alpha=0.8)
    ax1.annotate("", xy=(onc["K"], 20), xytext=(bicim["gorevler"]["S2 jelatin/KB/TNBS"]["K_ml_g"], 20),
                 arrowprops=dict(arrowstyle="-|>", color=INK1, lw=1.0, mutation_scale=8))
    ax1.text(np.sqrt(onc["K"] * bicim["gorevler"]["S2 jelatin/KB/TNBS"]["K_ml_g"]), 24.5,
             f"keratin {ts(onc['K_orani'])} kat\ndaha fazla MAA ister", fontsize=7.6, color=INK1, ha="center",
             va="bottom", linespacing=1.4)
    ax1.set_xlim(0.01, 2.0)
    ax1.set_ylim(0, 105)
    ax1.set_xlabel("MAA (mL/g, log)", color=INK1, fontsize=8.4)
    ax1.set_ylabel("Derece (%)", color=INK1, fontsize=8.4)
    baslik(ax1, "a) Eğri jelatinden aktarılır, konumu KerMA'dan")
    ax1.legend(loc="lower right", fontsize=7.2, frameon=False, labelcolor=INK2)

    eksen(ax2)
    a = np.linspace(0, 3.0, 200)
    c = g["c"]
    eta = 1.0 / (1.0 + c * np.maximum(a - 0.5, 0))
    ax2.plot(a, eta, color=SERI1, lw=2.0, zorder=4)
    ax2.fill_between(a, 1.0 / (1.0 + (c + g["c_sd"]) * np.maximum(a - 0.5, 0)),
                     1.0 / (1.0 + max(c - g["c_sd"], 0) * np.maximum(a - 0.5, 0)), color=BANT, alpha=0.6, lw=0,
                     zorder=2)
    for r in g["c_tablo"]:
        nokta(ax2, [r["asit_yuku"]], [r["eta"]], SERI2, 48)
        ax2.annotate(r["id"], (r["asit_yuku"], r["eta"]), xytext=(0, -13), textcoords="offset points",
                     fontsize=7.2, color=INK1, ha="center")
    s = g["c_saglama"]
    nokta(ax2, [s["asit_yuku"]], [s["eta"]], SERI3, 48)
    ax2.annotate(f"{s['id']} (sağlama)", (s["asit_yuku"], s["eta"]), xytext=(4, 6), textcoords="offset points",
                 fontsize=7.2, color=INK1)
    ax2.set_xlim(0, 3.0)
    ax2.set_ylim(0.3, 1.06)
    ax2.set_xlabel("Asit yükü oranı", color=INK1, fontsize=8.4)
    ax2.set_ylabel("$\\eta$: MAA'nın etkin kesri", color=INK1, fontsize=8.4)
    baslik(ax2, "b) pH korunmazsa MAA'nın etkisi azalır")
    fig.subplots_adjust(wspace=0.32)
    kayit(8, kaydet(fig, kl, "sekil_08_oncul_kurulus.png"), "Başlangıç eğrisinin kuruluşu",
          "Jelatinden aktarılan eğri biçimi ve pH cezasının kalibrasyonu.",
          "Solda: eğrinin biçimi jelatin verisinden gelir, konumu iki KerMA noktasından. Ok, keratinin aynı "
          "dereceye ulaşmak için kaç kat fazla MAA istediğini gösterir. Sağda: pH korunmadığında MAA'nın "
          "etkisini azaltan çarpan; noktalar bu çarpanın kalibre edildiği jelatin ölçümleridir.")


def sekil9_gsr_dogrulama(V, kl):
    loo = V["gsr_oncesi"]["s3_loo"]
    oz = V["gsr_oncesi"]["s3_ozet"]
    fig, ax = plt.subplots(figsize=(4.6, 4.2))
    eksen(ax, x_izgara=True)
    lo, hi = 35, 100
    ax.plot([lo, hi], [lo, hi], color=EKSEN, lw=1.0, zorder=2)
    for r in loo:
        ax.plot([r["gercek"]] * 2, [r["tahmin"] - 1.96 * r["sd"], r["tahmin"] + 1.96 * r["sd"]],
                color=SERI1, lw=1.0, alpha=0.45, zorder=3)
    ax.scatter([r["gercek"] for r in loo], [r["tahmin"] for r in loo], s=34, color=SERI1, edgecolor=YUZEY,
               linewidth=1.0, zorder=5)
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.set_aspect("equal")
    ax.set_xlabel("Ölçülen derece (%)", color=INK1, fontsize=8.6)
    ax.set_ylabel("Modelin tahmini (%)", color=INK1, fontsize=8.6)
    kutu = (f"Ortalama hata (RMSE)\n"
            f"  model: {ts(oz['RMSE'], 2)} puan\n"
            f"  yalnız doygunluk eğrisi: {ts(oz['hill_rmse'], 2)}\n"
            f"  ortalamayla tahmin: {ts(oz['sabit_rmse'], 2)}")
    ax.text(0.04, 0.96, kutu, transform=ax.transAxes, fontsize=7.6, color=INK1, va="top", linespacing=1.5,
            bbox=dict(fc=YUZEY, ec=IZGARA, lw=0.8, pad=4.5))
    baslik(ax, "GSR'nin doğrulaması (24 jelatin ölçümü)",
           "Noktalar çapraz çizgiye ne kadar yakınsa tahmin o kadar iyi.")
    kayit(9, kaydet(fig, kl, "sekil_09_gsr_dogrulama.png"), "GSR'nin doğrulaması",
          "Jelatin verisinde birini dışarıda bırak sınaması.",
          "Her nokta, o ölçüm modelden çıkarıldıktan sonra yapılan tahmindir. Çapraz çizgi kusursuz tahmini "
          "gösterir. Kutudaki karşılaştırma önemlidir: GSR katmanı, yalnız doygunluk eğrisine göre hatayı "
          "düşürür; ikisi de verilerin ortalamasını söylemekten kat kat iyidir.")


def sekil10_egri_oncesi(V, kl):
    g = V["gsr_oncesi"]
    P, B = g["egriler"]["P"], g["egriler"]["B"]
    bes = g["bes_kosul_4sa"]
    fig, ax = plt.subplots(figsize=(6.9, 4.0))
    eksen(ax)
    log_eksen(ax, [0.1, 0.2, 0.3, 0.44, 0.6, 0.8])
    x = np.array(P["x"])
    mu, sp = np.array(P["mu"]), np.array(P["sd_parti"])
    ax.fill_between(x, mu - 1.96 * sp, mu + 1.96 * sp, color=BANT, alpha=0.5, lw=0, zorder=1)
    ax.axhspan(70, 80, color=GRI_DOLGU, zorder=0)
    ax.text(0.103, 70.8, "tercih bandı (%70–80)", fontsize=7.4, color=INK2, va="bottom", zorder=2)
    ax.plot(x, mu, color=SERI1, lw=2.2, zorder=5)
    ax.plot(B["x"], B["mu"], color=SERI2, lw=2.0, zorder=4)
    ax.text(0.815, P["mu"][-1], "pH her porsiyonda\nyeniden ayarlanırsa", color=INK1, fontsize=7.4,
            ha="left", va="center", linespacing=1.4)
    ax.text(0.815, B["mu"][-1], "pH yalnız başta\nayarlanırsa", color=INK1, fontsize=7.4, ha="left",
            va="center", linespacing=1.4)
    referans_cizgi(ax, 55, "H-1 eşiği: %55 (her parti)", x=0.103)
    for i, r in enumerate(bes, start=1):
        nokta(ax, [r["reaktif_ml_g"]], [r["mu"]], SERI1, 42)
        ax.text(r["reaktif_ml_g"], r["mu"] - 3.4, str(i), ha="center", va="top", fontsize=7.6, color=INK1)
    for kod, ad, dx, dy in [("A01", "A01 · Akdağ 2026\n0,2 mL/g, TNBS", -0.17, -34),
                            ("A06", "A06 · Yu 2022\n0,58 mL/g", -0.26, 30)]:
        r = next(h for h in g["harita"] if h["id"] == kod)
        ax.scatter([r["ml_g"]], [r["derece"]], marker="o", s=52, facecolor="none", edgecolor=INK1, linewidth=1.3,
                   zorder=6)
        if r["sd"]:
            ax.plot([r["ml_g"]] * 2, [r["derece"] - r["sd"], r["derece"] + r["sd"]], color=INK1, lw=1.0, zorder=5)
        ax.annotate(ad, (r["ml_g"], r["derece"]), xytext=(dx * 100, dy), textcoords="offset points", fontsize=7.2,
                    color=INK1, ha="center", linespacing=1.4,
                    arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
    ax.set_xlim(0.1, 0.85)
    ax.set_ylim(30, 100)
    ax.set_xlabel("MAA miktarı (mL / g keratin, logaritmik ölçek)", color=INK1, fontsize=8.6)
    ax.set_ylabel("Metakrilasyon derecesi (%)", color=INK1, fontsize=8.6)
    baslik(ax, "Deney öncesi: modelin derece–MAA eğrisi ve önerilen beş koşul",
           "Mavi bant tek bir partinin %95 aralığı. Numaralar Sonuçlar belgesindeki koşullardır.")
    kayit(10, kaydet(fig, kl, "sekil_10_egri_deney_oncesi.png"), "Deney öncesi derece–MAA eğrisi",
          "Modelin deneylerden önceki tahmini ve beş önerilen koşul.",
          "Mavi çizgi, pH'ın ekleme boyunca korunduğu durumda beklenen dereceyi verir; turuncu çizgi pH yalnız "
          "başta ayarlanırsa ne olacağını. Bandın sağa doğru genişlemesi önemlidir: 0,2 mL/g'nin ötesinde "
          "ölçüm yok, oradaki her tahmin bir uzatmadır.")


def sekil11_stres(V, kl):
    g = V["gsr_oncesi"]
    r1 = g["bes_kosul_4sa"][0]
    acik = g["stres_aciklama"]
    senaryolar = [(k.split("|", 1)[1], 100 * v) for k, v in r1.items() if k.startswith("P_stres|")]
    senaryolar.sort(key=lambda s: -s[1])
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.9, 2.9), gridspec_kw={"width_ratios": [1.55, 1]})
    eksen(ax1, y_izgara=False, x_izgara=True)
    en_dusuk = min(s[1] for s in senaryolar)
    for i, (ad, v) in enumerate(senaryolar):
        y = len(senaryolar) - i
        taban = ad == "taban"
        ax1.barh(y, v, height=0.52, color=SERI1 if taban else (SERI2 if v == en_dusuk else GRI_KOYU),
                 alpha=1.0 if (taban or v == en_dusuk) else 0.5, zorder=3)
        ax1.text(v + 0.9, y, f"%{ts(v)}", va="center", fontsize=7.6, color=INK1)
        ax1.text(-1.2, y, "taban model" if taban else ad, ha="right", va="center", fontsize=7.8, color=INK1)
    ax1.set_yticks([])
    ax1.set_ylim(0.3, len(senaryolar) + 0.75)
    ax1.set_xlim(0, 108)
    ax1.set_xticks([0, 25, 50, 75, 100])
    ax1.set_xlabel("1. koşulun güveni (%)", color=INK1, fontsize=8.4)
    baslik(ax1, "a) Stres testleri: kötü senaryolarda güven")
    ax1.text(1.0, 1.005, "en kısa çubuk = temkinli güven", transform=ax1.transAxes, ha="right", fontsize=7.4,
             color=SERI2, va="bottom")

    b = g["bilesen"]
    paylar = [("başlangıç eğrisi\n(az KerMA verisi)", b["oncul"], SERI1),
              ("partiden partiye fark", b["parti"], SERI3),
              ("KerMA'nın eğriden\nsapma payı", b["artik"], GRI_KOYU)]
    ax2.axis("off")
    sol = 0.0
    for ad, p, renk in paylar:
        ax2.add_patch(plt.Rectangle((sol, 0.52), p - 0.006, 0.18, color=renk, zorder=3))
        sol += p
    ax2.set_xlim(-0.02, 1.02)
    ax2.set_ylim(0, 1)
    ys = [0.40, 0.25, 0.10]
    hiza = ["left", "center", "right"]
    sol = 0.0
    for (ad, p, renk), y, h in zip(paylar, ys, hiza):
        x = sol + p / 2
        ax2.plot([x, x], [0.52, y + 0.05], color=EKSEN, lw=0.7, zorder=2)
        ax2.text(0.0 if h == "left" else (1.0 if h == "right" else x), y,
                 f"%{ts(100 * p, 0)}  {ad}", fontsize=7.4, color=INK1, ha=h, va="top", linespacing=1.4)
        sol += p
    ax2.text(0, 0.80, f"b) Belirsizliğin kaynağı (±{ts(1.96 * b['sd_toplam'], 0)} puan)", fontsize=9.5,
             color=INK1, va="bottom")
    ax2.text(0, 0.74, "İlk ölçümler en büyük parçayı küçültür.", fontsize=8, color=INK2, va="bottom")
    fig.subplots_adjust(wspace=0.08)
    kayit(11, kaydet(fig, kl, "sekil_11_stres_belirsizlik.png"), "Stres testleri ve belirsizliğin kaynağı",
          "Modelin kendi varsayımlarını sınaması.",
          "Solda: modelin bilmediği konular kötü çıkarsa 1. koşulun güveni ne olur. En kısa çubuk 'temkinli "
          "güven' olarak raporlanır. Sağda: tek bir partinin belirsizliği üç kaynaktan gelir; en büyük payı "
          "olan başlangıç eğrisi, ilk kendi ölçümlerimizle doğrudan küçülecek olan parçadır.")


def sekil12_edinim(V, kl):
    e = V["gsr_oncesi"]["edinim"]
    sonraki = V["gsr_oncesi"]["sonraki"]
    bes = V["gsr_oncesi"]["bes_kosul_4sa"]
    x = np.array(e["x"])
    fig, ax = plt.subplots(figsize=(6.9, 3.3))
    eksen(ax)
    ax.plot(x, 100 * np.array(e["P55"]), color=SERI1, lw=2.0, zorder=4)
    ax.plot(x, 100 * np.array(e["iyilesme"]), color=SERI2, lw=2.0, zorder=4)
    ax.plot(x, 100 * np.array(e["edinim"]), color=INK1, lw=2.4, zorder=5)
    ax.text(0.655, 100 * e["P55"][np.argmin(abs(x - 0.655))] - 3.0, "başarı şansı: P(derece ≥ %55)", color=INK1,
            fontsize=7.6, ha="center", va="top")
    i35 = np.argmin(abs(x - 0.33))
    ax.text(0.33, 100 * e["iyilesme"][i35] + 3.5, "MAA tasarrufu", color=INK1, fontsize=7.6, ha="center",
            rotation=-31, rotation_mode="anchor")
    i_tepe = int(np.argmax(e["edinim"]))
    ax.text(x[i_tepe] + 0.016, 100 * e["edinim"][i_tepe] + 3.0, "edinim puanı =\nikisinin çarpımı", color=INK1,
            fontsize=7.6, linespacing=1.4)
    nokta(ax, [x[i_tepe]], [100 * e["edinim"][i_tepe]], INK1, 42)
    for i, r in enumerate(sonraki, start=1):
        ax.axvline(r["reaktif_ml_g"], color=SERI3, lw=1.0, ls=(0, (3, 2)), zorder=2)
    sira = sorted(sonraki, key=lambda r: r["reaktif_ml_g"])
    etiket = "  ·  ".join(f"{ts(r['reaktif_ml_g'], 3)}" for r in sira)
    ax.text(0.253, 90, f"modelin önerdiği\növrenme deneyleri:\n{etiket} mL/g".replace("övrenme", "öğrenme"),
            fontsize=7.4, color=SERI3, va="top", linespacing=1.5)
    ax.axvline(e["maa_ref"], color=INK2, lw=1.1, ls=(0, (6, 4)), zorder=2)
    ax.text(e["maa_ref"] + 0.01, 62, f"şimdiki en iyi uygun koşul:\n{ts(e['maa_ref'], 3)} mL/g", fontsize=7.4,
            color=INK2, linespacing=1.4)
    for r in bes:
        ax.scatter([r["reaktif_ml_g"]], [2.5], marker="^", s=30, color=SERI1, zorder=5)
    ax.text(bes[-1]["reaktif_ml_g"] + 0.014, 2.5, "üretim için önerilen beş koşul", fontsize=7.2, color=INK2,
            va="center")
    ax.set_xlim(0.10, 0.80)
    ax.set_ylim(0, 102)
    ax.set_xlabel("MAA miktarı (mL / g keratin)", color=INK1, fontsize=8.6)
    ax.set_ylabel("Yüzde (%)", color=INK1, fontsize=8.6)
    baslik(ax, "Bayesçi optimizasyon sıradaki deneyi nasıl seçer",
           "Edinim puanı, başarı şansı ile MAA tasarrufunun çarpımıdır; en yüksek puanlı koşul önerilir.")
    kayit(12, kaydet(fig, kl, "sekil_12_edinim.png"), "Edinim puanı ve deney önerileri",
          "Modelin sıradaki deneyi seçme ölçütü.",
          "Yüksek MAA'da başarı şansı yüksektir ama tasarruf yoktur; düşük MAA'da tersi. Edinim puanı ikisinin "
          "çarpımı olduğu için tepe noktası ikisini birden gözeten koşuldur. Yeşil kesikli çizgiler modelin "
          "önerdiği üç öğrenme deneyidir.")


def sekil13_tasarim(V, kl):
    t = V["tasarim"]["taban"]
    bes = next(r for r in t if r["grup"].startswith("beşi"))
    dortler = [r for r in t if r["grup"] == "5'ten 4"]
    secilen = "0.44 / 0.49 / 0.59 / 0.66"
    fig, ax = plt.subplots(figsize=(6.9, 2.9))
    eksen(ax, y_izgara=False, x_izgara=True)
    sira = sorted(dortler, key=lambda r: r["öneri başarılı %"])
    for i, r in enumerate(sira):
        bu = r["tasarim"] == secilen
        ax.barh(i, r["öneri başarılı %"], height=0.5, color=SERI1 if bu else GRI_KOYU, alpha=1.0 if bu else 0.45,
                zorder=3)
        ax.text(r["öneri başarılı %"] - 0.8, i, f"%{ts(r['öneri başarılı %'])}", va="center", ha="right",
                fontsize=7.6, color=YUZEY if bu else INK1)
    ax.axvline(bes["öneri başarılı %"], color=INK2, lw=1.1, ls=(0, (6, 4)), zorder=4)
    ax.text(bes["öneri başarılı %"] + 1.0, -0.62, f"beş koşulun tamamı: %{ts(bes['öneri başarılı %'])}",
            fontsize=7.4, color=INK2, va="center")
    ax.set_yticks(range(len(sira)))
    ax.set_yticklabels([r["tasarim"].replace(".", ",").replace(" / ", "  ·  ") + (
        "   ← seçilen" if r["tasarim"] == secilen else "") for r in sira], fontsize=7.6, color=INK1)
    ax.set_xlim(0, 72)
    ax.set_ylim(-0.95, len(sira) - 0.4)
    ax.set_xlabel("20 000 simülasyonda doğru koşulu önerme oranı (%)", color=INK1, fontsize=8.6)
    baslik(ax, "Hangi dört koşul denenmeli? Simülasyonla tasarım seçimi",
           "Bir koşulu düşürmenin bedeli yarım puandan az; iki ucu korumak önemli.")
    kayit(13, kaydet(fig, kl, "sekil_13_tasarim_secimi.png"), "Dört koşul seçiminin simülasyonu",
          "Beş koşuldan dördünü seçmenin bilgi kaybı.",
          "Her çubuk bir tasarımın, 20 000 benzetilmiş gerçek eğri üzerinde doğru koşulu önerme oranıdır. "
          "Kesikli çizgi beş koşulun tamamıdır. Seçilen tasarımın ona çok yakın olması, malzeme kısıtı yüzünden "
          "bir koşul düşürmenin neredeyse bilgi kaybettirmediğini gösterir.")


def sekil14_ph_seyri(V, kl):
    kayitlar = V["ph"]["kayit"]
    kodlar = [("K1", "Koşul 1 · 0,432 mL/g"), ("K2", "Koşul 2 · 0,490 mL/g"), ("K4", "Koşul 4 · 0,590 mL/g"),
              ("K5", "Koşul 5 · döküldü")]
    fig, eksenler = plt.subplots(1, 4, figsize=(6.9, 2.9), sharey=True)
    dk = lambda s, s0: (int(s[:2]) - int(s0[:2])) * 60 + int(s[3:]) - int(s0[3:])
    for ax, (kod, ad) in zip(eksenler, kodlar):
        eksen(ax)
        satir = [r for r in kayitlar if r["kosul"] == kod]
        bas = next(r for r in satir if r["olay"] == "baslangic")
        t0 = bas["saat"]
        ax.axhspan(9.0, 9.5, color=GRI_DOLGU, zorder=0)
        xs, ys = [], []
        for r in satir:
            if r["olay"] != "porsiyon":
                continue
            x = dk(r["saat"], t0)
            xs.append(x)
            ys.append(r["ph_olculen"])
            ax.scatter([x], [r["ph_olculen"]], s=20, color=GRI_KOYU, zorder=5, linewidth=0)
            if r.get("ph_sonra"):
                ax.scatter([x], [r["ph_sonra"]], s=22, facecolor=YUZEY, edgecolor=GRI_KOYU, linewidth=1.0, zorder=6)
                d = r.get("naoh_damla")
                ax.text(x, r["ph_sonra"] + 0.07, "?" if not d else f"{int(d)}", fontsize=6.2, color=INK2,
                        ha="center")
                xs.append(x)
                ys.append(r["ph_sonra"])
        ax.scatter([0], [bas["ph_olculen"]], marker="s", s=20, color=GRI_KOYU, zorder=5, linewidth=0)
        ax.plot([0] + xs, [bas["ph_olculen"]] + ys, color=GRI_KOYU, lw=0.9, alpha=0.55, zorder=3)
        enaz = min(ys) if ys else None
        if enaz is not None:
            i = ys.index(enaz)
            ax.scatter([xs[i]], [enaz], s=26, color=SERI2, zorder=7, linewidth=0)
            ax.text(xs[i] + 0.4, enaz - 0.06, ts(enaz, 2), fontsize=6.8, color=SERI2, va="top")
        enbuyuk = max(ys) if ys else 0
        if enbuyuk > 10:
            i = ys.index(enbuyuk)
            ax.text(xs[i] + 0.5, enbuyuk + 0.02, ts(enbuyuk, 2), fontsize=6.8, color=SERI1, ha="left")
            ax.scatter([xs[i]], [enbuyuk], s=26, color=SERI1, zorder=7, linewidth=0)
        dur = [r for r in satir if r["olay"] == "durdurma"]
        alt = f"3 sa sonra: pH {ts(dur[0]['ph_olculen'], 2)}" if dur else "döküldü"
        ax.set_title(ad, fontsize=7.8, color=INK1, loc="left", pad=4)
        ax.text(0.03, 0.022, alt, transform=ax.transAxes, fontsize=6.8, color=INK2, va="bottom",
                bbox=dict(fc=YUZEY, ec="none", pad=1.0, alpha=0.9))
        ax.set_xlim(-1.5, 18)
        ax.set_ylim(7.15, 11.2)
        ax.set_xticks([0, 5, 10, 15])
    eksenler[0].set_ylabel("pH", color=INK1, fontsize=8.6)
    fig.text(0.5, -0.055, "Eklemenin başından geçen süre (dakika)", ha="center", fontsize=8.6, color=INK1)
    fig.text(0.013, 1.10, "Her MAA porsiyonu pH'ı düşürdü, NaOH geri çekti", fontsize=9.5, color=INK1, va="top")
    fig.text(0.013, 1.035, "Gri şerit hedef aralık (pH 9,0–9,5). Dolu nokta: porsiyondan sonra. "
             "İçi boş nokta: NaOH'tan sonra; üstündeki sayı damla sayısı.", fontsize=7.6, color=INK2, va="top")
    fig.subplots_adjust(wspace=0.12)
    kayit(14, kaydet(fig, kl, "sekil_14_ph_seyri.png"), "20 Aralık sentezinde pH seyri",
          "Dört koşulun ekleme boyunca ölçülen pH değerleri.",
          "Testere dişi deseni her porsiyonun asit üretmesinden, NaOH'un da pH'ı geri çekmesinden gelir. "
          "Koşul 4 en düzenli sentezdir: sekiz düzeltmenin sekizi de hedef şeride dönmüştür. Koşul 1'deki "
          "yüksek değer ve Koşul 2'deki derin düşüş metinde ayrıca ele alınıyor.")


def sekil15_tampon(V, kl):
    t = V["ph"]["titrasyon"]
    basamak = V["ph"]["basamak"]
    fig, ax = plt.subplots(figsize=(6.9, 3.2))
    eksen(ax)
    x = [r["damla_35ul"] * 35 for r in t]
    y = [r["ph"] for r in t]
    ax.plot(x, y, color=GRI_KOYU, lw=2.0, zorder=3)
    ax.axhspan(9.0, 9.5, color=GRI_DOLGU, zorder=0)
    ax.text(x[-1], 9.25, "hedef pH 9,0–9,5", fontsize=7.4, color=INK2, ha="right", va="center")
    ax.axhline(V["ph"]["pKa2"], color=INK2, lw=1.1, ls=(0, (6, 4)), zorder=2)
    ax.text(8, V["ph"]["pKa2"] + 0.06, f"pKa$_2$' ≈ {ts(V['ph']['pKa2'], 2)}: tampon en güçlü, eğri en yatık",
            fontsize=7.4, color=INK2)
    import bisect
    for ph0 in (8.0, 8.5, 9.0, 9.5):
        i = bisect.bisect_left(y, ph0)
        x0, d = x[i], basamak[f"{ph0:.1f}"]
        ax.plot([x0, x0 + 35], [ph0, ph0], color=SERI1, lw=1.5, zorder=5)
        ax.plot([x0 + 35, x0 + 35], [ph0, ph0 + d], color=SERI1, lw=1.5, zorder=5)
        ax.text(x0 + 42, ph0 + d / 2, f"+{ts(d, 2)}", fontsize=7.4, color=INK1, va="center")
    ax.text(150, 7.75, "pH 7,5–8,5: tampon en zayıf, eğri en dik", fontsize=7.4, color=INK2)
    ax.set_xlim(0, max(x))
    ax.set_ylim(7.0, 10.6)
    ax.set_xlabel("Eklenen 5 M NaOH (µL), pH 7,0'dan başlayarak", color=INK1, fontsize=8.6)
    ax.set_ylabel("pH", color=INK1, fontsize=8.6)
    baslik(ax, "Bir damla NaOH'un etkisi, başlangıç pH'ına bağlıdır",
           "12,5 mL 0,25 M NaHCO$_3$, 50 °C, iyonik şiddet düzeltmeli. Mavi basamaklar bir damlanın (35 µL) etkisi.")
    kayit(15, kaydet(fig, kl, "sekil_15_tampon_egrisi.png"), "Karbonat tamponunun titrasyon eğrisi",
          "Sentez ortamının hesaplanan pH–NaOH ilişkisi.",
          "Eğrinin dik olduğu yerde tampon zayıftır ve bir damla pH'ı çok oynatır; pKa₂′ yakınında eğri "
          "yatıktır ve aynı damla neredeyse etkisizdir. Hocanın 'bir damlanın etkisi eğimine bağlı' açıklaması "
          "tam olarak budur: pH 8,0'da bir damla pH'ı yarım puandan fazla yükseltirken 9,5'te ancak onda bir "
          "puan yükseltir.")


def sekil16_damla(V, kl):
    duz = [r for r in V["ph"]["duzeltmeler"] if r.get("damla_basi_ul")]
    fig, ax = plt.subplots(figsize=(6.9, 3.2))
    eksen(ax)
    kodlar = ["K1", "K2", "K4", "K5"]
    ax.axhspan(30, 40, color=GRI_DOLGU, zorder=0)
    ax.text(2.46, 35, "hocanın tahmini: 30–40 µL", fontsize=7.4, color=INK2, va="center", ha="center",
            bbox=dict(fc=YUZEY, ec="none", pad=1.2, alpha=0.9))
    for i, kod in enumerate(kodlar):
        satir = [r for r in duz if r["kosul"] == kod]
        xs = np.linspace(i - 0.22, i + 0.22, max(len(satir), 1))
        for x, r in zip(xs, satir):
            ic = not r["aykiri"]
            ax.scatter([x], [min(r["damla_basi_ul"], 108)], s=16 + 10 * float(r["naoh_damla"]),
                       facecolor=GRI_KOYU if ic else "none", edgecolor=GRI_KOYU if ic else SERI1,
                       linewidth=0 if ic else 1.3, alpha=0.72 if ic else 1.0, zorder=5)
            if not ic:
                ax.annotate(f"{ts(r['damla_basi_ul'], 0)} µL · 11:38 · pH 10,80", (x, 105), xytext=(8, 4),
                            textcoords="offset points", fontsize=7.2, color=SERI1)
        kt = V["ph"]["kosul_toplu_ul"].get(kod)
        if kt:
            ax.plot([i - 0.3, i + 0.3], [kt, kt], color=INK1, lw=1.6, zorder=6)
            ax.text(i + 0.33, kt, f"{ts(kt, 0)} µL", fontsize=7.4, color=INK1, va="center")
    ax.axhline(V["ph"]["toplu_ul"], color=SERI1, lw=1.3, ls=(0, (6, 4)), zorder=4)
    ax.text(-0.42, 70, f"bütün kayıtlardan toplu tahmin: {ts(V['ph']['toplu_ul'], 0)} µL",
            fontsize=7.6, color=SERI1)
    ax.plot([-0.1, -0.1], [69, V["ph"]["toplu_ul"] + 1], color=SERI1, lw=0.8, zorder=4)
    ax.set_xticks(range(len(kodlar)))
    say = {r["kosul"]: 0 for r in duz}
    for r in duz:
        say[r["kosul"]] += int(r["naoh_damla"])
    ax.set_xticklabels([f"Koşul {k[1]}\n{say.get(k, 0)} damla" for k in kodlar], fontsize=7.8, color=INK1)
    ax.set_xlim(-0.5, 3.45)
    ax.set_ylim(0, 115)
    ax.set_ylabel("Düzeltme başına hesaplanan damla hacmi (µL)", color=INK1, fontsize=8.6)
    baslik(ax, "Kayıtlar hocanın damla hacmi tahminini doğruluyor",
           "Her nokta bir pH düzeltmesi; nokta büyüklüğü o düzeltmedeki damla sayısı. Koyu çizgi: koşulun "
           "kendi toplu değeri.")
    kayit(16, kaydet(fig, kl, "sekil_16_damla_hacmi.png"), "NaOH damla hacminin kayıtlardan bulunması",
          "Her düzeltme için gereken NaOH, kaydedilen damla sayısına bölündü.",
          "Tek tek değerlerin saçılması beklenen bir durumdur: pH metrenin okuma hatası tek damlalık bir "
          "düzeltmede hesabı yüzde kırka kadar oynatır. Önemli olan toplu değerdir ve o, hocanın verdiği "
          "aralığın içine düşüyor. İçi boş nokta ölçeğin dışındadır: 'bir damla' yazılan o ekleme gerçekte "
          "çok daha büyüktü.")


def sekil17_denge(V, kl):
    d = V["ph"]["denge"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.9, 3.0), gridspec_kw={"width_ratios": [1.35, 1]})
    eksen(ax1)
    kodlar = [r["kosul"] for r in d]
    x = np.arange(len(kodlar))
    g = 0.26
    ax1.bar(x - g, [r["asit_potansiyel_mmol"] for r in d], width=g * 0.92, color=SERI2, zorder=3)
    ort = [(r["naoh_mmol_alt"] + r["naoh_mmol_ust"]) / 2 for r in d]
    ax1.bar(x, ort, width=g * 0.92, color=SERI1, zorder=3)
    for i, r in enumerate(d):
        ax1.plot([x[i], x[i]], [r["naoh_mmol_alt"], r["naoh_mmol_ust"]], color=INK1, lw=1.1, zorder=5)
    kalan = [(r["kalan_mmol_alt"] + r["kalan_mmol_ust"]) / 2 for r in d]
    ax1.bar(x + g, kalan, width=g * 0.92, color=GRI_KOYU, alpha=0.6, zorder=3)
    for i, r in enumerate(d):
        ax1.plot([x[i] + g, x[i] + g], [r["kalan_mmol_ust"], r["kalan_mmol_alt"]], color=INK1, lw=1.1, zorder=5)
    ax1.set_xticks(x)
    ax1.set_xticklabels([f"Koşul {k[1]}" for k in kodlar], fontsize=7.8, color=INK1)
    ax1.set_ylabel("mmol", color=INK1, fontsize=8.6)
    ax1.set_ylim(0, 7.6)
    baslik(ax1, "a) MAA'nın vereceği asit, eklenen NaOH ve kalan")
    ax1.legend(handles=[Patch(fc=SERI2, label="MAA'nın vereceği asit"), Patch(fc=SERI1, label="eklenen NaOH"),
                        Patch(fc=GRI_KOYU, alpha=0.6, label="ekleme bitince kalan asit")],
               loc="upper left", fontsize=7.2, frameon=False, labelcolor=INK2, handlelength=1.2, ncol=1,
               borderaxespad=0.1)
    ax1.annotate("NaOH kaydı eksik", (0, ort[0]), xytext=(2, 26), fontsize=7.0, color=INK2, ha="left",
                 textcoords="offset points", arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))

    eksen(ax2)
    gorunen = [r for r in d if r.get("olculen_son_ph") is not None]
    for i, r in enumerate(gorunen):
        ax2.plot([i, i], [r["beklenen_son_ph_alt"], r["beklenen_son_ph_ust"]], color=SERI1, lw=4.5,
                 solid_capstyle="round", alpha=0.85, zorder=3)
        ax2.scatter([i], [r["olculen_son_ph"]], marker="*", s=130, color=INK1, edgecolor=YUZEY, linewidth=0.8,
                    zorder=6)
    ax2.set_xticks(range(len(gorunen)))
    ax2.set_xticklabels([f"Koşul {r['kosul'][1]}" for r in gorunen], fontsize=7.8, color=INK1)
    ax2.set_ylabel("3 saat sonra pH", color=INK1, fontsize=8.6)
    ax2.set_ylim(5.25, 9.4)
    ax2.set_xlim(-0.55, len(gorunen) - 0.45)
    baslik(ax2, "b) Beklenen ve ölçülen son pH")
    i2 = next(i for i, r in enumerate(gorunen) if r["kosul"] == "K2")
    ax2.annotate("açıklanamayan ölçüm", (i2, 5.94), xytext=(10, -14), textcoords="offset points", fontsize=7.2,
                 color=SERI2, arrowprops=dict(arrowstyle="-", color=SERI2, lw=0.8))
    i1 = next(i for i, r in enumerate(gorunen) if r["kosul"] == "K1")
    ax2.annotate("NaOH kaydı eksik:\ndenge güvenilmez", (i1, 5.75), xytext=(8, 30), textcoords="offset points",
                 fontsize=7.0, color=INK2, linespacing=1.4,
                 arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
    ax2.legend(handles=[Line2D([], [], color=SERI1, lw=4.5, label="dengenin beklediği"),
                        Line2D([], [], marker="*", ls="none", color=INK1, markersize=9, label="ölçülen")],
               loc="upper left", fontsize=7.2, frameon=False, labelcolor=INK2, handletextpad=0.5)
    fig.subplots_adjust(wspace=0.3)
    kayit(17, kaydet(fig, kl, "sekil_17_asit_baz_dengesi.png"), "Asit-baz dengesi",
          "Eklenen NaOH, MAA'nın ürettiği asidin ne kadarını karşıladı?",
          "Solda, her koşulda MAA'nın verebileceği asit ile eklenen NaOH karşılaştırılıyor; aradaki fark "
          "ekleme bittiğinde kapta kalan asittir ve üç saatlik tepkimede pH'ı düşüren budur. Sağda, bu "
          "dengenin öngördüğü son pH ile ölçülen değer var. Koşul 2'nin ölçümü kendi kaydıyla açıklanamıyor.")


def sekil18_beklenti(V, kl):
    sen = V["gerceklesen"]["senaryolar"]
    nmr = V["girdiler"]["nmr"]
    fig, ax = plt.subplots(figsize=(6.9, 3.4))
    eksen(ax)
    kodlar = [(ad, kod, maa) for kod, ad, maa, *_ in GERCEK_KOSULLAR]
    for i, (ad, kod, maa) in enumerate(kodlar):
        P = next(r for r in sen if r["kosul"] == ad and r["senaryo"] == "P")
        B = next(r for r in sen if r["kosul"] == ad and r["senaryo"] == "B")
        nao = [r for r in sen if r["kosul"] == ad and r["senaryo"] == "NaOH"]
        ax.plot([i, i], [P["alt_%95"], P["ust_%95"]], color=SERI1, lw=1.3, zorder=3, alpha=0.75)
        for v in (P["alt_%95"], P["ust_%95"]):
            ax.plot([i - 0.055, i + 0.055], [v, v], color=SERI1, lw=1.3, zorder=3, alpha=0.75)
        if nao:
            lo, hi = min(r["mu"] for r in nao), max(r["mu"] for r in nao)
            ax.plot([i, i], [lo, hi], color=SERI1, lw=6.5, solid_capstyle="round", zorder=4, alpha=0.9)
        nokta(ax, [i], [P["mu"]], SERI1, 56)
        ax.text(i + 0.085, P["mu"], f"%{ts(P['mu'])}", fontsize=7.8, color=INK1, va="center")
        ax.scatter([i], [B["mu"]], marker="_", s=180, color=SERI2, linewidth=2.0, zorder=5)
        ax.text(i + 0.085, B["mu"], f"alt sınır %{ts(B['mu'])}", fontsize=7.2, color=INK2, va="center")
        d = nmr.get(kod, {})
        if d.get("nmr_derece") is not None:
            ax.scatter([i], [d["nmr_derece"]], marker="*", s=190, color=INK1, edgecolor=YUZEY, linewidth=0.9,
                       zorder=7)
            ax.text(i - 0.085, d["nmr_derece"], f"ölçülen %{ts(d['nmr_derece'])} ", fontsize=7.8, color=INK1,
                    va="center", ha="right")
        else:
            ax.text(i - 0.085, P["mu"], "ölçüm bekleniyor ", fontsize=7.4, color=GRI_KOYU, va="center", ha="right",
                    style="italic")
    referans_cizgi(ax, 55, "H-1 eşiği: %55", x=-0.45)
    ax.set_xticks(range(len(kodlar)))
    ax.set_xticklabels([f"{ad}\n{ts(maa, 3)} mL/g" for ad, _, maa in kodlar], fontsize=8, color=INK1)
    ax.set_xlim(-0.72, len(kodlar) - 0.28)
    ax.set_ylim(40, 105)
    ax.set_ylabel("Metakrilasyon derecesi (%)", color=INK1, fontsize=8.6)
    baslik(ax, "Modelin gerçekleşen üç koşul için beklentisi",
           "Nokta: pH korunmuş senaryosu. Kalın çubuk: NaOH kaydına göre. İnce çizgi: tek sentezin %95 aralığı.")
    kayit(18, kaydet(fig, kl, "sekil_18_model_beklentisi.png"), "Modelin beklentisi ve ölçülen değerler",
          "20 Aralık'ta gerçekleşen koşullar için üç senaryo.",
          "Mavi nokta ve kalın çubuk, pH'ın ekleme boyunca korunduğu varsayımına dayanır; turuncu çizgi pH'ın "
          "hiç korunmadığı alt sınırdır. İnce dikey çizgi tek bir sentezin %95 aralığıdır ve çok geniştir: "
          "ölçülen değerin bu aralığın içine düşmesi, modelin genel seviyeyi doğru kurduğu anlamına gelir.")


def sekil19_guncelleme(V, kl):
    g = V.get("gsr_sonrasi")
    fig, ax = plt.subplots(figsize=(6.9, 3.7))
    eksen(ax)
    log_eksen(ax, [0.1, 0.2, 0.3, 0.44, 0.6, 0.8])
    if not g:
        once = V["gsr_oncesi"]["egriler"]["P"]
        x = np.array(once["x"])
        mu, sp = np.array(once["mu"]), np.array(once["sd_parti"])
        ax.fill_between(x, mu - 1.96 * sp, mu + 1.96 * sp, color=GRI_DOLGU, alpha=0.75, lw=0, zorder=1)
        ax.plot(x, mu, color=GRI_KOYU, lw=2.0, ls=(0, (5, 3)), zorder=4)
        ax.text(0.3, 42, "NMR sonuçları girilince bu şekil\nmodelin güncellenmiş eğrisiyle yenilenir.",
                fontsize=9, color=GRI_KOYU, ha="center", style="italic", linespacing=1.5)
        for _, ad, maa, *_ in GERCEK_KOSULLAR:
            ax.axvline(maa, color=EKSEN, lw=0.9, ls=(0, (2, 2.5)), zorder=2)
            ax.text(maa, 101, ts(maa, 3), fontsize=7.0, color=GRI_KOYU, ha="center")
    else:
        o, s = g["egri_once"], g["egri_sonra"]
        x = np.array(s["x"])
        mu, sp = np.array(s["mu"]), np.array(s["sd_parti"])
        ax.fill_between(x, mu - 1.96 * sp, mu + 1.96 * sp, color=BANT, alpha=0.55, lw=0, zorder=1)
        ax.plot(o["x"], o["mu"], color=GRI_KOYU, lw=1.8, ls=(0, (5, 3)), zorder=3)
        ax.plot(x, mu, color=SERI1, lw=2.3, zorder=5)
        ax.text(0.815, o["mu"][-1], "deney öncesi", color=INK2, fontsize=7.4, ha="left", va="center")
        ax.text(0.815, mu[-1], "kendi verimizle\ngüncellenmiş", color=INK1, fontsize=7.4, ha="left",
                va="center", linespacing=1.4)
        for r in g["egitim"]:
            ax.scatter([r["reaktif_ml_g"]], [r["derece_yuzde"]], marker="*", s=190, color=INK1, edgecolor=YUZEY,
                       linewidth=0.9, zorder=7)
        ax.text(float(np.mean([r["reaktif_ml_g"] for r in g["egitim"]])),
                min(r["derece_yuzde"] for r in g["egitim"]) - 4.5, "kendi ölçümlerimiz", fontsize=7.4,
                color=INK1, ha="center", va="top")
        sira3 = sorted(g["sonraki"], key=lambda r: r["reaktif_ml_g"])
        for r in sira3:
            ax.scatter([r["reaktif_ml_g"]], [r["mu"]], marker="^", s=58, color=SERI3, edgecolor=YUZEY,
                       linewidth=1.0, zorder=6)
        ax.text(float(np.mean([r["reaktif_ml_g"] for r in sira3])),
                max(r["mu"] for r in sira3) + 3.5, "modelin sonraki önerileri", fontsize=7.4, color=SERI3,
                ha="center", va="bottom")
    referans_cizgi(ax, 55, "H-1 eşiği: %55", x=0.103)
    ax.set_xlim(0.1, 0.80)
    ax.set_ylim(30, 105)
    ax.set_xlabel("MAA miktarı (mL / g keratin, logaritmik ölçek)", color=INK1, fontsize=8.6)
    ax.set_ylabel("Metakrilasyon derecesi (%)", color=INK1, fontsize=8.6)
    baslik(ax, "Kendi ölçümlerimizden sonra modelin eğrisi" + ("" if g else " (ölçüm bekleniyor)"),
           "Yıldızlar kendi ölçümlerimiz; bandın onların çevresinde daralması modelin öğrendiğini gösterir."
           if g else "Kesikli çizgi ve gri bant, deneylerden önceki durumdur.")
    kayit(19, kaydet(fig, kl, "sekil_19_guncellenmis_egri.png"), "NMR sonrası güncellenen eğri",
          "Kendi ölçümlerimizin modeli nasıl değiştirdiği.",
          "Kesikli çizgi deneylerden önceki eğridir, düz çizgi kendi ölçümlerimiz eklendikten sonraki eğridir. "
          "Bandın ölçüm yaptığımız bölgede daralması, modelin bizim verimizden öğrendiğinin doğrudan "
          "göstergesidir. Üçgenler modelin bir sonraki tur için önerdiği koşullardır.")


def uret(y: Yollar) -> dict:
    V = json.loads(y.veri_json.read_text())
    kl = y.sekil_klasoru
    for f in (sekil1_akis, sekil2_keratin_veri, sekil3_oncul_sonsal, sekil4_keratin_loo, sekil5_sure_sicaklik,
              sekil6_tarif, sekil7_harita, sekil8_oncul_kurulus, sekil9_gsr_dogrulama, sekil10_egri_oncesi,
              sekil11_stres, sekil12_edinim, sekil13_tasarim, sekil14_ph_seyri, sekil15_tampon, sekil16_damla,
              sekil17_denge, sekil18_beklenti, sekil19_guncelleme):
        f(V, kl)
    kayitlar = {no: {**s, "dosya": str(Path(s["dosya"]).name)} for no, s in sorted(SEKILLER.items())}
    (kl / "sekiller.json").write_text(json.dumps(kayitlar, ensure_ascii=False, indent=1))
    return kayitlar


if __name__ == "__main__":
    y = Yollar()
    k = uret(y)
    for no, s in k.items():
        print(f"Şekil {no}: {s['dosya']}")
