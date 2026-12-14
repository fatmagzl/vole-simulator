1. 0x78 değerini ikilik sisteme çevir:

7 onaltılık basamağı 0111, 8 onaltılık basamağı 1000 olduğundan 0x78 = 01111000 (8 bit). (İstersen 2'ye bölme yöntemiyle de 120 onluk sayısının 01111000 ettiğini doğrulayabilirsin.)


2. İşaret, üs ve mantissa alanlarını ayır:

İşaret (sign): ilk bit -> 0

Üs bitleri (exponent): sonraki 3 bit -> 111 (7 onluk); Excess-4 çıkarıldığında gerçek üs: 7 - 4 = +3

Mantissa: son 4 bit -> 1000 (8 onluk)


3. İki sayının üslerini karşılaştır:

Her iki sayı da 0x78 olduğu için ikisinin de üssü +3 (max_exp = 3).

Üs farkı 0 olduğundan sağa kaydırma (shift) yapılmaz; her iki mantissa da 1000 (8) olarak kalır.


4. Mantissaları topla ve normalizasyonu göster:

İşaretler aynı (0) olduğu için mantissalar toplanır: 8 + 8 = 16 (10000 ikilik, 5 bit).

Mantissa 4 bit sınırını aştığı için 1 bit sağa kaydırılır (10000 >> 1 = 1000) ve üs 1 artırılır: yeni üs 3 + 1 = +4.


5. Yeni üssün izin verilen aralığı aşıp aşmadığını kontrol et:

İzin verilen üs aralığı -4 ile +3 arasındadır.

Bulunan yeni üs +4 olduğu için üst sınır (+3) aşılır; bu nedenle FLOAT OVERFLOW (OverflowError) oluşur.