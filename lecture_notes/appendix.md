---
chapter: 0
title: Appendix - formula sheet, glossary, lab-report structure and references
clos: all
weeks: all
---
## Formula sheet
| Quantity | Expression | Conditions |
|---|---|---|
| Transmission time | L/R | L bits, R b/s |
| Propagation time | d/v | consistent units |
| Payload efficiency | P/(P+H) | define included overhead |
| Ideal M-state bit rate | symbol rate × log₂M | excludes coding |
| Shannon bound | B·log₂(1+S/N) | linear S/N, AWGN |
| Nyquist bound | 2B·log₂M | noiseless, ideal |
| Window-limited rate | 8W/RTT | W bytes |
| Stop-and-wait utilisation | T/(T+RTT) | RTT excludes frame time |
| Code rate | k/n | k data bits, n coded |
| Correction guarantee | ⌊(d_min−1)/2⌋ | minimum-distance model |
| Entropy | −Σ pᵢ log₂ pᵢ | stated source |
| Average code length | Σ pᵢ lᵢ | bits/symbol |
| Compression ratio | original/compressed | include metadata |
| Availability | 1 − downtime/total | define observation |
## Glossary
- **Acknowledgement** - feedback confirming a specified reception state; not necessarily application commitment.
- **ARP** - IPv4 link-neighbour address resolution.
- **ARQ** - automatic repeat request: detection plus feedback.
- **Bandwidth-delay product** - rate × RTT in the stated window model.
- **Broadcast domain** - link scope within which broadcasts are distributed.
- **Checksum** - arithmetic redundancy for accidental-error detection.
- **CIDR** - classless addressing with prefixes.
- **CRC** - polynomial error-detection remainder over GF(2).
- **Datagram** - separately addressed data unit without connection setup at that layer.
- **Default gateway** - next-hop router for off-link destinations.
- **DHCP** - protocol family for leasing addresses/configuration.
- **DNS** - distributed naming system of resource records.
- **Encapsulation** - adding a lower-layer representation around higher-layer data.
- **FEC** - forward error correction.
- **Goodput** - useful application bits delivered per unit time.
- **Hamming distance** - number of differing positions between equal-length words.
- **Idempotency** - repeating the same logical operation has the effect of one.
- **Jitter** - delay variation under a stated definition.
- **MAC** - medium access control / link-layer address.
- **MTU** - maximum transmission unit of a link or path.
- **NAT** - translation of network addresses, often with ports.
- **Prefix** - leading address bits defining a block.
- **RPO** - maximum acceptable data loss measured back in time.
- **RTO** - target maximum restoration time.
- **Session** - application interaction context that can span connections.
- **SLAAC** - IPv6 stateless address autoconfiguration.
- **Socket** - operating-system communication endpoint.
- **Subnet** - an address block treated as a network under a prefix design.
- **Throughput** - delivered traffic rate at a stated layer and point.
- **VLAN** - logical Layer-2 segment on supported switching.
## Laboratory report structure
Title and objective; CLO alignment; equipment and versions; topology; address and port tables; baseline; numbered procedure; configurations or source code; expected results; actual evidence; calculations; troubleshooting log; limitations; security considerations; conclusions supported by the results. Redact passwords, keys and unrelated personal traffic.
## Suggested practical marking rubric (100 marks, scaled to the 20 % practical weight)
| Criterion | Marks |
|---|---|
| Design and addressing | 20 |
| Configuration or implementation | 25 |
| Verification and interpretation | 25 |
| Troubleshooting and recovery | 15 |
| Documentation and teamwork | 15 |
## Evidence rules used throughout this course
- All case datasets are **synthetic** (seed 451) and must not be cited as measurements of a real network.
- Device configurations are **templates**: validate them in your simulator/hardware and record the software version.
- Rendered model captures are *not* Packet Tracer or GNS3 screenshots; capture real GUI evidence yourself.
## Key references
Braden et al. (1988) RFC 1071; Deering & Hinden (2017) RFC 8200; Deutsch (1996) RFC 1951; Droms (1997) RFC 2131; Eddy (2022) RFC 9293; Fielding et al. (2022) RFC 9110; Malkin (1998) RFC 2453; Moy (1998) RFC 2328; Narten et al. (2007) RFC 4861; Paxson et al. (2011) RFC 6298; Postel (1981) RFC 791; Rescorla (2018) RFC 8446; Huffman (1952) Proc. IRE 40(9); Wireshark User Guide; GNS3 documentation.
