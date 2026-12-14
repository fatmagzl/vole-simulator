
import re
import sys
import subprocess
from pathlib import Path


# Proje ve test klasorlerinin yollarini belirle
TEST_KLASORU = Path(__file__).resolve().parent
PROJE_KLASORU = TEST_KLASORU.parent
VOLE_DOSYASI = PROJE_KLASORU / "vole.py"


def trace_normalize(trace):
    """Trace satirlarindaki gereksiz bosluklari duzenler."""
    return re.sub(r"\s+", " ", trace).strip()


def expected_oku(expected_dosyasi):
    """Expected dosyasindaki bilgileri sozluge aktarir."""

    beklenen = {
        "STOP_REASON": None,
        "PC": None,
        "STEPS": None,
        "REGISTERS": {},
        "MEMORY": {},
        "TRACE": {}
    }

    bellek_bolumu = False

    with open(expected_dosyasi, "r", encoding="utf-8") as dosya:
        for satir in dosya:
            satir = satir.strip()

            if not satir:
                continue

            # Tek satirlik bellek formati: # Bellek: 0A=C0
            if satir.startswith("# Bellek:"):
                bellek_bilgisi = satir.split(":", 1)[1].strip()

                if "=" in bellek_bilgisi:
                    for kayit in bellek_bilgisi.split(","):
                        adres, deger = kayit.strip().split("=", 1)
                        adres = adres.strip().upper()

                        if adres.startswith("MEM_"):
                            adres = adres[4:]

                        beklenen["MEMORY"][adres] = deger.strip().upper()

                continue

            # Yorum satirlari
            if satir.startswith("#"):
                if satir.startswith("# Degisen bellek"):
                    bellek_bolumu = True
                continue

            # Trace kayitlari
            if satir.startswith("TRACE_"):
                anahtar, deger = satir.split("=", 1)
                beklenen["TRACE"][anahtar] = deger.strip()

            # Durma nedeni
            elif satir.startswith("STOP_REASON="):
                beklenen["STOP_REASON"] = satir.split("=", 1)[1].strip()

            # PC
            elif satir.startswith("PC="):
                beklenen["PC"] = satir.split("=", 1)[1].strip().upper()

            # Adim sayisi
            elif satir.startswith("STEPS="):
                beklenen["STEPS"] = int(satir.split("=", 1)[1].strip())

            # Degisen bellek hucreleri
            elif bellek_bolumu and ":" in satir:
                adres, deger = satir.split(":", 1)
                beklenen["MEMORY"][adres.strip().upper()] = deger.strip().upper()

            # Register degerleri
            elif re.fullmatch(r"R[0-9A-F]=[0-9A-Fa-f]{2}", satir):
                register_adi, deger = satir.split("=", 1)
                beklenen["REGISTERS"][register_adi] = deger.upper()

    return beklenen


def gercek_ciktiyi_oku(cikti):
    """Vole makinesinin gercek ciktisini ayrisir."""

    gercek = {
        "STOP_REASON": None,
        "PC": None,
        "REGISTERS": {},
        "MEMORY": {},
        "TRACE": []
    }

    bellek_bolumu = False

    for satir in cikti.splitlines():
        satir = satir.strip()

        # Trace satirlari
        if satir.startswith("Step "):
            gercek["TRACE"].append(satir)

        # Durma nedeni
        elif satir.startswith("REASON:"):
            gercek["STOP_REASON"] = satir.split(":", 1)[1].strip()

        # PC
        elif satir.startswith("PC:"):
            gercek["PC"] = satir.split(":", 1)[1].strip().upper()

        # Register degerleri
        elif satir.startswith("REGISTERS:"):
            register_bolumu = satir.split(":", 1)[1].strip()

            for kayit in register_bolumu.split():
                register_adi, deger = kayit.split("=", 1)
                gercek["REGISTERS"][register_adi] = deger.upper()

        # Degisen bellek bolumu
        elif satir == "CHANGED MEMORY:":
            bellek_bolumu = True

        elif bellek_bolumu and ":" in satir:
            adres, deger = satir.split(":", 1)
            gercek["MEMORY"][adres.strip().upper()] = deger.strip().upper()

    return gercek


def karsilastir(ad, gercek, beklenen):
    """Gercek ve beklenen degerleri karsilastirir."""

    if gercek == beklenen:
        print(f"  {ad}: PASSED")
        return True

    print(f"  {ad}: FAILED")
    print(f"    Gercek   : {gercek}")
    print(f"    Beklenen : {beklenen}")
    return False


def expected_yolunu_bul(test_dosyasi):
    """Expected dosyasini test klasorunde veya proje klasorunde arar."""

    beklenen_yol = test_dosyasi.with_suffix(".expected")

    if beklenen_yol.exists():
        return beklenen_yol

    proje_yolu = PROJE_KLASORU / beklenen_yol.name

    if proje_yolu.exists():
        return proje_yolu

    return None


