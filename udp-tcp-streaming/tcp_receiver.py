"""
ET1524 Inlamningsuppgift 2 - Del C, Uppgift C1
TCP-MOTTAGARE

Tar emot TCP-data, plockar ut sekvensnumret och loggar nar ett
meddelande kommer i oordning eller saknas.
"""

import socket

# ===== INSTALLNINGAR =====
LYSSNAR_IP   = "0.0.0.0"
LYSSNAR_PORT = 5006        # Samma port som sandaren skickar till
PAYLOAD_STORLEK = 1465     # Samma storlek som sandaren anvander
# =========================


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((LYSSNAR_IP, LYSSNAR_PORT))
        server.listen(1)

        print(f"TCP-mottagare lyssnar pa port {LYSSNAR_PORT}")
        print(f"Vantar pa anslutning...")
        print("-" * 40)

        conn, avsandare = server.accept()
        print(f"Anslutning fran {avsandare[0]}:{avsandare[1]}")

        forvantat_nummer  = None
        antal_mottagna    = 0
        antal_hopp_framat = 0
        antal_oordning    = 0

        buffer = b""

        try:
            with conn:
                while True:
                    data = conn.recv(4096)
                    if not data:
                        break

                    buffer += data

                    # Bearbeta kompletta meddelanden ur bufferten
                    while len(buffer) >= PAYLOAD_STORLEK:
                        meddelande = buffer[:PAYLOAD_STORLEK]
                        buffer = buffer[PAYLOAD_STORLEK:]

                        text = meddelande.decode("ascii", errors="replace")
                        nummer_str = text.split(";")[0]

                        try:
                            nummer = int(nummer_str)
                        except ValueError:
                            print(f"  Kunde inte lasa meddelandenummer ('{nummer_str}') - hoppar over")
                            continue

                        antal_mottagna += 1

                        if forvantat_nummer is None:
                            print(f"Forsta meddelandet mottaget: nr {nummer}")
                        elif nummer > forvantat_nummer:
                            lucka = nummer - forvantat_nummer
                            print(f"  ORDNINGSFEL (hopp framat): forvantade {forvantat_nummer}, "
                                  f"fick {nummer}  -> {lucka} meddelanden kan ha forlorats")
                            antal_hopp_framat += 1
                        elif nummer < forvantat_nummer:
                            print(f"  ORDNINGSFEL (oordning): forvantade {forvantat_nummer}, "
                                  f"fick {nummer}  -> meddelande kom for sent")
                            antal_oordning += 1

                        forvantat_nummer = nummer + 1

        except KeyboardInterrupt:
            pass
        finally:
            print()
            print("-" * 40)
            print(f"Sammanstallning:")
            print(f"  Mottagna meddelanden:  {antal_mottagna}")
            print(f"  Hopp framat (luckor):  {antal_hopp_framat}")
            print(f"  Meddelanden i oordning: {antal_oordning}")


if __name__ == "__main__":
    main()
