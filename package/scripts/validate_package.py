"""Finite reproducibility checks for the CPE451 teaching models. Standard library only."""
import csv,json,math,statistics,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
from algorithms import crc_encode,crc_remainder,hamming_encode,hamming_decode_single,huffman_codes,huffman_decode
from simulator import shortest,route_report,edges,distance_vector
r=json.loads((R/'case_results.json').read_text());m=json.loads((R/'datasets/manifest.json').read_text())
assert len(m)==15
for record in m:
 with (R/'datasets'/record['file']).open() as f:
  reader=csv.DictReader(f);assert reader.fieldnames==record['fields'];assert len(list(reader))==record['rows']
assert math.isclose(r['3'][2]['payload_bps'],74902.47074122237,rel_tol=1e-8) or any(math.isclose(x['payload_bps'],74902.47074122237,rel_tol=1e-8) for x in r['3'])
assert [x['packet'] for x in r['4'] if x['exceeds_mtu']]==[5,6]
assert r['5'][0]['raw_rto_ms']==300 and r['5'][0]['recommended_floor_rto_ms']==1000
assert math.isclose(r['5'][1]['srtt_ms'],102.5)
assert r['6']['trials']==32 and r['6']['changed']==24
assert r['7']['total_bits']==r['7']['coded_bits']+128
assert r['8'][6]['action']=='forward port 5'
assert r['9'][2]['issues']==['gateway off link'] and 'duplicate address' in r['9'][4]['issues']
assert r['11']==dict(new_effects=3,replays=2,rejected_mismatched_keys=1,committed_units=1000,reopen_verified=True)
assert [x['allowed'] for x in r['12']]==[True,True,False,False,True,False]
assert r['13']['total_requests']==6 and r['13']['transport_errors']==1
assert r['14']['union_downtime_min']==55
assert r['15']['paired_differences']==[1,2,1,2,4]
assert math.isclose(r['15']['ci95_low'],.479278386208,abs_tol=1e-10)
from algorithms import send_record,recv_record
import socket,struct
a,b=socket.socketpair()
try:
 payload='café λ'.encode('utf-8');send_record(a,payload);assert recv_record(b)==payload
 a.sendall(struct.pack('!I',65535))
 try:recv_record(b);raise AssertionError('Oversize record accepted')
 except ValueError:pass
finally:a.close();b.close()
for row in csv.DictReader((R/'datasets/ch06_errors.csv').open()):assert crc_remainder(row['received'],row['generator'])==row['remainder']
# Exhaustive single-error Hamming checks and CRC single-bit checks for one generator.
for n in range(16):
 word=hamming_encode(f'{n:04b}')
 for i in range(7):
  corrupted=word[:i]+str(1-int(word[i]))+word[i+1:]
  out=hamming_decode_single(corrupted)
  assert out[0]==f'{n:04b}'
for n in range(32):
 word=crc_encode(f'{n:05b}','1011');assert set(crc_remainder(word,'1011'))=={'0'}
 for i in range(len(word)):
  changed=word[:i]+str(1-int(word[i]))+word[i+1:]
  assert set(crc_remainder(changed,'1011'))!={'0'}
for s in ['ABRACADABRA','AAAAA','a b c a b','001101']:
 c=huffman_codes(s);b=''.join(c[x] for x in s);assert huffman_decode(b,c)==s
rr=route_report();assert rr['baseline']['path']==['R1','R2','R4'] and rr['baseline']['cost']==4
assert rr['after_R2_R4_failure']['path']==['R1','R3','R4'] and rr['after_R2_R4_failure']['cost']==6
assert distance_vector(edges())['final']['R1']==shortest(edges())['distances']
# IPv4 fragments for 4000-byte packet, 20-byte header and MTU 1500.
capacity=((1500-20)//8)*8;lengths=[capacity,capacity,3980-2*capacity]
assert lengths==[1480,1480,1020] and [sum(lengths[:i])//8 for i in range(3)]==[0,185,370]
# Policy intent truth table, independent of unexecuted device syntax.
import ipaddress
for v,src,dst,expected in [(4,'192.168.10.10','192.168.30.10',False),(4,'192.168.10.10','192.168.20.10',True),(6,'2001:db8:451:10::10','2001:db8:451:30::10',False),(6,'2001:db8:451:10::10','2001:db8:451:20::10',True)]:
 prefix='192.168.30.0/24' if v==4 else '2001:db8:451:30::/64'
 assert (ipaddress.ip_address(dst) not in ipaddress.ip_network(prefix))==expected
print('PASS: 15 dataset schemas/results; 112 Hamming single-error cases; 256 CRC single-bit cases; Huffman round trips; policy intent checks. No device execution asserted.')
