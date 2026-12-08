# Keratin ekstraksiyonu: model raporu

Eğitim satırı 7 (kendi kaydınız 0); önem örneklemesi etkin örnek sayısı 7419. Verim = saf kuru keratin / yıkanmış kuru yün. Tahminler laboratuvarınız (MAR) içindir; laboratuvar sapması b_MAR = 1,2 ± 3,7 puan.

## Önerilen ve referans koşullar

| Koşul | Yöntem | T °C | t sa | Üre M | İndirgen M | mL/g | SDS | Verim | P10 | P90 | P(≥%50) | Temkinli P | En zayıf senaryo | Karbamilasyon / Akdağ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Akdağ tarifi, 16 sa (şimdiki) | 2ME | 70 | 16 | 4,50 | 0,41 | 30 | evet | 59,9 | 53,6 | 66,0 | %98 | %65 | Akdağ yok | 1,00 |
| Akdağ tarifi, 48 sa (makaledeki) | 2ME | 70 | 48 | 4,50 | 0,41 | 30 | evet | 53,4 | 41,4 | 63,5 | %67 | %32 | SDS fazlası yüksek | 3,00 |
| Wang 2016 / Bedir 2024 tarifi | LCYS | 75 | 5 | 8,00 | 0,17 | 20 | hayır | 32,4 | 24,2 | 40,9 | %1 | %0 | yavaş çözünme | 1,05 |
| Wang tarifi + SDS | LCYS | 75 | 5 | 8,00 | 0,17 | 20 | evet | 55,6 | 47,9 | 63,4 | %82 | %56 | Akdağ yok | 1,05 |
| Trojanowska 2022 sistein | LCYS | 70 | 24 | 8,00 | 0,04 | 20 | evet | 53,2 | 45,5 | 61,1 | %70 | %35 | SDS fazlası yüksek | 2,67 |
| Akdağ tarifi, 8 sa (süre testi) | 2ME | 70 | 8 | 4,50 | 0,41 | 30 | evet | 51,6 | 44,4 | 58,8 | %60 | %21 | Akdağ yok | 0,50 |
| Önerilen: 2-ME | 2ME | 60 | 24 | 8,00 | 0,60 | 20 | evet | 60,1 | 53,0 | 67,1 | %97 | %81 | Akdağ yok | 0,70 |
| Önerilen: L-sistein | LCYS | 60 | 24 | 8,00 | 0,17 | 20 | evet | 60,1 | 53,0 | 67,1 | %97 | %81 | Akdağ yok | 0,70 |
| Önerilen: L-sistein, SDS'siz | LCYS | 60 | 24 | 8,00 | 0,17 | 20 | hayır | 35,0 | 26,5 | 43,6 | %2 | %1 | SDS fazlası yüksek | 0,70 |

## Parametreler: öncül → sonsal (medyan [P10-P90])

| Parametre | Öncül | Sonsal | Daralma | Gerekçe |
|---|---|---|---|---|
| Dmax | 0.906 [0.847-0.948] | 0.907 [0.857-0.947] | 11% | Yünün ~%95'i keratin (Banasaz 2024); kütikül ve hücre zarı kısmı zor çözünür. DES ve alt kritik su %90-94 çözüyor (Okoro 2022, Verdnik 2021). |
| q | 0.81 [0.695-0.9] | 0.757 [0.671-0.855] | 10% | Çözünenin diyaliz + liyofilizasyondan geçen kesri. Zhang 2022: verim/çözünme = 56/67,8 = 0,83. |
| s0 | 0.554 [0.344-0.749] | 0.574 [0.454-0.691] | 41% | SDS'siz geri kazanım çarpanı. Trojanowska 2022: SDS verimi 'neredeyse iki katına' çıkardı. |
| rho0 | 2 [0.936-4.24] | 0.773 [0.527-1.01] | 85% | İndirgeme doygunluk ölçeği (tiyol / disülfit). Tiyol-disülfit değişimi en az 2:1 ister, dengeyi itmek için fazlası gerekir. |
| k70 | 0.202 [0.0729-0.544] | 0.236 [0.188-0.339] | 68% | 70 °C ve 8 M ürede çözünme hızı (1/sa); medyan 0,2 → %63 çözünme ~5 sa. |
| Ea | 70.1 [40.6-102] | 83.3 [69.5-98.9] | 52% | Çözünmenin aktivasyon enerjisi (kJ/mol). Yünün DTT ile indirgenmesi: difüzyon denetimli ~56, kimyasal denetimli ~105 kJ/mol (arama özeti). |
| beta_u | 0.839 [0.281-1.46] | 0.418 [0.105-0.876] | 35% | Üre derişiminin hıza etkisi, k ∝ (üre/8)^β. Üre lifi şişirir; Na2S ile etkisiz bulunmuş (Yalçın ve Top 2024), bu yüzden geniş tutuldu. β ≥ 0: daha çok üre çözünmeyi yavaşlatmaz. |
| kd70 | 0.00311 [0.000854-0.011] | 0.00479 [0.00126-0.0124] | -10% | Uzun ısıtmada geri kazanılabilir keratin kaybı (1/sa); medyan 0,003 → 48 sa'te ~%13. |
| Ea_d | 100 [74.5-126] | 100 [74.6-126] | -1% | Kayıp hızının aktivasyon enerjisi (peptit hidrolizi tipi). |
| f_sds | 0.0788 [0.02-0.202] | 0.0594 [0.0153-0.152] | 25% | Keratine bağlı kalan SDS'nin tartıya katkısı (kesir). Denatüre proteinler 1,4 g/g'a kadar SDS bağlar (Reynolds ve Tanford 1970); diyaliz serbest SDS'yi uzaklaştırır, bağlıyı tam değil. |
| sig_lab | 5.51 [1.03-13.2] | 3.62 [0.623-9.24] | 29% | Laboratuvarlar ve yünler arası fark (puan). |

