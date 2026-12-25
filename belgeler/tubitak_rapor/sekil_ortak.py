"""Şekillerin ortak biçimi: renkler, eksen düzeni, Türkçe sayı biçimi.

Renkler dataviz yönergesinin doğrulanmış kategorik slotlarından alındı (açık yüzey):
slot 1 mavi, slot 2 turuncu, slot 3 su yeşili. Sıra rampası (sıcaklık, açık → koyu) aynı mavi ailesidir.
Metin asla seri rengini giymez; kimlik, metnin yanındaki renkli işaretten gelir.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter, NullFormatter

# ── renkler (dataviz: doğrulanmış slotlar) ───────────────────────────────────
SERI1, SERI2, SERI3 = "#257de0", "#f47230", "#00b894"
RAMPA = ["#84b9f3", "#519ced", "#2370cd", "#0e3d7e"]     # sıra rampası: açık → koyu
INK1, INK2 = "#191919", "#666666"                         # birincil / ikincil metin
IZGARA, EKSEN, YUZEY = "#e7e7e7", "#c2c2c2", "#ffffff"
GRI_DOLGU, GRI_KOYU = "#efefef", "#9c9c9c"
BANT = "#cce3fd"                                          # belirsizlik bandı (mavi, açık)
BANT2 = "#fde3d3"

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "font.size": 9, "axes.unicode_minus": False, "savefig.dpi": 300, "figure.dpi": 300,
    "savefig.facecolor": YUZEY, "figure.facecolor": YUZEY, "axes.facecolor": YUZEY,
    "mathtext.fontset": "dejavuserif",
})

virgul = FuncFormatter(lambda v, _=None: f"{v:g}".replace(".", ","))


def ts(x, d=1) -> str:
    """Türkçe sayı (ondalık virgül)."""
    return f"{x:.{d}f}".replace(".", ",")


def eksen(ax, y_izgara=True, x_izgara=False):
    """Hairline, geri planda ızgara; üst ve sağ çerçeve yok (dataviz: recessive grid/axes)."""
    if y_izgara:
        ax.grid(axis="y", color=IZGARA, lw=0.6, ls="-")
    if x_izgara:
        ax.grid(axis="x", color=IZGARA, lw=0.6, ls="-")
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(EKSEN)
        ax.spines[s].set_linewidth(0.8)
    ax.tick_params(colors=INK2, length=3, width=0.6, labelsize=8)
    ax.yaxis.set_major_formatter(virgul)
    ax.xaxis.set_major_formatter(virgul)
    for etiket in list(ax.get_xticklabels()) + list(ax.get_yticklabels()):
        etiket.set_color(INK2)
    return ax


def baslik(ax, metin, alt=None, pad=6):
    """Başlık üstte, açıklama onun altında: ikisi çakışmasın diye başlık pay bırakır."""
    if alt:
        satir = 1 + alt.count("\n")
        ax.set_title(metin, fontsize=9.5, color=INK1, loc="left", pad=pad + 11.5 * satir)
        ax.annotate(alt, xy=(0, 1.0), xytext=(0, pad + 1), xycoords="axes fraction",
                    textcoords="offset points", fontsize=8, color=INK2, va="bottom", linespacing=1.4)
    else:
        ax.set_title(metin, fontsize=9.5, color=INK1, loc="left", pad=pad)


def referans_cizgi(ax, y, metin, x=None, va="bottom", dx=0.0):
    """1,5 px kesikli eşik çizgisi, ikincil metin renginde (dataviz: reference line)."""
    ax.axhline(y, color=INK2, lw=1.1, ls=(0, (6, 4)), zorder=1.5)
    if metin:
        x0 = ax.get_xlim()[0] if x is None else x
        ax.text(x0 + dx, y + (0.6 if va == "bottom" else -0.6), metin, color=INK2, fontsize=7.6, va=va,
                bbox=dict(fc=YUZEY, ec="none", pad=0.8, alpha=0.9), zorder=4)


def nokta(ax, x, y, renk, boyut=46, **kw):
    """Yüzey halkalı işaret (dataviz: 2 px surface ring)."""
    return ax.scatter(x, y, s=boyut, color=renk, edgecolor=YUZEY, linewidth=1.4, zorder=6, **kw)


def it(ys, bosluk):
    """Üst üste binen satır sonu etiketlerini iter (sırayı korur)."""
    sira = np.argsort(ys)
    yeni = np.array(ys, float)
    for k in range(1, len(sira)):
        a, b = sira[k - 1], sira[k]
        if yeni[b] - yeni[a] < bosluk:
            yeni[b] = yeni[a] + bosluk
    return yeni


def log_eksen(ax, ticks):
    """Logaritmik x ekseni: yalnız verilen etiketler görünsün (ara etiketler kapatılır)."""
    ax.set_xscale("log")
    ax.set_xticks(ticks)
    ax.xaxis.set_major_formatter(virgul)
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())


def kaydet(fig, klasor: Path, ad: str) -> Path:
    klasor.mkdir(parents=True, exist_ok=True)
    yol = klasor / ad
    fig.savefig(yol, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    return yol
