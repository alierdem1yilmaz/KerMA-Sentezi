# KerMA Sentez Optimizasyonu

Keratin metakrilat (KerMA) sentezinde koşul → metakrilasyon derecesi ilişkisini Gauss süreci
regresyonu (GSR) ile modelleyen ve proje kriterlerini karşılayacak koşulları öneren kod.
Model ve veri kuralları `KerMA_egitim_verisi_v3` belgesinin Bölüm 0, 1, 11 ve 13'üne dayanır.

## Kurulum

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Veri dosyaları `cikti/` klasöründe olmalıdır: `KerMA_sentez_v3.csv`, `KerMA_hidrojel_v3.csv`,
`KerMA_hedefler_v3.csv` (repoda mevcut).

## Çalıştırma

```bash
.venv/bin/python kerma_model.py                 # TNBS derecesi, ilk tur arama
.venv/bin/python kerma_model.py --yontem NMR    # NMR derecesi için ayrı model (K7)
.venv/bin/python kerma_model.py --aktif reaktif_ml_g,ph_kontrol_kod   # yalnız MAA ve pH kontrolü aranır
.venv/bin/python kerma_model.py --haric ""      # A04 dahil bütün destekleyici satırlarla (karşılaştırma)
```

Varsayılan aramada MAA miktarı, pH kontrol biçimi, sıcaklık ve süre değişir.

Çıktılar `sonuclar/` klasörüne yazılır:

| dosya | içerik |
|---|---|
| `rapor.md` | özet rapor |
| `d_plani_tahminleri.csv` | D1-D6 için μ ± σ, %95 aralık, P(derece ≥ 55) |
| `guvenilir_oneriler.csv` | Bölüm 1 optimumuna göre en güvenilir 5 koşul |
| `sonraki_deneyler.csv` | kısıtlı beklenen iyileşmeyle önerilen 3 deney |
| `loo_dogrulama.csv` | birini dışarıda bırak doğrulaması |
| `veri_kategorileri.csv` | her veri satırının kategorisi ve gerekçesi |
| `model_parametreleri.json` | öncül ve GSR hiperparametreleri |

## Sonuçlar belgesi

`Sonuçlar.pdf`: güncel 5 koşul ve bütün parametreleri, koşulların veri ve makalelere göre tartısı, beş kriterin
durumu, yünden KerMA'ya protokol, deney planı ve Bayesçi optimizasyon döngüsü. Araştırmacılar için yazıldı.
Yeniden üretmek için `belgeler/sonuclar_pdf/` içinde sırayla: `sonuc_verileri.py` ve `sekiller.py` (proje
ortamı; matplotlib), sonra `sonuclar_pdf.py` (reportlab kurulu bir Python). Metin bu sürümün sonuçlarına göre
yazıldı; yeni deney verisinden sonra metin de gözden geçirilmeli.

## Kendi deney verisini ekleme (L satırları)

**Laboratuvar kaydı için:** `kendi_veri/KerMA_deney_kayit.xlsx` (Excel veya Google E-Tablolar). Beş koşulun ve iki
isteğe bağlı ek koşulun bütün parametreleri, her koşul için 3 bağımsız sentez satırı, her gün 1 sahte sentez, TNBS
derecesinin otomatik hesabı, hidrojel (Q1/Q2) testleri, karar özeti ve modelin istediği L/Q satırları tek dosyada.
Dolu dosya Claude'a gönderildiğinde satırlar aşağıdaki CSV'lere aktarılır. Dosyayı yeniden üretmek ve formülleri
sınamak için `belgeler/deney_kayit/` (openpyxl ve formulas paketleri gerekir).

**4 koşullu tek sentezli plan için (Aralık 2026):** `kendi_veri/KerMA_4kosul_kayit.xlsx`. Daha sade; sayfalar deney
sırasını izler: Reçete (tartım, tampon, porsiyon başına MAA, keratin bütçesi), Sentez (başlangıç ve 6 porsiyon), Saflaştırma,
Ölçümler (NMR derecesi, FTIR, DSC), Hidrojel (Q1/Q2) ve kendiliğinden dolan Özet. Yeniden üretmek ve formülleri sınamak için
`belgeler/deney_kayit_4kosul/` (openpyxl ve formulas paketleri gerekir).

Elle CSV ile çalışmak isterseniz:

1. `kendi_veri/KerMA_L_sablon.csv` dosyasını `kendi_veri/KerMA_L_satirlari.csv` olarak kopyalayın.
2. Her bağımsız sentez partisi için bir satır ekleyin. TNBS ve NMR dereceleri ayrı sütunlardadır;
   ölçülmeyeni boş bırakın (boş değer asla doldurulmaz).
3. Başarısız denemeleri de yazın; satır silmeyin.
4. `.venv/bin/python kerma_model.py` komutunu yeniden çalıştırın.

### Hidrojel testleri (Q satırları)

`kendi_veri/KerMA_Q_sablon.csv` → `kendi_veri/KerMA_Q_satirlari.csv`. Her satırda `kerma_partisi`
sütunu ilgili L satırının `id`'sini, `test` sütunu `Q1` veya `Q2` değerini taşır.

