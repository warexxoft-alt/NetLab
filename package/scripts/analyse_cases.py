"""Analyse the supplied synthetic datasets; standard library only."""
import csv,json,math,ipaddress,statistics,sqlite3,tempfile
from pathlib import Path
R=Path(__file__).resolve().parents[1];D=R/'datasets';results={}
def rows(n):return list(csv.DictReader(next(D.glob(f'ch{n:02}_*.csv')).open(encoding='utf-8')))
a=rows(1);payload=sum(8*float(x['payload_bytes'])/float(x['period_s']) for x in a);wire=sum(8*(float(x['payload_bytes'])+float(x['overhead_bytes']))/float(x['period_s']) for x in a)
results[1]=dict(payload_bps=payload,offered_bps=wire,margin_25_bps=1.25*wire,per_source=[dict(source_id=x['source_id'],payload_bps=8*float(x['payload_bytes'])/float(x['period_s']),overhead_bps=8*float(x['overhead_bytes'])/float(x['period_s'])) for x in a])
results[2]=[dict(channel=x['channel_id'],linear_snr=10**(float(x['snr_db'])/10),capacity_bps=float(x['bandwidth_hz'])*math.log2(1+10**(float(x['snr_db'])/10)),nyquist_bps=2*float(x['bandwidth_hz'])*math.log2(int(x['states']))) for x in rows(2)]
results[3]=[dict(format=x['format'],line_bps=float(x['line_bps']),idle_us=float(x['idle_us']),payload_bps=int(x['data_bits'])/((int(x['data_bits'])+int(x['start_bits'])+int(x['parity_bits'])+int(x['stop_bits']))/float(x['line_bps'])+float(x['idle_us'])*1e-6)) for x in rows(3)]
results[4]=[dict(packet=int(x['packet_id']),total_ip_bytes=int(x['payload_bytes'])+int(x['ip_header_bytes'])+int(x['tcp_header_bytes']),payload_fraction_in_defined_frame=int(x['payload_bytes'])/(int(x['payload_bytes'])+int(x['ip_header_bytes'])+int(x['tcp_header_bytes'])+int(x['link_overhead_bytes'])),exceeds_mtu=(int(x['payload_bytes'])+int(x['ip_header_bytes'])+int(x['tcp_header_bytes'])>int(x['mtu_bytes']))) for x in rows(4)]
sr=vr=None;rt=[]
for x in rows(5):
 sample=float(x['rtt_ms'])
 if sr is None:sr=sample;vr=sample/2
 else:vr=.75*vr+.25*abs(sr-sample);sr=.875*sr+.125*sample
 raw=sr+max(float(x['clock_granularity_ms']),4*vr)
 rt.append(dict(sample=int(x['sample_id']),window_bound_bps=8*int(x['window_bytes'])/(sample/1000),srtt_ms=sr,rttvar_ms=vr,raw_rto_ms=raw,recommended_floor_rto_ms=max(1000,raw)))
results[5]=rt
err=rows(6);results[6]=dict(trials=len(err),changed=sum(int(x['flipped_bits'])>0 for x in err),detected=sum(set(x['remainder'])!={'0'} for x in err),undetected_changed=sum(int(x['flipped_bits'])>0 and set(x['remainder'])=={'0'} for x in err))
import sys,heapq,itertools
# Keep the source-code implementation with the dataset package.
sys.path.insert(0,str(R/'scripts'))
from algorithms import huffman_codes,huffman_decode
freq={x['symbol']:int(x['count']) for x in rows(7)};text=''.join(k*v for k,v in freq.items());code=huffman_codes(text);bits=''.join(code[c] for c in text);assert huffman_decode(bits,code)==text
N=len(text);H=-sum(v/N*math.log2(v/N) for v in freq.values());results[7]=dict(code=code,entropy=H,mean_bits=len(bits)/N,raw_bits=8*N,coded_bits=len(bits),metadata_bits=128,total_bits=len(bits)+128)
table={};events=[]
for x in rows(8):
 v=int(x['vlan']);p=int(x['ingress']);table[(v,x['source'])]=p;target=table.get((v,x['destination']))
 action='flood' if target is None else 'filter same port' if target==p else f'forward port {target}'
 events.append(dict(event=int(x['event']),vlan=v,action=action))
