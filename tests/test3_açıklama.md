1. İki sayının mantissa değerlerini ikilik sistemde yaz:

0x48 = 01001000 -> işaret: 0, üs bitleri: 100 (4 - 4 = 0), mantissa: 1000 (8 onluk / 0b1000 ikilik)

0x48 = 01001000 -> işaret: 0, üs bitleri: 100 (4 - 4 = 0), mantissa: 1000 (8 onluk / 0b1000 ikilik)


2. Üsleri eşitle:

İki sayının da üssü zaten 0 (max_exp = 0).

Kaydırma miktarları: shift_a = 0 - 0 = 0, shift_b = 0 - 0 = 0 -> mantissalar 1000 (8) ve 1000 (8) olarak kalır.


3. Mantissaları topla ve gerekiyorsa normalizasyon yap:

İşaretler aynı (0 ve 0) olduğu için toplama yapılır: 8 + 8 = 16 (10000 ikilik, 5 bit).

Mantissa 4 bitten uzun (len == 5) olduğu için 1 bit sağa kaydırılır (10000 >> 1 = 1000, yani 8) ve üs 1 artırılır (max_exp = 0 + 1 = 1).


4. Sonucu 8 bitlik formata dönüştür:

İşaret biti: 0

Kodlanmış üs (1 + 4 = 5): 101 (3 bit)

Normalleştirilmiş mantissa: 1000 (4 bit)

Birleşik 8-bit sonuç: 0 + 101 + 1000 = 01011000 = 0x58 (max_exp = 1 <= 3 olduğu için taşma yok)