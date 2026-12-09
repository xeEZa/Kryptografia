import subprocess
import random
from PIL import Image

def stworz_obraz_testowy(szerokosc=300, wysokosc=300):
    obraz = Image.new("RGB", (szerokosc, wysokosc))
    piksele = obraz.load()
    rng = random.Random(42)
    for y in range(wysokosc):
        for x in range(szerokosc):
            r = 40 + (x * 150) // szerokosc + rng.randint(-15, 15)
            g = 40 + (y * 150) // wysokosc + rng.randint(-15, 15)
            b = 120 + rng.randint(-30, 30)
            piksele[x, y] = (r, g, b)
    return obraz

def ukryj_lsb(obraz, wiadomosc):
    obraz_kopia = obraz.convert("RGB").copy()
    piksele = obraz_kopia.load()
    szerokosc, wysokosc = obraz_kopia.size

    dane = wiadomosc.encode("utf-8")
    naglowek = len(dane).to_bytes(4, "big")
    bity = "".join(f"{bajt:08b}" for bajt in naglowek + dane)

    if len(bity) > szerokosc * wysokosc * 3:
        raise ValueError("Wiadomość jest za długa dla tego obrazu.")

    idx = 0
    for y in range(wysokosc):
        for x in range(szerokosc):
            if idx >= len(bity):
                return obraz_kopia
            nowe = []
            for kanal in piksele[x, y]:
                if idx < len(bity):
                    kanal = (kanal & ~1) | int(bity[idx])
                    idx += 1
                nowe.append(kanal)
            piksele[x, y] = tuple(nowe)
    return obraz_kopia

def odczytaj_lsb(obraz):
    obraz_rgb = obraz.convert("RGB")
    piksele = obraz_rgb.load()
    szerokosc, wysokosc = obraz_rgb.size

    bity = []
    dlugosc_bitow = None

    for y in range(wysokosc):
        for x in range(szerokosc):
            for kanal in piksele[x, y]:
                bity.append(str(kanal & 1))
                if dlugosc_bitow is None and len(bity) == 32:
                    dlugosc_bajtow = int("".join(bity), 2)
                    dlugosc_bitow = 32 + dlugosc_bajtow * 8
                if dlugosc_bitow is not None and len(bity) == dlugosc_bitow:
                    bity_wiadomosci = "".join(bity[32:])
                    bajty = bytes(
                        int(bity_wiadomosci[i:i + 8], 2)
                        for i in range(0, len(bity_wiadomosci), 8)
                    )
                    return bajty.decode("utf-8")
    return ""

def osadz_patchwork(obraz, klucz, n=5000, delta=3):
    obraz_szary = obraz.convert("L").copy()
    piksele = obraz_szary.load()
    szerokosc, wysokosc = obraz_szary.size
    rng = random.Random(klucz)

    for _ in range(n):
        ax, ay = rng.randrange(szerokosc), rng.randrange(wysokosc)
        bx, by = rng.randrange(szerokosc), rng.randrange(wysokosc)
        while (ax, ay) == (bx, by):
            bx, by = rng.randrange(szerokosc), rng.randrange(wysokosc)
        piksele[ax, ay] = min(255, piksele[ax, ay] + delta)
        piksele[bx, by] = max(0, piksele[bx, by] - delta)

    return obraz_szary

def wykryj_patchwork(obraz, klucz, n=5000, delta=3):
    obraz_szary = obraz.convert("L")
    piksele = obraz_szary.load()
    szerokosc, wysokosc = obraz_szary.size
    rng = random.Random(klucz)

    suma = 0
    for _ in range(n):
        ax, ay = rng.randrange(szerokosc), rng.randrange(wysokosc)
        bx, by = rng.randrange(szerokosc), rng.randrange(wysokosc)
        while (ax, ay) == (bx, by):
            bx, by = rng.randrange(szerokosc), rng.randrange(wysokosc)
        suma += piksele[ax, ay] - piksele[bx, by]

    oczekiwana = 2 * delta * n
    wykryto = suma >= oczekiwana * 0.5
    return wykryto, suma, oczekiwana

def zadanie_1_lsb(obraz):
    print("--- 1. ALGORYTM NAJMNIEJ ZNACZĄCEGO BITU (LSB) ---")
    wiadomosc = "Tajna wiadomość ukryta metodą LSB!"
    obraz_z_wiadomoscia = ukryj_lsb(obraz, wiadomosc)
    obraz_z_wiadomoscia.save("wynik_lsb.png")

    odczytana = odczytaj_lsb(obraz_z_wiadomoscia)
    print(f"Wiadomość oryginalna: {wiadomosc}")
    print(f"Wiadomość odczytana:  {odczytana}")
    print(f"Poprawność:           {wiadomosc == odczytana}")

def zadanie_2_patchwork(obraz):
    print("\n--- 2. ALGORYTM PATCHWORK ---")
    tajny_klucz = "sekretny_klucz_123"
    n = 5000
    delta = 3

    wykryto_przed, suma_przed, oczekiwana = wykryj_patchwork(obraz, tajny_klucz, n, delta)
    obraz_ze_znakiem = osadz_patchwork(obraz, tajny_klucz, n, delta)
    obraz_ze_znakiem.save("wynik_patchwork.png")

    wykryto_po, suma_po, _ = wykryj_patchwork(obraz_ze_znakiem, tajny_klucz, n, delta)
    wykryto_zly_klucz, suma_zly_klucz, _ = wykryj_patchwork(obraz_ze_znakiem, "zly_klucz", n, delta)

    print(f"Oczekiwana wartość 2*delta*n:        {oczekiwana}")
    print(f"Przed osadzeniem:   S_n = {suma_przed:6d} | Znak wykryty: {wykryto_przed}")
    print(f"Po osadzeniu:      S'_n = {suma_po:6d} | Znak wykryty: {wykryto_po}")
    print(f"Zły klucz:         S'_n = {suma_zly_klucz:6d} | Znak wykryty: {wykryto_zly_klucz}")

obraz_bazowy = stworz_obraz_testowy()
obraz_bazowy.save("oryginal.png")
zadanie_1_lsb(obraz_bazowy)
zadanie_2_patchwork(obraz_bazowy)

for plik in ["oryginal.png", "wynik_lsb.png", "wynik_patchwork.png"]:
    subprocess.run(["code", plik], shell=True)