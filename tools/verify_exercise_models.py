"""Verification of the textbook's exercise models (textbook Appendix E, 42 checks).
Run: python tools/verify_exercise_models.py   - tests calculations and small software models only;
it does not prove that a router, firewall or production database has been configured or secured."""
import math, ipaddress, struct, statistics, tempfile, hashlib, shutil, sys, os
from pathlib import Path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "package", "scripts"))
from algorithms import crc_encode, crc_remainder, huffman_codes

checks = []


def check(label, condition):
    assert condition, label
    checks.append(label)


def run():
    checks.clear()
    check('1.1 source rate', 25 * 240 * 8 / 2 == 24000)
    check('1.2 raw image size', 640 * 480 * 24 // 8 == 921600)
    check('1.3 delays', math.isclose(2000 * 8 / 20e6 + 100e3 / 2e8, .0013))
    check('1.4 mesh edges', 6 * 5 // 2 == 15)
    check('1.5 port allocation', 16 - (10 + 1 + 1 + 1) == 3)
    check('2.2 bit rate', 5000 * math.log2(64) == 30000)
    check('2.3 Shannon bound', math.isclose(1e6 * math.log2(101) / 1e6, 6.658211482751795))
    check('2.4 Nyquist bound', 2 * 4000 * math.log2(4) == 16000)
    check('3.1 UART efficiency', 19200 * 7 / 10 == 13440)
    check('3.2 block efficiency', math.isclose(512 / 544, 0.9411764705882353))
    check('3.3 in-flight bytes', 10e6 * .05 / 8 == 62500)
    check('3.4 stop and wait', math.isclose((2000 * 8 / 2e6) / (.008 + .032), .2))
    check('4.3 efficiency', math.isclose(800 / 858, 0.9324009324009324))
    check('5.1 SYN acknowledgement', 700 + 1 == 701)
    check('5.2 window bound', 256000 * 8 / .08 == 25.6e6)
    check('6.1 even parity limitation', sum(map(int, '11101000')) % 2 == sum(map(int, '00101000')) % 2 == 0)
    check('6.2 CRC result', crc_encode('1010', '1011') == '1010011' and crc_remainder('1010011', '1011') == '000')
    check('6.3 code rate and bound', math.isclose(11 / 15, .7333333333333333) and (3 - 1) // 2 == 1)
    check('6.4 sequence spaces', 2 ** 4 - 1 == 15 and 2 ** 3 == 8)
    s = 0x1234 + 0xF234; s = (s & 0xffff) + (s >> 16)
    check('6.5 checksum', ((~s) & 0xffff) == 0xfb96 and s + 0xfb96 == 0xffff)
    codes = huffman_codes('AAAABBBCCD')
    check('7.1 Huffman mean', math.isclose(sum(len(codes[c]) for c in 'AAAABBBCCD') / 10, 1.9))
    book = {'A': '0', 'B': '10', 'C': '110', 'D': '111'}
    check('7.2 encoded record', ''.join(book[x] for x in 'ABCD') == '010110111')
    check('7.3 size measures', 12000 / 7500 == 1.6 and 1 - 7500 / 12000 == .375)
    check('7.4 break even', 5 * 134 + 400 < 8 * 134 and not 5 * 133 + 400 < 8 * 133)
    check('8.2 wire efficiency', math.isclose(1000 / 1038, .9633911368015414))
    mac = {'C': 3}; mac['C'] = 5; check('8.3 learning model', mac['C'] == 5)
    net = ipaddress.ip_interface('172.16.5.130/27').network
    check('9.1 subnet bounds', str(net.network_address) == '172.16.5.128' and str(net.broadcast_address) == '172.16.5.159' and len(list(net.hosts())) == 30)
    nets = [ipaddress.ip_network(x) for x in ['192.168.60.0/26', '192.168.60.64/27', '192.168.60.96/28']]
    check('9.2 VLSM alignment', all(not a.overlaps(b) for i, a in enumerate(nets) for b in nets[i + 1:]) and [n.num_addresses - 2 for n in nets] == [62, 30, 14])
    check('9.3 IPv6 expansion', ipaddress.IPv6Address('2001:db8:10::5').exploded == '2001:0db8:0010:0000:0000:0000:0000:0005')
    check('10.3 path comparison', sum([4, 7, 9]) == 20 < 25)
    operations, effects = {}, []

    def pay(key, payload):
        if key in operations:
            old, result = operations[key]
            if old != payload: raise ValueError('key reused with different payload')
            return result
        result = {'status': 'committed', 'amount': payload}
        effects.append(payload); operations[key] = (payload, result)
        return result
    check('11.3 keyed retry', pay('op-1', 5000) == pay('op-1', 5000) and len(effects) == 1)
    check('11.4 RPO interval comparison', 6 > 2)
    mode = 0o750
    check('12.5 permission fields', ((mode >> 6) & 7, (mode >> 3) & 7, mode & 7) == (7, 5, 0))
    check('13.3 network byte order', struct.pack('!I', 258).hex(' ') == '00 00 01 02')
    raw = {'request_id': 'r1', 'method': 'GET', 'path': '/courses', 'status': 200, 'duration_ms': 12, 'password': 'dummy', 'token': 'dummy'}
    safe = {k: raw[k] for k in ('request_id', 'method', 'path', 'status', 'duration_ms')}
    check('13.5 log allowlist', 'password' not in safe and 'token' not in safe)
    permit_ssh = lambda src: ipaddress.ip_address(src) in ipaddress.ip_network('192.168.30.0/24')
    check('14.1 policy model', permit_ssh('192.168.30.10') and not permit_ssh('192.168.10.10'))
    check('14.3 availability', math.isclose(100 * (1 - 120 / (30 * 24 * 60)), 99.72222222222223))
    live = {'file': 'original'}; replica = live.copy(); backup = live.copy(); del live['file']; del replica['file']
    check('14.4 replication limitation', 'file' not in replica and backup['file'] == 'original')
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory); original = root / 'synthetic.txt'; copy = root / 'backup.txt'
        original.write_bytes(b'CPE451 synthetic restore test\n'); digest = hashlib.sha256(original.read_bytes()).hexdigest()
        shutil.copyfile(original, copy); original.unlink(); shutil.copyfile(copy, original)
        check('14.5 byte restore', hashlib.sha256(original.read_bytes()).hexdigest() == digest)
    check('15.1 goodput', 25e6 * 8 / 10 == 20e6)
    check('15.2 missing datagrams', math.isclose((2000 - 1940) / 2000, .03))
    check('15.3 sample statistics', statistics.mean([8, 10, 12]) == 10 and statistics.stdev([8, 10, 12]) == 2)
    return list(checks)


if __name__ == '__main__':
    done = run()
    print(f'PASS: {len(done)} calculation and model checks')
