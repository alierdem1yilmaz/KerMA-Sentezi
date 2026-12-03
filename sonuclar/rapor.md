# KerMA modeli (Aşama A + B): çalıştırma raporu

Hedef: **TNBS derecesi**; kriter H-1 ≥ %55; uygunluk eşiği P ≥ 0.95.

## 1. Veri kategorileri

| kategori | satır |
|---|---|
| destekleyici (öncül) | 3 |
| dışarıda | 21 |
| görev: S2 jelatin/KB/TNBS | 6 |
| görev: S3 jelatin/DPBS/NMR | 24 |
| yalnız aralık/sağlama | 3 |

- GSR eğitim satırı (KerMA): **0** → model şu an yalnız öncüle dayanıyor; L satırları geldikçe öğrenecek.
- Destekleyici (yalnız öncül): A01, A04, A06
- Yalnız aralık/sağlama: A02 (%60.07, TNBS), A03 (%63.07, TNBS), A05 (%92.5, TNBS)
- Not: Kendi veri dosyası yok (KerMA_L_satirlari.csv); L satırı kullanılmadı.
- Not: Q veri dosyası yok (KerMA_Q_satirlari.csv); Q satırı kullanılmadı.

## 2. Literatür öncülleri (süre, sıcaklık, pH kontrolü × asit yükü)

Kaynak tablo: `cikti/KerMA_literatur_v1.csv`; ayrıntılı tarama: `literatur_taramasi.md`.

