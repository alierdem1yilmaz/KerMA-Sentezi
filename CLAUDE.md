# KerMA Sentezi: Claude için kurallar

Bu dosyayı Claude her oturumun başında okur. Kural eklemek veya silmek için bu dosyayı düzenle.

## İletişim
- Her zaman Türkçe yaz.
- İç kodları (D1-D6, K1, T5, H-1 gibi) açıklamadan kullanma; ilk geçtiği yerde ne olduğunu yaz.
- Güveni etiketle ("yüksek", "orta") değil, yüzdeyle ver.
- Emin olmadığın bir model ya da deney kararını uydurma, bana sor.

## Git ve paylaşım
- Commit veya push etmeden önce bana sor; bazen kendim yapmak istiyorum.
- Repo public: ham laboratuvar verisini push'lamadan önce mutlaka sor.

## Veri ve araçlar
- Python: `.venv/bin/python` (numpy, pandas, scipy, scikit-learn, matplotlib var; openpyxl ve reportlab yok).
- Türkçe Excel CSV'si noktalı virgül ve ondalık virgül kullanır; CSV'yi Excel'den aldırma, xlsx'i oku.
- Bu Mac'te LibreOffice yok.

## Grafikler
- Eksen adları ve birimler Türkçe olsun (örn. "MAA / keratin (mL/g)", "Metakrilasyon derecesi (%)").
- Tek deneme (n = 1) olan noktalarda hata çubuğu uydurma; belirsizlik modelden geliyorsa bunu yaz.
