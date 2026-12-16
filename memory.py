HEX_KARAKTERLER = set("0123456789ABCDEFabcdef")


def bellek_olustur(boyut=256):
    return [0] * boyut


def hex_mi(metin, *uzunluklar):
    return (
        isinstance(metin, str)
        and len(metin) in uzunluklar
        and set(metin) <= HEX_KARAKTERLER
    )


def satir_ayir(ham_satir):
    temiz_satir = ham_satir.split(";", 1)[0].strip()
    if not temiz_satir:
        return "bos", None

    parcalar = temiz_satir.split(":")
    if len(parcalar) != 2:
        mesaj = "':' ayıracı eksik" if len(parcalar) == 1 else "Birden fazla ':' var"
        return "hata", mesaj

    adres_str, deger_str = parcalar[0].strip(), parcalar[1].strip()

    if not hex_mi(adres_str, 2):
        return "hata", "Adres 2 haneli hex olmalı"
    if not hex_mi(deger_str, 2, 4):
        return "hata", "Değer 2 veya 4 haneli hex olmalı"

    return "tamam", (adres_str.upper(), deger_str.upper())


def satirlari_yukle(satirlar, bellek):
    hatalar = []
    yazilacaklar = []

    for satir_no, ham_satir in enumerate(satirlar, start=1):
        durum, veri = satir_ayir(ham_satir)
        if durum == "bos":
            continue
        if durum == "hata":
            hatalar.append(f"Satır {satir_no}: {veri}")
            continue

        adres_str, deger_str = veri
        adres = int(adres_str, 16)
        baytlar = [int(deger_str[i : i + 2], 16) for i in range(0, len(deger_str), 2)]

        if adres + len(baytlar) > len(bellek):
            hatalar.append(
                f"Satır {satir_no}: {len(deger_str)} haneli değer bellek sınırını aşıyor"
            )
            continue

        for ofset, bayt in enumerate(baytlar):
            yazilacaklar.append((adres + ofset, bayt))

    if hatalar:
        return False, hatalar

    for adres, bayt in yazilacaklar:
        bellek[adres] = bayt

    return True, []


def dosyadan_yukle(dosya_yolu, bellek):
    try:
        with open(dosya_yolu, "r", encoding="utf-8-sig") as dosya:
            return satirlari_yukle(dosya, bellek)
    except (OSError, UnicodeDecodeError):
        return False, [f"Dosya açılamadı: {dosya_yolu}"]


if __name__ == "__main__":
    bellek = bellek_olustur()
    print("Bellek hücresi sayısı:", len(bellek))
    print("Geçerli satır:", satir_ayir("00:2005; $R0<-05"))
    print("Hatalı satır:", satir_ayir("00:ZZ"))

    sonuc, mesajlar = dosyadan_yukle("olmayan_dosya.txt", bellek)
    print("Dosya testi:", sonuc, mesajlar)

    ornek_satirlar = [
        "; yorum satırı",
        "00:2005; $R0<-05",
        "02:ZZ; hatalı satır",
        "04: 2107",
    ]
    basarili, hata_listesi = satirlari_yukle(ornek_satirlar, bellek)
    print("Başarılı mı:", basarili)
    print("Hatalar:", hata_listesi)
