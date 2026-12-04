# KerMA modeli (Aşama A + B): çalıştırma raporu

Hedef: **TNBS derecesi**. Zorunlu kriterler: H-1 (derece ≥ %55, P ≥ 0.95) ve H-2 (basma modülü ≥ 15 kPa, P ≥ 0.9); ikincil kriterler H-3, H-4, H-5 (bölüm 4b).

## 1. Veri kategorileri

| kategori | satır |
|---|---|
| destekleyici (öncül) | 2 |
| dışarıda | 21 |
| dışarıda (öncülden çıkarıldı) | 1 |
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

## 4b. Beş kriter (H-1…H-5) ve Aşama B (kriterler Q1'de, öğrenme Q2'de)

Bölüm 1: ilk aşamada H-1 ve H-2 zorunludur; güven = P(H-1) × P(H-2). H-3, H-4 ve H-5 ikincildir ve ilk 8-10 Q testine kadar kural tabanlı izlenir (Bölüm 13, K18-K20). Q1 = GelMA/KerMA 32/8 (H04 koşulları); Q2 = yalnız KerMA %20.

| kod | kriter | eşik | öncelik | modeldeki rolü | Q1 kanıtı | durum |
|---|---|---|---|---|---|---|
| H-1 | metakrilasyon derecesi | ≥ %55 | zorunlu | kısıt: P(≥55) ≥ 0.95 (parti başına, K15) ve ortalama ≥ %65 (K15, K20); güvenin parçası | Aşama A (sentez → derece) | koşula bağlı (bölüm 5-6) |
| H-2 | basma modülü | ≥ 15 kPa (Q1) | zorunlu | kısıt: P(E_Q1 ≥ 15) ≥ 0.9; güvenin parçası | H04 tek ölçümü (90 ± 10 kPa; KerMA derecesi bilinmiyor) + VARSAYIM log-SD 0.5; Q1 verisi yok | %99.98 (sağlanıyor) |
| H-3 | şişme | %300-600 (Q1) | ikincil | K20: ortalama derece %70-80 bandı sıralamada önce gelir (aşırı derece şişmeyi %300'ün altına iter); Q2 GSR'si ≥ 8 satırla | H04: 537.7 → geçer | 1/1 ölçüm geçti |
| H-4 | bozunma | 7. gün kalan kütle ≥ %50 (Q1) | ikincil | K20: ortalama derece ≥ %65, tercihen %70-80 (yüksek derece bozunmayı yavaşlatır); Q2 GSR'si ≥ 8 satırla | H04: PBS, 37 °C: 120 saatte %100 kütle kaybı → kalır | 0/1 ölçüm geçti |
| H-5 | hücre canlılığı | ≥ %70 (Q1) | ikincil | K10: diyaliz ≥ 7 gün (12-14 kDa) sabit protokol; sentez koşuluna bağlı değil | H04: 84.2 → geçer | 1/1 ölçüm geçti |

- H-2: tahmini Q1 modülü 90 kPa (log-SD 0.51); P(E_Q1 ≥ 15 kPa) = 0.9998 (sağlanıyor, eşik 0.9). Q1'de KerMA polimerin yalnız %20'si olduğundan bu olasılık koşuldan bağımsız alınmıştır.
- H-4 Q1'de şimdiye kadar hiç sağlanmadı. Sentez buna yalnız dereceyi %70-80 bandına taşıyarak katkı yapabilir; ışık dozu (K19), polimer derişimi ve kaplama gibi formülasyon değişkenleri bu modelin dışındadır.
- Q2 E (H-2) GSR'si kurulmadı: dereceye bağlanmış Q2 satırı 0 < 8.
- Q2 şişme (H-3) GSR'si kurulmadı: dereceye bağlanmış Q2 satırı 0 < 8.
- Q2 kalan kütle (H-4) GSR'si kurulmadı: dereceye bağlanmış Q2 satırı 0 < 8.

## 5. D1-D6 tahminleri

| koşul | MAA mL/g | pH kod | μ % | σ ortalama | σ parti | %95 alt | %95 üst | P(≥55) | P(E_Q1≥15) | güven | temkinli güven | P(%70-80) | en zayıf senaryo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D1 | 0.20 | B | 57.03 | 7.13 | 8.71 | 39.96 | 74.11 | %59.2 | %100.0 | %59.2 | %47.1 | %6.4 | yavaş tepkime |
| D2 | 0.20 | P | 57.49 | 7.06 | 8.65 | 40.53 | 74.45 | %61.3 | %100.0 | %61.3 | %48.6 | %6.9 | yavaş tepkime |
| D3 | 0.40 | B | 65.27 | 7.07 | 8.66 | 48.29 | 82.25 | %88.2 | %100.0 | %88.2 | %72.9 | %24.8 | yavaş tepkime |
| D4 | 0.40 | P | 70.04 | 8.04 | 9.47 | 51.49 | 88.60 | %94.4 | %100.0 | %94.4 | %82.3 | %35.5 | yavaş tepkime |
| D5 | 0.60 | B | 68.52 | 8.00 | 9.43 | 50.04 | 87.01 | %92.4 | %100.0 | %92.4 | %79.4 | %32.6 | yavaş tepkime |
| D6 | 0.60 | P | 75.39 | 10.66 | 11.77 | 52.32 | 98.47 | %95.8 | %100.0 | %95.8 | %87.4 | %32.9 | yavaş tepkime |

σ ortalama: koşulun gerçek ortalamasının belirsizliği. σ parti: tek bir yeni partinin belirsizliği (H-1 parti başına sağlanmalı, bu yüzden P(≥55) σ parti ile hesaplanır). Güven = P(≥55) × P(E_Q1≥15): bir partinin iki zorunlu kriteri birlikte sağlama olasılığı. Temkinli güven: bölüm 6b'deki stres testlerinde (taban dahil) en düşük güven. P(%70-80): bir partinin derecesinin K20 tercih bandına düşme olasılığı (H-3, H-4).

KerMA eğitim satırı olmadığından tahminler öncüle dayanır: MAA miktarı (doygunluk eğrisi), süre (τ kinetiği) ve pH kontrolü × asit yükü (c) literatürden; sıcaklığın ortalama etkisi sıfır kabul edilir, yalnız belirsizliğe katkı yapar. pH değeri ve keratin derişiminin etkisi bilinmiyor.

## 6. En güvenilir 5 koşul (Bölüm 1 optimumu, beş kriterle)

Arama: reaktif_ml_g, ph_kontrol_kod, sicaklik_c, sure_saat değişiyor; diğerleri referansta sabit. Uygunluk: P(≥55) ≥ 0.95 (H-1), P(E_Q1≥15) ≥ 0.9 (H-2) ve ortalama derece ≥ %65 (K15, K20). Sıralama: önce ortalaması %70-80 bandında olanlar (K20; H-3, H-4), sonra en az MAA; aynı MAA'da temkinli güveni en yüksek süre (1 puandan küçük farkta kısa süre), sonra referans protokole yakınlık. Sabit protokol: diyaliz 12-14 kDa, ≥ 7 gün (K10; H-5).

| MAA mL/g | pH kod | pH | T °C | t sa | keratin % | μ % | σ ortalama | σ parti | %95 alt | %95 üst | P(≥55) | P(E_Q1≥15) | güven | temkinli güven | P(%70-80) | en zayıf senaryo | uygun |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.44 | P | 9.00 | 50.00 | 4.00 | 5.00 | 71.50 | 8.63 | 9.97 | 51.96 | 91.04 | %95.1 | %100.0 | %95.1 | %88.1 | %36.3 | A06'ya az güven | evet |
| 0.49 | P | 9.00 | 50.00 | 4.00 | 5.00 | 72.85 | 9.26 | 10.52 | 52.23 | 93.47 | %95.5 | %100.0 | %95.5 | %88.1 | %35.8 | A06'ya az güven | evet |
| 0.54 | P | 9.00 | 50.00 | 4.00 | 5.00 | 74.10 | 9.91 | 11.10 | 52.34 | 95.85 | %95.7 | %100.0 | %95.7 | %87.9 | %34.7 | A06'ya az güven | evet |
| 0.59 | P | 9.00 | 50.00 | 4.00 | 5.00 | 75.28 | 10.59 | 11.71 | 52.32 | 98.23 | %95.8 | %100.0 | %95.8 | %87.7 | %33.1 | A06'ya az güven | evet |
| 0.66 | P | 9.00 | 50.00 | 3.00 | 5.00 | 76.38 | 11.27 | 12.33 | 52.20 | 100.55 | %95.8 | %100.0 | %95.8 | %87.5 | %31.3 | A06'ya az güven | evet |

## 6b. Stres testleri (temkinli güven)

Bilinmeyenler kötü çıkarsa güven ne olur? Her senaryo ayrı bir model kurar; büyüklükler VARSAYIM'dır (kerma_model.py, bölüm 0.7c).

- **yavaş tepkime:** keratin jelatinden 4 kat yavaş tepkimeye girer (τ 15 dk → 1 sa); keratinde süre ölçülmedi
- **parti farkı σ 7:** partiden partiye fark 5 yerine 7 puan (K8: KerMA tekrar SD'si 2,5-8)
- **A06'ya az güven:** A06'nın ek sapması 8 → 15 puan (doğrulanmamış, PBS, ölçüm yöntemi bilinmiyor)
- **eğri biçimi ×2:** jelatin → keratin eğri biçimi aktarım belirsizliği ±%30 → ±%60
- **basma değişkenliği ×2:** Q1 basma modülünün parti log-SD'si 0,5 → 1,0 (H-2)

| MAA mL/g | pH kod | t sa | taban | yavaş tepkime | parti farkı σ 7 | A06'ya az güven | eğri biçimi ×2 | basma değişkenliği ×2 | temkinli |
|---|---|---|---|---|---|---|---|---|---|
| 0.44 | P | 4.00 | %95.1 | %92.1 | %91.9 | %88.1 | %95.0 | %91.5 | %88.1 |
| 0.49 | P | 4.00 | %95.5 | %92.9 | %92.5 | %88.1 | %95.5 | %91.9 | %88.1 |
| 0.54 | P | 4.00 | %95.7 | %93.3 | %92.9 | %87.9 | %95.7 | %92.1 | %87.9 |
| 0.59 | P | 4.00 | %95.8 | %93.6 | %93.1 | %87.7 | %95.8 | %92.2 | %87.7 |
| 0.66 | P | 3.00 | %95.8 | %87.9 | %93.2 | %87.5 | %95.8 | %92.3 | %87.5 |

## 7. Sonraki 3 deney (kısıtlı EI, kriging believer)

Amaç: kısıtı sağlayan en az MAA. Edinim = göreli MAA tasarrufu × P(≥55) × P(E_Q1≥15) (Bölüm 13). Başlangıç referansı MAA* = 0.442 mL/g (model tahmini (gözlenmiş uygun koşul yok)). Aşama B: P(E_Q1 ≥ 15 kPa) = 0.9998 (sağlanıyor, eşik 0.9).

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
- H-3 ve H-4, Q verisi gelene kadar yalnız derece kuralıyla (K20) temsil edilir; H-5 saflaştırmaya bağlıdır (diyaliz ≥ 7 gün). Q1 kanıtı tek bir yayımlanmış hidrojele (H04) dayanır ve o hidrojeldeki KerMA'nın derecesi bilinmiyor.
- H-4 eşiği (7. gün kalan kütle ≥ %50) ekip kararıdır (2026-12-04).
