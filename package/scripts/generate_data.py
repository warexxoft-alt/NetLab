"""Synthetic teaching data only. Reproducible seed 451. Python 3.10+."""
import csv,json,random,math
from pathlib import Path
R=Path(__file__).resolve().parents[1];D=R/'datasets';D.mkdir(exist_ok=True);rng=random.Random(451);manifest=[]
def save(ch,name,rows,units,purpose):
 fields=list(rows[0]);path=D/name
 with path.open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
 manifest.append(dict(chapter=ch,file=name,rows=len(rows),fields=fields,units=units,origin='Synthetic teaching scenario generated with seed 451',purpose=purpose))
save(1,'ch01_traffic.csv',[dict(source_id=f'S{i:02}',payload_bytes=80+10*(i%5),overhead_bytes=48,period_s=[.5,1,2][i%3]) for i in range(1,31)],{'payload_bytes':'bytes','overhead_bytes':'bytes','period_s':'seconds'},'Heterogeneous periodic sensor traffic')
save(2,'ch02_channel.csv',[dict(channel_id=f'C{i}',bandwidth_hz=b,snr_db=s,states=m) for i,(b,s,m) in enumerate([(3000,10,4),(3000,20,16),(1e6,0,4),(1e6,10,16),(1e6,20,64),(2e6,15,16)],1)],{'bandwidth_hz':'hertz','snr_db':'decibels','states':'dimensionless'},'Noiseless signalling and AWGN capacity bounds')
save(3,'ch03_uart.csv',[dict(format=fmt,line_bps=rate,data_bits=d,start_bits=1,parity_bits=p,stop_bits=1,idle_us=g) for fmt,d,p in [('8N1',8,0),('8E1',8,1),('7E1',7,1)] for rate in [9600,115200] for g in [0,20]],{'line_bps':'bits per second','idle_us':'microseconds'},'Framing efficiency with elapsed idle time')
save(4,'ch04_packets.csv',[dict(packet_id=i,payload_bytes=p,ip_header_bytes=20,tcp_header_bytes=h,link_overhead_bytes=18,mtu_bytes=1500) for i,(p,h) in enumerate([(100,20),(800,20),(1448,32),(1460,20),(1480,32),(2000,20)],1)],{'all size fields':'bytes'},'Defined-layer overhead and MTU checking')
save(5,'ch05_rtt.csv',[dict(sample_id=i,rtt_ms=x,window_bytes=256000,clock_granularity_ms=1) for i,x in enumerate([100,120,90,160,110,105,140,100],1)],{'rtt_ms':'milliseconds','window_bytes':'bytes','clock_granularity_ms':'milliseconds'},'RTO estimator order and window bound')
from algorithms import crc_encode,crc_remainder
rows=[]
for i in range(32):
 data=f'{i:05b}';word=crc_encode(data,'1011');positions=rng.sample(range(len(word)),i%4);received=''.join(str(1-int(b)) if j in positions else b for j,b in enumerate(word))
 rows.append(dict(trial_id=i,data=data,generator='1011',codeword=word,received=received,flipped_bits=len(positions),remainder=crc_remainder(received,'1011')))
save(6,'ch06_errors.csv',rows,{'flipped_bits':'count'},'CRC finite-frame error experiment; preserve leading zeros')
save(7,'ch07_symbols.csv',[dict(symbol=s,count=n,raw_bits_per_symbol=8,metadata_bits=128) for s,n in zip('ABCDEF',[50,20,12,8,6,4])],{'count':'symbols','metadata_bits':'bits'},'Static Huffman source model and metadata accounting')
save(8,'ch08_frames.csv',[dict(event=i,vlan=v,ingress=p,source=s,destination=d) for i,(v,p,s,d) in enumerate([(10,1,'A','B'),(10,2,'B','A'),(10,1,'A','B'),(20,3,'C','D'),(20,4,'D','C'),(10,5,'A','B'),(10,2,'B','A'),(20,3,'C','FF:FF:FF:FF:FF:FF')],1)],{'ingress':'logical port number'},'VLAN-scoped source learning and source movement')
save(9,'ch09_hosts.csv',[dict(host=h,address=a,prefix=p,gateway=g) for h,a,p,g in [('PC1','192.168.80.10',26,'192.168.80.1'),('PC2','192.168.80.70',27,'192.168.80.65'),('PC3','192.168.80.130',27,'192.168.80.1'),('PC4','192.168.80.63',26,'192.168.80.1'),('PC5','192.168.80.10',26,'192.168.80.1')]],{'prefix':'bits'},'Intentional faults: off-link gateway, broadcast host and duplicate')
save(10,'ch10_edges.csv',[dict(source=s,target=t,cost=c,delay_ms=d,active=1) for s,t,c,d in [('R1','R2',2,3),('R2','R4',2,3),('R1','R3',1,2),('R3','R4',5,4),('R2','R3',3,2)]],{'cost':'configured dimensionless weight','delay_ms':'illustrative one-way milliseconds'},'Undirected topology; cost and delay are different attributes')
save(11,'ch11_requests.csv',[dict(request=i,client='student-demo',operation_key=k,amount_units=a) for i,(k,a) in enumerate([('K1',500),('K2',300),('K1',500),('K3',200),('K2',999),('K3',200)],1)],{'amount_units':'exact integer teaching units'},'Duplicate keys and deliberately mismatched reuse')
save(12,'ch12_permissions.csv',[dict(resource=r,mode_octal=m,owner='lecturer',group='cpe451',actor=u,member=member,operation=op) for r,m,u,member,op in [('notes','750','lecturer',1,'write'),('notes','750','student1',1,'read'),('notes','750','student1',1,'write'),('notes','750','visitor',0,'execute'),('data','640','student1',1,'read'),('data','640','visitor',0,'read')]],{'mode_octal':'octal string; not decimal'},'Simplified owner/group/other permission model')
save(13,'ch13_http.csv',[dict(request=i,status=s,payload_bytes=b,elapsed_ms=t,transport_error=e) for i,(s,b,t,e) in enumerate([(200,1200,30,''),(200,2400,50,''),(404,140,20,''),(500,200,70,''),(200,1200,40,''),('',0,1000,'timeout')],1)],{'payload_bytes':'bytes','elapsed_ms':'milliseconds'},'Separate received HTTP status from transport failure')
save(14,'ch14_outages.csv',[dict(event=i,start_min=s,end_min=e,backup_age_min=b,restore_duration_min=r,rpo_target_min=60,rto_target_min=120) for i,(s,e,b,r) in enumerate([(600,620,30,60),(610,635,90,110),(1800,1820,45,150)],1)],{'all time fields':'minutes from common observation start or duration as named'},'Overlapping service outages; 30-day observation')
save(15,'ch15_trials.csv',[dict(trial=i,topology_A_mbps=a,topology_B_mbps=b,load_percent=l) for i,(a,b,l) in enumerate([(18,19,40),(19,21,50),(20,21,60),(21,23,70),(22,26,80)],1)],{'throughput fields':'megabits per second','load_percent':'percent'},'Five paired synthetic independent trial scenarios; differences 1,2,1,2,4')
(D/'manifest.json').write_text(json.dumps(manifest,indent=2))
print('Generated',len(manifest),'chapter datasets')
