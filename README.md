# vole-simulator
# Vole Makinesi Simülatörü


Vole Makinesi Simülatörü, makine diliyle yazılmış programları okuyup çalıştıran ve işlem sırasında bilgisayarın durumunu gösteren Python tabanlı bir simülatördür.

Simülatör; komutları çözümler ve yürütür, yazmaçları ve belleği yönetir, programın çalışma sürecini izler ve sonuçları kullanıcıya sunar. Ayrıca projeye kayan noktalı sayı işlemleri için 8 bitlik Float8 gösterimi eklenmiştir.

## Projenin Özellikleri

Vole Makinesi aşağıdaki temel özelliklere sahiptir:

- 16 adet yazmaç (R0–RF)
- 256 adet bellek hücresi (00–FF)
- Her bellek hücresinde 8 bit veri saklama
- 2 bayt uzunluğunda komutlar
- Program Sayacı (PC)
- Komut Yazmacı (IR)

## Temel Özellikler

- Makine dili programlarını dosyadan okuma ve çalıştırma
- Yazmaç ve bellek yönetimi
- Komutların çözülmesi ve yürütülmesi
- Program Sayacı ve Komut Yazmacının takibi
- `--trace` seçeneğiyle komutların adım adım izlenmesi
- Program çıktılarının ve son makine durumunun gösterilmesi
- Hatalı program dosyalarının ve geçersiz komutların kontrol edilmesi
- 8 bitlik kayan noktalı sayı gösterimi
- Float8 toplama işlemi
- Taşma (overflow) ve alt taşma (underflow) kontrolü
- Otomatik test çalıştırıcısı

## Float8 – 8 Bitlik Kayan Noktalı Sayı Gösterimi

Projede 8 bitlik kayan noktalı sayı gösterimi kullanılmıştır.

| Alan | Bit sayısı |
|---|---:|
| İşaret (Sign) | 1 |
| Üs (Exponent) | 3 |
| Mantis (Mantissa) | 4 |
| **Toplam** | **8** |

Üs alanında Excess-4 gösterimi kullanılır. Float8 modülü; sayıları kodlama, çözme, toplama, normalleştirme ve taşma durumlarını kontrol etme işlemlerini gerçekleştirir.

## Proje Dosya Yapısı

```text
vole-simulator/
│
├── vole.py
├── cpu.py
├── memory.py
├── float8.py
│
├── tests/
│   ├── run_tests.py
│   ├── test1_...
│   ├── test2_...
│   └── ...
│
├── samples/
│   ├── sample1_add.txt
│   ├── sample2_output.txt
│   └── sample3_errors.txt
│
└── README.md
```

Dosyaların görevleri:

- **vole.py:** Programın başlangıç noktası, komut satırı işlemleri ve çıktıların gösterilmesi.
- **cpu.py:** İşlemci yazmaçları, komutların yürütülmesi ve kontrol akışı.
- **memory.py:** Bellek yönetimi ve program dosyalarının yüklenmesi.
- **float8.py:** 8 bitlik kayan noktalı sayıların kodlanması, çözülmesi ve toplanması.
- **tests/:** Test programları, beklenen çıktılar ve otomatik test çalıştırıcısı.
- **samples/:** Simülatörün farklı özelliklerini gösteren ortak örnek programlar.

## Gereksinimler

Projeyi çalıştırmak için:

- Python 3
- Float8 birim testlerini çalıştırmak için pytest

pytest kurmak için:

```bash
python -m pip install pytest
```

## Projenin Çalıştırılması

Öncelikle GitHub deposunu bilgisayarınıza klonlayın:

```bash
git clone https://github.com/fatmagzl/vole-simulator.git
```

Proje klasörüne girin:

```bash
cd vole-simulator
```

Bir örnek programı çalıştırın:

```bash
python vole.py samples/sample1_add.txt
```

Programı izleme modunda çalıştırmak için:

```bash
python vole.py tests/test4_float_overflow.txt --trace
```

`--trace` seçeneği, komutların yürütülme sürecini adım adım gösterir.

## Testlerin Çalıştırılması

Otomatik makine testlerini çalıştırmak için:

```bash
python tests/run_tests.py
```

Float8 birim testlerini çalıştırmak için:

```bash
python -m pytest -v
```

Proje kapsamında 6 makine testi ve 15 Float8 birim testi bulunmaktadır.

## Ekip Görev Dağılımı

Proje, üç farklı modüle ayrılarak ekip çalışmasıyla geliştirilmiştir.

- **A Modülü – Bellek ve Yükleyici:** Bellek yönetimi, program dosyalarının yüklenmesi, giriş kontrolleri ve çıktı işlemleri.
- **B Modülü – İşlemci Çekirdeği:** Yazmaçlar, komut döngüsü, komutların yürütülmesi ve izleme işlemleri.
- **C Modülü – Kayan Nokta ve Test:** Float8 gösterimi, kayan noktalı sayı işlemleri, taşma kontrolleri, test programları ve otomatik test çalıştırıcısı.

Ekip üyeleri kendi sorumluluk alanlarındaki çalışmaları ortak GitHub deposuna commit ederek projeye katkıda bulunmuştur.

## Ders Bilgileri

- **Üniversite:** İstanbul Sağlık ve Teknoloji Üniversitesi
- **Bölüm:** Bilgisayar Mühendisliği
- **Ders:** BIL101 – Bilgisayar Mühendisliğine Giriş
- **Proje:** Vole Makinesi Simülatörü
- **Akademik Yıl:** 2026–2027 Güz Dönemi

