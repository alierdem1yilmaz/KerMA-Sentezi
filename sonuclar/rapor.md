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

## 2. Öncül (doygunluk eğrisi)

Jelatin görevlerinin ortak biçim parametresi n = 1.04 ± 0.19; aktarım belirsizliği eklenince ± 0.37.

| görev | satır | Dmax % | K (mL/g) | artık SD |
|---|---|---|---|---|
| S2 jelatin/KB/TNBS | 6 | 100.000 | 0.021 | 5.580 |
| S3 jelatin/DPBS/NMR | 24 | 75.383 | 0.171 | 4.456 |

KerMA öncülü (destekleyici: A01, A04, A06): Dmax = 95.1 ± 18.7, K = 0.136 mL/g (log K ± 0.55), n = 1.04 ± 0.37.
Örtük keratin/jelatin(KB, TNBS) MAA oranı K_keratin / K_jelatin = 6.6 kat (PDF B2/K16: ~6 kat).

## 3. GSR hiperparametreleri

- S3 görev GSR'si (girdiler: log_ml_g, sicaklik_c, ekleme_hizi_ml_dk, karistirma_rpm): genlik 4.44, gürültü SD 1.18, uzunluklar log_ml_g 0.05, sicaklik_c 3, ekleme_hizi_ml_dk 5.22, karistirma_rpm 337
- KerMA artık genliği: 4.44 puan; σ_parti = 5.00 (öncül değer 5.0 (K8); tekrar parti verisi yok); sabit (eğitim satırı 0 < 10); S3 aktarımı + alan bilgisi
- KerMA uzunluk ölçekleri: log_ml_g = 0.3 (S3'ten aktarıldı (0.05, [0.3, 3.0] aralığına kırpıldı)); ph = 1 (alan bilgisi (VARSAYIM)); kod_B = 1 (alan bilgisi (VARSAYIM)); kod_P = 1 (alan bilgisi (VARSAYIM)); kod_S = 1 (alan bilgisi (VARSAYIM)); sicaklik_c = 5 (S3'ten aktarıldı (3, [5.0, 50.0] aralığına kırpıldı)); sure_saat = 3 (alan bilgisi (VARSAYIM)); protein_yuzde = 5 (alan bilgisi (VARSAYIM)); asit_yuku_orani = 1 (alan bilgisi (VARSAYIM))

## 4. Birini dışarıda bırak doğrulaması

| model | n | RMSE | MAE | ortalama mutlak z | %95 kapsama |
|---|---|---|---|---|---|
| S3 jelatin/DPBS/NMR | 24 | 3.56 | 2.55 | 1.08 | 0.79 |
| KerMA öncülü (sağlama) | 3 | 4.22 | 4.20 | 0.24 | 1.00 |

İyi kalibre edilmiş bir modelde ortalama mutlak z ≈ 0,8 ve %95 kapsama ≈ 0,95 olur.

S3 karşılaştırma: yalnız Hill RMSE 4.54, sabit ortalama RMSE 16.12.

KerMA öncül sağlaması (her satır diğer ikisinden tahmin edildi):

| id | olcum | gercek | tahmin | sd |
|---|---|---|---|---|
| A01 | TNBS | 57.00 | 53.46 | 329.06 |
| A04 | NMR | 80.00 | 75.41 | 12.80 |
| A06 | NA | 75.00 | 79.46 | 12.48 |

KerMA GSR'si için LOO yapılamadı: eğitim satırı 0 (< 3).

## 4b. Aşama B: basma modülü (kriter Q1, eğitim Q2)

- H-2 kriteri Q1 testinde (GelMA/KerMA 32/8, H04 koşulları): tahmini modül 90 kPa (log-SD 0.51); P(E_Q1 ≥ 15 kPa) = 0.9998 (sağlanıyor, eşik 0.9).
  Dayanak: H04 tek ölçümü (90 ± 10 kPa; KerMA derecesi bilinmiyor) + VARSAYIM log-SD 0.5; Q1 verisi yok. Q1'de KerMA polimerin yalnız %20'si olduğundan bu olasılık koşuldan bağımsız alınmıştır.
- Q2 GSR'si kurulmadı: dereceye bağlanmış Q2 satırı 0 < 8 (Bölüm 13: o zamana kadar kural tabanlı, K18-K20).

## 5. D1-D6 tahminleri

| koşul | MAA mL/g | pH kod | μ % | σ ortalama | σ parti | %95 alt | %95 üst | P(≥55) | P(E_Q1≥15) | P(ikisi) | güven | μ−1,645σ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D1 | 0.20 | B | 56.97 | 7.14 | 8.71 | 39.89 | 74.05 | 0.59 | 1.00 | 0.59 | düşük | 42.63 |
| D2 | 0.20 | P | 56.97 | 7.14 | 8.71 | 39.89 | 74.05 | 0.59 | 1.00 | 0.59 | düşük | 42.63 |
| D3 | 0.40 | B | 71.78 | 6.18 | 7.95 | 56.20 | 87.37 | 0.98 | 1.00 | 0.98 | yüksek | 58.70 |
| D4 | 0.40 | P | 71.78 | 6.18 | 7.95 | 56.20 | 87.37 | 0.98 | 1.00 | 0.98 | yüksek | 58.70 |
| D5 | 0.60 | B | 78.41 | 7.24 | 8.80 | 61.17 | 95.65 | 1.00 | 1.00 | 1.00 | yüksek | 63.94 |
| D6 | 0.60 | P | 78.41 | 7.24 | 8.80 | 61.17 | 95.65 | 1.00 | 1.00 | 1.00 | yüksek | 63.94 |

