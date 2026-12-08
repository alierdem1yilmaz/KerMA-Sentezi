"""Keratin ekstraksiyon belgesinin şekilleri. Girdi: sonuclar_keratin/model_sonuclari.json (keratin_model.py).
Çalıştırma: .venv/bin/python belgeler/keratin_pdf/sekiller.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch
from matplotlib.ticker import FuncFormatter

BURA = Path(__file__).parent
J = json.loads((BURA.parents[1] / "sonuclar_keratin" / "model_sonuclari.json").read_text())
plt.rcParams.update({"font.family": "Arial", "font.size": 8.5, "axes.unicode_minus": False})
SERI1, SERI2 = "#257de0", "#f47230"                       # kategorik slot 1-2 (doğrulandı)
SICAKLIK = ["#84b9f3", "#519ced", "#2370cd", "#0e3d7e"]   # sıra rampası, düşük → yüksek sıcaklık (doğrulandı)
INK1, INK2, IZGARA, EKSEN, YUZEY, GRI = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#ffffff", "#b4b4b4"
virgul = FuncFormatter(lambda v, _=None: f"{v:g}".replace(".", ","))
CI = J["CI_akdag"]


def eksen_bicimi(ax):
    ax.grid(axis="y", color=IZGARA, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(EKSEN)
        ax.spines[s].set_linewidth(0.8)
    ax.tick_params(colors=INK2, length=3, width=0.6)
    ax.yaxis.set_major_formatter(virgul)


def hedef_cizgisi(ax, x0, y0=51, va="bottom"):
    ax.axhline(50, color=INK2, lw=0.9, ls=(0, (4, 3)), zorder=1)
    ax.text(x0, y0, "hedef %50", color=INK2, fontsize=7.5, va=va, zorder=4,
            bbox=dict(fc=YUZEY, ec="none", pad=0.6, alpha=0.85))


def it(ys, bosluk):
    """Satır sonu etiketlerini üst üste binmeyecek biçimde iter (sırayı korur)."""
    sira = np.argsort(ys)
    yeni = np.array(ys, float)
    for k in range(1, len(sira)):
        a, b = sira[k - 1], sira[k]
        if yeni[b] - yeni[a] < bosluk:
            yeni[b] = yeni[a] + bosluk
    return yeni


# ── Şekil 1: süre × sıcaklık, iki yöntem ─────────────────────────────────────
fig, eksenler = plt.subplots(1, 2, figsize=(6.9, 3.45), dpi=250, sharey=True)
_m, _c = J["en_iyi"]["2ME"], J["en_iyi"]["LCYS"]
_s = lambda v: f"{v:g}".replace(".", ",")
basliklar = {"2ME": f"a) Üre + SDS + 2-ME ({_s(_m['ure_M'])} M üre, {_s(_m['indirgen_M'])} M 2-ME, "
                    f"1:{_m['flotte_mL_g']:.0f})",
             "LCYS": f"b) Üre + L-sistein + SDS ({_s(_c['ure_M'])} M üre, {_s(_c['indirgen_M'])} M, pH 10,5, "
                     f"1:{_c['flotte_mL_g']:.0f})"}
for ax, m in zip(eksenler, ["2ME", "LCYS"]):
    eg = [e for e in J["egriler"] if e["yontem"] == m]
    oner = J["en_iyi"][m]
    son_y = []
    for i, e in enumerate(eg):
        t, y, k = np.array(e["t"]), np.array(e["ort"]), np.array(e["karb"])
        sec = t <= 48
        t, y, k = t[sec], y[sec], k[sec]
        renk = SICAKLIK[i]
        if e["T_C"] == oner["T_C"]:
            ax.fill_between(t, np.array(e["P10"])[sec], np.array(e["P90"])[sec], color=renk, alpha=0.13, lw=0, zorder=2)
        izin = k <= CI + 1e-9
        # izinli bölüm düz, Akdağ'ın üre maruziyetini aşan bölüm kesikli
        son = np.where(izin)[0].max() if izin.any() else 0
        ax.plot(t[:son + 1], y[:son + 1], color=renk, lw=2, solid_capstyle="round", zorder=3)
        if son + 1 < len(t):
            ax.plot(t[son:], y[son:], color=renk, lw=1.6, ls=(0, (2.5, 2)), zorder=3)
        son_y.append(y[-1])
    for e, yy in zip(eg, it(son_y, 4.2)):
        ax.text(48.8, yy, f"{e['T_C']} °C", color=INK1, fontsize=7.5, va="center", ha="left")
    oner_renk = SICAKLIK[[e["T_C"] for e in eg].index(oner["T_C"])]
    ax.plot(oner["t_sa"], oner["verim_ort"], "o", ms=8.5, color=oner_renk, mec=YUZEY, mew=1.8, zorder=6)
    ax.annotate(f"önerilen: {oner['T_C']:.0f} °C, {oner['t_sa']:.0f} sa → %{oner['verim_ort']:.0f}".replace(".", ","),
                xy=(oner["t_sa"], oner["verim_ort"]), xytext=(oner["t_sa"], 84), fontsize=7.5, ha="left",
                color=INK1, fontweight="bold", arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8, relpos=(0, 0)),
                zorder=7)
    ax.axhline(50, color=INK2, lw=0.9, ls=(0, (4, 3)), zorder=1)
    if m == "2ME":
        ax.errorbar(16, 65, yerr=3, fmt="o", ms=6.5, mfc="none", mec=INK1, mew=1.2, ecolor=INK1, elinewidth=0.9,
                    capsize=2.5, zorder=8)
        ax.annotate("Akdağ 2026 (MAR): 70 °C, 16 sa,\n4,5 M üre, 1:30; tartılan toz", xy=(16, 65), xytext=(1.5, 93),
                    fontsize=7.2, color=INK1, ha="left", arrowprops=dict(arrowstyle="-", color=INK2, lw=0.7), zorder=7)
        ax.plot(12, 26.2, "D", ms=6, mfc="none", mec=INK1, mew=1.2, zorder=8)
        ax.annotate("Ramya 2020: 50 °C,\nkırmızı koyun kılı", xy=(12, 26.2), xytext=(15, 12), fontsize=7.2, color=INK1,
                    arrowprops=dict(arrowstyle="-", color=INK2, lw=0.7), zorder=7)
        ax.plot(24, 63, "v", ms=7, mfc="none", mec=INK1, mew=1.2, zorder=8)
        ax.annotate("Trojanowska 2022:\n70 °C'de < %63", xy=(24, 63), xytext=(32, 72), fontsize=7.2, color=INK1,
                    ha="left", arrowprops=dict(arrowstyle="-", color=INK2, lw=0.7, relpos=(0, 0.5)), zorder=7)
    else:
        ax.plot(24, 56, "o", ms=6.5, mfc="none", mec=INK1, mew=1.2, zorder=8)
        ax.annotate("Trojanowska 2022: 70 °C,\nsistein yalnız 0,83 mmol/g", xy=(24, 56), xytext=(25.5, 33), fontsize=7.2,
                    color=INK1, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.7), zorder=7)
        ax.plot(5, 72, "s", ms=6, mfc="none", mec=INK1, mew=1.2, zorder=8)
        ax.annotate("Wang 2016: 75 °C, SDS'siz;\nçözünme %72 (saf verim değil)", xy=(5, 72), xytext=(1.5, 93),
                    fontsize=7.2, color=INK1, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.7), zorder=7)
    ax.set_xlim(0, 48)
    ax.set_xticks([0, 6, 12, 18, 24, 36, 48])
    ax.set_ylim(0, 100)
    ax.set_xlabel("Ekstraksiyon süresi (sa)", color=INK2)
    ax.set_title(basliklar[m], fontsize=8.2, color=INK1, loc="left", pad=6)
    eksen_bicimi(ax)
eksenler[0].set_ylabel("Saf kuru keratin / yıkanmış kuru yün (%)", color=INK2)
fig.legend(handles=[
    Line2D([], [], color=SICAKLIK[2], lw=2, label="Model ortalaması, laboratuvarınız için (koyu = sıcak)"),
    Line2D([], [], color=SICAKLIK[2], lw=1.6, ls=(0, (2.5, 2)), label="Üre maruziyeti Akdağ tarifini aşıyor"),
    Patch(color=SICAKLIK[1], alpha=0.25, lw=0, label=f"Tek partinin %80 aralığı (önerilen sıcaklık, {_m['T_C']:.0f} °C)"),
    Line2D([], [], marker="o", ls="", ms=6.5, mfc="none", mec=INK1, mew=1.2, label="Literatür (bildirildiği gibi)"),
    Line2D([], [], color=INK2, lw=0.9, ls=(0, (4, 3)), label="Hedef: %50"),
], loc="lower center", ncol=3, fontsize=7, frameon=False, labelcolor=INK1, handlelength=1.8, bbox_to_anchor=(0.5, -0.01),
    columnspacing=2.5)
fig.tight_layout(rect=(0, 0.1, 0.985, 1))
fig.savefig(BURA / "sekil1_sure_sicaklik.png", facecolor=YUZEY)
plt.close(fig)

# ── Şekil 2: L-sistein dozu ve SDS ───────────────────────────────────────────
fig, ax = plt.subplots(figsize=(6.9, 3.0), dpi=250)
lc = J["en_iyi"]["LCYS"]
for d, renk, ad in [(J["doz"][0], SERI1, "SDS'li"), (J["doz"][1], SERI2, "SDS'siz")]:
    x, y = np.array(d["mmol_g"]), np.array(d["ort"])
    ax.fill_between(x, d["P10"], d["P90"], color=renk, alpha=0.12, lw=0, zorder=2)
    ax.plot(x, y, color=renk, lw=2, solid_capstyle="round", zorder=3)
    ax.text(x[-1] + 0.08, y[-1], ad, color=INK1, fontsize=7.8, va="center")
for xv, ad in [(0.83, "Trojanowska 2022\n(%10 a/a)"), (3.3, "Wang 2016 / Bedir 2024\n(0,165 M, 1:20)")]:
    ax.axvline(xv, color=EKSEN, lw=0.8, zorder=1)
    ax.text(xv + 0.06, 97, ad, color=INK2, fontsize=7, va="top")
ax.plot(0.83, 56, "o", ms=6.5, mfc="none", mec=INK1, mew=1.2, zorder=8)
ax.plot(0.83, 29, "o", ms=6.5, mfc="none", mec=INK1, mew=1.2, zorder=8)
ax.annotate("bildirilen: SDS'li %56,\nSDS'siz ~%29 (70 °C, 24 sa)", xy=(0.83, 29), xytext=(1.25, 13), fontsize=7.2,
            color=INK1, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.7))
hedef_cizgisi(ax, 5.6)
ax.set_xlim(0, 7.2)
ax.set_ylim(0, 100)
ax.xaxis.set_major_formatter(virgul)
ax.set_xlabel("L-sistein (mmol / g yün); disülfit ~0,5 mmol/g", color=INK2)
ax.set_ylabel("Saf kuru keratin (%)", color=INK2)
ax.set_title(f"{lc['T_C']:.0f} °C, {lc['t_sa']:.0f} sa, {lc['ure_M']:.0f} M üre, 1:20; gölge: tek partinin %80 aralığı",
             fontsize=8.2, color=INK1, loc="left", pad=6)
eksen_bicimi(ax)
fig.tight_layout()
fig.savefig(BURA / "sekil2_sistein_sds.png", facecolor=YUZEY)
plt.close(fig)

# ── Şekil 3: tariflerin karşılaştırması ─────────────────────────────────────
R = sorted(J["referans"], key=lambda r: r["verim_ort"])
fig, ax = plt.subplots(figsize=(6.9, 3.35), dpi=250)
for i, r in enumerate(R):
    oner = r["ad"].startswith("Önerilen") and "SDS'siz" not in r["ad"]
    renk = SERI1 if oner else GRI
    ax.barh(i, r["verim_ort"], height=0.62, color=renk, zorder=2)
    ax.plot([r["verim_P10"], r["verim_P90"]], [i, i], color=INK1, lw=1, zorder=3)
    for xv in (r["verim_P10"], r["verim_P90"]):
        ax.plot([xv, xv], [i - 0.13, i + 0.13], color=INK1, lw=1, zorder=3)
    ax.text(r["verim_P90"] + 1.2, i, f"%{r['verim_ort']:.0f}  ·  P(≥%50) %{100 * r['P_hedef50']:.0f}".replace(".", ","),
            va="center", fontsize=7.3, color=INK1, zorder=4, bbox=dict(fc=YUZEY, ec="none", pad=0.8))
ax.set_yticks(range(len(R)))
ax.set_yticklabels([r["ad"] for r in R], fontsize=7.6, color=INK1)
ax.axvline(50, color=INK2, lw=0.9, ls=(0, (4, 3)), zorder=1)
ax.set_xlim(0, 100)
ax.set_xlabel("Beklenen saf kuru keratin verimi (%), çizgi: tek partinin %80 aralığı", color=INK2)
ax.grid(axis="x", color=IZGARA, lw=0.6)
ax.set_axisbelow(True)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color(EKSEN)
ax.tick_params(colors=INK2, length=0)
ax.tick_params(axis="y", labelcolor=INK1)
ax.xaxis.set_major_formatter(virgul)
fig.tight_layout()
fig.savefig(BURA / "sekil3_karsilastirma.png", facecolor=YUZEY)
plt.close(fig)

# ── Şekil 4: optimizasyon döngüsü ────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(6.9, 2.45), dpi=250)
ax.set_xlim(0, 10)
ax.set_ylim(0, 3.35)
ax.axis("off")
kutular = [
    ("1  Model önerir", "Her koşul için\nverim ve belirsizlik;\nbeklenen iyileşme\nen yüksek koşullar"),
    ("2  Küçük ölçek", "2 g yünle\nekstraksiyon,\nher koşul 2 kez"),
    ("3  Ölçüm", "Kalıntı, liyofilize\nkütle, protein oranı,\nserbest amin,\nSDS-PAGE"),
    ("4  Veri girişi", "Sonuçlar kayıt\ndosyasına yazılır\n(başarısızlar\ndahil)"),
    ("5  Güncelleme", "Sapma ve\nparametreler\nyeniden öğrenilir;\n≥ 4 satırda GSR"),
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
ax.text(5.0, 0.66, "yeni öneriler", ha="center", va="center", fontsize=7.4, color=INK1,
        bbox=dict(fc=YUZEY, ec="none", pad=1.2))
ax.text(5.0, 0.02, "Beklenen iyileşme 2 puanın altına inince durulur; kazanan koşulla büyük parti üretilir.",
        ha="center", va="bottom", fontsize=7.4, color=INK2)
fig.savefig(BURA / "sekil4_dongu.png", facecolor=YUZEY, bbox_inches="tight", pad_inches=0.03)
plt.close(fig)
print("şekiller kaydedildi")
