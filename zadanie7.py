import secrets
import math

def czy_pierwsza(n, k=20):
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0:
        return False

    r, d = 0, n - 1
    while d % 2 == 0:
        r += 1
        d //= 2

    for _ in range(k):
        a = secrets.randbelow(n - 3) + 2
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True

def generuj_liczbe_pierwsza(bity=128):
    while True:
        liczba = secrets.randbits(bity) | (1 << (bity - 1)) | 1
        if czy_pierwsza(liczba):
            return liczba

def generuj_klucze_rsa(bity=128):
    p = generuj_liczbe_pierwsza(bity)
    q = generuj_liczbe_pierwsza(bity)
    while p == q:
        q = generuj_liczbe_pierwsza(bity)

    N = p * q
    phi = (p - 1) * (q - 1)

    e = 65537
    if e >= phi or math.gcd(phi, e) != 1:
        while True:
            e = secrets.randbelow(phi - 2) + 2
            if math.gcd(phi, e) == 1:
                break

    d = pow(e, -1, phi)
    return (N, e), (N, d)

def podpisz(M, d, N):
    return pow(M, d, N)

def weryfikuj(S, klucz_publiczny, M):
    N, e = klucz_publiczny
    M_prim = pow(S, e, N)
    return M_prim == M

def zadanie_1_podpis_rsa():
    print("--- 1. NAIWNY PODPIS CYFROWY RSA ---")
    klucz_publiczny, klucz_prywatny = generuj_klucze_rsa(128)
    N, e = klucz_publiczny
    _, d = klucz_prywatny

    wiadomosc = "Przelew na 100 PLN"
    M = int.from_bytes(wiadomosc.encode("utf-8"), "big")

    S = podpisz(M, d, N)
    poprawny = weryfikuj(S, klucz_publiczny, M)
    falszywy = weryfikuj(S, klucz_publiczny, M + 1)

    print(f"Wiadomość M:                  {M}")
    print(f"Wygenerowany podpis S:        {S}")
    print(f"Weryfikacja oryginału:        {poprawny}")
    print(f"Weryfikacja zmienionej (M+1): {falszywy}")

    return klucz_publiczny, klucz_prywatny

def zadanie_2_falszerstwo(klucz_publiczny):
    print("\n--- 2. FAŁSZERSTWO EGZYSTENCJALNE ---")
    N, e = klucz_publiczny

    S_prim = secrets.randbelow(N - 2) + 2
    M_prim = pow(S_prim, e, N)
    wynik = weryfikuj(S_prim, klucz_publiczny, M_prim)

    print(f"Losowy sfałszowany podpis S':  {S_prim}")
    print(f"Dopasowana wiadomość M':       {M_prim}")
    print(f"Czy weryfikacja przeszła?      {wynik}")

def zadanie_3_homomorfizm(klucz_publiczny, klucz_prywatny):
    print("\n--- 3. PODATNOŚĆ HOMOMORFICZNA ---")
    N, _ = klucz_publiczny
    _, d = klucz_prywatny

    M1 = 2
    M2 = 3
    S1 = podpisz(M1, d, N)
    S2 = podpisz(M2, d, N)

    S3 = (S1 * S2) % N
    M3 = (M1 * M2) % N
    wynik = weryfikuj(S3, klucz_publiczny, M3)

    print(f"M1 = {M1}, S1 = {S1}")
    print(f"M2 = {M2}, S2 = {S2}")
    print(f"M3 = (M1 * M2) mod N = {M3}")
    print(f"S3 = (S1 * S2) mod N = {S3}")
    print(f"Czy S3 jest poprawnym podpisem dla M3? {wynik}")

klucz_publiczny, klucz_prywatny = zadanie_1_podpis_rsa()
zadanie_2_falszerstwo(klucz_publiczny)
zadanie_3_homomorfizm(klucz_publiczny, klucz_prywatny)