- **Q1** (GelMA/KerMA 32/8, H04 koşulları): H-2 (≥ 15 kPa), H-3 (şişme %300-600), H-4 (7. gün kalan
  kütle ≥ %50) ve H-5 (canlılık ≥ %70) kriterlerinin değerlendirildiği test.
- **Q2** (yalnız KerMA %20, LAP %0,25, 405 nm, 12 mW/cm², 90 s): Aşama B modelinin eğitim verisi.
  En az 8 Q2 satırı olunca derece → basma modülü, şişme ve 7. gün kalan kütle GSR'leri kurulur.

Ölçülmeyen değeri boş bırakın; bir Q satırında yalnız ölçülen kriterler sayılır.

En az 10 L satırı olduğunda uzunluk ölçekleri ve genlik veriden öğrenilir. Aynı koşulda tekrarlanan
partiler parti SD'sini (σ ≈ 5 öncülü) günceller.

## Model

```
derece(x) = m(x) + f(x) + ε
m(x): Hill(x_etkin) · (1 − e^(−t/τ))   (mekanistik öncül)
      Hill = Dmax / (1 + (K / x)^n); biçim (n): jelatin S2 + S3; Dmax, K: A01, A06 (yalnız öncül;
      A04 derecesi doğrulanamadığı için çıkarıldı)
      τ: süre kinetiği (Shirahama 2016); x_etkin = x / (1 + c·max(asit yükü − 0,5, 0)) yalnız başta pH ayarında,
      c: Lee 2015 + MAR B01/B02 kalibrasyonu. Ayrıntı: literatur_taramasi.md
f(x): Matérn 5/2 ARD GSR (scikit-learn çekirdeği); ölçekler S3'ten aktarılır veya alan bilgisinden
ε   : parti gürültüsü σ ≈ 5 puan (K8)
```

Öncül parametrelerinin belirsizliği kovaryansa `J Σθ Jᵀ` olarak eklenir; veri geldikçe o da daralır.
Öneri, Bölüm 1 optimumuna göre kısıtlı beklenen iyileşmeyle yapılır: P(derece ≥ 55) ≥ 0,95 iken en az MAA.

### Beş kriter

| kod | kriter | eşik | öncelik | modeldeki rolü |
|---|---|---|---|---|
| H-1 | metakrilasyon derecesi | ≥ %55 (parti başına) | zorunlu | P(≥ 55) ≥ 0,95 (K15) ve ortalama ≥ %65; güvenin parçası |
| H-2 | basma modülü | ≥ 15 kPa, Q1 testinde | zorunlu | P(E_Q1 ≥ 15) ≥ 0,90; güvenin parçası |
| H-3 | şişme | %300-600, Q1 | ikincil | K20: ortalama derece %70-80 bandı sıralamada önce gelir |
| H-4 | bozunma | 7. gün kalan kütle ≥ %50, Q1 (ekip kararı) | ikincil | K20: derece ≥ %65, tercihen %70-80 |
| H-5 | hücre canlılığı | ≥ %70, Q1 | ikincil | K10: diyaliz ≥ 7 gün (12-14 kDa) sabit protokol |

Güven = P(H-1) × P(H-2). H-3, H-4 ve H-5'in Q1 sonuçları raporda "geçen / ölçülen" olarak izlenir;
en az 8 Q2 sonucu olunca derece → basma modülü, şişme ve kalan kütle GSR'leri kurulur (bilgi amaçlı).
H-4 şimdiye kadar Q1'de hiç sağlanmadı (H04: 5 günde %100 kütle kaybı); sentez buna yalnız dereceyi
yükselterek katkı yapabilir, ışık dozu ve formülasyon bu modelin dışındadır.

### Temkinli güven (stres testleri)

Model beş kötü senaryoda yeniden kurulur: keratin 4 kat yavaş tepkimeye girerse, parti farkı 7 puansa,
A06'ya daha az güvenilirse, eğri biçimi iki kat belirsizse, Q1 basma modülü iki kat değişkense.
Temkinli güven bu senaryolardaki (taban dahil) en düşük güvendir. En güvenilir koşullar listesinde
aynı MAA miktarında temkinli güveni en yüksek süre seçilir (1 puandan küçük farkta kısa süre).
Senaryo büyüklükleri `kerma_model.py` bölüm 0.7c'de (`STRES_TESTLERI`).

Kodda `VARSAYIM` diye işaretli değerler kaynakta yoktur; doğrulanmamış başlangıç değerleridir.

## Dört koşul seçimi (tek sentezli plan, Aralık 2026)

Ekip 4 Ocak'a kadar beş koşuldan dördünü birer kez (tek keratin partisi, koşul başına 0,625 g keratin + 12,5 mL tampon,
%5 a/h) deneyecek. Diyaliz 4 gün (su saat başı, 2-3 kat hacimde değişir; çıkış 23 Aralık), liyofilizasyondan çıkış
26 Aralık, derece ölçümü ¹H NMR (hedef 4 Ocak 2027).
`belgeler/tasarim_4kosul/tasarim_analizi.py` hangi dördünün seçileceğini ön-sonsal simülasyonla karşılaştırır: modelin
öncülünden 20 000 gerçek eğri, gerçek parti SD'si 2,5-8 (K8), her koşulda tek sentez, `KerMAGSR` güncellemesi, modelin öneri
kuralı ve önerinin gerçek eğriyle sınanması. Sonuç: uçlar (0,44 ve 0,66) kalmalı; 1, 2, 4 ve 5. koşullar seçildi.