def test_calistir(test_dosyasi):
    """Bir test programini calistirir ve sonucunu kontrol eder."""

    print("\n" + "=" * 50)
    print("TEST:", test_dosyasi.name)
    print("=" * 50)

    expected_dosyasi = expected_yolunu_bul(test_dosyasi)

    if expected_dosyasi is None:
        print("FAILED: Expected dosyasi bulunamadi!")
        return False

    # Vole programini calistir
    sonuc = subprocess.run(
        [
            sys.executable,
            str(VOLE_DOSYASI),
            str(test_dosyasi),
            "--trace"
        ],
        capture_output=True,
        text=True,
        cwd=PROJE_KLASORU
    )

    if sonuc.returncode != 0:
        print("FAILED: Vole programi hata koduyla sonlandi.")
        print(sonuc.stderr)
        return False

    if sonuc.stderr.strip():
        print("Program hata mesaji:")
        print(sonuc.stderr)

    # Gercek ve beklenen ciktilari oku
    gercek = gercek_ciktiyi_oku(sonuc.stdout)
    beklenen = expected_oku(expected_dosyasi)

    kontroller = []

    # Durma nedeni
    kontroller.append(
        karsilastir(
            "STOP REASON",
            gercek["STOP_REASON"],
            beklenen["STOP_REASON"]
        )
    )

    # PC
    kontroller.append(
        karsilastir(
            "PC",
            gercek["PC"],
            beklenen["PC"]
        )
    )

    # Adim sayisi
    beklenen_adim = beklenen["STEPS"]

    kontroller.append(
        karsilastir(
            "STEPS",
            len(gercek["TRACE"]),
            beklenen_adim
        )
    )

    # Trace kayitlari
    gercek_trace = [
        trace_normalize(satir)
        for satir in gercek["TRACE"]
    ]

    beklenen_trace = [
        trace_normalize(beklenen["TRACE"][anahtar])
        for anahtar in sorted(
            beklenen["TRACE"],
            key=lambda x: int(x.split("_")[1])
        )
    ]

    kontroller.append(
        karsilastir(
            "TRACE",
            gercek_trace,
            beklenen_trace
        )
    )

    # 16 register kontrolu
    registerler_dogru = True

    for i in range(16):
        register_adi = f"R{i:X}"

        if register_adi not in beklenen["REGISTERS"]:
            print(f"  REGISTER {register_adi}: EXPECTED MISSING")
            registerler_dogru = False
            continue

        gercek_deger = gercek["REGISTERS"].get(register_adi)
        beklenen_deger = beklenen["REGISTERS"][register_adi]

        if gercek_deger != beklenen_deger:
            print(f"  REGISTER {register_adi}: FAILED")
            print("    Gercek:", gercek_deger)
            print("    Beklenen:", beklenen_deger)
            registerler_dogru = False

    if registerler_dogru:
        print("  REGISTERS: PASSED")
    else:
        print("  REGISTERS: FAILED")

    kontroller.append(registerler_dogru)

    # Degisen bellek kontrolu
    kontroller.append(
        karsilastir(
            "CHANGED MEMORY",
            gercek["MEMORY"],
            beklenen["MEMORY"]
        )
    )

    # Testin genel sonucu
    if all(kontroller):
        print("\nTEST RESULT: PASSED")
        return True

    print("\nTEST RESULT: FAILED")
    return False


def main():
    """Butun test programlarini bulur ve calistirir."""

    if not VOLE_DOSYASI.exists():
        print("HATA: vole.py dosyasi bulunamadi!")
        return

    test_dosyalari = sorted(
        TEST_KLASORU.glob("test*.txt")
    )

    if not test_dosyalari:
        print("Test dosyasi bulunamadi!")
        return

    print("=" * 50)
    print("VOLE MACHINE AUTOMATED TEST RUNNER")
    print("Bulunan test sayisi:", len(test_dosyalari))
    print("=" * 50)

    basarili = 0
    basarisiz = 0

    for test_dosyasi in test_dosyalari:
        sonuc = test_calistir(test_dosyasi)

        if sonuc:
            basarili += 1
        else:
            basarisiz += 1

    print("\n" + "=" * 50)
    print("GENEL TEST SONUCU")
    print("=" * 50)

    print("Toplam test:", len(test_dosyalari))
    print("Basarili:", basarili)
    print("Basarisiz:", basarisiz)

    if basarisiz == 0:
        print("\nALL TESTS PASSED!")
    else:
        print("\nSOME TESTS FAILED!")


if __name__ == "__main__":
    main()
