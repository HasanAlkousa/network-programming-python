"""
ET1524 Inlamningsuppgift 2 - Del C, Uppgift C1
TCP-SANDARE

Skickar TCP-meddelanden av en bestamd storlek, under en bestamd tid,
med ett bestamt antal meddelanden per sekund.

Meddelandeformat (payload):
    [ meddelandenr; ] [ fyllnad ] [ #### ]
    t.ex.  "10001;AAAA....AAAA####"
"""

import socket
import time

# ===== INSTALLNINGAR - andra dessa per uppgift =====
MOTTAGAR_IP     = "127.0.0.1"       # ANDRA till mottagarens IP-adress
MOTTAGAR_PORT   = 5006              # Annan port an UDP (5005)
ANTAL_PAKET     = 600               # C2: 600 (20 pkt/sek i 30 sek)
                                    # C3: 900 (45 pkt/sek i 20 sek)
PAKET_PER_SEK   = 20               # C2: 20  |  C3: 45
PAYLOAD_STORLEK = 1465
START_NUMMER    = 10001
# ====================================================


def bygg_meddelande(nummer):
    """Bygger ett meddelande pa exakt PAYLOAD_STORLEK byte."""
    prefix = f"{nummer};"
    slut = "####"
    fyllnad_langd = PAYLOAD_STORLEK - len(prefix) - len(slut)
    fyllnad = "A" * fyllnad_langd
    meddelande = prefix + fyllnad + slut
    return meddelande.encode("ascii")


def main():
    fordrojning = 1 / PAKET_PER_SEK

    print(f"TCP-sandare startar")
    print(f"  Mal:          {MOTTAGAR_IP}:{MOTTAGAR_PORT}")
    print(f"  Antal paket:  {ANTAL_PAKET}")
    print(f"  Onskad takt:  {PAKET_PER_SEK} paket/sek")
    print(f"  Sleep-tid:    {fordrojning*1000:.2f} ms mellan paket")
    print("-" * 40)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.connect((MOTTAGAR_IP, MOTTAGAR_PORT))
        print(f"Ansluten till {MOTTAGAR_IP}:{MOTTAGAR_PORT}")

        start = time.time()
        for i in range(ANTAL_PAKET):
            nummer = START_NUMMER + i
            paket = bygg_meddelande(nummer)
            sock.sendall(paket)
            time.sleep(fordrojning)

        total_tid = time.time() - start
        faktisk_takt = ANTAL_PAKET / total_tid

        print(f"Klart!")
        print(f"  Skickade {ANTAL_PAKET} paket pa {total_tid:.2f} sekunder")
        print(f"  Faktisk takt: {faktisk_takt:.1f} paket/sek")


if __name__ == "__main__":
    main()
