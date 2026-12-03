# Literatür taraması: KerMA sentezinde süre, sıcaklık ve pH kontrolü

Tarih: 3 Aralık 2026. Amaç: KerMA modeline (kerma_model.py) sıcaklık, süre ve pH kontrolünün etkisini
literatürden öncül olarak eklemek. Sayısal bulgular `cikti/KerMA_literatur_v1.csv` dosyasındadır; model bu
dosyayı okur.

## 1. Modele giren bulgular

| konu | bulgu | kaynak | modelde kullanımı |
|---|---|---|---|
| Süre (KB, pH 9) | Derece 30 dakikaya kadar artar, 1 saatten sonra anlamlı fark yok. | Shirahama 2016 (Şekil 7A; değerler yalnız şekilde) | m(t) = m∞·(1 − e^(−t/τ)), τ öncülü medyan 0,25 sa; keratin için geniş belirsizlik (log-SD 0,8) |
| Süre (PBS, pH kontrolsüz) | %10 jelatin, 0,1 mL/g, 50 °C: 1 sa ~%30, 3 sa ~%60, 6 sa ~%75 (NMR) | Aljaber 2025 | Bilgi amaçlı: τ ≈ 2,1 sa. pH 7,4'te tepkime yavaş, KB/pH 9'da hızlı; süre etkisi tampona bağlı |
| Sıcaklık | KB 0,25 M, pH 9: 35-50 °C arasında anlamlı fark yok; 35 °C'de %96 | Shirahama 2016 (Şekil 6B) | Ortalama sıcaklıktan bağımsız; GSR uzunluk ölçeği 15 °C |
| Sıcaklık | 0,25 M KB + 4 M üre, pH 9, oda sıcaklığı, 1 sa, 0,1 mL/g: 8 jelatinde %73-91 (TNBS) | Grijalva Garces 2023 | Düşük sıcaklıkta da yüksek derece; sıcaklığın etkisinin küçük olduğunu destekler |
| Sıcaklık üst sınırı | 60 °C üstünde zincir bozunması riski (jelatin, yün) | Zhu 2019; yün patent literatürü | Arama 40-55 °C |
| pH kontrolü | 0,1 mL/g, 50 °C, 3 sa, 6 porsiyon: KB pH ayarsız %76,24 ± 0,54 → her porsiyonda pH 9'a ayar %97,20 ± 0,28; PBS %51,81 → %80,35 (TNBS) | Lee 2015 (Tablo 1) | Asit yükü tamponu aşınca yalnız başta pH ayarı (B) MAA'nın etkin miktarını düşürür: η = 1/(1 + c·(asit yükü − 0,5)) |
| pH korunmuş ideal eğri | KB, pH 9 ayarlı: 0,0125 → %22,3; 0,1 mL/g → %97,2 (ara noktalar %36,2 ve %66,0; besleme oranları çıkarım) | Lee 2015 | c kalibrasyonu: MAR B01 (asit yükü 1,34) ve B02 (2,69) ile c = 0,59; B03 sağlaması %95,8 tahmin, %95,75 gerçek |

## 2. Veri doğrulama bulguları (önemli)

1. **Bedir 2024'te KerMA derecesi yok.** Makaledeki "%80 (TNBS), %85 (NMR), 1:2 oranı" ifadesi
   Hoch ve ark.'nın **jelatin** sonucunun alıntısıdır. PDF'teki "Bedir 2024: derece bildirilmemiş" notu doğrudur.
2. **Jiang 2026'daki KerMA ≈%80 (NMR) değeri kendi ölçümü olmayabilir.** Metin "methacryloyl substitution was
   ≈80% by 1H NMR [25]" diyor; [25] numaralı kaynak Bedir 2024'tür ve bu kaynakta KerMA derecesi yoktur.
   Değer büyük olasılıkla jelatin sonucunun yanlış aktarımıdır. **Ekip kararı (2026-12-03): A04 öncülden
   çıkarıldı.** Böylece en düşük güvenli MAA 0,33'ten 0,44 mL/g'ye yükseldi; öncül artık A01 ve A06'ya dayanıyor.
   Aynı makalenin GelMA ≈%73 değeri de ([24], Nichol 2010) alıntıdır (B15).
3. **Akdağ 2026:** Beş formülasyonun aralığı %49-63; derece keratin ve MAA derişimiyle artıyor. Diğer
   dört formülasyonun koşulları ek tablolarda, erişilemedi.

## 3. Bulunan ama kullanılmayan kaynaklar

| kaynak | neden kullanılmadı |
|---|---|
| Yue 2018 (insan saçı keratini, görünür ışık) | Tiyol-norbornen kimyası; metakrilasyon yok |
| Keratin-GMA biyomürekkebi (Fibers and Polymers 2025) | GMA reaktifi (MAA değil); DS %27,8 (NMR); tam metin erişilemedi |
| Yün kumaş açilasyonu (DMF içinde süksinik/glutarik anhidrit) | Katı lif ve organik çözücü; sulu KerMA sentezine aktarılamaz (65-80 °C ve 1-2 sa ile artış bildiriliyor) |
| Akış kimyası ile GelMA (RSC Appl Polym 2025) ve GelMA DoE+ML (ACS Omega) | Tam metne erişilemedi (403) |
| Metakrilik anhidrit hidroliz hızı | Ölçülmüş yarı ömür bulunamadı |

## 4. Açık sorular

- Keratinde süre ve sıcaklığın etkisini ölçen yayımlanmış çalışma bulunamadı. Bu etkiler jelatinden
  aktarılmıştır; ilk deneylerde (ör. aynı koşulda 1 sa ve 3 sa) doğrudan ölçülmesi modeli en çok iyileştirir.
- Lee 2015'in karbonat tamponu molaritesi ek dosyada; MAR B01 ile aynı sonucu vermesi 0,1 M olduğunu düşündürüyor.

## Kaynaklar

- Shirahama H, Lee BH, Tan LP, Cho N-J. Sci Rep 2016;6:31036. https://pmc.ncbi.nlm.nih.gov/articles/PMC4977492/
- Lee BH, Shirahama H, Cho N-J, Tan LP. RSC Adv 2015;5:106094-106097. https://doi.org/10.1039/C5RA22028A
- Aljaber MB, Alageel O, Chau DYS, Knowles JC. Gels 2025;11:945. https://discovery.ucl.ac.uk/id/eprint/10217893/
- Grijalva Garces D ve ark. 2023 (jelatin kaynağının GelMA sentezine etkisi). https://pmc.ncbi.nlm.nih.gov/articles/PMC10742808/
- Zhu M ve ark. Sci Rep 2019;9:6863. https://www.nature.com/articles/s41598-019-42186-x
- Bedir T ve ark. Nanomaterials 2024;14(7):563. https://pmc.ncbi.nlm.nih.gov/articles/PMC11013928/
- Jiang D ve ark. Materials Today Bio 2026;41:103791. https://pmc.ncbi.nlm.nih.gov/articles/PMC13756189/
- Akdag Z ve ark. Materials Letters 2026;405:139713. https://doi.org/10.1016/j.matlet.2025.139713
- Balters L, Reichl S. J Appl Biomater Funct Mater 2026. https://doi.org/10.1177/22808000261453778
- Yue K ve ark. Bioeng Transl Med 2018;3:37-48. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5773942/
- Keratin-based bioink (Fibers and Polymers 2025). https://link.springer.com/article/10.1007/s12221-025-01298-0
