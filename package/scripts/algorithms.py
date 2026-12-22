"""CPE 451 instructional algorithms; Python 3.10 standard library."""
from collections import Counter
import heapq
import itertools
import struct


def crc_remainder(bits, generator):
    if (not bits or set(bits) - {'0', '1'} or
        len(generator) < 2 or set(generator) - {'0', '1'} or
        generator[0] != '1' or generator[-1] != '1'):
        raise ValueError('Use binary data and a generator starting/ending in 1')
    work = list(map(int, bits))
    poly = list(map(int, generator))
    for i in range(len(work) - len(poly) + 1):
        if work[i]:
            for j, bit in enumerate(poly):
                work[i + j] ^= bit
    return ''.join(map(str, work[-(len(poly) - 1):]))


def crc_encode(data, generator):
    r = len(generator) - 1
    return data + crc_remainder(data + '0' * r, generator)


def hamming_encode(data):
    if len(data) != 4 or set(data) - {'0', '1'}:
        raise ValueError('Exactly four binary data bits required')
    a = [0] * 8  # indices 1..7 represent code positions
    for pos, bit in zip((3, 5, 6, 7), map(int, data)):
        a[pos] = bit
    for p in (1, 2, 4):
        a[p] = sum(a[j] for j in range(1, 8) if j & p) % 2
    return ''.join(map(str, a[1:]))


def hamming_decode_single(received):
    # Valid only when at most one bit is wrong; NOT SECDED.
    if len(received) != 7 or set(received) - {'0', '1'}:
        raise ValueError('Exactly seven binary code bits required')
    a = [0] + list(map(int, received))
    syndrome = 0
    for p in (1, 2, 4):
        if sum(a[j] for j in range(1, 8) if j & p) % 2:
            syndrome |= p
    if syndrome:
        a[syndrome] ^= 1
    return ''.join(str(a[j]) for j in (3, 5, 6, 7)), syndrome


def huffman_codes(text):
    if not text:
        return {}
    serial = itertools.count()
    heap = [(count, next(serial), ch)
            for ch, count in sorted(Counter(text).items())]
    heapq.heapify(heap)
    while len(heap) > 1:
        w1, _, left = heapq.heappop(heap)
        w2, _, right = heapq.heappop(heap)
        heapq.heappush(heap, (w1 + w2, next(serial), (left, right)))
    codes = {}
    def walk(node, prefix):
        if isinstance(node, str):
            codes[node] = prefix or '0'
        else:
            walk(node[0], prefix + '0')
            walk(node[1], prefix + '1')
    walk(heap[0][2], '')
    return codes


def huffman_decode(bits, codes):
    inverse = {v: k for k, v in codes.items()}
    if len(inverse) != len(codes):
        raise ValueError('Duplicate codewords')
    words = list(inverse)
    if any(not w or set(w) - {'0', '1'} for w in words):
        raise ValueError('Invalid codeword')
    if any(a != b and b.startswith(a) for a in words for b in words):
        raise ValueError('Codebook is not prefix free')
    out, prefix = [], ''
    for bit in bits:
        if bit not in '01':
            raise ValueError('Invalid bit')
        prefix += bit
        if prefix in inverse:
            out.append(inverse[prefix])
            prefix = ''
        elif not any(w.startswith(prefix) for w in words):
            raise ValueError('Invalid encoded path')
    if prefix:
        raise ValueError('Truncated codeword')
    return ''.join(out)


def recv_exact(sock, count):
    chunks = bytearray()
    while len(chunks) < count:
        part = sock.recv(count - len(chunks))
        if not part:
            raise EOFError('Connection ended before record was complete')
        chunks.extend(part)
    return bytes(chunks)


def send_record(sock, payload):
    if len(payload) > 4096:
        raise ValueError('Payload limit is 4096 bytes')
    sock.sendall(struct.pack('!I', len(payload)) + payload)


def recv_record(sock):
    length = struct.unpack('!I', recv_exact(sock, 4))[0]
    if length > 4096:
        raise ValueError('Record exceeds 4096-byte limit')
    return recv_exact(sock, length)


if __name__ == '__main__':
    assert crc_encode('1101', '1011') == '1101001'
    assert crc_encode('1010', '1011') == '1010011'
    assert hamming_encode('1011') == '0110011'
    tests = 0
    for n in range(16):
        data = f'{n:04b}'
        code = hamming_encode(data)
        assert hamming_decode_single(code) == (data, 0)
        for i in range(7):
            bad = code[:i] + str(1 - int(code[i])) + code[i+1:]
            assert hamming_decode_single(bad) == (data, i + 1)
            tests += 1
    for text in ('', 'AAAA', 'ABACABAD', 'CPE 451 networks', 'café λ'):
        codes = huffman_codes(text)
        bits = ''.join(codes[c] for c in text)
        assert huffman_decode(bits, codes) == text
    print(f'PASS: {tests} single-error Hamming cases; CRC and Huffman tests')
