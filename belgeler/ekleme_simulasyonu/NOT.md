# MAA ekleme düzeni simülasyonu — denendi, DOĞRULANAMADI

**Durum: kullanmayın.** Bu betik 20 Aralık 2026'da, "MAA porsiyonlu mu yoksa damla damla mı eklenmeli?"
sorusunu yanıtlamak için yazıldı. Sonuçları güvenilir çıkmadı; burada yalnız kayıt olarak duruyor.

## Ne yapıyor

`kerma_model.py` ekleme düzenini görmez: yalnız toplam süreyi ve "pH korunuyor mu" bilgisini kullanır.
İki düzenin farkı pH'ın tepkime boyunca nasıl seyrettiğindedir. Bu betik onu açıkça hesaplar:

- **Tepkime:** MAA + keratin−NH₂ → KerMA + metakrilik asit (1 asit)
- **Hidroliz:** MAA + H₂O → 2 metakrilik asit (2 asit)
- pH her adımda karbonat tamponu + metakrilik asit + amin yük dengesinden çözülür (50 °C sabitleri).
- Tepkime hızı, aminin yüksüz (−NH₂) kesriyle orantılıdır; o da pH'a bağlıdır.
- `kh/k1` oranı, pH sabit tutulduğunda ana modelin Hill eğrisini vermesi için kalibre edilir (`R_kalibre`).

## Neden güvenilmiyor

Betik, Akdağ 2026'nın bilinen sonucunu (0,2 mL/g, pH yalnız başta ayarlı, %57) **%1,2** olarak tahmin
ediyor. Elli kat sapma var. Eksik olanlar:

1. **Keratinin kendi tamponlaması yok.** İndirgenerek çıkarılmış keratinde bol serbest tiyol (−SH) var;
   pKa'ları ~8,5, yani tam pH 9 bölgesinde tamponluyorlar. Karboksilatlar ve histidinler de katkı yapar.
   Modelde yalnız karbonat tamponu ve aminler var.
2. **CO₂ kaçışı yok.** Açık kapta 50 °C'de HCO₃⁻ + H⁺ → CO₂↑ tepkimesi protonu ortamdan uzaklaştırır.
   Model kapalı sistem varsayıyor, bu yüzden pH'ı gerçekte olduğundan hızlı düşürüyor.
3. **MAA hidroliz hızı ölçülmemiş** (`literatur_taramasi.md` bölüm 3). Geniş bir aralık tarandı
   (2-120 dk yarı ömür); sonuç hiçbirinde Akdağ'a oturmadı.
4. **Tiyollerin MAA ile yan tepkimesi yok.** Yu 2022 tiyolleri bloklamış; Akdağ bloklamamış.

## Yine de geçerli olan iki sonuç

Bunlar simülasyonun sayılarına değil, denklemlerin yapısına ve basit denge hesabına dayanır:

1. **pH sabit tutulduğu sürece ekleme düzeni dereceyi değiştirmez.** Hem metakrilasyon hem hidroliz
   MAA'ya göre birinci derecedendir; ikisinin oranı yalnız o andaki serbest amin derişimine bağlıdır,
   MAA derişimine değil. Bu yüzden `dM/dA = 1 + (k_h/k_1)/A` ve toplam dönüşüm, besleme programından
   bağımsız olarak yalnız toplam MAA, başlangıç amini ve seçiciliğe bağlıdır. **Sonuç: pH'ı en iyi
   tutabildiğiniz düzeni seçin.** Damla damla + sürekli pH izleme, 6 porsiyon + 6 düzeltmeden iyidir.
2. **0,25 M NaHCO₃ pH 9'da zayıf tampondur.** pH 9, iki pKa'nın (6,29 ve 10,17) ortasında kalır:

   | Eklenen asit | pH |
   |---|---|
   | 20 mM | 9,0 → 8,2 |
   | 35 mM | 9,0 → 7,5 |
   | 50 mM | 9,0 → 7,2 |

   MAA derişimi 148-222 mM'dir (Koşul 1 → Koşul 5). Her MAA molekülü amine eklenirse 1, suda
   hidroliz olursa 2 asit verdiği için **asit yükü 148-443 mM**, hidroliz ağır basarsa 295-443 mM'dir.
   Yani NaOH'u baştan sona vermeniz gerekir. pH 9,5'ten başlamak karbonat rezervini ~16 mM'den
   ~44 mM'ye çıkarır.

   Mutlak olarak: 12,5 mL'de 0,25 M NaHCO₃ = **3,1 mmol** bikarbonat; asit yükü Koşul 1'de
   1,8-3,7 mmol, Koşul 4'te 2,5-5,0 mmol. Yani toplam asit, elinizdeki bütün bikarbonata eşit
   ya da ondan fazla.

**21 Aralık 2026 düzeltmesi:** yukarıdaki tampon sayıları aktiflik düzeltmesi olmadan hesaplandı. 50 °C ve
I ≈ 0,3 M'de pKa2' ≈ 9,75 olur; CO₃²⁻ rezervi pH 9,0'da ~38 mM, 9,5'te ~90 mM'dir ve tablodaki düşüşler daha
küçüktür. Sonuç değişmez (asit yükü yine bütün tampondan büyük). Ayrıntı ve 20 Aralık NaOH kayıtlarıyla
doğrulama: `belgeler/sentez_2026-12-20/`.

## 20 Aralık 2026'da gözlenen (bu tahmini doğruluyor)

Dört sentezde de ekleme bitince NaOH kesildi ve 3 saatlik tepkime süresince pH kendi haline bırakıldı.
Sonuçta pH düştü: Koşul 2'de 3 saat sonunda 7,4'ün **altına** indi; Koşul 1 ise 8,36'da kaldı, çünkü
eklemenin ortasında yanlışlıkla pH 10,80'e çıkılmış ve kapta fazladan baz kalmıştı. Düşüşün nedeni
yukarıdaki iki madde: (a) tepkimemiş MAA tepkime süresince hidroliz olmaya devam edip asit üretir,
(b) pH 6,29 ile 10,17 arasında karbonatın tamponlaması zayıftır, bu yüzden bikarbonat tükenince pH
9 → 7 aralığından hızla kayar. Bir sonraki sentezde pH, ekleme bitince değil **tepkime boyunca**
izlenmeli.

## Düzeltilmek istenirse

Önce tiyol tamponlaması ve CO₂ kaçışı eklenmeli, sonra Akdağ 2026 (%57, pH kontrolsüz) ve
Lee 2015 (jelatin: pH kontrolsüz %76,24 / pH korunmuş %97,20) sonuçlarına birlikte oturtulmalı.
İkisini birden veremiyorsa model yine kullanılmamalı.

## Çalıştırma

```bash
.venv/bin/python -c "
import sys; sys.path.insert(0,'belgeler/ekleme_simulasyonu')
from ekleme_simulasyonu import *
p = dict(amin_mmol_g=0.4, ulasilabilir=0.882, maa_yari_omur_dk=15, R_mM=85, pKa_am=10.0,
         alt_esik=9.0, hedef_ph=9.4)
print(calistir(0.44, dict(tip='damla', sure_dk=15, kontrol_dk=1), 180, 9.5, p))
"
```