```bash
.venv/bin/python belgeler/tasarim_4kosul/tasarim_analizi.py 20000 taban kapsamli   # senaryolar: taban, sigma5, sigma8, yavas
```

## MAA ekleme düzeni (denendi, doğrulanamadı)

`belgeler/ekleme_simulasyonu/`: MAA'nın porsiyonlu mu damla damla mı ekleneceğini pH ve hidroliz kinetiğiyle
karşılaştıran betik. **Sonuçları kullanılmıyor:** Akdağ 2026'nın bilinen %57'sini %1,2 tahmin ediyor (keratinin
tiyol tamponlaması ve CO₂ kaçışı modelde yok). Ayrıntı ve yine de geçerli olan iki sonuç: `belgeler/ekleme_simulasyonu/NOT.md`.

## Araştırma raporu (TÜBİTAK proje raporu için kaynak belge)

`Araştırma raporu - KerMA sentezi ve keratin ekstraksiyonu optimizasyonu.pdf` (repo kökü): üç modelin
kuruluşu, deney öncesi öneriler, kısıtlar nedeniyle yapılan uyarlamalar, 20 Aralık 2026 sentezi, pH ve tampon
analizleri, 19 şekil, yapay zekâ beyan taslağı ve ekip katkı tablosu. `Sonuçlar.pdf` ve keratin PDF'i deney
öncesi hâlleriyle durur; bu belge onların yerine geçmez.

```bash
.venv/bin/python belgeler/tubitak_rapor/rapor_uret.py     # girdiler → modeller → şekiller → PDF (~1 dk)
```

**Ölçüm sonuçlarını girmek için:** `kendi_veri/rapor_girdileri.xlsx` doldurulur (NMR dereceleri ve eksik
ekstraksiyon bilgileri; ölçülmeyen hücre boş bırakılır), sonra `girdileri_isle.py` → `kerma_model.py --yontem NMR`
→ `rapor_uret.py`. Şekil 18-19 ölçülen değerlerle, bölüm 5.4 otomatik yorumla dolar. Ayrıntı:
`belgeler/tubitak_rapor/README.md`.

## İkinci model: koyun yününden keratin ekstraksiyon verimi

KerMA optimizasyonu tek keratin partisiyle yapılmalı. Bunun için `keratin_model.py`, yünden en yüksek saf keratin
verimini veren ekstraksiyon koşulunu arar. Verim = (liyofilize kütle × protein oranı) ÷ yıkanmış kuru yün × 100.
Yöntemler (ekip kararı): üre + SDS + 2-ME (Akdağ 2026) ve üre + L-sistein (Wang 2016 / Bedir 2024).

```bash
.venv/bin/python keratin_model.py                       # → sonuclar_keratin/
.venv/bin/python belgeler/keratin_pdf/sekiller.py       # şekiller (matplotlib)
python belgeler/keratin_pdf/keratin_pdf.py              # reportlab kurulu bir python ile → PDF
```

- **Model:** Bayesçi mekanistik verim modeli. Kimyaya dayalı tek denklem: indirgeme tamlığı × Arrhenius çözünme
  kinetiği × uzun ısıtma kaybı × diyaliz geri kazanımı × SDS etkisi. 11 parametrenin öncülleri literatürden gelir.
  Laboratuvarlar arası sapma ayrı tutulur. Öğrenme: uyarlamalı önem örneklemesi.
- **Veri:** `keratin_veri/ekstraksiyon_literatur.csv`. 7 gözlem eğitimde (6 yayın + laboratuvarın 7 Aralık 2026
  yanıtı: Akdağ'ın %65'i kuru toz ÷ yıkanmış kuru yün, ~16 sa; yün tamamen çözünüyor), 12 çalışma yalnız
  karşılaştırmada; her satırda kaynak, DOI, okuma türü ve modele girmeme nedeni yazılı.
- **Kısıtlar:** T ≤ 75 °C; süre ≤ 24 sa; üre maruziyeti (üre M × 70 °C'ye eşdeğer saat, Ea 127 kJ/mol) ≤ Akdağ
  tarifi (4,5 M × 16 sa = 72); indirgen literatürde sınanmış dozun altına inmez.
- **Kendi verileriniz:** `kendi_veri/keratin_ekstraksiyon_kayit.csv` (şablon: `keratin_ekstraksiyon_sablon.csv`).
  ≥ 4 satırda bir GSR katmanı eklenir ve sonraki deneyleri beklenen iyileşme seçer (`sonraki_deneyler.csv`).
- **Belge:** `Sonuçlar-maksimum verimde keratin elde etme koyun yününden.pdf` (repo kökü).
