import argparse
import sys
from cpu import CPU
from memory import bellek_olustur, dosyadan_yukle, hex_mi


def hex_adres_tipi(deger):
    temiz = deger.strip()
    if not hex_mi(temiz, 2):
        raise argparse.ArgumentTypeError(
            f"--start değeri 2 haneli hex olmalıdır (alınan: {deger})"
        )
    return int(temiz, 16)


def argumanlari_coz():
    parser = argparse.ArgumentParser(description="Vole makinesi çalıştırıcı")
    parser.add_argument("dosya", help="Program dosyası yolu")
    parser.add_argument(
        "--trace",
        action="store_true",
        help="Her adımı izleme çıktısında göster",
    )
    parser.add_argument(
        "--start",
        type=hex_adres_tipi,
        default=0,
        help="Başlangıç adresi (2 haneli hex, varsayılan: 00)",
    )
    args = parser.parse_args()
    return args.dosya, args.start, args.trace


def degisen_bellek_yazdir(bellek, onceki_bellek):
    print("CHANGED MEMORY:")
    for adres, (eski, yeni) in enumerate(zip(onceki_bellek, bellek)):
        if eski != yeni:
            print(f"{adres:02X}: {yeni:02X}")


def son_durumu_yazdir(sayac, bellek, kayitlar=None, eski_bellek=None, sebep="HALT"):
    kayitlar = kayitlar or [0] * 16
    print("FINAL STATE")
    print(f"PC: {sayac:02X}")
    print(f"REASON: {sebep}")
    kayit_metni = " ".join(f"R{i:X}={deger:02X}" for i, deger in enumerate(kayitlar))
    print(f"REGISTERS: {kayit_metni}")
    if eski_bellek is not None:
        degisen_bellek_yazdir(bellek, eski_bellek)


def baslat():
    dosya_yolu, sayac, izle = argumanlari_coz()
    bellek = bellek_olustur()
    basarili, hatalar = dosyadan_yukle(dosya_yolu, bellek)
    if not basarili:
        for hata in hatalar:
            print(hata)
        return

    eski_bellek = bellek.copy()
    islemci = CPU(memory=bellek, start_pc=sayac)

   
    trace_satirlari = []

    while True:
        devam = islemci.step()

        if izle:
            trace_satirlari.append(islemci.format_trace())

        if not devam:
            break

    # Once programin OUTPUT bolumunu yazdir
    if islemci.output:
        print("OUTPUT:")
        for cikti in islemci.output:
            print(f"  {cikti}")

    # Trace istenmisse butun adimlari yazdir
    if izle:
        print("TRACE:")
        for satir in trace_satirlari:
            print(satir)


    sebep = islemci.stop_reason or "CPU_BEKLENIYOR"
    son_durumu_yazdir(
        islemci.halt_pc if islemci.halt_pc is not None else islemci.pc,
        bellek,
        kayitlar=islemci.registers,
        eski_bellek=eski_bellek,
        sebep=sebep,
    )


if __name__ == "__main__":
    baslat()