# 20 Aralık 2026 sentezi: pH, NaOH ve model tahmini

Rapor: "KerMA sentezi: 20 Aralık 2026 deney raporu" (Claude Docs).
Veri: `kendi_veri/sentez_2026-12-20_ph_kaydi.csv` (Excel'in 2-Sentez sayfasındaki pH kaydı, elle aktarıldı).

```bash
.venv/bin/python belgeler/sentez_2026-12-20/ph_tampon_analizi.py   # tampon eğrisi, damla hacmi, asit dengesi
.venv/bin/python belgeler/sentez_2026-12-20/model_tahmini.py        # P / B / NaOH senaryoları
```

Çıktılar `sonuclar/sentez_2026-12-20/` altına yazılır.

## Bulgular (21 Aralık 2026)

- Bir damla 5 M NaOH: hoca 30-40 µL dedi. Tampon eğrisi 19 düzeltmeden toplam 38 µL/damla
  (ortanca 33-34) veriyor; Koşul 4 (20 damla) 31 µL, Koşul 2 (18 damla) 38 µL.
- İyonik şiddet düzeltmesi şart: 50 °C, I ≈ 0,3 M'de pKa2' ≈ 9,75 (düzeltmesiz 10,17).
  Düzeltme olmadan aynı kayıtlar 19 µL/damla verir ve hocanın tahminiyle çelişir.
- Bir damlanın etkisi başlangıç pH'ına bağlı (eğim = 1/tampon kapasitesi): pH 8,0'da +0,58,
  8,5'te +0,33, 9,0'da +0,16, 9,5'te +0,10.
- Koşul 1, 11:38: "1 damla" ile 8,74 → 10,80. Eğri ~530 µL ister; asit dengesi 300-530 µL'ye işaret ediyor.
- Ekleme sırasında Koşul 2 ve 4'te asidin %64-88'i nötrlendi. Kalan asit yükü (0,15-0,57) modelin
  pH cezası eşiğinin (0,5) çoğunlukla altında → NaOH senaryosu ≈ P senaryosu: %71,2 / 70,2-72,9 / 74,7-75,2.
- Koşul 2'nin durdurmadaki 5,94'ü kendi NaOH kaydıyla açıklanamıyor (denge 6,7-8,7 bekliyor).

## Varsayımlar

Karbonat sabitleri 50 °C (ekleme_simulasyonu.py ile aynı), Davies aktiflik düzeltmesi, her MAA ≈ 2 proton,
CO2 kaçışı yok, keratin tamponlaması temel hesapta yok (0,4 mmol/g tiyol yalnız duyarlılık: 43 µL/damla).
"NaOH" senaryosu kerma_model.py'yi değiştirmez; modelin girdisine (asit_yuku_orani) kalan yük verilir.
