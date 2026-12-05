"""Sonuçlar belgesinin iki şekli: (1) derece–MAA tahmin eğrisi, (2) Bayesçi optimizasyon döngüsü."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator
import numpy as np

BURA = Path(__file__).parent
V = json.loads((BURA / "sonuc_verileri.json").read_text())
plt.rcParams.update({"font.family": "Arial", "font.size": 9, "axes.unicode_minus": False})
SERI1, SERI2 = "#257de0", "#f47230"          # kategorik slot 1-2 (doğrulandı)
INK1, INK2, IZGARA, EKSEN, YUZEY = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#ffffff"
virgul = lambda v, _=None: f"{v:g}".replace(".", ",")

# ── Şekil 1: tahmin eğrisi ────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(6.8, 4.1), dpi=250)
ax.axhspan(70, 80, color="#f1f1f1", lw=0, zorder=0)
ax.text(0.103, 70.6, "K20 tercih bandı (%70–80)", color=INK2, fontsize=8, va="bottom", zorder=1)
ax.axhline(55, color=INK2, lw=1, ls=(0, (4, 3)), zorder=1)
ax.text(0.103, 55.8, "H-1 eşiği: %55 (her parti)", color=INK2, fontsize=8, va="bottom", zorder=1)
P, B = V["egri"]["P"], V["egri"]["B"]
x = np.array(P["x"])
muP, sdP = np.array(P["mu"]), np.array(P["sd_parti"])
ax.fill_between(x, muP - 1.96 * sdP, np.minimum(muP + 1.96 * sdP, 100), color=SERI1, alpha=0.10, lw=0, zorder=2)
ax.plot(x, B["mu"], color=SERI2, lw=2, solid_capstyle="round", zorder=3)
ax.plot(x, muP, color=SERI1, lw=2, solid_capstyle="round", zorder=4)
# Önerilen 5 koşul (4 sa)
for i, r in enumerate(V["bes_kosul_4sa"], 1):
    ax.plot(r["reaktif_ml_g"], r["mu"], "o", ms=7, color=SERI1, mec=YUZEY, mew=1.6, zorder=6)
    ax.text(r["reaktif_ml_g"], r["mu"] - 2.6, str(i), ha="center", va="top", fontsize=8, color=INK1, zorder=7)
# Literatür KerMA noktaları (öncülün dayanağı)
ax.errorbar(0.2, 57.0, yerr=2.5, fmt="o", ms=7, mfc="none", mec=INK1, mew=1.3, ecolor=INK1, elinewidth=1,
            capsize=3, zorder=8)
ax.annotate("A01 · Akdağ 2026\n0,2 mL/g, pH yalnız başta, TNBS", xy=(0.2, 57.0), xytext=(0.24, 44.0),
            fontsize=8, color=INK1, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8), zorder=7)
ax.plot(0.58, 75.0, "D", ms=7, mfc="none", mec=INK1, mew=1.3, zorder=8)
ax.annotate("A06 · Yu 2022\nPBS, 1 sa, yöntem bilinmiyor", xy=(0.58, 75.0), xytext=(0.355, 90.5),
            fontsize=8, color=INK1, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8), zorder=7)
# Doğrudan çizgi etiketleri (yazı mürekkebi; renkli çizgi bitişikte)
ax.text(0.79, muP[-1] + 1.2, "porsiyonlu pH ayarı", ha="right", va="bottom", fontsize=8, color=INK1, zorder=7)
ax.text(0.79, B["mu"][-1] - 2.2, "pH yalnız başta", ha="right", va="top", fontsize=8, color=INK1, zorder=7)
ax.set_xscale("log")
ax.set_xlim(0.1, 0.8)
ax.set_ylim(30, 100)
ax.xaxis.set_major_locator(FixedLocator([0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8]))
ax.xaxis.set_minor_locator(NullLocator())
ax.xaxis.set_major_formatter(FuncFormatter(virgul))
ax.set_yticks(range(30, 101, 10))
ax.set_xlabel("MAA miktarı (mL / g keratin, logaritmik ölçek)", color=INK2)
ax.set_ylabel("Metakrilasyon derecesi, TNBS (%)", color=INK2)
ax.grid(axis="y", color=IZGARA, lw=0.6, ls="-", zorder=0)
ax.set_axisbelow(True)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
for s in ("left", "bottom"):
    ax.spines[s].set_color(EKSEN)
    ax.spines[s].set_linewidth(0.8)
ax.tick_params(colors=INK2, length=3, width=0.6)
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
ax.legend(handles=[
    Line2D([], [], color=SERI1, lw=2, label="Model ortalaması: porsiyonlu pH ayarı, 4 sa"),
    Patch(color=SERI1, alpha=0.18, lw=0, label="Bir partinin %95 aralığı (porsiyonlu)"),
    Line2D([], [], color=SERI2, lw=2, label="Model ortalaması: pH yalnız başta, 4 sa"),
    Line2D([], [], marker="o", ls="", ms=7, color=SERI1, mec=YUZEY, mew=1.6, label="Önerilen koşullar 1–5"),
    Line2D([], [], marker="o", ls="", ms=7, mfc="none", mec=INK1, mew=1.3, label="A01 · Akdağ 2026 (literatür, TNBS)"),
    Line2D([], [], marker="D", ls="", ms=6.5, mfc="none", mec=INK1, mew=1.3, label="A06 · Yu 2022 (literatür, yöntem bilinmiyor)"),
], loc="upper left", bbox_to_anchor=(0.0, 1.01), fontsize=7.5, frameon=False, labelcolor=INK1, handlelength=1.8)
fig.tight_layout()
fig.savefig(BURA / "sekil1_egri.png", facecolor=YUZEY)
plt.close(fig)

# ── Şekil 2: Bayesçi optimizasyon döngüsü ─────────────────────────────────
fig, ax = plt.subplots(figsize=(6.8, 2.45), dpi=250)
ax.set_xlim(0, 10)
ax.set_ylim(0, 3.35)
ax.axis("off")
kutular = [
    ("1  Model önerir", "GSR her koşul\niçin derece ve\nbelirsizliği\nhesaplar; edinim\nfonksiyonu seçer"),
    ("2  Laboratuvar", "Önerilen koşullar\n≥ 3 bağımsız\nsentezle üretilir"),
    ("3  Ölçüm", "TNBS derecesi\n(+ NMR); H-1'i\ngeçenlere Q1/Q2\nhidrojel testleri"),
    ("4  Veri girişi", "Sonuçlar L ve Q\nsatırlarına yazılır\n(başarısızlar\ndahil)"),
    ("5  Güncelleme", "Model yeniden\nkurulur: eğri,\nbelirsizlik ve\nöneriler değişir"),
]
w, h, y0, bosluk = 1.78, 1.95, 1.15, 0.25
for i, (bas, govde) in enumerate(kutular):
    x0 = 0.05 + i * (w + bosluk) * 0.987
    ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc="#f5f9fe" if i in (0, 4) else "#f7f7f7", ec=SERI1 if i in (0, 4) else EKSEN, lw=1))
    ax.text(x0 + 0.12, y0 + h - 0.18, bas, fontsize=8.5, fontweight="bold", color=INK1, va="top")
    ax.text(x0 + 0.12, y0 + h - 0.55, govde, fontsize=7.2, color=INK1, va="top", linespacing=1.35)
    if i < len(kutular) - 1:
        ax.add_patch(FancyArrowPatch((x0 + w + 0.02, y0 + h / 2), (x0 + w + bosluk * 0.987 - 0.02, y0 + h / 2),
                                     arrowstyle="-|>", mutation_scale=9, color=INK2, lw=1))
son_x = 0.05 + 4 * (w + bosluk) * 0.987 + w / 2
ax.add_patch(FancyArrowPatch((son_x, y0 - 0.03), (0.05 + w / 2, y0 - 0.03), connectionstyle="arc3,rad=-0.16",
                             arrowstyle="-|>", mutation_scale=10, color=SERI1, lw=1.4))
ax.text(5.0, 0.66, "yeni öneriler", ha="center", va="center", fontsize=7.4, color=SERI1 if False else INK1,
        bbox=dict(fc=YUZEY, ec="none", pad=1.2))
ax.text(5.0, 0.02, "Durdurma kuralı sağlanana kadar tekrarlanır (art arda 3 turda beklenen iyileşme < 2 puan "
        "ve kısıtları sağlama olasılığı ≥ %95)", ha="center", va="bottom", fontsize=7.4, color=INK2)
fig.savefig(BURA / "sekil2_dongu.png", facecolor=YUZEY, bbox_inches="tight", pad_inches=0.03)
plt.close(fig)
print("şekiller kaydedildi")
