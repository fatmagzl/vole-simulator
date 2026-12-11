import argparse
import sys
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
        "--start",
        type=hex_adres_tipi,
        default="00",
        help="Başlangıç adresi (2 haneli hex, varsayılan: 00)",
    )
    args = parser.parse_args()
    return args.dosya, args.start


def final_state_yazdir(pc, bellek, yazmaclar=None):
    yazmaclar = yazmaclar or [0] * 16

    print("FINAL STATE")
    print(f"PC: {pc:02X}")
    print("REGISTERS:", " ".join(f"R{i:X}={val:02X}" for i, val in enumerate(yazmaclar)))
    print("MEMORY:")
    for i in range(0, len(bellek), 16):
        bayt_metni = " ".join(f"{b:02X}" for b in bellek[i : i + 16])
        print(f"{i:02X}: {bayt_metni}")


def main():
    dosya_yolu, pc = argumanlari_coz()
    bellek = bellek_olustur()

    yuklendi, hatalar = dosyadan_yukle(dosya_yolu, bellek)
    if not yuklendi:
        sys.exit("\n".join(hatalar))

    final_state_yazdir(pc, bellek)


if __name__ == "__main__":
    main()