## Birini dışarıda bırak doğrulaması

| Kod | Kaynak | Gözlenen | Tahmin | P10 | P90 | z | %90 aralıkta |
|---|---|---|---|---|---|---|---|
| E01 | Akdağ ve ark. 2026 (MAR) | 65,00 | 60,91 | 50,66 | 71,59 | 0,46 | True |
| E02 | Trojanowska ve ark. 2022 | 56,00 | 44,92 | 32,98 | 57,18 | 1,19 | True |
| E03 | Trojanowska ve ark. 2022 | 29,00 | 28,54 | 15,43 | 41,34 | 0,05 | True |
| E05 | Ramya ve ark. 2020 | 26,20 | 42,00 | 21,57 | 62,86 | -0,98 | True |
| E07 | Wang ve ark. 2016 | 72,00 | 80,88 | 67,72 | 93,19 | -0,85 | True |

## Stres testleri

| Senaryo | Koşul | Verim | P(≥%50) |
|---|---|---|---|
| Yamauchi dahil | Akdağ tarifi, 16 sa (şimdiki) | 60,1 | %97 |
| Yamauchi dahil | Akdağ tarifi, 48 sa (makaledeki) | 53,4 | %68 |
| Yamauchi dahil | Wang 2016 / Bedir 2024 tarifi | 32,6 | %0 |
| Yamauchi dahil | Wang tarifi + SDS | 55,9 | %83 |
| Yamauchi dahil | Trojanowska 2022 sistein | 53,5 | %71 |
| Yamauchi dahil | Akdağ tarifi, 8 sa (süre testi) | 52,1 | %64 |
| Yamauchi dahil | Önerilen: 2-ME | 61,0 | %97 |
| Yamauchi dahil | Önerilen: L-sistein | 60,9 | %97 |
| Yamauchi dahil | Önerilen: L-sistein, SDS'siz | 35,6 | %2 |
| Akdağ 48 sa | Akdağ tarifi, 16 sa (şimdiki) | 57,5 | %85 |
| Akdağ 48 sa | Akdağ tarifi, 48 sa (makaledeki) | 60,1 | %98 |
| Akdağ 48 sa | Wang 2016 / Bedir 2024 tarifi | 32,0 | %2 |
| Akdağ 48 sa | Wang tarifi + SDS | 53,8 | %68 |
| Akdağ 48 sa | Trojanowska 2022 sistein | 56,1 | %83 |
| Akdağ 48 sa | Akdağ tarifi, 8 sa (süre testi) | 44,9 | %28 |
| Akdağ 48 sa | Önerilen: 2-ME | 59,9 | %94 |
| Akdağ 48 sa | Önerilen: L-sistein | 59,8 | %94 |
| Akdağ 48 sa | Önerilen: L-sistein, SDS'siz | 35,5 | %4 |
| Tam çözünme bilgisi yok | Akdağ tarifi, 16 sa (şimdiki) | 59,5 | %97 |
| Tam çözünme bilgisi yok | Akdağ tarifi, 48 sa (makaledeki) | 55,0 | %73 |
| Tam çözünme bilgisi yok | Wang 2016 / Bedir 2024 tarifi | 33,3 | %1 |
| Tam çözünme bilgisi yok | Wang tarifi + SDS | 56,1 | %84 |
| Tam çözünme bilgisi yok | Trojanowska 2022 sistein | 54,5 | %76 |
| Tam çözünme bilgisi yok | Akdağ tarifi, 8 sa (süre testi) | 49,8 | %48 |
| Tam çözünme bilgisi yok | Önerilen: 2-ME | 60,6 | %97 |
| Tam çözünme bilgisi yok | Önerilen: L-sistein | 60,6 | %97 |
| Tam çözünme bilgisi yok | Önerilen: L-sistein, SDS'siz | 35,9 | %3 |
| Akdağ yok | Akdağ tarifi, 16 sa (şimdiki) | 52,9 | %65 |
| Akdağ yok | Akdağ tarifi, 48 sa (makaledeki) | 51,1 | %57 |
| Akdağ yok | Wang 2016 / Bedir 2024 tarifi | 29,2 | %2 |
| Akdağ yok | Wang tarifi + SDS | 51,0 | %56 |
| Akdağ yok | Trojanowska 2022 sistein | 51,4 | %58 |
| Akdağ yok | Akdağ tarifi, 8 sa (süre testi) | 42,0 | %21 |
| Akdağ yok | Önerilen: 2-ME | 56,4 | %81 |
| Akdağ yok | Önerilen: L-sistein | 56,4 | %81 |
| Akdağ yok | Önerilen: L-sistein, SDS'siz | 32,2 | %3 |
| SDS fazlası yüksek | Akdağ tarifi, 16 sa (şimdiki) | 54,3 | %81 |
| SDS fazlası yüksek | Akdağ tarifi, 48 sa (makaledeki) | 45,2 | %32 |
| SDS fazlası yüksek | Wang 2016 / Bedir 2024 tarifi | 31,9 | %0 |
| SDS fazlası yüksek | Wang tarifi + SDS | 51,6 | %59 |
| SDS fazlası yüksek | Trojanowska 2022 sistein | 47,6 | %35 |
| SDS fazlası yüksek | Akdağ tarifi, 8 sa (süre testi) | 47,3 | %31 |
| SDS fazlası yüksek | Önerilen: 2-ME | 55,2 | %83 |
| SDS fazlası yüksek | Önerilen: L-sistein | 55,2 | %83 |
| SDS fazlası yüksek | Önerilen: L-sistein, SDS'siz | 34,1 | %1 |
| yavaş çözünme | Akdağ tarifi, 16 sa (şimdiki) | 59,9 | %97 |
| yavaş çözünme | Akdağ tarifi, 48 sa (makaledeki) | 53,7 | %69 |
| yavaş çözünme | Wang 2016 / Bedir 2024 tarifi | 32,1 | %0 |
| yavaş çözünme | Wang tarifi + SDS | 54,9 | %79 |
| yavaş çözünme | Trojanowska 2022 sistein | 53,5 | %71 |
| yavaş çözünme | Akdağ tarifi, 8 sa (süre testi) | 51,0 | %57 |
| yavaş çözünme | Önerilen: 2-ME | 60,0 | %97 |
| yavaş çözünme | Önerilen: L-sistein | 59,9 | %97 |
| yavaş çözünme | Önerilen: L-sistein, SDS'siz | 35,0 | %1 |
| kayıp ×3 | Akdağ tarifi, 16 sa (şimdiki) | 59,4 | %96 |
| kayıp ×3 | Akdağ tarifi, 48 sa (makaledeki) | 47,8 | %42 |
| kayıp ×3 | Wang 2016 / Bedir 2024 tarifi | 32,9 | %1 |
| kayıp ×3 | Wang tarifi + SDS | 56,5 | %86 |
| kayıp ×3 | Trojanowska 2022 sistein | 51,8 | %62 |
| kayıp ×3 | Akdağ tarifi, 8 sa (süre testi) | 52,2 | %63 |
| kayıp ×3 | Önerilen: 2-ME | 60,7 | %97 |
| kayıp ×3 | Önerilen: L-sistein | 60,7 | %97 |
| kayıp ×3 | Önerilen: L-sistein, SDS'siz | 35,3 | %2 |