results[8]=events
seen=set();issues=[]
for x in rows(9):
 net=ipaddress.ip_interface(f"{x['address']}/{x['prefix']}").network;ip=ipaddress.ip_address(x['address']);gw=ipaddress.ip_address(x['gateway']);fault=[]
 if gw not in net:fault.append('gateway off link')
 if ip in [net.network_address,net.broadcast_address]:fault.append('reserved host address')
 if x['address'] in seen:fault.append('duplicate address')
 seen.add(x['address']);issues.append(dict(host=x['host'],issues=fault))
results[9]=issues
from simulator import route_report
results[10]=route_report()
tmpdb=tempfile.TemporaryDirectory();dbpath=Path(tmpdb.name)/'operations.sqlite';db=sqlite3.connect(dbpath);db.execute('CREATE TABLE operations (client TEXT,key TEXT,amount INTEGER,PRIMARY KEY(client,key))');effects=0;replays=0;rejects=0
for x in rows(11):
 client,key,amount=x['client'],x['operation_key'],int(x['amount_units'])
 with db:
  old=db.execute('SELECT amount FROM operations WHERE client=? AND key=?',(client,key)).fetchone()
  if old:replays+=int(old[0]==amount);rejects+=int(old[0]!=amount)
  else:db.execute('INSERT INTO operations VALUES (?,?,?)',(client,key,amount));effects+=1
db.close();db=sqlite3.connect(dbpath)
results[11]=dict(new_effects=effects,replays=replays,rejected_mismatched_keys=rejects,committed_units=db.execute('SELECT sum(amount) FROM operations').fetchone()[0],reopen_verified=True)
db.close();tmpdb.cleanup()
rights={'read':4,'write':2,'execute':1};answers=[]
for x in rows(12):
 m=int(x['mode_octal'],8);shift=6 if x['actor']==x['owner'] else 3 if int(x['member']) else 0;allowed=bool(((m>>shift)&7)&rights[x['operation']]);answers.append(dict(actor=x['actor'],resource=x['resource'],operation=x['operation'],allowed=allowed))
results[12]=answers
http=rows(13);results[13]=dict(total_requests=len(http),transport_errors=sum(bool(x['transport_error']) for x in http),http_2xx=sum(x['status'].startswith('2') for x in http),http_4xx=sum(x['status'].startswith('4') for x in http),http_5xx=sum(x['status'].startswith('5') for x in http),payload_bytes=sum(int(x['payload_bytes']) for x in http),serial_elapsed_ms=sum(float(x['elapsed_ms']) for x in http),serial_payload_goodput_bps=8*sum(int(x['payload_bytes']) for x in http)/(sum(float(x['elapsed_ms']) for x in http)/1000))
intervals=sorted((float(x['start_min']),float(x['end_min'])) for x in rows(14));merged=[]
for s,e in intervals:
 if merged and s<=merged[-1][1]:merged[-1][1]=max(e,merged[-1][1])
 else:merged.append([s,e])
down=sum(e-s for s,e in merged);results[14]=dict(union_downtime_min=down,availability_percent=100*(1-down/43200),rpo_fail_events=[x['event'] for x in rows(14) if float(x['backup_age_min'])>float(x['rpo_target_min'])],rto_fail_events=[x['event'] for x in rows(14) if float(x['restore_duration_min'])>float(x['rto_target_min'])])
a=[float(x['topology_A_mbps']) for x in rows(15)];b=[float(x['topology_B_mbps']) for x in rows(15)];dif=[y-x for x,y in zip(a,b)];mean=statistics.mean(dif);se=statistics.stdev(dif)/math.sqrt(len(dif));t4=2.7764451051977987
results[15]=dict(mean_A=statistics.mean(a),mean_B=statistics.mean(b),paired_differences=dif,mean_difference=mean,sample_sd=statistics.stdev(dif),ci95_low=mean-t4*se,ci95_high=mean+t4*se,assumption='Independent paired trial differences, approximately normal, synthetic data')
(R/'case_results.json').write_text(json.dumps(results,indent=2));print('Analysed 15 datasets; results saved')
