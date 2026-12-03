#!/usr/bin/env python3
"""Echo na serijskom portu: sve sto primi, vrati nazad.

Bajtovi se skupljaju dok linija ne utihne (pauza --gap ms), pa se cela
poruka vraca odjednom. Tako echo ne krene dok druga strana jos salje,
sto je obavezno na RS485 (half-duplex).

Pokretanje:
    python com_echo.py                      # pita za port i brzinu
    python com_echo.py COM4 9600            # direktno
    python com_echo.py COM4 9600 --no-echo  # samo prikaz, bez slanja nazad
    python com_echo.py COM4 9600 --gap 50   # pauza za kraj poruke u ms

Potrebno: pip install pyserial
"""
import argparse
import time

import serial
from serial.tools import list_ports


def choose_port():
    ports = sorted(list_ports.comports(), key=lambda p: p.device)
    if not ports:
        raise SystemExit("Nema dostupnih serijskih portova.")
    for i, p in enumerate(ports):
        print(f"  [{i}] {p.device}  {p.description}")
    sel = input("Port (broj ili ime, npr. COM4): ").strip()
    if sel.isdigit() and int(sel) < len(ports):
        return ports[int(sel)].device
    return sel


def choose_baud():
    sel = input("Brzina [9600]: ").strip()
    return int(sel) if sel else 9600


def main():
    ap = argparse.ArgumentParser(description="Serijski echo")
    ap.add_argument("port", nargs="?")
    ap.add_argument("baud", nargs="?", type=int)
    ap.add_argument("--no-echo", action="store_true", help="samo prikazi, ne vracaj")
    ap.add_argument("--gap", type=float, default=20, help="pauza [ms] koja zavrsava poruku")
    args = ap.parse_args()

    port = args.port or choose_port()
    baud = args.baud or choose_baud()

    ser = serial.Serial(port, baud, bytesize=8, parity="N", stopbits=1,
                        timeout=0.005, rtscts=False, xonxoff=False)
    mode = "samo prijem" if args.no_echo else "echo"
    print(f"{mode} na {port} @ {baud} 8N1, gap {args.gap:g} ms. Ctrl+C za kraj.")
    total = 0
    buf = bytearray()
    last = 0.0
    try:
        while True:
            data = ser.read(256)
            now = time.monotonic()
            if data:
                buf += data
                last = now
                continue
            if not buf or (now - last) * 1000 < args.gap:
                continue
            if not args.no_echo:
                ser.write(buf)
            total += len(buf)
            text = buf.decode("ascii", errors="replace").replace("\r", "\\r").replace("\n", "\\n")
            print(f"RX {len(buf):3d} B (ukupno {total}): {buf.hex(' ')}  |{text}|")
            buf.clear()
    except KeyboardInterrupt:
        print(f"\nKraj, primljeno {total} bajtova.")
    finally:
        ser.close()


if __name__ == "__main__":
    main()
