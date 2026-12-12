"""
ET1524 Inlamningsuppgift 2 - Del A, Uppgift A2
UDP-MOTTAGARE

Tar emot UDP-paketen, plockar ut sekvensnumret och loggar nar ett
paket kommer i oordning eller saknas:
  - numret vaxer med mer an 1  -> hopp framat (mojlig paketforlust)
  - numret sjunker             -> paket i oordning
"""

import socket

# ===== INSTALLNINGAR =====
LYSSNAR_IP   = "0.0.0.0"   # 0.0.0.0 = lyssna pa alla natverkskort
LYSSNAR_PORT = 5005        # MASTE vara samma port som sandaren skickar till
BUFFERT      = 2048        # bytes - storre an vart paket (1465 + headers)
# =========================


def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((LYSSNAR_IP, LYSSNAR_PORT))

    print(f"UDP-mottagare lyssnar pa port {LYSSNAR_PORT}")
    print(f"Avsluta med Ctrl+C nar strommen ar slut")
    print("-" * 40)

    forvantat_nummer  = None   # vilket nummer vi forvantar oss nast
    antal_mottagna    = 0
    antal_hopp_framat = 0      # luckor / mojliga forluster
    antal_oordning    = 0      # paket som kom for sent

    try:
        while True:
            data, avsandare = sock.recvfrom(BUFFERT)
            text = data.decode("ascii", errors="replace")

            # meddelandenumret ar allt fore forsta ';'
            nummer_str = text.split(";")[0]
            try:
                nummer = int(nummer_str)
            except ValueError:
                print(f"  Kunde inte lasa meddelandenummer ('{nummer_str}') - hoppar over")
                continue

            antal_mottagna += 1

            if forvantat_nummer is None:
                print(f"Forsta paketet mottaget: nr {nummer}")
            elif nummer > forvantat_nummer:
                lucka = nummer - forvantat_nummer
                print(f"  ORDNINGSFEL (hopp framat): forvantade {forvantat_nummer}, "
                      f"fick {nummer}  -> {lucka} paket kan ha forlorats")
                antal_hopp_framat += 1
            elif nummer < forvantat_nummer:
                print(f"  ORDNINGSFEL (oordning): forvantade {forvantat_nummer}, "
                      f"fick {nummer}  -> paket kom for sent")
                antal_oordning += 1
            # annars nummer == forvantat_nummer  -> ratt ordning, ingen utskrift

            forvantat_nummer = nummer + 1

    except KeyboardInterrupt:
        print()
        print("-" * 40)
        print(f"Sammanstallning:")
        print(f"  Mottagna paket:        {antal_mottagna}")
        print(f"  Hopp framat (luckor):  {antal_hopp_framat}")
        print(f"  Paket i oordning:      {antal_oordning}")
    finally:
        sock.close()


if __name__ == "__main__":
    main()
