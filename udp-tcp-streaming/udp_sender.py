"""
ET1524 Inlamningsuppgift 2 - Del A, Uppgift A1
UDP-SANDARE

Skickar UDP-meddelanden av en bestamd storlek, under en bestamd tid,
med ett bestamt antal meddelanden per sekund.

Meddelandeformat (payload):
    [ meddelandenr; ] [ fyllnad ] [ #### ]
    t.ex.  "10001;AAAA....AAAA####"
"""

import socket
import time

# ===== INSTALLNINGAR - andra dessa per uppgift =====
MOTTAGAR_IP    = "127.0.0.1"   # ANDRA till mottagardatorns IP-adress
MOTTAGAR_PORT  = 5005
ANTAL_PAKET    = 600           # B1: 600 (30 s)  |  B2: 900 (20 s)  |  B3: utoka rejalt
PAKET_PER_SEK  = 20            # B1: 20  |  B2: 45
PAYLOAD_STORLEK = 1465         # bytes i datadelen
START_NUMMER   = 10001

# Sleep-lage (anvands i Del B3 - stresstest)
#   "normal" -> time.sleep(1/PAKET_PER_SEK)   (vanlig kontrollerad takt)
#   "noll"   -> time.sleep(0)                 (B3a)
#   "ingen"  -> ingen sleep alls              (B3b)
SLEEP_LAGE = "normal"
# ====================================================


def bygg_meddelande(nummer):
    """Bygger ett meddelande pa exakt PAYLOAD_STORLEK byte."""
    prefix = f"{nummer};"          # t.ex. "10001;"
    slut = "####"                  # markerar att datadelen ar slut
    fyllnad_langd = PAYLOAD_STORLEK - len(prefix) - len(slut)
    fyllnad = "A" * fyllnad_langd   # fyller pa med bokstaven A
    meddelande = prefix + fyllnad + slut
    return meddelande.encode("ascii")


def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    fordrojning = 1 / PAKET_PER_SEK   # sekunder mellan varje paket

    print(f"UDP-sandare startar")
    print(f"  Mal:          {MOTTAGAR_IP}:{MOTTAGAR_PORT}")
    print(f"  Antal paket:  {ANTAL_PAKET}")
    print(f"  Onskad takt:  {PAKET_PER_SEK} paket/sek")
    print(f"  Sleep-lage:   {SLEEP_LAGE}")
    if SLEEP_LAGE == "normal":
        print(f"  Sleep-tid:    {fordrojning*1000:.2f} ms mellan paket")
    print("-" * 40)

    start = time.time()
    for i in range(ANTAL_PAKET):
        nummer = START_NUMMER + i
        paket = bygg_meddelande(nummer)
        sock.sendto(paket, (MOTTAGAR_IP, MOTTAGAR_PORT))

        if SLEEP_LAGE == "normal":
            time.sleep(fordrojning)
        elif SLEEP_LAGE == "noll":
            time.sleep(0)
        # "ingen": gor ingenting - skicka sa fort det gar

    total_tid = time.time() - start
    faktisk_takt = ANTAL_PAKET / total_tid

    print(f"Klart!")
    print(f"  Skickade {ANTAL_PAKET} paket pa {total_tid:.2f} sekunder")
    print(f"  Faktisk takt: {faktisk_takt:.1f} paket/sek")
    sock.close()


if __name__ == "__main__":
    main()
