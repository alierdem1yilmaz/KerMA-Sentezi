# Keratin ekstraksiyonu: model raporu

Eğitim satırı 6 (kendi kaydınız 0); önem örneklemesi etkin örnek sayısı 17614. Verim = saf kuru keratin / yıkanmış kuru yün. Tahminler laboratuvarınız (MAR) içindir; laboratuvar sapması b_MAR = 1,7 ± 4,9 puan.

## Önerilen ve referans koşullar

| Koşul | Yöntem | T °C | t sa | Üre M | İndirgen M | mL/g | SDS | Verim | P10 | P90 | P(≥%50) | Temkinli P | En zayıf senaryo | Karbamilasyon / Akdağ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Akdağ 2026 tarifi (referans) | 2ME | 70 | 48 | 4,50 | 0,41 | 30 | evet | 57,5 | 49,5 | 65,7 | %89 | %56 | Akdağ yok | 1,00 |
| Akdağ tarifi, 24 sa | 2ME | 70 | 24 | 4,50 | 0,41 | 30 | evet | 59,2 | 50,9 | 67,9 | %92 | %74 | Akdağ yok | 0,50 |
| Wang 2016 / Bedir 2024 tarifi | LCYS | 75 | 5 | 8,00 | 0,17 | 20 | hayır | 31,2 | 21,9 | 41,2 | %1 | %1 | yavaş çözünme | 0,35 |
| Wang tarifi + SDS | LCYS | 75 | 5 | 8,00 | 0,17 | 20 | evet | 53,0 | 43,6 | 62,9 | %64 | %44 | SDS fazlası yüksek | 0,35 |
| Trojanowska 2022 sistein | LCYS | 70 | 24 | 8,00 | 0,04 | 20 | evet | 54,5 | 46,2 | 63,7 | %75 | %49 | SDS fazlası yüksek | 0,89 |
| 2-ME, 70 °C 12 sa (süre testi) | 2ME | 70 | 12 | 7,00 | 0,60 | 20 | evet | 58,5 | 50,0 | 67,5 | %90 | %72 | SDS fazlası yüksek | 0,39 |
| Önerilen: 2-ME | 2ME | 65 | 24 | 7,00 | 0,60 | 20 | evet | 61,2 | 53,1 | 69,9 | %96 | %84 | SDS fazlası yüksek | 0,40 |
| Önerilen: L-sistein | LCYS | 65 | 24 | 8,00 | 0,17 | 20 | evet | 62,0 | 53,9 | 70,6 | %97 | %87 | SDS fazlası yüksek | 0,46 |
| Önerilen: L-sistein, SDS'siz | LCYS | 65 | 24 | 8,00 | 0,17 | 20 | hayır | 36,4 | 26,9 | 46,4 | %5 | %4 | Akdağ yok | 0,46 |

## Parametreler: öncül → sonsal (medyan [P10-P90])

