"""Render readable records of executed model output. These are not GUI screenshots.
Optional illustration dependencies: reportlab and PyMuPDF. Core analysis is standard-library only.
"""
import json
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
import fitz
R=Path(__file__).resolve().parents[1];x=json.loads((R/'case_results.json').read_text());out=R/'screenshots';out.mkdir(exist_ok=True)
a=x['10']['baseline'];b=x['10']['after_R2_R4_failure'];dv=x['10']['distance_vector'];rt=x['5'];tx=x['11'];rr=x['14']
reports=[
('01_baseline','Shortest path baseline',[f"Path: {' - '.join(a['path'])}",f"Total configured cost: {a['cost']}",'Settled node     Minimum cost']+[f"{e['settle']:<16}{e['cost']}" for e in a['events']]),
('02_failure','Route after link removal',['Removed edge: R2 - R4',f"Path: {' - '.join(b['path'])}",f"Total configured cost: {b['cost']}",'Graph costs are dimensionless.']),
('03_distance_vector','Synchronous distance vector',['Round     R1 to R4 estimate']+[f"{e['round']:<10}{'infinity' if e['R1_to_R4'] is None else e['R1_to_R4']}" for e in dv['history']]+['Rounds are model steps, not seconds.']),
('04_switch_learning','VLAN scoped switch replay',['Event VLAN   Action']+[f"{e['event']:<6}{e['vlan']:<7}{e['action']}" for e in x['8']]),
('05_crc','CRC error experiment',[f"Frames tested: {x['6']['trials']}",f"Changed codewords: {x['6']['changed']}",f"Detected changed words: {x['6']['detected']}",f"Undetected changed words: {x['6']['undetected_changed']}",'Finite trials for generator 1011.']),
('06_rtt','RTT estimator calculation',['Sample   SRTT(ms)  Var(ms)  Raw RTO(ms)']+[f"{e['sample']:<9}{e['srtt_ms']:<10.3f}{e['rttvar_ms']:<9.3f}{e['raw_rto_ms']:.3f}" for e in rt[:3]],),
('07_transactions','Transaction replay model',[f"New committed effects: {tx['new_effects']}",f"Matching replays: {tx['replays']}",f"Mismatched keys rejected: {tx['rejected_mismatched_keys']}",f"Committed units: {tx['committed_units']}",f"File database reopen verified: {tx['reopen_verified']}"]),
('08_recovery','Outage and recovery checks',[f"Union downtime: {rr['union_downtime_min']:.0f} minutes",f"Availability: {rr['availability_percent']:.6f}%",f"RPO failing events: {rr['rpo_fail_events']}",f"RTO failing events: {rr['rto_fail_events']}",'Observation interval: 30 days.'])]
for name,title,lines in reports:
 width=800;height=180+30*len(lines);p=out/(name+'.pdf');c=canvas.Canvas(str(p),pagesize=(width,height));c.setFillColor(HexColor('#12304a'));c.setFont('Helvetica-Bold',26);c.drawString(30,height-40,title);c.setFont('Helvetica',15);c.drawString(30,height-67,'Executed CPE 451 teaching-model output, synthetic inputs')
 c.setFillColor(HexColor('#263e50'));c.setFont('Courier',22)
 for i,line in enumerate(lines):c.drawString(30,height-110-30*i,line)
 c.setFont('Helvetica',14);c.drawString(30,24,'Rendered report. Not a Packet Tracer or GNS3 GUI screenshot.');c.save()
 pdf=fitz.open(p);pdf[0].get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).save(out/(name+'.png'))
print('Rendered eight executed-model output captures')