σ ortalama: koşulun gerçek ortalamasının belirsizliği. σ parti: tek bir yeni partinin belirsizliği (H-1 parti başına sağlanmalı, bu yüzden P(≥55) σ parti ile hesaplanır). P(ikisi) = P(≥55) × P(E_Q1≥15). Güven: yüksek ≥ 0,95; orta 0,80-0,95; düşük < 0,80.

Eğitim satırı olmadığından tahminler yalnız MAA miktarına (öncül eğri) bağlıdır; pH kontrol biçimi, pH, sıcaklık, süre ve keratin derişiminin etkisini model henüz bilmiyor. Bu yüzden örneğin D1 ile D2 aynı çıkar; farkı ancak deney gösterecek.

## 6. En güvenilir 5 koşul (Bölüm 1 optimumu)

Arama: reaktif_ml_g, ph_kontrol_kod değişiyor; diğerleri referansta sabit. Sıralama: P(≥55) ≥ 0.95 ve P(E_Q1≥15) ≥ 0.9 olanlar içinde en az MAA, en kısa süre.

| MAA mL/g | pH kod | pH | T °C | t sa | keratin % | μ % | σ ortalama | σ parti | %95 alt | %95 üst | P(≥55) | P(E_Q1≥15) | P(ikisi) | güven | uygun |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.36 | B | 9.00 | 50.00 | 3.00 | 5.00 | 69.90 | 6.12 | 7.90 | 54.41 | 85.39 | 0.97 | 1.00 | 0.97 | yüksek | True |
| 0.40 | B | 9.00 | 50.00 | 3.00 | 5.00 | 71.78 | 6.18 | 7.95 | 56.20 | 87.37 | 0.98 | 1.00 | 0.98 | yüksek | True |
| 0.44 | B | 9.00 | 50.00 | 3.00 | 5.00 | 73.56 | 6.33 | 8.07 | 57.75 | 89.37 | 0.99 | 1.00 | 0.99 | yüksek | True |
| 0.49 | B | 9.00 | 50.00 | 3.00 | 5.00 | 75.24 | 6.55 | 8.24 | 59.08 | 91.39 | 0.99 | 1.00 | 0.99 | yüksek | True |
| 0.54 | B | 9.00 | 50.00 | 3.00 | 5.00 | 76.79 | 6.84 | 8.48 | 60.17 | 93.40 | 0.99 | 1.00 | 0.99 | yüksek | True |

## 7. Sonraki 3 deney (kısıtlı EI, kriging believer)

Amaç: kısıtı sağlayan en az MAA. Edinim = göreli MAA tasarrufu × P(≥55) × P(E_Q1≥15). Başlangıç referansı MAA* = 0.362 mL/g (model tahmini (gözlenmiş uygun koşul yok)). Aşama B: P(E_Q1 ≥ 15 kPa) = 0.9998 (sağlanıyor, eşik 0.9).

| sıra | MAA mL/g | pH kod | pH | T °C | t sa | keratin % | μ % | σ ortalama | σ parti | %95 alt | %95 üst | P(≥55) | P(E_Q1≥15) | P(ikisi) | güven | MAA tasarrufu | edinim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.221 | B | 9.000 | 50.000 | 3.000 | 5.000 | 59.320 | 6.844 | 8.476 | 42.708 | 75.933 | 0.695 | 1.000 | 0.695 | düşük | 0.390 | 0.271 |
| 2 | 0.221 | P | 9.000 | 50.000 | 3.000 | 5.000 | 59.320 | 6.844 | 8.476 | 42.708 | 75.933 | 0.695 | 1.000 | 0.695 | düşük | 0.390 | 0.279 |
| 3 | 0.244 | B | 9.000 | 50.000 | 3.000 | 5.000 | 61.594 | 6.588 | 8.270 | 45.384 | 77.803 | 0.787 | 1.000 | 0.787 | düşük | 0.326 | 0.277 |

μ, σ ve P sütunları asıl modelden; edinim ise seçim anındaki (önceki seçimlerin sahte gözlemlerini içeren) modelden hesaplanmıştır.

Bu öneriler bilinçli olarak sınıra yakındır: amaç, %55'i güvenle sağlayan en düşük MAA miktarını öğrenmektir. Güvenli seçenekler 6. bölümdedir.

## 8. Varsayımlar ve sınırlar

- `VARSAYIM` işaretli değerler (kerma_model.py, bölüm 0) kaynakta yoktur; kendi verinizle güncellenmelidir.
- Öncül ortalama yalnız MAA miktarına bağlıdır; diğer koşulların etkisi GSR artığına bırakılmıştır.
- A01 Akdağ'ın beş formülasyonunun en iyisidir (seçim yanlılığı); A04 NMR, A06 doğrulanmamış.
- H-2 olasılığı Q1 verisi gelene kadar tek bir yayımlanmış ölçüme (H04) ve VARSAYIM log-SD 0.5 değerine dayanır.
- Şişme (H-3), bozunma (H-4) ve canlılık (H-5) henüz modellenmedi; Q satırlarında kaydedilmeleri yeterli.