| Parametre | Öncül | Sonsal | Daralma | Gerekçe |
|---|---|---|---|---|
| Dmax | 0.906 [0.847-0.948] | 0.892 [0.829-0.939] | -9% | Yünün ~%95'i keratin (Banasaz 2024); kütikül ve hücre zarı kısmı zor çözünür. DES ve alt kritik su %90-94 çözüyor (Okoro 2022, Verdnik 2021). |
| q | 0.81 [0.695-0.9] | 0.74 [0.656-0.831] | 15% | Çözünenin diyaliz + liyofilizasyondan geçen kesri. Zhang 2022: verim/çözünme = 56/67,8 = 0,83. |
| s0 | 0.554 [0.344-0.749] | 0.574 [0.458-0.69] | 43% | SDS'siz geri kazanım çarpanı. Trojanowska 2022: SDS verimi 'neredeyse iki katına' çıkardı. |
| rho0 | 2 [0.936-4.24] | 0.768 [0.522-1.02] | 85% | İndirgeme doygunluk ölçeği (tiyol / disülfit). Tiyol-disülfit değişimi en az 2:1 ister, dengeyi itmek için fazlası gerekir. |
| k70 | 0.202 [0.0729-0.544] | 0.22 [0.169-0.301] | 72% | 70 °C ve 8 M ürede çözünme hızı (1/sa); medyan 0,2 → %63 çözünme ~5 sa. |
| Ea | 70.1 [40.6-102] | 79.3 [65.2-96.7] | 48% | Çözünmenin aktivasyon enerjisi (kJ/mol). Yünün DTT ile indirgenmesi: difüzyon denetimli ~56, kimyasal denetimli ~105 kJ/mol (arama özeti). |
| beta_u | 0.802 [0.177-1.44] | 0.786 [0.166-1.41] | 1% | Üre derişiminin hıza etkisi, k ∝ (üre/8)^β. Üre lifi şişirir; Na2S ile etkisiz bulunmuş (Yalçın ve Top 2024), bu yüzden geniş tutuldu. |
| kd70 | 0.00295 [0.000823-0.0109] | 0.00268 [0.000906-0.00657] | 44% | Uzun ısıtmada geri kazanılabilir keratin kaybı (1/sa); medyan 0,003 → 48 sa'te ~%13. |
| Ea_d | 101 [75-125] | 100 [73.6-125] | -3% | Kayıp hızının aktivasyon enerjisi (peptit hidrolizi tipi). |
| f_sds | 0.0786 [0.0196-0.205] | 0.0563 [0.0149-0.14] | 32% | Keratine bağlı kalan SDS'nin tartıya katkısı (kesir). Denatüre proteinler 1,4 g/g'a kadar SDS bağlar (Reynolds ve Tanford 1970); diyaliz serbest SDS'yi uzaklaştırır, bağlıyı tam değil. |
| sig_lab | 5.27 [1.02-13] | 3.95 [0.762-9.98] | 23% | Laboratuvarlar ve yünler arası fark (puan). |

## Birini dışarıda bırak doğrulaması

| Kod | Kaynak | Gözlenen | Tahmin | P10 | P90 | z | %90 aralıkta |
|---|---|---|---|---|---|---|---|
| E01 | Akdağ ve ark. 2026 (MAR) | 65,00 | 54,79 | 38,65 | 69,97 | 0,80 | True |
| E02 | Trojanowska ve ark. 2022 | 56,00 | 46,15 | 34,45 | 58,01 | 1,09 | True |
| E03 | Trojanowska ve ark. 2022 | 29,00 | 28,45 | 15,28 | 41,26 | 0,05 | True |
| E05 | Ramya ve ark. 2020 | 26,20 | 33,79 | 13,64 | 56,26 | -0,46 | True |
| E07 | Wang ve ark. 2016 | 72,00 | 57,34 | 33,00 | 81,83 | 0,78 | True |

## Stres testleri

