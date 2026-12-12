# Network Programming in Python

Two socket programming assignments from the course **Network-Based Systems (ET1524)** at Blekinge Institute of Technology (BTH), spring 2026. The programs use only Python's built-in `socket` module, and the traffic was checked in Wireshark.

| Folder | Assignment |
| --- | --- |
| [`web-browser/`](web-browser/) | A minimal web browser: an HTTP GET request over a plain TCP socket |
| [`udp-tcp-streaming/`](udp-tcp-streaming/) | Streaming numbered messages over UDP and TCP, with checks for lost and out-of-order messages |

Code comments and program output are in Swedish, because the course was taught in Swedish.

## 1. A minimal web browser

`web_browser.py` connects to a web server on port 80 and writes the HTTP/1.1 request by hand: the request line, the `Host` and `Connection: close` headers and the empty line that ends the request. It then reads from the socket until the server closes the connection and prints the whole response: status line, headers and HTML body.

The server was a tic-tac-toe service used in the course. The board is sent in the URL (`?board=xoxoeoeex`), and the server answers with a page that shows its next move. In Wireshark I followed the GET request, the `200 OK` response and the flow graph between my computer and the server.

## 2. Streaming over UDP and TCP

A sender streams messages of exactly 1465 bytes at a fixed rate. Each message starts with a sequence number and ends with a marker:

```
10001;AAAA...AAAA####
```

The receiver reads the number in each message and reports gaps (possible packet loss) and messages that arrive out of order.

| File | What it does |
| --- | --- |
| `udp_sender.py` | Sends a set number of datagrams at a set rate with `time.sleep(1 / rate)`. Two stress-test modes: `sleep(0)` and no sleep at all |
| `udp_receiver.py` | Counts received datagrams, gaps and late packets, and prints a summary when it is stopped with Ctrl+C |
| `tcp_sender.py` | Sends the same messages over one TCP connection with `sendall` |
| `tcp_receiver.py` | TCP is a byte stream without message borders, so it buffers the incoming bytes and cuts them into 1465-byte messages before it checks the order |

This part was a pair lab: the sender and the receiver ran on two laptops on the BTH wifi, and both sides captured the traffic in Wireshark.

The receiver and the sender after a test run on one computer, with 600 messages at 20 per second:

![UDP receiver and sender after 600 messages: all 600 received, no gaps and no reordering, real rate 19.9 messages per second](docs/udp-streaming.png)

### Results

| Test | Result |
| --- | --- |
| UDP, 20 messages/s for 30 s | Real rate 19.8 messages/s. No loss and no reordering |
| UDP, 45 messages/s for 20 s | Stable. No loss and no reordering |
| UDP stress test, 50,000 messages | About 11,100 messages/s with `sleep(0)` and 10,900 messages/s with no sleep |
| TCP, 20 and 45 messages/s | Stable. Everything arrived in order and no retransmissions were seen |

### What I learned

- `time.sleep()` is precise enough for a steady rate, but the operating system wakes the program a little late, so 20 messages/s became 19.8.
- In the stress test, `sleep(0)` and no sleep gave almost the same rate on Windows. The limit was the operating system's network stack and the network card, not the sleep call.
- With TCP, Wireshark showed three to four times more packets than the program sent. Part of that is the ACKs coming back. Another part is the message size: 1465 bytes is a little more than one TCP segment carries on a normal network (1460 bytes), so a message never fits in a single segment.
- UDP is lighter and suits real-time streaming, where a lost packet is better than a late one. TCP costs more overhead but delivers everything, in order.

### What I would improve

The receivers reset the expected number after every message, so one late message is counted as two gaps and one out-of-order message. Comparing with the highest number seen so far would count it once.

## How to run

Python 3, no packages to install.

```bash
# Web browser (connects to the course's test server)
python3 web-browser/web_browser.py

# UDP: start the receiver first, then the sender in a second terminal
python3 udp-tcp-streaming/udp_receiver.py
python3 udp-tcp-streaming/udp_sender.py
# UDP has no end of stream, so stop the receiver with Ctrl+C to see the summary

# TCP: start the receiver first, then the sender
python3 udp-tcp-streaming/tcp_receiver.py
python3 udp-tcp-streaming/tcp_sender.py
# The TCP receiver prints its summary when the sender closes the connection
```

The settings are at the top of each file: `ANTAL_PAKET` (number of messages), `PAKET_PER_SEK` (messages per second) and `SLEEP_LAGE` (sleep mode). Both senders send to `127.0.0.1` by default. To run between two computers, set `MOTTAGAR_IP` to the receiver's IP address and allow the port (UDP 5005, TCP 5006) in the receiver's firewall. To point the web browser at another server, change `serverName` and the `Host` header.
