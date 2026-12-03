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
- Destekleyici (yalnız öncül): A01, A06
- Yalnız aralık/sağlama: A02 (%60.07, TNBS), A03 (%63.07, TNBS), A05 (%92.5, TNBS)
- Not: Kendi veri dosyası yok (KerMA_L_satirlari.csv); L satırı kullanılmadı.
- Not: Q veri dosyası yok (KerMA_Q_satirlari.csv); Q satırı kullanılmadı.
- Not: A04 öncülden çıkarıldı: derece doğrulanamadı: Jiang 2026 %80 değerini Bedir 2024'e dayandırıyor, Bedir 2024 ise KerMA derecesi bildirmiyor (%80/%85, Hoch ve ark.'nın jelatin sonucunun alıntısı).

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

KerMA öncülü (destekleyici: A01, A06): Dmax = 88.2 ± 22.2, K = 0.110 mL/g (log K ± 0.75), n = 1.04 ± 0.37, τ = 0.25 sa (log τ ± 0.80), c = 0.59 ± 0.26.
A01'in tepkime süresi bilinmediği için öncülde A01'e süre çarpanı uygulanmadı (plato sayıldı); A06 KB tamponunda olmadığı için süre çarpanı yalnız KB satırlarına uygulanır.
Örtük keratin/jelatin(KB, TNBS) MAA oranı K_keratin / K_jelatin = 5.3 kat (PDF B2/K16: ~6 kat).

## 3. GSR hiperparametreleri