| Senaryo | Koşul | Verim | P(≥%50) |
|---|---|---|---|
| Yamauchi dahil | Akdağ 2026 tarifi (referans) | 58,0 | %89 |
| Yamauchi dahil | Akdağ tarifi, 24 sa | 60,4 | %94 |
| Yamauchi dahil | Wang 2016 / Bedir 2024 tarifi | 32,3 | %2 |
| Yamauchi dahil | Wang tarifi + SDS | 54,1 | %67 |
| Yamauchi dahil | Trojanowska 2022 sistein | 55,4 | %76 |
| Yamauchi dahil | 2-ME, 70 °C 12 sa (süre testi) | 59,9 | %92 |
| Yamauchi dahil | Önerilen: 2-ME | 62,5 | %97 |
| Yamauchi dahil | Önerilen: L-sistein | 63,1 | %97 |
| Yamauchi dahil | Önerilen: L-sistein, SDS'siz | 37,6 | %7 |
| Akdağ çözünme | Akdağ 2026 tarifi (referans) | 40,6 | %24 |
| Akdağ çözünme | Akdağ tarifi, 24 sa | 43,5 | %30 |
| Akdağ çözünme | Wang 2016 / Bedir 2024 tarifi | 18,3 | %0 |
| Akdağ çözünme | Wang tarifi + SDS | 39,8 | %21 |
| Akdağ çözünme | Trojanowska 2022 sistein | 40,2 | %18 |
| Akdağ çözünme | 2-ME, 70 °C 12 sa (süre testi) | 44,2 | %32 |
| Akdağ çözünme | Önerilen: 2-ME | 46,4 | %40 |
| Akdağ çözünme | Önerilen: L-sistein | 47,3 | %43 |
| Akdağ çözünme | Önerilen: L-sistein, SDS'siz | 22,7 | %0 |
| Akdağ yok | Akdağ 2026 tarifi (referans) | 51,1 | %56 |
| Akdağ yok | Akdağ tarifi, 24 sa | 55,1 | %74 |
| Akdağ yok | Wang 2016 / Bedir 2024 tarifi | 29,1 | %2 |
| Akdağ yok | Wang tarifi + SDS | 50,7 | %54 |
| Akdağ yok | Trojanowska 2022 sistein | 51,3 | %57 |
| Akdağ yok | 2-ME, 70 °C 12 sa (süre testi) | 55,8 | %78 |
| Akdağ yok | Önerilen: 2-ME | 58,2 | %86 |
| Akdağ yok | Önerilen: L-sistein | 59,0 | %88 |
| Akdağ yok | Önerilen: L-sistein, SDS'siz | 33,8 | %4 |
| SDS fazlası yüksek | Akdağ 2026 tarifi (referans) | 52,2 | %63 |
| SDS fazlası yüksek | Akdağ tarifi, 24 sa | 54,6 | %76 |
| SDS fazlası yüksek | Wang 2016 / Bedir 2024 tarifi | 31,2 | %3 |
| SDS fazlası yüksek | Wang tarifi + SDS | 49,3 | %44 |
| SDS fazlası yüksek | Trojanowska 2022 sistein | 50,3 | %49 |
| SDS fazlası yüksek | 2-ME, 70 °C 12 sa (süre testi) | 54,3 | %72 |
| SDS fazlası yüksek | Önerilen: 2-ME | 56,7 | %84 |
| SDS fazlası yüksek | Önerilen: L-sistein | 57,5 | %87 |
| SDS fazlası yüksek | Önerilen: L-sistein, SDS'siz | 36,3 | %6 |
| yavaş çözünme | Akdağ 2026 tarifi (referans) | 57,9 | %89 |
| yavaş çözünme | Akdağ tarifi, 24 sa | 59,2 | %91 |
| yavaş çözünme | Wang 2016 / Bedir 2024 tarifi | 30,9 | %1 |
| yavaş çözünme | Wang tarifi + SDS | 52,1 | %60 |
| yavaş çözünme | Trojanowska 2022 sistein | 54,9 | %76 |
| yavaş çözünme | 2-ME, 70 °C 12 sa (süre testi) | 58,1 | %88 |
| yavaş çözünme | Önerilen: 2-ME | 61,1 | %95 |
| yavaş çözünme | Önerilen: L-sistein | 62,0 | %97 |
| yavaş çözünme | Önerilen: L-sistein, SDS'siz | 36,6 | %5 |
| kayıp ×3 | Akdağ 2026 tarifi (referans) | 56,0 | %82 |
| kayıp ×3 | Akdağ tarifi, 24 sa | 60,1 | %93 |
| kayıp ×3 | Wang 2016 / Bedir 2024 tarifi | 33,3 | %4 |
| kayıp ×3 | Wang tarifi + SDS | 55,3 | %73 |
| kayıp ×3 | Trojanowska 2022 sistein | 55,6 | %78 |
| kayıp ×3 | 2-ME, 70 °C 12 sa (süre testi) | 60,6 | %94 |
| kayıp ×3 | Önerilen: 2-ME | 63,0 | %97 |
| kayıp ×3 | Önerilen: L-sistein | 63,9 | %98 |
| kayıp ×3 | Önerilen: L-sistein, SDS'siz | 38,3 | %9 |
