![RGL WAN Doctor](docs/banner.svg)

# RGL WAN Doctor

[English](README.md) · [Licencja](LICENSE)

Diagnostyka sieci IPv4 bez zmiany ustawień routera. Sprawdza trasę przez lokalną bramę, opcjonalny drugi skok (modem), niezależne połączenia TCP i DNS systemowy. Dwa nieudane pomiary są sygnałem do diagnostyki, nie dowodem awarii operatora.

![Schemat diagnostyki](docs/diagnostic.svg)

## Uruchomienie

Linux, Python 3.9+, iproute2, iputils-ping, traceroute i getent (glibc).

    git clone https://github.com/RGL-Ai-Lab/RGL-WAN-Doctor.git
    cd RGL-WAN-Doctor
    python3 wan_doctor.py --router 192.0.2.1 --upstream 192.0.2.2

Zastąp przykładowe adresy dokumentacyjne rzeczywistymi adresami bram. Drugi skok jest opcjonalny. Domyślne sondy TCP to 1.1.1.1 i 8.8.8.8 na porcie 443; DNS sprawdzany jest dla example.com. Możesz podać własne cele przez --target. Flaga --json daje wynik maszynowy.

Kody wyjścia: 0 – co najmniej jedna sonda TCP działa, 2 – powtórzona awaria sond, 3 – brak potwierdzenia. Brak odpowiedzi traceroute nie oznacza awarii urządzenia.

    python3 -m unittest -v

Wersja 0.1.0, licencja MIT. Bez danych prywatnej instalacji, bez automatycznych napraw i bez zdalnej telemetrii.
