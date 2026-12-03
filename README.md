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

## Kendi deney verisini ekleme (L satırları)

1. `kendi_veri/KerMA_L_sablon.csv` dosyasını `kendi_veri/KerMA_L_satirlari.csv` olarak kopyalayın.
2. Her bağımsız sentez partisi için bir satır ekleyin. TNBS ve NMR dereceleri ayrı sütunlardadır;
   ölçülmeyeni boş bırakın (boş değer asla doldurulmaz).
3. Başarısız denemeleri de yazın; satır silmeyin.
4. `.venv/bin/python kerma_model.py` komutunu yeniden çalıştırın.

### Hidrojel testleri (Q satırları)

`kendi_veri/KerMA_Q_sablon.csv` → `kendi_veri/KerMA_Q_satirlari.csv`. Her satırda `kerma_partisi`
sütunu ilgili L satırının `id`'sini, `test` sütunu `Q1` veya `Q2` değerini taşır.

- **Q1** (GelMA/KerMA 32/8, H04 koşulları): H-2 kriterinin (≥ 15 kPa) değerlendirildiği test.
- **Q2** (yalnız KerMA %20, LAP %0,25, 405 nm, 12 mW/cm², 90 s): Aşama B modelinin eğitim verisi.
  En az 8 Q2 satırı olunca derece → basma modülü GSR'si kurulur.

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

Kodda `VARSAYIM` diye işaretli değerler kaynakta yoktur; doğrulanmamış başlangıç değerleridir.