- S3 görev GSR'si (girdiler: log_ml_g, sicaklik_c, ekleme_hizi_ml_dk, karistirma_rpm): genlik 4.44, gürültü SD 1.18, uzunluklar log_ml_g 0.05, sicaklik_c 3, ekleme_hizi_ml_dk 5.22, karistirma_rpm 337
- KerMA artık genliği: 4.44 puan; σ_parti = 5.00 (öncül değer 5.0 (K8); tekrar parti verisi yok); sabit (eğitim satırı 0 < 10); S3 aktarımı + alan bilgisi
- KerMA uzunluk ölçekleri: log_ml_g = 0.3 (S3'ten aktarıldı (0.05, [0.3, 3.0] aralığına kırpıldı)); ph = 1 (alan bilgisi (VARSAYIM)); kod_B = 1 (alan bilgisi (VARSAYIM)); kod_P = 1 (alan bilgisi (VARSAYIM)); kod_S = 1 (alan bilgisi (VARSAYIM)); sicaklik_c = 15 (alan bilgisi (VARSAYIM)); sure_saat = 3 (alan bilgisi (VARSAYIM)); protein_yuzde = 5 (alan bilgisi (VARSAYIM)); asit_yuku_orani = 1 (alan bilgisi (VARSAYIM))

## 4. Birini dışarıda bırak doğrulaması

| model | n | RMSE | MAE | ortalama mutlak z | %95 kapsama |
|---|---|---|---|---|---|
| S3 jelatin/DPBS/NMR | 24 | 3.56 | 2.55 | 1.08 | 0.79 |

İyi kalibre edilmiş bir modelde ortalama mutlak z ≈ 0,8 ve %95 kapsama ≈ 0,95 olur.

S3 karşılaştırma: yalnız Hill RMSE 4.54, sabit ortalama RMSE 16.12.

KerMA öncül sağlaması yapılamadı: destekleyici satır 2 (< 3). Öncülün doğruluğu ancak kendi deney sonuçlarınızla sınanabilir.

KerMA GSR'si için LOO yapılamadı: eğitim satırı 0 (< 3).

## 4b. Aşama B: basma modülü (kriter Q1, eğitim Q2)

- H-2 kriteri Q1 testinde (GelMA/KerMA 32/8, H04 koşulları): tahmini modül 90 kPa (log-SD 0.51); P(E_Q1 ≥ 15 kPa) = 0.9998 (sağlanıyor, eşik 0.9).
  Dayanak: H04 tek ölçümü (90 ± 10 kPa; KerMA derecesi bilinmiyor) + VARSAYIM log-SD 0.5; Q1 verisi yok. Q1'de KerMA polimerin yalnız %20'si olduğundan bu olasılık koşuldan bağımsız alınmıştır.
- Q2 GSR'si kurulmadı: dereceye bağlanmış Q2 satırı 0 < 8 (Bölüm 13: o zamana kadar kural tabanlı, K18-K20).

## 5. D1-D6 tahminleri

| koşul | MAA mL/g | pH kod | μ % | σ ortalama | σ parti | %95 alt | %95 üst | P(≥55) | P(E_Q1≥15) | güven: P(ikisi) | μ−1,645σ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| D1 | 0.20 | B | 57.03 | 7.13 | 8.71 | 39.96 | 74.11 | %59.2 | %100.0 | %59.2 | 42.71 |
| D2 | 0.20 | P | 57.49 | 7.06 | 8.65 | 40.53 | 74.45 | %61.3 | %100.0 | %61.3 | 43.25 |
| D3 | 0.40 | B | 65.27 | 7.07 | 8.66 | 48.29 | 82.25 | %88.2 | %100.0 | %88.2 | 51.02 |
| D4 | 0.40 | P | 70.04 | 8.04 | 9.47 | 51.49 | 88.60 | %94.4 | %100.0 | %94.4 | 54.47 |
| D5 | 0.60 | B | 68.52 | 8.00 | 9.43 | 50.04 | 87.01 | %92.4 | %100.0 | %92.4 | 53.01 |
| D6 | 0.60 | P | 75.39 | 10.66 | 11.77 | 52.32 | 98.47 | %95.8 | %100.0 | %95.8 | 56.02 |

σ ortalama: koşulun gerçek ortalamasının belirsizliği. σ parti: tek bir yeni partinin belirsizliği (H-1 parti başına sağlanmalı, bu yüzden P(≥55) σ parti ile hesaplanır). Güven = P(ikisi) = P(≥55) × P(E_Q1≥15): bir partinin iki kriteri birlikte sağlama olasılığı.

KerMA eğitim satırı olmadığından tahminler öncüle dayanır: MAA miktarı (doygunluk eğrisi), süre (τ kinetiği) ve pH kontrolü × asit yükü (c) literatürden; sıcaklığın ortalama etkisi sıfır kabul edilir, yalnız belirsizliğe katkı yapar. pH değeri ve keratin derişiminin etkisi bilinmiyor.

## 6. En güvenilir 5 koşul (Bölüm 1 optimumu)

Arama: reaktif_ml_g, ph_kontrol_kod, sicaklik_c, sure_saat değişiyor; diğerleri referansta sabit. Sıralama: P(≥55) ≥ 0.95 ve P(E_Q1≥15) ≥ 0.9 olanlar içinde en az MAA, en kısa süre.

| MAA mL/g | pH kod | pH | T °C | t sa | keratin % | μ % | σ ortalama | σ parti | %95 alt | %95 üst | P(≥55) | P(E_Q1≥15) | güven: P(ikisi) | uygun |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.44 | P | 9.00 | 50.00 | 2.00 | 5.00 | 71.47 | 8.62 | 9.97 | 51.93 | 91.01 | %95.1 | %100.0 | %95.1 | True |
| 0.49 | P | 9.00 | 50.00 | 2.00 | 5.00 | 72.83 | 9.26 | 10.52 | 52.20 | 93.45 | %95.5 | %100.0 | %95.5 | True |
| 0.54 | P | 9.00 | 50.00 | 2.00 | 5.00 | 74.07 | 9.91 | 11.10 | 52.32 | 95.83 | %95.7 | %100.0 | %95.7 | True |
| 0.59 | P | 9.00 | 50.00 | 2.00 | 5.00 | 75.25 | 10.59 | 11.71 | 52.30 | 98.20 | %95.8 | %100.0 | %95.8 | True |
| 0.66 | P | 9.00 | 50.00 | 2.00 | 5.00 | 76.35 | 11.27 | 12.33 | 52.18 | 100.52 | %95.8 | %100.0 | %95.8 | True |

## 7. Sonraki 3 deney (kısıtlı EI, kriging believer)

Amaç: kısıtı sağlayan en az MAA. Edinim = göreli MAA tasarrufu × P(≥55) × P(E_Q1≥15). Başlangıç referansı MAA* = 0.442 mL/g (model tahmini (gözlenmiş uygun koşul yok)). Aşama B: P(E_Q1 ≥ 15 kPa) = 0.9998 (sağlanıyor, eşik 0.9).

| sıra | MAA mL/g | pH kod | pH | T °C | t sa | keratin % | μ % | σ ortalama | σ parti | %95 alt | %95 üst | P(≥55) | P(E_Q1≥15) | güven: P(ikisi) | MAA tasarrufu | edinim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.221 | P | 9.000 | 50.000 | 4.000 | 5.000 | 59.540 | 6.792 | 8.434 | 43.009 | 76.071 | %70.5 | %100.0 | %70.5 | 0.500 | 0.352 |
| 2 | 0.244 | P | 9.000 | 50.000 | 4.000 | 5.000 | 61.501 | 6.654 | 8.324 | 45.187 | 77.816 | %78.3 | %100.0 | %78.2 | 0.448 | 0.376 |
| 3 | 0.200 | P | 9.000 | 50.000 | 4.000 | 5.000 | 57.488 | 7.061 | 8.652 | 40.529 | 74.447 | %61.3 | %100.0 | %61.3 | 0.548 | 0.355 |

μ, σ ve P sütunları asıl modelden; edinim ise seçim anındaki (önceki seçimlerin sahte gözlemlerini içeren) modelden hesaplanmıştır.

Bu öneriler bilinçli olarak sınıra yakındır: amaç, %55'i güvenle sağlayan en düşük MAA miktarını öğrenmektir. Güvenli seçenekler 6. bölümdedir.

## 8. Varsayımlar ve sınırlar

- `VARSAYIM` işaretli değerler (kerma_model.py, bölüm 0) kaynakta yoktur; kendi verinizle güncellenmelidir.
- Öncül ortalama MAA miktarına, süreye (yalnız KB tamponunda) ve pH kontrolü × asit yüküne bağlıdır; pH değeri, sıcaklık ve keratin derişiminin etkisi GSR artığına bırakılmıştır.
- A01 Akdağ'ın beş formülasyonunun en iyisidir (seçim yanlılığı); A06 doğrulanmamış. A04 öncülden çıkarıldı (derecesi doğrulanamadı); öncül yalnız iki KerMA noktasına dayanır.
- H-2 olasılığı Q1 verisi gelene kadar tek bir yayımlanmış ölçüme (H04) ve VARSAYIM log-SD 0.5 değerine dayanır.
- Şişme (H-3), bozunma (H-4) ve canlılık (H-5) henüz modellenmedi; Q satırlarında kaydedilmeleri yeterli.
