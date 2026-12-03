#!/usr/bin/env python3
"""Salje poruku za redom na serijski port, ili prisluskuje port.

Pokretanje:
    python com_spam.py                         # salje, COM6 @ 9600
    python com_spam.py COM6 115200             # drugi port / brzina
    python com_spam.py COM6 9600 --delay 100   # pauza izmedju slanja u ms
    python com_spam.py COM6 9600 --chunk 10    # koliko poruka po slanju
    python com_spam.py COM6 9600 --mode listen # samo prisluskuje i ispisuje

Potrebno: pip install pyserial
"""
import argparse
import time

import serial

MESSAGE = b"Hello World!\r\n"


def send(ser, args):
    data = MESSAGE * args.chunk
    print(f"Saljem {MESSAGE!r} na {args.port} @ {args.baud} 8N1. Ctrl+C za kraj.")
    total = 0
    try:
        while True:
            ser.write(data)
            ser.flush()
            total += len(data)
            print(f"\rPoslato: {total}", end="", flush=True)
            if args.delay:
                time.sleep(args.delay / 1000)
    except KeyboardInterrupt:
        print(f"\nKraj, poslato {total} bajtova.")


def listen(ser, args):
    print(f"Prisluskujem {args.port} @ {args.baud} 8N1. Ctrl+C za kraj.")
    total = 0
    try:
        while True:
            data = ser.read(256)
            if not data:
                continue
            total += len(data)
            text = data.decode("ascii", errors="replace").replace("\r", "\\r").replace("\n", "\\n")
            print(f"RX {len(data):3d} B (ukupno {total}): {data.hex(' ')}  |{text}|")
    except KeyboardInterrupt:
        print(f"\nKraj, primljeno {total} bajtova.")


def main():
    ap = argparse.ArgumentParser(description="Salje ili prisluskuje serijski port")
    ap.add_argument("port", nargs="?", default="COM6")
    ap.add_argument("baud", nargs="?", type=int, default=9600)
    ap.add_argument("--mode", choices=["send", "listen"], default="send",
                    help="send = salje poruku u petlji, listen = samo prima i ispisuje")
    ap.add_argument("--delay", type=float, default=0, help="pauza izmedju slanja [ms]")
    ap.add_argument("--chunk", type=int, default=1, help="broj poruka po jednom slanju")
    args = ap.parse_args()

    ser = serial.Serial(args.port, args.baud, bytesize=8, parity="N", stopbits=1,
                        timeout=0.05, rtscts=False, xonxoff=False)
    try:
        if args.mode == "listen":
            listen(ser, args)
        else:
            send(ser, args)
    finally:
        ser.close()


if __name__ == "__main__":
    main()