- **Süre (KB tamponu):** m(t) = m∞·(1 − e^(−t/τ)); τ öncülü medyan 0.25 sa, log-SD 0.8 (Shirahama 2016: 30 dk'ya kadar artış, 1 sa sonra anlamlı fark yok).
  Karşılaştırma, PBS (pH kontrolsüz, Aljaber 2025): τ = 2.1 sa, plato %80. pH 7,4'te tepkime yavaştır; KB/pH 9'da hızlıdır. Bu yüzden süre etkisi tampona bağlıdır.
- **Sıcaklık:** KB'de 35-50 °C arasında anlamlı fark yok (Shirahama 2016), oda sıcaklığında 1 sa'te %77-91 (Grijalva 2023). Ortalama sıcaklıktan bağımsız; GSR uzunluk ölçeği 15 °C. 60 °C üstü zincir bozunması riski nedeniyle arama 40-55 °C.
- **pH kontrolü × asit yükü:** yalnız başta pH ayarında (B) x_etkin = x/(1 + c·max(asit yükü − 0.5, 0)); porsiyonlu ekleme + pH yeniden ayarında (P) kayıp yok. c = 0.59 ± 0.26 (aktarım belirsizliği dahil).

| satır | ölçüm | MAA mL/g | asit yükü | derece % | ideal eğride eşdeğer mL/g | η | c |
|---|---|---|---|---|---|---|---|
| B01 | NMR | 0.100 | 1.340 | 75.400 | 0.065 | 0.650 | 0.640 |
| B02 | NMR | 0.200 | 2.690 | 92.100 | 0.092 | 0.459 | 0.538 |

Sağlama (B03, asit yükü 0.54): η = 0.977 → tahmin %95.8, gerçek %95.75.

Lee 2015 Tablo 1 (jelatin, 0,1 mL/g, 50 °C, 3 sa, 6 porsiyon; TNBS): pH yeniden ayarının etkisi

| satır | tampon | pH kod | derece % | SD |
|---|---|---|---|---|
| LT01 | PBS | B | 51.81 | 0.16 |
| LT02 | PBS | P | 80.35 | 0.49 |
| LT03 | karbonat-bikarbonat | B | 76.24 | 0.54 |
| LT04 | karbonat-bikarbonat | P | 97.20 | 0.28 |

## 2b. Öncül (doygunluk eğrisi)

Jelatin görevlerinin ortak biçim parametresi n = 1.04 ± 0.19; aktarım belirsizliği eklenince ± 0.37.

| görev | satır | Dmax % | K (mL/g) | artık SD |
|---|---|---|---|---|
| S2 jelatin/KB/TNBS | 6 | 100.000 | 0.021 | 5.580 |
| S3 jelatin/DPBS/NMR | 24 | 75.383 | 0.171 | 4.456 |

KerMA öncülü (destekleyici: A01, A04, A06): Dmax = 95.5 ± 19.3, K = 0.134 mL/g (log K ± 0.55), n = 1.05 ± 0.37, τ = 0.25 sa (log τ ± 0.80), c = 0.58 ± 0.26.
A01'in tepkime süresi bilinmediği için öncülde A01'e süre çarpanı uygulanmadı (plato sayıldı); A06 KB tamponunda olmadığı için süre çarpanı yalnız KB satırlarına uygulanır.
Örtük keratin/jelatin(KB, TNBS) MAA oranı K_keratin / K_jelatin = 6.5 kat (PDF B2/K16: ~6 kat).

## 3. GSR hiperparametreleri

- S3 görev GSR'si (girdiler: log_ml_g, sicaklik_c, ekleme_hizi_ml_dk, karistirma_rpm): genlik 4.44, gürültü SD 1.18, uzunluklar log_ml_g 0.05, sicaklik_c 3, ekleme_hizi_ml_dk 5.22, karistirma_rpm 337
- KerMA artık genliği: 4.44 puan; σ_parti = 5.00 (öncül değer 5.0 (K8); tekrar parti verisi yok); sabit (eğitim satırı 0 < 10); S3 aktarımı + alan bilgisi
- KerMA uzunluk ölçekleri: log_ml_g = 0.3 (S3'ten aktarıldı (0.05, [0.3, 3.0] aralığına kırpıldı)); ph = 1 (alan bilgisi (VARSAYIM)); kod_B = 1 (alan bilgisi (VARSAYIM)); kod_P = 1 (alan bilgisi (VARSAYIM)); kod_S = 1 (alan bilgisi (VARSAYIM)); sicaklik_c = 15 (alan bilgisi (VARSAYIM)); sure_saat = 3 (alan bilgisi (VARSAYIM)); protein_yuzde = 5 (alan bilgisi (VARSAYIM)); asit_yuku_orani = 1 (alan bilgisi (VARSAYIM))

## 4. Birini dışarıda bırak doğrulaması

| model | n | RMSE | MAE | ortalama mutlak z | %95 kapsama |
|---|---|---|---|---|---|
| S3 jelatin/DPBS/NMR | 24 | 3.56 | 2.55 | 1.08 | 0.79 |
| KerMA öncülü (sağlama) | 3 | 12.46 | 10.42 | 0.31 | 1.00 |

İyi kalibre edilmiş bir modelde ortalama mutlak z ≈ 0,8 ve %95 kapsama ≈ 0,95 olur.

S3 karşılaştırma: yalnız Hill RMSE 4.54, sabit ortalama RMSE 16.12.

KerMA öncül sağlaması (her satır diğer ikisinden tahmin edildi):

| id | olcum | gercek | tahmin | sd |
|---|---|---|---|---|
| A01 | TNBS | 57.00 | 77.09 | 493.14 |
| A04 | NMR | 80.00 | 74.46 | 12.35 |
| A06 | NA | 75.00 | 80.63 | 12.79 |

KerMA GSR'si için LOO yapılamadı: eğitim satırı 0 (< 3).

## 4b. Aşama B: basma modülü (kriter Q1, eğitim Q2)

- H-2 kriteri Q1 testinde (GelMA/KerMA 32/8, H04 koşulları): tahmini modül 90 kPa (log-SD 0.51); P(E_Q1 ≥ 15 kPa) = 0.9998 (sağlanıyor, eşik 0.9).
  Dayanak: H04 tek ölçümü (90 ± 10 kPa; KerMA derecesi bilinmiyor) + VARSAYIM log-SD 0.5; Q1 verisi yok. Q1'de KerMA polimerin yalnız %20'si olduğundan bu olasılık koşuldan bağımsız alınmıştır.
- Q2 GSR'si kurulmadı: dereceye bağlanmış Q2 satırı 0 < 8 (Bölüm 13: o zamana kadar kural tabanlı, K18-K20).

## 5. D1-D6 tahminleri

| koşul | MAA mL/g | pH kod | μ % | σ ortalama | σ parti | %95 alt | %95 üst | P(≥55) | P(E_Q1≥15) | güven: P(ikisi) | μ−1,645σ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| D1 | 0.20 | B | 57.09 | 7.13 | 8.71 | 40.02 | 74.16 | %59.5 | %100.0 | %59.5 | 42.77 |
| D2 | 0.20 | P | 57.61 | 7.07 | 8.66 | 40.64 | 74.58 | %61.8 | %100.0 | %61.8 | 43.37 |
| D3 | 0.40 | B | 66.75 | 6.51 | 8.21 | 50.67 | 82.84 | %92.4 | %100.0 | %92.4 | 53.25 |
| D4 | 0.40 | P | 72.45 | 6.23 | 7.99 | 56.79 | 88.12 | %98.6 | %100.0 | %98.5 | 59.31 |
| D5 | 0.60 | B | 70.68 | 6.86 | 8.49 | 54.04 | 87.31 | %96.8 | %100.0 | %96.7 | 56.72 |
| D6 | 0.60 | P | 79.06 | 7.46 | 8.98 | 61.47 | 96.66 | %99.6 | %100.0 | %99.6 | 64.29 |

σ ortalama: koşulun gerçek ortalamasının belirsizliği. σ parti: tek bir yeni partinin belirsizliği (H-1 parti başına sağlanmalı, bu yüzden P(≥55) σ parti ile hesaplanır). Güven = P(ikisi) = P(≥55) × P(E_Q1≥15): bir partinin iki kriteri birlikte sağlama olasılığı.

KerMA eğitim satırı olmadığından tahminler öncüle dayanır: MAA miktarı (doygunluk eğrisi), süre (τ kinetiği) ve pH kontrolü × asit yükü (c) literatürden; sıcaklığın ortalama etkisi sıfır kabul edilir, yalnız belirsizliğe katkı yapar. pH değeri ve keratin derişiminin etkisi bilinmiyor.

## 6. En güvenilir 5 koşul (Bölüm 1 optimumu)

Arama: reaktif_ml_g, ph_kontrol_kod, sicaklik_c, sure_saat değişiyor; diğerleri referansta sabit. Sıralama: P(≥55) ≥ 0.95 ve P(E_Q1≥15) ≥ 0.9 olanlar içinde en az MAA, en kısa süre.

| MAA mL/g | pH kod | pH | T °C | t sa | keratin % | μ % | σ ortalama | σ parti | %95 alt | %95 üst | P(≥55) | P(E_Q1≥15) | güven: P(ikisi) | uygun |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.33 | P | 9.00 | 50.00 | 2.00 | 5.00 | 68.60 | 6.12 | 7.90 | 53.11 | 84.09 | %95.7 | %100.0 | %95.7 | True |
| 0.36 | P | 9.00 | 50.00 | 2.00 | 5.00 | 70.55 | 6.13 | 7.91 | 55.04 | 86.06 | %97.5 | %100.0 | %97.5 | True |
| 0.40 | P | 9.00 | 50.00 | 1.00 | 5.00 | 71.13 | 7.49 | 9.01 | 53.47 | 88.79 | %96.3 | %100.0 | %96.3 | True |
| 0.44 | P | 9.00 | 50.00 | 1.00 | 5.00 | 72.88 | 7.70 | 9.18 | 54.88 | 90.88 | %97.4 | %100.0 | %97.4 | True |
| 0.49 | P | 9.00 | 50.00 | 1.00 | 5.00 | 74.51 | 7.97 | 9.41 | 56.07 | 92.96 | %98.1 | %100.0 | %98.1 | True |

## 7. Sonraki 3 deney (kısıtlı EI, kriging believer)

Amaç: kısıtı sağlayan en az MAA. Edinim = göreli MAA tasarrufu × P(≥55) × P(E_Q1≥15). Başlangıç referansı MAA* = 0.328 mL/g (model tahmini (gözlenmiş uygun koşul yok)). Aşama B: P(E_Q1 ≥ 15 kPa) = 0.9998 (sağlanıyor, eşik 0.9).

| sıra | MAA mL/g | pH kod | pH | T °C | t sa | keratin % | μ % | σ ortalama | σ parti | %95 alt | %95 üst | P(≥55) | P(E_Q1≥15) | güven: P(ikisi) | MAA tasarrufu | edinim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.200 | P | 9.000 | 50.000 | 4.000 | 5.000 | 57.609 | 7.069 | 8.658 | 40.638 | 74.579 | %61.8 | %100.0 | %61.8 | 0.390 | 0.241 |
| 2 | 0.221 | P | 9.000 | 50.000 | 4.000 | 5.000 | 59.972 | 6.777 | 8.422 | 43.466 | 76.479 | %72.3 | %100.0 | %72.2 | 0.326 | 0.253 |
| 3 | 0.200 | B | 9.000 | 50.000 | 4.000 | 5.000 | 57.094 | 7.131 | 8.709 | 40.024 | 74.165 | %59.5 | %100.0 | %59.5 | 0.390 | 0.239 |

μ, σ ve P sütunları asıl modelden; edinim ise seçim anındaki (önceki seçimlerin sahte gözlemlerini içeren) modelden hesaplanmıştır.

Bu öneriler bilinçli olarak sınıra yakındır: amaç, %55'i güvenle sağlayan en düşük MAA miktarını öğrenmektir. Güvenli seçenekler 6. bölümdedir.

## 8. Varsayımlar ve sınırlar

- `VARSAYIM` işaretli değerler (kerma_model.py, bölüm 0) kaynakta yoktur; kendi verinizle güncellenmelidir.
- Öncül ortalama yalnız MAA miktarına bağlıdır; diğer koşulların etkisi GSR artığına bırakılmıştır.
- A01 Akdağ'ın beş formülasyonunun en iyisidir (seçim yanlılığı); A04 NMR, A06 doğrulanmamış.
- H-2 olasılığı Q1 verisi gelene kadar tek bir yayımlanmış ölçüme (H04) ve VARSAYIM log-SD 0.5 değerine dayanır.
- Şişme (H-3), bozunma (H-4) ve canlılık (H-5) henüz modellenmedi; Q satırlarında kaydedilmeleri yeterli.
