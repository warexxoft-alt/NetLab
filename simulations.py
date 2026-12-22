"""Lab engines: line coding, modulation + noise, error detection/correction, TCP/UDP socket demos."""
import math
import random
import socket
import threading

import numpy as np


def line_code(bits, scheme):
    lv, last, ami = [], -1, -1
    for b in bits:
        if scheme == "NRZ-L": lv += [1 if b else -1] * 2
        elif scheme == "NRZ-I":
            if b: last = -last
            lv += [last] * 2
        elif scheme == "RZ": lv += [1, 0] if b else [-1, 0]
        elif scheme == "Manchester": lv += [-1, 1] if b else [1, -1]
        elif scheme == "AMI":
            if b: ami = -ami; lv += [ami] * 2
            else: lv += [0, 0]
    return lv


def modulate(bits, scheme, spb=100, fc=4):
    t = np.arange(spb) / spb
    out = []
    for b in bits:
        if scheme == "ASK": out.append((1.0 if b else 0.0) * np.sin(2 * np.pi * fc * t))
        elif scheme == "FSK": out.append(np.sin(2 * np.pi * (2 * fc if b else fc) * t))
        else: out.append(np.sin(2 * np.pi * fc * t + (0 if b else np.pi)))
    return np.concatenate(out)


def demodulate(sig, scheme, spb=100, fc=4):
    t = np.arange(spb) / spb
    s1, s2 = np.sin(2 * np.pi * fc * t), np.sin(2 * np.pi * 2 * fc * t)
    bits = []
    for k in range(len(sig) // spb):
        seg = sig[k * spb:(k + 1) * spb]
        c1, c2 = seg @ s1 / spb, seg @ s2 / spb
        if scheme == "ASK": bits.append(int(c1 > 0.25))
        elif scheme == "FSK": bits.append(int(abs(c2) > abs(c1)))
        else: bits.append(int(c1 > 0))
    return bits


def add_noise(sig, snr_db):
    sigma = math.sqrt(0.5 / 10 ** (snr_db / 10))
    return sig + np.random.normal(0, sigma, len(sig))


def crc_div(bits, poly):
    p, n, b = [int(c) for c in poly], len(poly) - 1, list(bits)
    for i in range(len(b) - n):
        if b[i]:
            for j in range(len(p)): b[i + j] ^= p[j]
    return b[-n:]


def to_words(bits):
    bits = list(bits) + [0] * (-len(bits) % 16)
    return [int("".join(map(str, bits[i:i + 16])), 2) for i in range(0, len(bits), 16)]


def fold(words):
    s = sum(words)
    while s >> 16: s = (s & 0xFFFF) + (s >> 16)
    return s


def encode(method, bits, poly=None):
    if method == "Even parity": return bits + [sum(bits) % 2]
    if method == "Internet checksum":
        ck = (~fold(to_words(bits))) & 0xFFFF
        return list(bits) + [int(x) for x in f"{ck:016b}"]
    if method == "CRC": return bits + crc_div(bits + [0] * (len(poly) - 1), poly)
    if method == "Hamming(7,4)":
        bits = bits + [0] * (-len(bits) % 4); out = []
        for i in range(0, len(bits), 4):
            d1, d2, d3, d4 = bits[i:i + 4]
            out += [d1 ^ d2 ^ d4, d1 ^ d3 ^ d4, d1, d2 ^ d3 ^ d4, d2, d3, d4]
        return out


def check(method, cw, poly=None, n_data=None):
    """Return (ok, corrected_codeword)."""
    if method == "Even parity": return sum(cw) % 2 == 0, cw
    if method == "Internet checksum":
        return fold(to_words(cw[:-16]) + [int("".join(map(str, cw[-16:])), 2)]) == 0xFFFF, cw
    if method == "CRC": return not any(crc_div(cw, poly)), cw
    if method == "Hamming(7,4)":
        out, ok = [], True
        for i in range(0, len(cw), 7):
            c = list(cw[i:i + 7]); sidx = (c[0] ^ c[2] ^ c[4] ^ c[6]) + 2 * (c[1] ^ c[2] ^ c[5] ^ c[6]) + 4 * (c[3] ^ c[4] ^ c[5] ^ c[6])
            if sidx: ok = False; c[sidx - 1] ^= 1
            out += c
        return ok, out


def hamming_data(cw): return [b for i in range(0, len(cw), 7) for b in (cw[i + 2], cw[i + 4], cw[i + 5], cw[i + 6])]


CRCS = {"CRC-8 (x^8+x^2+x+1)": "100000111", "CRC-16-CCITT": "10001000000100001",
        "CRC-32": "100000100110000010001110110110111", "Custom": ""}


def tcp_demo(msgs):
    log = []
    srv = socket.socket(); srv.bind(("127.0.0.1", 0)); srv.listen(1); port = srv.getsockname()[1]

    def serve():
        conn, _ = srv.accept()
        with conn:
            while True:
                data = conn.recv(1024)
                if not data: break
                conn.sendall(b"ACK:" + data.upper())
        srv.close()
    t = threading.Thread(target=serve, daemon=True); t.start()
    c = socket.socket(); c.settimeout(3); c.connect(("127.0.0.1", port))
    log.append(f"[TCP] 3-way handshake complete: client {c.getsockname()} <-> server 127.0.0.1:{port}")
    for m in msgs:
        c.sendall(m.encode()); r = c.recv(1024).decode()
        log.append(f"client -> server: {m!r}   |   server -> client: {r!r}")
    c.close(); t.join(2); log.append("[TCP] connection closed (FIN/ACK exchange)")
    return log


def udp_demo(msgs, loss, retries):
    log = []
    srv = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); srv.bind(("127.0.0.1", 0)); srv.settimeout(0.3)
    port, stop = srv.getsockname()[1], threading.Event()

    def serve():
        while not stop.is_set():
            try: data, addr = srv.recvfrom(1024)
            except socket.timeout: continue
            srv.sendto(b"ACK:" + data.upper(), addr)
    t = threading.Thread(target=serve, daemon=True); t.start()
    cl = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); cl.settimeout(0.5)
    for m in msgs:
        for a in range(retries + 1):
            if random.random() < loss:
                log.append(f"{m!r}: attempt {a+1} LOST in network (simulated {loss:.0%} loss)"); continue
            cl.sendto(m.encode(), ("127.0.0.1", port))
            try:
                r, _ = cl.recvfrom(1024); log.append(f"{m!r}: attempt {a+1} delivered, reply {r.decode()!r}"); break
            except socket.timeout: log.append(f"{m!r}: attempt {a+1} timeout")
        else: log.append(f"{m!r}: GIVEN UP after {retries+1} attempts (UDP offers no guarantee)")
    stop.set(); t.join(1); srv.close(); cl.close()
    return log
