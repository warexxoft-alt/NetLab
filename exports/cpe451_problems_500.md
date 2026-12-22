# CPE 451 Problem Bank

## Chapter 1: Foundations of Data Communication

**C01-01 (P001) - Transmission and propagation delay [Basic, UG core]**

A 5 MB file (1 MB = 10^6 bytes) is sent over a single 50 Mbit/s link that is 5000 km long. Signal speed is 2x10^8 m/s. Ignore processing, queueing and protocol overhead. Find the total delay (transmission + propagation) in milliseconds.

*Solution*

1. L = 5 MB x 8 = 40000000 bits
2. Transmission delay = L/R = 40000000 / 50000000 = 800 ms
3. Propagation delay = d/v = 5000000 m / 2x10^8 m/s = 25 ms
4. Total = 800 + 25 = 825 ms

**Answer: 825 ms**

**C01-02 (P002) - Transmission and propagation delay [Basic, UG core]**

A 2 MB file (1 MB = 10^6 bytes) is sent over a single 500 Mbit/s link that is 2000 km long. Signal speed is 2x10^8 m/s. Ignore processing, queueing and protocol overhead. Find the total delay (transmission + propagation) in milliseconds.

*Solution*

1. L = 2 MB x 8 = 16000000 bits
2. Transmission delay = L/R = 16000000 / 500000000 = 32 ms
3. Propagation delay = d/v = 2000000 m / 2x10^8 m/s = 10 ms
4. Total = 32 + 10 = 42 ms

**Answer: 42 ms**

**C01-03 (P003) - Transmission and propagation delay [Basic, UG core]**

A 25 MB file (1 MB = 10^6 bytes) is sent over a single 50 Mbit/s link that is 2000 km long. Signal speed is 2x10^8 m/s. Ignore processing, queueing and protocol overhead. Find the total delay (transmission + propagation) in milliseconds.

*Solution*

1. L = 25 MB x 8 = 200000000 bits
2. Transmission delay = L/R = 200000000 / 50000000 = 4000 ms
3. Propagation delay = d/v = 2000000 m / 2x10^8 m/s = 10 ms
4. Total = 4000 + 10 = 4010 ms

**Answer: 4010 ms**

**C01-04 (P004) - Topologies and link counts [Basic, UG core]**

A network has 18 nodes. (a) How many point-to-point links does a full mesh need, and how many ports per node? (b) How many links does a ring need? (c) How many additional links does the full mesh need compared with the ring? Give (c) as your answer.

*Solution*

1. Full mesh links = n(n-1)/2 = 18x17/2 = 153; ports per node = n-1 = 17
2. Ring links = n = 18
3. Difference = 153 - 18 = 135

**Answer: 135**

**C01-05 (P005) - Topologies and link counts [Basic, UG core]**

A network has 14 nodes. (a) How many point-to-point links does a full mesh need, and how many ports per node? (b) How many links does a ring need? (c) How many additional links does the full mesh need compared with the ring? Give (c) as your answer.

*Solution*

1. Full mesh links = n(n-1)/2 = 14x13/2 = 91; ports per node = n-1 = 13
2. Ring links = n = 14
3. Difference = 91 - 14 = 77

**Answer: 77**

**C01-06 (P006) - Topologies and link counts [Basic, UG core]**

A network has 30 nodes. (a) How many point-to-point links does a full mesh need, and how many ports per node? (b) How many links does a ring need? (c) How many additional links does the full mesh need compared with the ring? Give (c) as your answer.

*Solution*

1. Full mesh links = n(n-1)/2 = 30x29/2 = 435; ports per node = n-1 = 29
2. Ring links = n = 30
3. Difference = 435 - 30 = 405

**Answer: 405**

**C01-07 (P007) - Types and sources of data: bit rates [Basic, UG core]**

Uncompressed audio uses 44100 samples/s, 16 bits per sample and 1 channel(s). Find the bit rate in kbit/s.

*Solution*

1. Rate = 44100 x 16 x 1 = 705600 bit/s = 705.6 kbit/s

**Answer: 705.6 kbit/s**

**C01-08 (P008) - Types and sources of data: bit rates [Basic, UG core]**

Uncompressed audio uses 48000 samples/s, 16 bits per sample and 1 channel(s). Find the bit rate in kbit/s.

*Solution*

1. Rate = 48000 x 16 x 1 = 768000 bit/s = 768 kbit/s

**Answer: 768 kbit/s**

**C01-09 (P009) - Types and sources of data: bit rates [Basic, UG core]**

Raw (uncompressed) video is 1920x1080 pixels, 16 bits per pixel, 15 frames/s. Find the bit rate in Mbit/s.

*Solution*

1. Bits per frame = 1920x1080x16 = 33177600
2. Rate = 33177600 x 15 = 497664000 bit/s = 497.7 Mbit/s

**Answer: 497.7 Mbit/s**

**C01-10 (P010) - Bottleneck link and transfer time [Basic, UG core]**

A path has links of 5, 20, 20 Mbit/s. A 10 MB file (10^6 bytes per MB) is sent along it. Ignoring delays and overhead, how many seconds does the transfer take in steady state?

*Solution*

1. Bottleneck = min(5, 20, 20) = 5 Mbit/s
2. Time = 10x8 Mbit / 5 Mbit/s = 16 s

**Answer: 16 s**

**C01-11 (P011) - Bottleneck link and transfer time [Basic, UG core]**

A path has links of 10, 2, 2 Mbit/s. A 50 MB file (10^6 bytes per MB) is sent along it. Ignoring delays and overhead, how many seconds does the transfer take in steady state?

*Solution*

1. Bottleneck = min(10, 2, 2) = 2 Mbit/s
2. Time = 50x8 Mbit / 2 Mbit/s = 200 s

**Answer: 200 s**

**C01-12 (P012) - Bottleneck link and transfer time [Basic, UG core]**

A path has links of 45, 5, 45, 2 Mbit/s. A 100 MB file (10^6 bytes per MB) is sent along it. Ignoring delays and overhead, how many seconds does the transfer take in steady state?

*Solution*

1. Bottleneck = min(45, 5, 45, 2) = 2 Mbit/s
2. Time = 100x8 Mbit / 2 Mbit/s = 400 s

**Answer: 400 s**

**C01-13 (P013) - Packet switching, store-and-forward [Intermediate, UG core]**

A 4000-byte message is split into 8 packets of 500 bytes payload, each with a 20-byte header. The path has 3 identical 50 Mbit/s links (so 2 store-and-forward switches). Ignore propagation, processing and queueing. How long (in ms) until the last packet is fully received? (For comparison, the solution also gives the time if the whole message were sent as one packet.)

*Solution*

1. Packet time per link = (500+20)x8 / 50x10^6 = 0.0832 ms
2. Pipeline: first packet needs 3 link-times, each of the remaining 7 adds one more: (n + k - 1) = 10 link-times
3. Total = 10 x 0.0832 = 0.832 ms
4. Single 4020-byte packet: 3 x 0.6432 = 1.93 ms  -> pipelining saves 1.098 ms

**Answer: 0.832 ms**

**C01-14 (P014) - Packet switching, store-and-forward [Intermediate, UG core]**

A 29200-byte message is split into 20 packets of 1460 bytes payload, each with a 58-byte header. The path has 5 identical 10 Mbit/s links (so 4 store-and-forward switches). Ignore propagation, processing and queueing. How long (in ms) until the last packet is fully received? (For comparison, the solution also gives the time if the whole message were sent as one packet.)

*Solution*

1. Packet time per link = (1460+58)x8 / 10x10^6 = 1.214 ms
2. Pipeline: first packet needs 5 link-times, each of the remaining 19 adds one more: (n + k - 1) = 24 link-times
3. Total = 24 x 1.214 = 29.15 ms
4. Single 29258-byte packet: 5 x 23.41 = 117 ms  -> pipelining saves 87.89 ms

**Answer: 29.15 ms**

**C01-15 (P015) - Packet switching, store-and-forward [Intermediate, UG core]**

A 4000-byte message is split into 8 packets of 500 bytes payload, each with a 58-byte header. The path has 2 identical 50 Mbit/s links (so 1 store-and-forward switches). Ignore propagation, processing and queueing. How long (in ms) until the last packet is fully received? (For comparison, the solution also gives the time if the whole message were sent as one packet.)

*Solution*

1. Packet time per link = (500+58)x8 / 50x10^6 = 0.08928 ms
2. Pipeline: first packet needs 2 link-times, each of the remaining 7 adds one more: (n + k - 1) = 9 link-times
3. Total = 9 x 0.08928 = 0.8035 ms
4. Single 4058-byte packet: 2 x 0.6493 = 1.299 ms  -> pipelining saves 0.495 ms

**Answer: 0.8035 ms**

**C01-16 (P016) - Nodal delay over several hops [Intermediate, UG core]**

A 1000-byte packet crosses 5 identical links (10 Mbit/s, 200 km each, v = 2x10^8 m/s) through 4 routers. Each router adds 10 us processing and 0.5 ms queueing delay. Find the end-to-end delay in ms.

*Solution*

1. Per link: transmission = 0.8 ms, propagation = 1 ms
2. 5 links: 9 ms
3. 4 routers x (10 us + 0.5 ms) = 2.04 ms
4. Total = 11.04 ms

**Answer: 11.04 ms**

**C01-17 (P017) - Nodal delay over several hops [Intermediate, UG core]**

A 1500-byte packet crosses 6 identical links (1000 Mbit/s, 10 km each, v = 2x10^8 m/s) through 5 routers. Each router adds 20 us processing and 0.1 ms queueing delay. Find the end-to-end delay in ms.

*Solution*

1. Per link: transmission = 0.012 ms, propagation = 0.05 ms
2. 6 links: 0.372 ms
3. 5 routers x (20 us + 0.1 ms) = 0.6 ms
4. Total = 0.972 ms

**Answer: 0.972 ms**

**C01-18 (P018) - Nodal delay over several hops [Intermediate, UG core]**

A 500-byte packet crosses 3 identical links (1000 Mbit/s, 10 km each, v = 2x10^8 m/s) through 2 routers. Each router adds 10 us processing and 2 ms queueing delay. Find the end-to-end delay in ms.

*Solution*

1. Per link: transmission = 0.004 ms, propagation = 0.05 ms
2. 3 links: 0.162 ms
3. 2 routers x (10 us + 2 ms) = 4.02 ms
4. Total = 4.182 ms

**Answer: 4.182 ms**

**C01-19 (P019) - Reading throughput measurements [Intermediate, UG core]**

Synthetic link test (offered load -> measured throughput, Mbit/s): 10->9.7, 20->19.4, 30->29.1, 40->38.8, 50->48.5, 60->58.2, 70->58.2, 80->58.2, 90->58.2. Estimate the usable capacity as the maximum measured throughput (Mbit/s).

*Solution*

1. Throughput rises with load until it flattens at 58.2 Mbit/s
2. The plateau starts at offered load 60 Mbit/s - the link is saturated beyond this point
3. Estimated usable capacity = 58.2 Mbit/s (about 3% below nominal 60 Mbit/s because of overhead)

**Answer: 58.2 Mbit/s**

**C01-20 (P020) - Reading throughput measurements [Intermediate, UG core]**

Synthetic link test (offered load -> measured throughput, Mbit/s): 10->9.7, 20->19.4, 30->29.1, 40->38.8, 50->48.5, 60->48.5, 70->48.5, 80->48.5. Estimate the usable capacity as the maximum measured throughput (Mbit/s).

*Solution*

1. Throughput rises with load until it flattens at 48.5 Mbit/s
2. The plateau starts at offered load 50 Mbit/s - the link is saturated beyond this point
3. Estimated usable capacity = 48.5 Mbit/s (about 3% below nominal 50 Mbit/s because of overhead)

**Answer: 48.5 Mbit/s**

**C01-21 (P021) - Reading throughput measurements [Intermediate, UG core]**

Synthetic link test (offered load -> measured throughput, Mbit/s): 10->9.7, 20->19.4, 30->29.1, 40->38.8, 50->48.5, 60->58.2, 70->67.9, 80->77.6, 90->77.6. Estimate the usable capacity as the maximum measured throughput (Mbit/s).

*Solution*

1. Throughput rises with load until it flattens at 77.6 Mbit/s
2. The plateau starts at offered load 80 Mbit/s - the link is saturated beyond this point
3. Estimated usable capacity = 77.6 Mbit/s (about 3% below nominal 80 Mbit/s because of overhead)

**Answer: 77.6 Mbit/s**

**C01-22 (P022) - Exam practice: multi-hop latency [Intermediate, UG core]**

A 500-byte packet crosses 4 store-and-forward links, each 10 Mbit/s, with 100 km of cable in total (v = 2x10^8 m/s). Ignore processing and queueing. What is the one-way delay in ms?

*Solution*

1. Transmission = 4 x 500x8/10x10^6 = 1.6 ms
2. Propagation = 100x10^3/2x10^8 = 0.5 ms
3. Total = 2.1 ms

**Answer: 2.1 ms**

**C01-23 (P023) - Exam practice: multi-hop latency [Intermediate, UG core]**

A 1500-byte packet crosses 4 store-and-forward links, each 100 Mbit/s, with 100 km of cable in total (v = 2x10^8 m/s). Ignore processing and queueing. What is the one-way delay in ms?

*Solution*

1. Transmission = 4 x 1500x8/100x10^6 = 0.48 ms
2. Propagation = 100x10^3/2x10^8 = 0.5 ms
3. Total = 0.98 ms

**Answer: 0.98 ms**

**C01-24 (P024) - Exam practice: multi-hop latency [Intermediate, UG core]**

A 1000-byte packet crosses 3 store-and-forward links, each 1000 Mbit/s, with 3000 km of cable in total (v = 2x10^8 m/s). Ignore processing and queueing. What is the one-way delay in ms?

*Solution*

1. Transmission = 3 x 1000x8/1000x10^6 = 0.024 ms
2. Propagation = 3000x10^3/2x10^8 = 15 ms
3. Total = 15.02 ms

**Answer: 15.02 ms**

**C01-25 (P025) - Heterogeneous sensor aggregation with margin [Intermediate, UG core]**

20 sensors each send 90 payload bytes plus 48 overhead bytes every 2 s. Find the average offered rate including overhead, then add a 25 % capacity margin. Give the margined rate in kbit/s.

*Solution*

1. Payload rate = 20 x 90 x 8 / 2 = 7200 bit/s
2. Offered rate = 20 x (90+48) x 8 / 2 = 11040 bit/s
3. With 25 % margin = 13800 bit/s = 13.8 kbit/s
4. These are average rates; simultaneous bursts and physical-layer overhead need separate treatment.

**Answer: 13.8 kbit/s**

**C01-26 (P026) - Heterogeneous sensor aggregation with margin [Intermediate, UG core]**

25 sensors each send 120 payload bytes plus 48 overhead bytes every 2 s. Find the average offered rate including overhead, then add a 25 % capacity margin. Give the margined rate in kbit/s.

*Solution*

1. Payload rate = 25 x 120 x 8 / 2 = 12000 bit/s
2. Offered rate = 25 x (120+48) x 8 / 2 = 16800 bit/s
3. With 25 % margin = 21000 bit/s = 21 kbit/s
4. These are average rates; simultaneous bursts and physical-layer overhead need separate treatment.

**Answer: 21 kbit/s**

**C01-27 (P027) - Heterogeneous sensor aggregation with margin [Intermediate, UG core]**

40 sensors each send 90 payload bytes plus 48 overhead bytes every 0.5 s. Find the average offered rate including overhead, then add a 25 % capacity margin. Give the margined rate in kbit/s.

*Solution*

1. Payload rate = 40 x 90 x 8 / 0.5 = 57600 bit/s
2. Offered rate = 40 x (90+48) x 8 / 0.5 = 88320 bit/s
3. With 25 % margin = 110400 bit/s = 110.4 kbit/s
4. These are average rates; simultaneous bursts and physical-layer overhead need separate treatment.

**Answer: 110.4 kbit/s**

**C01-28 (P028) - Statistical multiplexing vs circuit switching [Advanced, PG extension]**

A 11 Mbit/s link serves 35 users; each user needs 1 Mbit/s when active and is active independently with probability 0.2. Circuit switching could support only 11 users. With packet switching, what is the probability that MORE than 11 users are active at once? (Give a decimal.)

*Solution*

1. Number active X ~ Binomial(n=35, p=0.2); mean = 7
2. P(X > 11) = sum_(i=12)^(35) C(35,i) 0.2^i (1-0.2)^(35-i)
3. = 0.034357
4. Packet switching serves 35 users (vs 11) with overload probability 0.0344

**Answer: 0.034357**

**C01-29 (P029) - Statistical multiplexing vs circuit switching [Advanced, PG extension]**

A 9 Mbit/s link serves 35 users; each user needs 1 Mbit/s when active and is active independently with probability 0.2. Circuit switching could support only 9 users. With packet switching, what is the probability that MORE than 9 users are active at once? (Give a decimal.)

*Solution*

1. Number active X ~ Binomial(n=35, p=0.2); mean = 7
2. P(X > 9) = sum_(i=10)^(35) C(35,i) 0.2^i (1-0.2)^(35-i)
3. = 0.14573
4. Packet switching serves 35 users (vs 9) with overload probability 0.146

**Answer: 0.14573**

**C01-30 (P030) - Statistical multiplexing vs circuit switching [Advanced, PG extension]**

A 6 Mbit/s link serves 25 users; each user needs 1 Mbit/s when active and is active independently with probability 0.1. Circuit switching could support only 6 users. With packet switching, what is the probability that MORE than 6 users are active at once? (Give a decimal.)

*Solution*

1. Number active X ~ Binomial(n=25, p=0.1); mean = 2.5
2. P(X > 6) = sum_(i=7)^(25) C(25,i) 0.1^i (1-0.1)^(25-i)
3. = 0.0094764
4. Packet switching serves 25 users (vs 6) with overload probability 0.00948

**Answer: 0.0094764**

**C01-31 (P031) - Burst buffering (fluid model) [Advanced, PG extension]**

A 15 Mbit/s burst meets a 6 Mbit/s service rate for 40 ms (queue initially empty, fluid approximation). Afterwards the arrival rate falls to 2 Mbit/s while the service stays at 6 Mbit/s. How many ms does the backlog take to drain?

*Solution*

1. Backlog = (15 - 6) Mbit/s x 40 ms = 360000 bits = 45000 bytes
2. Net drain rate = 6 - 2 = 4 Mbit/s
3. Drain time = 360000 / 4000000 = 90 ms

**Answer: 90 ms**

**C01-32 (P032) - Burst buffering (fluid model) [Advanced, PG extension]**

A 20 Mbit/s burst meets a 9 Mbit/s service rate for 100 ms (queue initially empty, fluid approximation). Afterwards the arrival rate falls to 3 Mbit/s while the service stays at 9 Mbit/s. How many ms does the backlog take to drain?

*Solution*

1. Backlog = (20 - 9) Mbit/s x 100 ms = 1100000 bits = 137500 bytes
2. Net drain rate = 9 - 3 = 6 Mbit/s
3. Drain time = 1100000 / 6000000 = 183.3 ms

**Answer: 183.3 ms**

## Chapter 2: Signals, Transmission Media and Communication Modes

**C02-01 (P033) - Nyquist maximum bit rate [Basic, UG core]**

A noiseless channel has bandwidth 10000 Hz and the signal uses 32 levels. Find the Nyquist maximum bit rate in bit/s.

*Solution*

1. C = 2 B log2(L) = 2 x 10000 x log2(32) = 2 x 10000 x 5
2. = 100000 bit/s

**Answer: 100000 bit/s**

**C02-02 (P034) - Nyquist maximum bit rate [Basic, UG core]**

A noiseless channel has bandwidth 4000 Hz and the signal uses 32 levels. Find the Nyquist maximum bit rate in bit/s.

*Solution*

1. C = 2 B log2(L) = 2 x 4000 x log2(32) = 2 x 4000 x 5
2. = 40000 bit/s

**Answer: 40000 bit/s**

**C02-03 (P035) - Nyquist maximum bit rate [Basic, UG core]**

A noiseless channel has bandwidth 3000 Hz and the signal uses 8 levels. Find the Nyquist maximum bit rate in bit/s.

*Solution*

1. C = 2 B log2(L) = 2 x 3000 x log2(8) = 2 x 3000 x 3
2. = 18000 bit/s

**Answer: 18000 bit/s**

**C02-04 (P036) - Nyquist maximum bit rate [Basic, UG core]**

A noiseless channel has bandwidth 4000 Hz and the signal uses 16 levels. Find the Nyquist maximum bit rate in bit/s.

*Solution*

1. C = 2 B log2(L) = 2 x 4000 x log2(16) = 2 x 4000 x 4
2. = 32000 bit/s

**Answer: 32000 bit/s**

**C02-05 (P037) - Baud rate vs bit rate [Basic, UG core]**

A 256-QAM modem signals at 5000000 baud. How many bit/s does it carry?

*Solution*

1. Bits per symbol = log2(256) = 8
2. Bit rate = baud x bits/symbol = 5000000 x 8 = 40000000 bit/s

**Answer: 40000000 bit/s**

**C02-06 (P038) - Baud rate vs bit rate [Basic, UG core]**

A 64-QAM modem signals at 5000000 baud. How many bit/s does it carry?

*Solution*

1. Bits per symbol = log2(64) = 6
2. Bit rate = baud x bits/symbol = 5000000 x 6 = 30000000 bit/s

**Answer: 30000000 bit/s**

**C02-07 (P039) - Baud rate vs bit rate [Basic, UG core]**

A 64-QAM modem signals at 9600 baud. How many bit/s does it carry?

*Solution*

1. Bits per symbol = log2(64) = 6
2. Bit rate = baud x bits/symbol = 9600 x 6 = 57600 bit/s

**Answer: 57600 bit/s**

**C02-08 (P040) - Transmission modes [Basic, UG core]**

Classify the transmission mode of a classic CB radio channel as simplex, half-duplex or full-duplex.

*Solution*

1. Simplex = one direction only; half-duplex = both directions but not at the same time; full-duplex = both directions simultaneously
2. Answer: half-duplex

**Answer: half-duplex**

**C02-09 (P041) - Transmission modes [Basic, UG core]**

Classify the transmission mode of a switched Ethernet link between a PC and a switch as simplex, half-duplex or full-duplex.

*Solution*

1. Simplex = one direction only; half-duplex = both directions but not at the same time; full-duplex = both directions simultaneously
2. Answer: full-duplex

**Answer: full-duplex**

**C02-10 (P042) - Transmission modes [Basic, UG core]**

Classify the transmission mode of a one-way temperature sensor pushing readings only as simplex, half-duplex or full-duplex.

*Solution*

1. Simplex = one direction only; half-duplex = both directions but not at the same time; full-duplex = both directions simultaneously
2. Answer: simplex

**Answer: simplex**

**C02-11 (P043) - Transmission codes (ASCII) [Basic, UG core]**

Write the 7-bit ASCII codes for the string 'CHS' as binary groups separated by single spaces.

*Solution*

1. 'C' = decimal 67 = 1000011
2. 'H' = decimal 72 = 1001000
3. 'S' = decimal 83 = 1010011
4. (Hex: 43 48 53)

**Answer: 1000011 1001000 1010011**

**C02-12 (P044) - Transmission codes (ASCII) [Basic, UG core]**

Write the 7-bit ASCII codes for the string '4R3' as binary groups separated by single spaces.

*Solution*

1. '4' = decimal 52 = 0110100
2. 'R' = decimal 82 = 1010010
3. '3' = decimal 51 = 0110011
4. (Hex: 34 52 33)

**Answer: 0110100 1010010 0110011**

**C02-13 (P045) - Transmission codes (ASCII) [Basic, UG core]**

Write the 7-bit ASCII codes for the string 'FEW' as binary groups separated by single spaces.

*Solution*

1. 'F' = decimal 70 = 1000110
2. 'E' = decimal 69 = 1000101
3. 'W' = decimal 87 = 1010111
4. (Hex: 46 45 57)

**Answer: 1000110 1000101 1010111**

**C02-14 (P046) - Shannon capacity [Intermediate, UG core]**

A channel has bandwidth 3000 Hz and SNR = 40 dB. Find the Shannon capacity in kbit/s.

*Solution*

1. SNR (linear) = 10^(40/10) = 10000
2. C = B log2(1+SNR) = 3000 x log2(10001) = 3000 x 13.29
3. = 39864 bit/s = 39.86 kbit/s

**Answer: 39.86 kbit/s**

**C02-15 (P047) - Shannon capacity [Intermediate, UG core]**

A channel has bandwidth 3000 Hz and SNR = 30 dB. Find the Shannon capacity in kbit/s.

*Solution*

1. SNR (linear) = 10^(30/10) = 1000
2. C = B log2(1+SNR) = 3000 x log2(1001) = 3000 x 9.967
3. = 29902 bit/s = 29.9 kbit/s

**Answer: 29.9 kbit/s**

**C02-16 (P048) - Shannon capacity [Intermediate, UG core]**

A channel has bandwidth 5000000 Hz and SNR = 20 dB. Find the Shannon capacity in kbit/s.

*Solution*

1. SNR (linear) = 10^(20/10) = 100
2. C = B log2(1+SNR) = 5000000 x log2(101) = 5000000 x 6.658
3. = 33291057 bit/s = 33291 kbit/s

**Answer: 33291 kbit/s**

**C02-17 (P049) - Shannon capacity [Intermediate, UG core]**

A channel has bandwidth 3100 Hz and SNR = 40 dB. Find the Shannon capacity in kbit/s.

*Solution*

1. SNR (linear) = 10^(40/10) = 10000
2. C = B log2(1+SNR) = 3100 x log2(10001) = 3100 x 13.29
3. = 41192 bit/s = 41.19 kbit/s

**Answer: 41.19 kbit/s**

**C02-18 (P050) - Line coding: AMI [Intermediate, UG core]**

Encode the bit string 10011110010 using bipolar AMI (alternate mark inversion): 0 is zero level, 1s alternate between + and -, starting with +. Give the symbol string using the characters +, 0 and -.

*Solution*

1. Rule: every 0 -> 0; first 1 -> +, next 1 -> -, and so on
2. 1->+  0->0  0->0  1->-  1->+  1->-  1->+  0->0  0->0  1->-  0->0
3. Result: +00-+-+00-0

**Answer: +00-+-+00-0**

**C02-19 (P051) - Line coding: AMI [Intermediate, UG core]**

Encode the bit string 11001101 using bipolar AMI (alternate mark inversion): 0 is zero level, 1s alternate between + and -, starting with +. Give the symbol string using the characters +, 0 and -.

*Solution*

1. Rule: every 0 -> 0; first 1 -> +, next 1 -> -, and so on
2. 1->+  1->-  0->0  0->0  1->+  1->-  0->0  1->+
3. Result: +-00+-0+

**Answer: +-00+-0+**

**C02-20 (P052) - Line coding: AMI [Intermediate, UG core]**

Encode the bit string 00100010111 using bipolar AMI (alternate mark inversion): 0 is zero level, 1s alternate between + and -, starting with +. Give the symbol string using the characters +, 0 and -.

*Solution*

1. Rule: every 0 -> 0; first 1 -> +, next 1 -> -, and so on
2. 0->0  0->0  1->+  0->0  0->0  0->0  1->-  0->0  1->+  1->-  1->+
3. Result: 00+000-0+-+

**Answer: 00+000-0+-+**

**C02-21 (P053) - PCM digitisation [Intermediate, UG core]**

An analogue signal with highest frequency 8000 Hz is digitised by PCM at the minimum Nyquist sampling rate using 16 bits per sample. Find the bit rate in kbit/s.

*Solution*

1. Minimum sampling rate = 2 f_max = 16000 samples/s
2. Bit rate = 16000 x 16 = 256,000 bit/s = 256 kbit/s
3. Quantisation levels = 2^16 = 65536; ideal quantisation SNR ~ 6.02n + 1.76 = 98.08 dB

**Answer: 256 kbit/s**

**C02-22 (P054) - PCM digitisation [Intermediate, UG core]**

An analogue signal with highest frequency 8000 Hz is digitised by PCM at the minimum Nyquist sampling rate using 10 bits per sample. Find the bit rate in kbit/s.

*Solution*

1. Minimum sampling rate = 2 f_max = 16000 samples/s
2. Bit rate = 16000 x 10 = 160,000 bit/s = 160 kbit/s
3. Quantisation levels = 2^10 = 1024; ideal quantisation SNR ~ 6.02n + 1.76 = 61.96 dB

**Answer: 160 kbit/s**

**C02-23 (P055) - PCM digitisation [Intermediate, UG core]**

An analogue signal with highest frequency 20000 Hz is digitised by PCM at the minimum Nyquist sampling rate using 10 bits per sample. Find the bit rate in kbit/s.

*Solution*

1. Minimum sampling rate = 2 f_max = 40000 samples/s
2. Bit rate = 40000 x 10 = 400,000 bit/s = 400 kbit/s
3. Quantisation levels = 2^10 = 1024; ideal quantisation SNR ~ 6.02n + 1.76 = 61.96 dB

**Answer: 400 kbit/s**

**C02-24 (P056) - Attenuation and link budget [Intermediate, UG core]**

A cable has attenuation 2 dB/km. A transmitter sends 0 dBm into 10 km of this cable. What is the received power in dBm?

*Solution*

1. Loss = 2 x 10 = 20 dB
2. P_out = 0 - 20 = -20 dBm
3. Linear: 0.01 mW

**Answer: -20 dBm**

**C02-25 (P057) - Attenuation and link budget [Intermediate, UG core]**

A cable has attenuation 3 dB/km. A transmitter sends 20 dBm into 5 km of this cable. What is the received power in dBm?

*Solution*

1. Loss = 3 x 5 = 15 dB
2. P_out = 20 - 15 = 5 dBm
3. Linear: 3.16 mW

**Answer: 5 dBm**

**C02-26 (P058) - Attenuation and link budget [Intermediate, UG core]**

A cable has attenuation 0.5 dB/km. A transmitter sends 20 dBm into 80 km of this cable. What is the received power in dBm?

*Solution*

1. Loss = 0.5 x 80 = 40 dB
2. P_out = 20 - 40 = -20 dBm
3. Linear: 0.01 mW

**Answer: -20 dBm**

**C02-27 (P059) - Which bound is binding: Nyquist or Shannon [Intermediate, UG core]**

A channel of 3100 Hz has SNR 30 dB. A modem proposal uses 64 signal states. The usable rate bound is the smaller of the noiseless (Nyquist) rate for 64 states and the AWGN Shannon capacity. What is that bound in kbit/s?

*Solution*

1. Nyquist = 2 B log2(M) = 2 x 3100 x 6 = 37200 bit/s
2. Shannon = B log2(1+SNR) = 3100 x log2(1001) = 30898 bit/s
3. Smaller = 30898 bit/s -> the Shannon (noise) limit is binding

**Answer: 30.9 kbit/s**

**C02-28 (P060) - Which bound is binding: Nyquist or Shannon [Intermediate, UG core]**

A channel of 3100 Hz has SNR 3 dB. A modem proposal uses 4 signal states. The usable rate bound is the smaller of the noiseless (Nyquist) rate for 4 states and the AWGN Shannon capacity. What is that bound in kbit/s?

*Solution*

1. Nyquist = 2 B log2(M) = 2 x 3100 x 2 = 12400 bit/s
2. Shannon = B log2(1+SNR) = 3100 x log2(2.995) = 4906 bit/s
3. Smaller = 4906 bit/s -> the Shannon (noise) limit is binding

**Answer: 4.906 kbit/s**

**C02-29 (P061) - Which bound is binding: Nyquist or Shannon [Intermediate, UG core]**

A channel of 3100 Hz has SNR 20 dB. A modem proposal uses 256 signal states. The usable rate bound is the smaller of the noiseless (Nyquist) rate for 256 states and the AWGN Shannon capacity. What is that bound in kbit/s?

*Solution*

1. Nyquist = 2 B log2(M) = 2 x 3100 x 8 = 49600 bit/s
2. Shannon = B log2(1+SNR) = 3100 x log2(101) = 20640 bit/s
3. Smaller = 20640 bit/s -> the Shannon (noise) limit is binding

**Answer: 20.64 kbit/s**

**C02-30 (P062) - Required SNR for a target rate [Advanced, PG extension]**

What is the minimum SNR, in dB, needed to reach a Shannon capacity of 50 Mbit/s over 2 MHz of bandwidth?

*Solution*

1. C/B = 25 bit/s/Hz
2. SNR = 2^(C/B) - 1 = 33554431
3. SNR(dB) = 10 log10(33554431) = 75.26 dB

**Answer: 75.26 dB**

**C02-31 (P063) - Required SNR for a target rate [Advanced, PG extension]**

What is the minimum SNR, in dB, needed to reach a Shannon capacity of 5 Mbit/s over 20 MHz of bandwidth?

*Solution*

1. C/B = 0.25 bit/s/Hz
2. SNR = 2^(C/B) - 1 = 0.1892
3. SNR(dB) = 10 log10(0.1892) = -7.231 dB

**Answer: -7.231 dB**

**C02-32 (P064) - Required SNR for a target rate [Advanced, PG extension]**

What is the minimum SNR, in dB, needed to reach a Shannon capacity of 2 Mbit/s over 2 MHz of bandwidth?

*Solution*

1. C/B = 1 bit/s/Hz
2. SNR = 2^(C/B) - 1 = 1
3. SNR(dB) = 10 log10(1) = 0 dB

**Answer: 0 dB**

## Chapter 3: Serial Transmission, Synchronisation and Efficiency

**C03-01 (P065) - Asynchronous frame efficiency [Basic, UG core]**

An asynchronous frame has 1 start bit, 7 data bits, 1 parity bit and 1 stop bit(s). What is the efficiency (data bits / total bits) in percent?

*Solution*

1. Frame length = 1 + 7 + 1 + 1 = 10 bits
2. Efficiency = 7/10 = 70 %

**Answer: 70 %**

**C03-02 (P066) - Asynchronous frame efficiency [Basic, UG core]**

An asynchronous frame has 1 start bit, 8 data bits, 1 parity bit and 2 stop bit(s). What is the efficiency (data bits / total bits) in percent?

*Solution*

1. Frame length = 1 + 8 + 1 + 2 = 12 bits
2. Efficiency = 8/12 = 66.67 %

**Answer: 66.67 %**

**C03-03 (P067) - Asynchronous frame efficiency [Basic, UG core]**

An asynchronous frame has 1 start bit, 5 data bits, 1 parity bit and 2 stop bit(s). What is the efficiency (data bits / total bits) in percent?

*Solution*

1. Frame length = 1 + 5 + 1 + 2 = 9 bits
2. Efficiency = 5/9 = 55.56 %

**Answer: 55.56 %**

**C03-04 (P068) - Synchronous frame efficiency [Basic, UG core]**

A synchronous frame carries 256 bytes of user data and 38 bytes of framing overhead (flags, header, trailer). Find the efficiency in percent.

*Solution*

1. Efficiency = 256/(256+38) = 0.87075
2. = 87.07 %

**Answer: 87.07 %**

**C03-05 (P069) - Synchronous frame efficiency [Basic, UG core]**

A synchronous frame carries 512 bytes of user data and 26 bytes of framing overhead (flags, header, trailer). Find the efficiency in percent.

*Solution*

1. Efficiency = 512/(512+26) = 0.95167
2. = 95.17 %

**Answer: 95.17 %**

**C03-06 (P070) - Synchronous frame efficiency [Basic, UG core]**

A synchronous frame carries 1500 bytes of user data and 26 bytes of framing overhead (flags, header, trailer). Find the efficiency in percent.

*Solution*

1. Efficiency = 1500/(1500+26) = 0.98296
2. = 98.3 %

**Answer: 98.3 %**

**C03-07 (P071) - Asynchronous transfer time [Basic, UG core]**

A serial port uses 8E2 framing at 19200 baud. How many seconds does it take to send 4096 characters back to back?

*Solution*

1. 8E2 = 12 bits per character (start + data + parity + stop)
2. Time = 4096 x 12 / 19200 = 2.56 s

**Answer: 2.56 s**

**C03-08 (P072) - Asynchronous transfer time [Basic, UG core]**

A serial port uses 8N2 framing at 1200 baud. How many seconds does it take to send 1000 characters back to back?

*Solution*

1. 8N2 = 11 bits per character (start + data + parity + stop)
2. Time = 1000 x 11 / 1200 = 9.167 s

**Answer: 9.167 s**

**C03-09 (P073) - Asynchronous transfer time [Basic, UG core]**

A serial port uses 8N1 framing at 1200 baud. How many seconds does it take to send 100 characters back to back?

*Solution*

1. 8N1 = 10 bits per character (start + data + parity + stop)
2. Time = 100 x 10 / 1200 = 0.8333 s

**Answer: 0.8333 s**

**C03-10 (P074) - Bandwidth-delay product and window [Basic, UG core]**

A path has 1000 Mbit/s capacity and 80 ms RTT. What is the bandwidth-delay product in bytes?

*Solution*

1. BDP = R x RTT = 1000x10^6 x 80x10^-3 = 80000000 bits = 10000000 bytes

**Answer: 10000000 bytes**

**C03-11 (P075) - Bandwidth-delay product and window [Basic, UG core]**

A path has 100 Mbit/s capacity and 5 ms RTT. What is the bandwidth-delay product in bytes?

*Solution*

1. BDP = R x RTT = 100x10^6 x 5x10^-3 = 500000 bits = 62500 bytes

**Answer: 62500 bytes**

**C03-12 (P076) - Bandwidth-delay product and window [Basic, UG core]**

A path has 10000 Mbit/s capacity and 80 ms RTT. What is the bandwidth-delay product in bytes?

*Solution*

1. BDP = R x RTT = 10000x10^6 x 80x10^-3 = 800000000 bits = 100000000 bytes

**Answer: 100000000 bytes**

**C03-13 (P077) - Serial vs parallel transfer time [Intermediate, UG core]**

Transfer 4096 bytes. A 32-bit parallel bus is clocked at 10 MHz (one word per clock). A serial link on one wire is clocked 16 times faster (160 MHz, one bit per clock). Compute the parallel time in microseconds, then say which is faster; give the parallel time as your numeric answer.

*Solution*

1. Parallel: words = ceil(4096x8/32) = 1024; time = words / 10 MHz = 102.4 us
2. Serial: bits = 32768; time = 32768 / 160 MHz = 204.8 us
3. Faster: parallel

**Answer: 102.4 us**

**C03-14 (P078) - Serial vs parallel transfer time [Intermediate, UG core]**

Transfer 10000 bytes. A 16-bit parallel bus is clocked at 10 MHz (one word per clock). A serial link on one wire is clocked 16 times faster (160 MHz, one bit per clock). Compute the parallel time in microseconds, then say which is faster; give the parallel time as your numeric answer.

*Solution*

1. Parallel: words = ceil(10000x8/16) = 5000; time = words / 10 MHz = 500 us
2. Serial: bits = 80000; time = 80000 / 160 MHz = 500 us
3. Faster: equal

**Answer: 500 us**

**C03-15 (P079) - Serial vs parallel transfer time [Intermediate, UG core]**

Transfer 4096 bytes. A 16-bit parallel bus is clocked at 5 MHz (one word per clock). A serial link on one wire is clocked 4 times faster (20 MHz, one bit per clock). Compute the parallel time in microseconds, then say which is faster; give the parallel time as your numeric answer.

*Solution*

1. Parallel: words = ceil(4096x8/16) = 2048; time = words / 5 MHz = 409.6 us
2. Serial: bits = 32768; time = 32768 / 20 MHz = 1638 us
3. Faster: parallel

**Answer: 409.6 us**

**C03-16 (P080) - Bit stuffing (HDLC) [Intermediate, UG core]**

HDLC inserts a 0 after every five consecutive 1s in the data. Give the stuffed bit string for the data 11111110010011110.

*Solution*

1. Scan left to right counting consecutive 1s; after the 5th insert 0 and restart the count
2. Original (17 bits): 11111110010011110
3. Stuffed (18 bits, +1): 111110110010011110

**Answer: 111110110010011110**

**C03-17 (P081) - Bit stuffing (HDLC) [Intermediate, UG core]**

HDLC inserts a 0 after every five consecutive 1s in the data. Give the stuffed bit string for the data 111111011110011.

*Solution*

1. Scan left to right counting consecutive 1s; after the 5th insert 0 and restart the count
2. Original (15 bits): 111111011110011
3. Stuffed (16 bits, +1): 1111101011110011

**Answer: 1111101011110011**

**C03-18 (P082) - Bit stuffing (HDLC) [Intermediate, UG core]**

HDLC inserts a 0 after every five consecutive 1s in the data. Give the stuffed bit string for the data 101101111111111111.

*Solution*

1. Scan left to right counting consecutive 1s; after the 5th insert 0 and restart the count
2. Original (18 bits): 101101111111111111
3. Stuffed (20 bits, +2): 10110111110111110111

**Answer: 10110111110111110111**

**C03-19 (P083) - Byte stuffing (PPP style) [Intermediate, UG core]**

A byte-oriented protocol uses FLAG = 0x7E and ESC = 0x7D. Any FLAG or ESC byte in the data is replaced by ESC followed by (byte XOR 0x20). The payload is 7D 7E 7D 41 7E 7D 7D 41 (hex). How many bytes are sent after stuffing (excluding the two delimiting flags)?

*Solution*

1. Bytes needing escape: 6
2. Stuffed payload: 7D 5D 7D 5E 7D 5D 41 7D 5E 7D 5D 7D 5D 41
3. Length = 8 + 6 = 14 bytes

**Answer: 14**

**C03-20 (P084) - Byte stuffing (PPP style) [Intermediate, UG core]**

A byte-oriented protocol uses FLAG = 0x7E and ESC = 0x7D. Any FLAG or ESC byte in the data is replaced by ESC followed by (byte XOR 0x20). The payload is 55 41 10 7D 10 10 10 7E (hex). How many bytes are sent after stuffing (excluding the two delimiting flags)?

*Solution*

1. Bytes needing escape: 2
2. Stuffed payload: 55 41 10 7D 5D 10 10 10 7D 5E
3. Length = 8 + 2 = 10 bytes

**Answer: 10**

**C03-21 (P085) - Byte stuffing (PPP style) [Intermediate, UG core]**

A byte-oriented protocol uses FLAG = 0x7E and ESC = 0x7D. Any FLAG or ESC byte in the data is replaced by ESC followed by (byte XOR 0x20). The payload is 7D 00 00 00 7E 7E 55 42 (hex). How many bytes are sent after stuffing (excluding the two delimiting flags)?

*Solution*

1. Bytes needing escape: 3
2. Stuffed payload: 7D 5D 00 00 00 7D 5E 7D 5E 55 42
3. Length = 8 + 3 = 11 bytes

**Answer: 11**

**C03-22 (P086) - Ethernet framing efficiency [Intermediate, UG core]**

Ethernet carries 100 bytes of payload per frame at 10 Mbit/s. Each frame also costs 8 bytes preamble/SFD, 14 bytes header, 4 bytes FCS and a 12 byte-time inter-frame gap. What is the best-case payload throughput (goodput) in Mbit/s? (Assume payload >= 46 bytes, so no padding is needed.)

*Solution*

1. Bytes on the wire per frame = 100 + 38 = 138
2. Efficiency = 100/138 = 0.72464
3. Goodput = 0.72464 x 10 = 7.246 Mbit/s

**Answer: 7.246 Mbit/s**

**C03-23 (P087) - Ethernet framing efficiency [Intermediate, UG core]**

Ethernet carries 512 bytes of payload per frame at 10 Mbit/s. Each frame also costs 8 bytes preamble/SFD, 14 bytes header, 4 bytes FCS and a 12 byte-time inter-frame gap. What is the best-case payload throughput (goodput) in Mbit/s? (Assume payload >= 46 bytes, so no padding is needed.)

*Solution*

1. Bytes on the wire per frame = 512 + 38 = 550
2. Efficiency = 512/550 = 0.93091
3. Goodput = 0.93091 x 10 = 9.309 Mbit/s

**Answer: 9.309 Mbit/s**

**C03-24 (P088) - Ethernet framing efficiency [Intermediate, UG core]**

Ethernet carries 100 bytes of payload per frame at 1000 Mbit/s. Each frame also costs 8 bytes preamble/SFD, 14 bytes header, 4 bytes FCS and a 12 byte-time inter-frame gap. What is the best-case payload throughput (goodput) in Mbit/s? (Assume payload >= 46 bytes, so no padding is needed.)

*Solution*

1. Bytes on the wire per frame = 100 + 38 = 138
2. Efficiency = 100/138 = 0.72464
3. Goodput = 0.72464 x 1000 = 724.6 Mbit/s

**Answer: 724.6 Mbit/s**

**C03-25 (P089) - Asynchronous vs synchronous overhead [Intermediate, UG core]**

Send 500 characters (8 data bits each). Asynchronous 8N1 framing uses 10 bits per character. A synchronous frame sends all 500 characters back to back with 18 bytes of overhead in total. How many MORE bits does the asynchronous method use?

*Solution*

1. Async = 500 x 10 = 5000 bits
2. Sync = (500 + 18) x 8 = 4144 bits
3. Difference = 856 bits

**Answer: 856**

**C03-26 (P090) - Asynchronous vs synchronous overhead [Intermediate, UG core]**

Send 5000 characters (8 data bits each). Asynchronous 8N1 framing uses 10 bits per character. A synchronous frame sends all 5000 characters back to back with 10 bytes of overhead in total. How many MORE bits does the asynchronous method use?

*Solution*

1. Async = 5000 x 10 = 50000 bits
2. Sync = (5000 + 10) x 8 = 40080 bits
3. Difference = 9920 bits

**Answer: 9920**

**C03-27 (P091) - Asynchronous vs synchronous overhead [Intermediate, UG core]**

Send 5000 characters (8 data bits each). Asynchronous 8N1 framing uses 10 bits per character. A synchronous frame sends all 5000 characters back to back with 6 bytes of overhead in total. How many MORE bits does the asynchronous method use?

*Solution*

1. Async = 5000 x 10 = 50000 bits
2. Sync = (5000 + 6) x 8 = 40048 bits
3. Difference = 9952 bits

**Answer: 9952**

**C03-28 (P092) - UART goodput with an idle gap [Intermediate, UG core]**

A UART uses 8E2 framing at 115200 baud, with an extra idle gap of 100 us after every character. Find the payload (data-bit) rate in bit/s.

*Solution*

1. Line bits per character = 1+8+1+2 = 12
2. Character time = 12/115200 + 100 us = 204.2 us
3. Payload rate = 8 bits / 204.2 us = 39184 bit/s

**Answer: 39184 bit/s**

**C03-29 (P093) - UART goodput with an idle gap [Intermediate, UG core]**

A UART uses 8E1 framing at 115200 baud, with an extra idle gap of 20 us after every character. Find the payload (data-bit) rate in bit/s.

*Solution*

1. Line bits per character = 1+8+1+1 = 11
2. Character time = 11/115200 + 20 us = 115.5 us
3. Payload rate = 8 bits / 115.5 us = 69272 bit/s

**Answer: 69272 bit/s**

**C03-30 (P094) - Clock tolerance in asynchronous links [Advanced, PG extension]**

An asynchronous receiver starts its bit clock at the centre of the start bit and then samples at the centre of every later bit. A frame has 9 bits in total (start + data + parity/stop). Treat the sender/receiver clock-rate mismatch as constant. The last sample must stay within half a bit-time of its ideal point. What is the maximum tolerable clock mismatch, in percent?

*Solution*

1. The last bit's centre is 8.5 bit-times after the start edge
2. Allowed accumulated drift < 0.5 bit-time
3. Mismatch < 0.5/8.5 = 5.882 %  (practical designs use much less)

**Answer: 5.882 %**

**C03-31 (P095) - Clock tolerance in asynchronous links [Advanced, PG extension]**

An asynchronous receiver starts its bit clock at the centre of the start bit and then samples at the centre of every later bit. A frame has 10 bits in total (start + data + parity/stop). Treat the sender/receiver clock-rate mismatch as constant. The last sample must stay within half a bit-time of its ideal point. What is the maximum tolerable clock mismatch, in percent?

*Solution*

1. The last bit's centre is 9.5 bit-times after the start edge
2. Allowed accumulated drift < 0.5 bit-time
3. Mismatch < 0.5/9.5 = 5.263 %  (practical designs use much less)

**Answer: 5.263 %**

**C03-32 (P096) - Clock tolerance in asynchronous links [Advanced, PG extension]**

An asynchronous receiver starts its bit clock at the centre of the start bit and then samples at the centre of every later bit. A frame has 12 bits in total (start + data + parity/stop). Treat the sender/receiver clock-rate mismatch as constant. The last sample must stay within half a bit-time of its ideal point. What is the maximum tolerable clock mismatch, in percent?

*Solution*

1. The last bit's centre is 11.5 bit-times after the start edge
2. Allowed accumulated drift < 0.5 bit-time
3. Mismatch < 0.5/11.5 = 4.348 %  (practical designs use much less)

**Answer: 4.348 %**

**C03-33 (P097) - Stop-and-wait with a slower ACK path [Advanced, PG extension]**

500-byte frames are sent at 1 Mbit/s; the round-trip delay excluding frame and ACK transmission is D = 32 ms; a 20-byte ACK is sent at 2 Mbit/s. Find the stop-and-wait utilisation in percent. (The solution also gives the window needed to fill the cycle.)

*Solution*

1. Frame time T = 4 ms; ACK time = 0.08 ms
2. Cycle = T + ACK + D = 36.08 ms
3. U = T/cycle = 11.09 %
4. Ideal integer window = ceil(36.08/4) = 10

**Answer: 11.09 %**

**C03-34 (P098) - Stop-and-wait with a slower ACK path [Advanced, PG extension]**

1000-byte frames are sent at 10 Mbit/s; the round-trip delay excluding frame and ACK transmission is D = 32 ms; a 20-byte ACK is sent at 0.5 Mbit/s. Find the stop-and-wait utilisation in percent. (The solution also gives the window needed to fill the cycle.)

*Solution*

1. Frame time T = 0.8 ms; ACK time = 0.32 ms
2. Cycle = T + ACK + D = 33.12 ms
3. U = T/cycle = 2.415 %
4. Ideal integer window = ceil(33.12/0.8) = 42

**Answer: 2.415 %**

## Chapter 4: Protocols, OSI and TCP/IP Architecture

**C04-01 (P099) - Encapsulation overhead [Basic, UG core]**

An application sends 1000 bytes in a TCP segment (32-byte header) inside an IPv4 packet (20-byte header) inside an Ethernet frame (14-byte header + 4-byte FCS). What percentage of the frame is overhead?

*Solution*

1. Frame length = 1000 + 32 + 20 + 18 = 1070 bytes
2. Overhead = 70 bytes
3. 70/1070 = 6.542 %

**Answer: 6.542 %**

**C04-02 (P100) - Encapsulation overhead [Basic, UG core]**

An application sends 1400 bytes in a TCP segment (20-byte header) inside an IPv4 packet (20-byte header) inside an Ethernet frame (14-byte header + 4-byte FCS). What percentage of the frame is overhead?

*Solution*

1. Frame length = 1400 + 20 + 20 + 18 = 1458 bytes
2. Overhead = 58 bytes
3. 58/1458 = 3.978 %

**Answer: 3.978 %**

**C04-03 (P101) - Encapsulation overhead [Basic, UG core]**

An application sends 512 bytes in a TCP segment (20-byte header) inside an IPv4 packet (20-byte header) inside an Ethernet frame (14-byte header + 4-byte FCS). What percentage of the frame is overhead?

*Solution*

1. Frame length = 512 + 20 + 20 + 18 = 570 bytes
2. Overhead = 58 bytes
3. 58/570 = 10.18 %

**Answer: 10.18 %**

**C04-04 (P102) - OSI layer identification [Basic, UG core]**

Which OSI layer is described? 'Manchester or NRZ signal encoding'

*Solution*

1. Answer: Physical layer

**Answer: Physical**

**C04-05 (P103) - OSI layer identification [Basic, UG core]**

Which OSI layer is described? 'Establishes, manages and terminates dialogues and can insert checkpoints'

*Solution*

1. Answer: Session layer

**Answer: Session**

**C04-06 (P104) - OSI layer identification [Basic, UG core]**

Which OSI layer is described? 'Forwarding decisions are made from the IP destination address'

*Solution*

1. Answer: Network layer

**Answer: Network**

**C04-07 (P105) - PDU names [Basic, UG core]**

What is the usual name of the protocol data unit (PDU) at the Transport (TCP) layer?

*Solution*

1. Transport (TCP) layer PDU = segment

**Answer: segment**

**C04-08 (P106) - PDU names [Basic, UG core]**

What is the usual name of the protocol data unit (PDU) at the Transport (UDP) layer?

*Solution*

1. Transport (UDP) layer PDU = datagram

**Answer: datagram**

**C04-09 (P107) - PDU names [Basic, UG core]**

What is the usual name of the protocol data unit (PDU) at the Physical layer?

*Solution*

1. Physical layer PDU = bits

**Answer: bits**

**C04-10 (P108) - Well-known ports [Basic, UG core]**

Which service normally listens on well-known port 80?

*Solution*

1. Port 80 is registered to HTTP

**Answer: HTTP**

**C04-11 (P109) - Well-known ports [Basic, UG core]**

Which service normally listens on well-known port 123?

*Solution*

1. Port 123 is registered to NTP

**Answer: NTP**

**C04-12 (P110) - Well-known ports [Basic, UG core]**

Which service normally listens on well-known port 23?

*Solution*

1. Port 23 is registered to Telnet

**Answer: Telnet**

**C04-13 (P111) - Wireshark display filters [Basic, UG core]**

Write the Wireshark display filter that will show packets whose source IPv4 address is 192.168.1.10.

*Solution*

1. Display filter: ip.src == 192.168.1.10  (display filters are case-sensitive for field names and use ==, &&, ||)

**Answer: ip.src == 192.168.1.10**

**C04-14 (P112) - Wireshark display filters [Basic, UG core]**

Write the Wireshark display filter that will show only DHCP traffic.

*Solution*

1. Display filter: dhcp  (display filters are case-sensitive for field names and use ==, &&, ||)

**Answer: dhcp**

**C04-15 (P113) - Wireshark display filters [Basic, UG core]**

Write the Wireshark display filter that will show only UDP traffic.

*Solution*

1. Display filter: udp  (display filters are case-sensitive for field names and use ==, &&, ||)

**Answer: udp**

**C04-16 (P114) - IEEE 802 standards [Basic, UG core]**

Which technology or function does IEEE 802.4 define?

*Solution*

1. IEEE 802.4 = Token Bus

**Answer: Token Bus**

**C04-17 (P115) - IEEE 802 standards [Basic, UG core]**

Which technology or function does IEEE 802.3 define?

*Solution*

1. IEEE 802.3 = Ethernet

**Answer: Ethernet**

**C04-18 (P116) - IEEE 802 standards [Basic, UG core]**

Which technology or function does IEEE 802.15 define?

*Solution*

1. IEEE 802.15 = Wireless PAN

**Answer: Wireless PAN**

**C04-19 (P117) - What changes at a routed Ethernet hop [Basic, UG core]**

A router forwards an ordinary (non-NAT, non-tunnel) packet from one Ethernet segment to the next. Does the IPv6 Hop Limit change at that hop? Answer yes or no.

*Solution*

1. yes: the link-layer frame is rebuilt for each hop; TTL/Hop Limit decreases and the IPv4 checksum is recomputed

**Answer: yes**

**C04-20 (P118) - What changes at a routed Ethernet hop [Basic, UG core]**

A router forwards an ordinary (non-NAT, non-tunnel) packet from one Ethernet segment to the next. Does the IPv4 TTL field change at that hop? Answer yes or no.

*Solution*

1. yes: the link-layer frame is rebuilt for each hop; TTL/Hop Limit decreases and the IPv4 checksum is recomputed

**Answer: yes**

**C04-21 (P119) - Demultiplexing fields [Basic, UG core]**

Which protocol does EtherType 0x0800 identify as the next layer's payload?

*Solution*

1. EtherType 0x0800 -> IPv4

**Answer: IPv4**

**C04-22 (P120) - Demultiplexing fields [Basic, UG core]**

Which protocol does EtherType 0x86DD identify as the next layer's payload?

*Solution*

1. EtherType 0x86DD -> IPv6

**Answer: IPv6**

**C04-23 (P121) - Segmentation by MSS [Intermediate, UG core]**

A 1000000-byte message is sent over TCP with MSS 536 bytes. Each segment gets a 20-byte TCP header, a 20-byte IPv4 header and 18 bytes of Ethernet header+FCS. How many segments are needed? (The solution also gives the total bytes on the wire.)

*Solution*

1. Segments = ceil(1000000/536) = 1866 (last carries 360 bytes)
2. Bytes on wire = 1000000 + 1866 x 58 = 1108228

**Answer: 1866**

**C04-24 (P122) - Segmentation by MSS [Intermediate, UG core]**

A 100000-byte message is sent over TCP with MSS 1220 bytes. Each segment gets a 20-byte TCP header, a 20-byte IPv4 header and 18 bytes of Ethernet header+FCS. How many segments are needed? (The solution also gives the total bytes on the wire.)

*Solution*

1. Segments = ceil(100000/1220) = 82 (last carries 1180 bytes)
2. Bytes on wire = 100000 + 82 x 58 = 104756

**Answer: 82**

**C04-25 (P123) - Segmentation by MSS [Intermediate, UG core]**

A 20000-byte message is sent over TCP with MSS 1460 bytes. Each segment gets a 20-byte TCP header, a 20-byte IPv4 header and 18 bytes of Ethernet header+FCS. How many segments are needed? (The solution also gives the total bytes on the wire.)

*Solution*

1. Segments = ceil(20000/1460) = 14 (last carries 1020 bytes)
2. Bytes on wire = 20000 + 14 x 58 = 20812

**Answer: 14**

**C04-26 (P124) - Header overhead with VLAN/IPv6 [Intermediate, UG core]**

A UDP datagram carries 512 bytes of data in an IPv6 packet (40-byte header) inside an Ethernet frame (14-byte header, 4-byte FCS). UDP header = 8 bytes. What percentage of the frame is application data?

*Solution*

1. Frame = 512 + 8 + 40 + 14 + 0 + 4 = 578 bytes
2. Efficiency = 512/578 = 88.58 %

**Answer: 88.58 %**

**C04-27 (P125) - Header overhead with VLAN/IPv6 [Intermediate, UG core]**

A UDP datagram carries 1200 bytes of data in an IPv6 packet (40-byte header) inside an Ethernet frame (14-byte header, 4-byte FCS, plus a 4-byte 802.1Q VLAN tag). UDP header = 8 bytes. What percentage of the frame is application data?

*Solution*

1. Frame = 1200 + 8 + 40 + 14 + 4 + 4 = 1270 bytes
2. Efficiency = 1200/1270 = 94.49 %

**Answer: 94.49 %**

**C04-28 (P126) - Header overhead with VLAN/IPv6 [Intermediate, UG core]**

A UDP datagram carries 1000 bytes of data in an IPv6 packet (40-byte header) inside an Ethernet frame (14-byte header, 4-byte FCS). UDP header = 8 bytes. What percentage of the frame is application data?

*Solution*

1. Frame = 1000 + 8 + 40 + 14 + 0 + 4 = 1066 bytes
2. Efficiency = 1000/1066 = 93.81 %

**Answer: 93.81 %**

## Chapter 5: Transport Protocols, Session Services and Reliable Delivery

**C05-01 (P127) - TCP handshake and acknowledgement numbers [Basic, UG core]**

In a TCP three-way handshake the client picks initial sequence number 617363593 and the server picks 330615655. After the handshake the client sends one segment with 100 bytes of data. What acknowledgement number does the server return for that data?

*Solution*

1. SYN: seq = 617363593 (SYN consumes one sequence number)
2. SYN-ACK: seq = 330615655, ack = 617363594
3. ACK: seq = 617363594, ack = 330615656
4. Data segment: seq = 617363594, length 100
5. Server ack = 617363594 + 100 = 617363694 (next byte expected)

**Answer: 617363694**

**C05-02 (P128) - TCP handshake and acknowledgement numbers [Basic, UG core]**

In a TCP three-way handshake the client picks initial sequence number 172429468 and the server picks 96669725. After the handshake the client sends one segment with 536 bytes of data. What acknowledgement number does the server return for that data?

*Solution*

1. SYN: seq = 172429468 (SYN consumes one sequence number)
2. SYN-ACK: seq = 96669725, ack = 172429469
3. ACK: seq = 172429469, ack = 96669726
4. Data segment: seq = 172429469, length 536
5. Server ack = 172429469 + 536 = 172430005 (next byte expected)

**Answer: 172430005**

**C05-03 (P129) - TCP handshake and acknowledgement numbers [Basic, UG core]**

In a TCP three-way handshake the client picks initial sequence number 466115561 and the server picks 899691336. After the handshake the client sends one segment with 100 bytes of data. What acknowledgement number does the server return for that data?

*Solution*

1. SYN: seq = 466115561 (SYN consumes one sequence number)
2. SYN-ACK: seq = 899691336, ack = 466115562
3. ACK: seq = 466115562, ack = 899691337
4. Data segment: seq = 466115562, length 100
5. Server ack = 466115562 + 100 = 466115662 (next byte expected)

**Answer: 466115662**

**C05-04 (P130) - TCP handshake and acknowledgement numbers [Basic, UG core]**

In a TCP three-way handshake the client picks initial sequence number 313949244 and the server picks 6614596. After the handshake the client sends one segment with 100 bytes of data. What acknowledgement number does the server return for that data?

*Solution*

1. SYN: seq = 313949244 (SYN consumes one sequence number)
2. SYN-ACK: seq = 6614596, ack = 313949245
3. ACK: seq = 313949245, ack = 6614597
4. Data segment: seq = 313949245, length 100
5. Server ack = 313949245 + 100 = 313949345 (next byte expected)

**Answer: 313949345**

**C05-05 (P131) - Choosing TCP or UDP [Basic, UG core]**

Which transport protocol is the usual choice for SNMP polling of a router: TCP or UDP?

*Solution*

1. UDP: this traffic is small or delay-sensitive, so retransmission delay or connection set-up is unwanted.

**Answer: UDP**

**C05-06 (P132) - Choosing TCP or UDP [Basic, UG core]**

Which transport protocol is the usual choice for a DNS query for a single name: TCP or UDP?

*Solution*

1. UDP: this traffic is small or delay-sensitive, so retransmission delay or connection set-up is unwanted.

**Answer: UDP**

**C05-07 (P133) - Choosing TCP or UDP [Basic, UG core]**

Which transport protocol is the usual choice for delivering an e-mail between servers: TCP or UDP?

*Solution*

1. TCP: this traffic needs reliable, ordered delivery.

**Answer: TCP**

**C05-08 (P134) - Choosing TCP or UDP [Basic, UG core]**

Which transport protocol is the usual choice for a database transaction commit: TCP or UDP?

*Solution*

1. TCP: this traffic needs reliable, ordered delivery.

**Answer: TCP**

**C05-09 (P135) - TCP window-limited throughput [Intermediate, UG core]**

A TCP sender has a fixed window of 16384 bytes. RTT is 200 ms and the bottleneck link is 10 Mbit/s. Ignoring loss and overhead, what is the maximum steady-state throughput in Mbit/s?

*Solution*

1. Window-limited rate = W/RTT = 16384x8 / 200 ms = 0.6554 Mbit/s
2. Link limit = 10 Mbit/s
3. Throughput = min = 0.6554 Mbit/s
4. (Bandwidth-delay product = 250000 bytes; a window smaller than this cannot fill the pipe)

**Answer: 0.6554 Mbit/s**

**C05-10 (P136) - TCP window-limited throughput [Intermediate, UG core]**

A TCP sender has a fixed window of 16384 bytes. RTT is 50 ms and the bottleneck link is 100 Mbit/s. Ignoring loss and overhead, what is the maximum steady-state throughput in Mbit/s?

*Solution*

1. Window-limited rate = W/RTT = 16384x8 / 50 ms = 2.621 Mbit/s
2. Link limit = 100 Mbit/s
3. Throughput = min = 2.621 Mbit/s
4. (Bandwidth-delay product = 625000 bytes; a window smaller than this cannot fill the pipe)

**Answer: 2.621 Mbit/s**

**C05-11 (P137) - TCP window-limited throughput [Intermediate, UG core]**

A TCP sender has a fixed window of 131072 bytes. RTT is 10 ms and the bottleneck link is 100 Mbit/s. Ignoring loss and overhead, what is the maximum steady-state throughput in Mbit/s?

*Solution*

1. Window-limited rate = W/RTT = 131072x8 / 10 ms = 104.9 Mbit/s
2. Link limit = 100 Mbit/s
3. Throughput = min = 100 Mbit/s
4. (Bandwidth-delay product = 125000 bytes; a window at least as large than this can fill the pipe)

**Answer: 100 Mbit/s**

**C05-12 (P138) - TCP window-limited throughput [Intermediate, UG core]**

A TCP sender has a fixed window of 65535 bytes. RTT is 20 ms and the bottleneck link is 1000 Mbit/s. Ignoring loss and overhead, what is the maximum steady-state throughput in Mbit/s?

*Solution*

1. Window-limited rate = W/RTT = 65535x8 / 20 ms = 26.21 Mbit/s
2. Link limit = 1000 Mbit/s
3. Throughput = min = 26.21 Mbit/s
4. (Bandwidth-delay product = 2500000 bytes; a window smaller than this cannot fill the pipe)

**Answer: 26.21 Mbit/s**

**C05-13 (P139) - Session layer checkpoints [Intermediate, UG core]**

A 100 MB transfer inserts a session-layer checkpoint every 20 MB. The connection fails after 86 MB has been sent. How many MB must be re-sent after recovery (restarting from the last checkpoint)?

*Solution*

1. Last checkpoint = floor(86/20) x 20 = 80 MB
2. Re-send = 86 - 80 = 6 MB (without checkpoints it would be all 86 MB)

**Answer: 6 MB**

**C05-14 (P140) - Session layer checkpoints [Intermediate, UG core]**

A 1000 MB transfer inserts a session-layer checkpoint every 10 MB. The connection fails after 890 MB has been sent. How many MB must be re-sent after recovery (restarting from the last checkpoint)?

*Solution*

1. Last checkpoint = floor(890/10) x 10 = 890 MB
2. Re-send = 890 - 890 = 0 MB (without checkpoints it would be all 890 MB)

**Answer: 0 MB**

**C05-15 (P141) - Session layer checkpoints [Intermediate, UG core]**

A 100 MB transfer inserts a session-layer checkpoint every 10 MB. The connection fails after 63 MB has been sent. How many MB must be re-sent after recovery (restarting from the last checkpoint)?

*Solution*

1. Last checkpoint = floor(63/10) x 10 = 60 MB
2. Re-send = 63 - 60 = 3 MB (without checkpoints it would be all 63 MB)

**Answer: 3 MB**

**C05-16 (P142) - Session layer checkpoints [Intermediate, UG core]**

A 1000 MB transfer inserts a session-layer checkpoint every 50 MB. The connection fails after 427 MB has been sent. How many MB must be re-sent after recovery (restarting from the last checkpoint)?

*Solution*

1. Last checkpoint = floor(427/50) x 50 = 400 MB
2. Re-send = 427 - 400 = 27 MB (without checkpoints it would be all 427 MB)

**Answer: 27 MB**

**C05-17 (P143) - Window and sequence arithmetic [Intermediate, UG core]**

A protocol numbers segments modulo 2^32. The receiver has acknowledged up to 4294967289; the sender then sends the segment numbered 122. How many segments ahead of 4294967289 is 122 (circular distance)?

*Solution*

1. Distance = (122 - 4294967289) mod 2^32 = 129
2. Sequence-number space wraps, so subtraction must be done modulo 2^n

**Answer: 129**

**C05-18 (P144) - Window and sequence arithmetic [Intermediate, UG core]**

A protocol numbers segments modulo 2^16. The receiver has acknowledged up to 65525; the sender then sends the segment numbered 105. How many segments ahead of 65525 is 105 (circular distance)?

*Solution*

1. Distance = (105 - 65525) mod 2^16 = 116
2. Sequence-number space wraps, so subtraction must be done modulo 2^n

**Answer: 116**

**C05-19 (P145) - Window and sequence arithmetic [Intermediate, UG core]**

A protocol numbers segments modulo 2^16. The receiver has acknowledged up to 65519; the sender then sends the segment numbered 20. How many segments ahead of 65519 is 20 (circular distance)?

*Solution*

1. Distance = (20 - 65519) mod 2^16 = 37
2. Sequence-number space wraps, so subtraction must be done modulo 2^n

**Answer: 37**

**C05-20 (P146) - Flight size needed to fill a path [Intermediate, UG core]**

What flight size (bytes in flight) is needed to sustain 50 Mbit/s over a path with 20 ms RTT, assuming no loss and a full pipe?

*Solution*

1. W = rate x RTT / 8 = 50x10^6 x 20x10^-3 / 8 = 125000 bytes
2. A configured receive window is not the same as actual congestion-limited flight.

**Answer: 125000 bytes**

**C05-21 (P147) - Flight size needed to fill a path [Intermediate, UG core]**

What flight size (bytes in flight) is needed to sustain 1000 Mbit/s over a path with 200 ms RTT, assuming no loss and a full pipe?

*Solution*

1. W = rate x RTT / 8 = 1000x10^6 x 200x10^-3 / 8 = 25000000 bytes
2. A configured receive window is not the same as actual congestion-limited flight.

**Answer: 25000000 bytes**

**C05-22 (P148) - Flight size needed to fill a path [Intermediate, UG core]**

What flight size (bytes in flight) is needed to sustain 250 Mbit/s over a path with 80 ms RTT, assuming no loss and a full pipe?

*Solution*

1. W = rate x RTT / 8 = 250x10^6 x 80x10^-3 / 8 = 2500000 bytes
2. A configured receive window is not the same as actual congestion-limited flight.

**Answer: 2500000 bytes**

**C05-23 (P149) - TCP retransmission timer (RFC 6298) [Advanced, PG extension]**

RFC 6298 estimator with alpha = 1/8, beta = 1/4, K = 4 and clock granularity G = 1 ms. Current SRTT = 150 ms and RTTVAR = 40 ms. A new RTT sample R = 80 ms arrives. Compute the new RAW RTO in ms (before applying the RFC's recommended 1-second lower bound).

*Solution*

1. RTTVAR' = (1-1/4)x40 + (1/4)|150 - 80| = 47.5 ms   (uses the OLD SRTT, so update RTTVAR first)
2. SRTT' = (1-1/8)x150 + (1/8)x80 = 141.2 ms
3. RTO = SRTT' + max(G, 4 RTTVAR') = 141.2 + 190 = 331.2 ms
4. A real stack would then apply its minimum RTO policy (RFC 6298 recommends 1 s), which is a separate step from the raw calculation.

**Answer: 331.2 ms**

**C05-24 (P150) - TCP retransmission timer (RFC 6298) [Advanced, PG extension]**

RFC 6298 estimator with alpha = 1/8, beta = 1/4, K = 4 and clock granularity G = 1 ms. Current SRTT = 300 ms and RTTVAR = 80 ms. A new RTT sample R = 250 ms arrives. Compute the new RAW RTO in ms (before applying the RFC's recommended 1-second lower bound).

*Solution*

1. RTTVAR' = (1-1/4)x80 + (1/4)|300 - 250| = 72.5 ms   (uses the OLD SRTT, so update RTTVAR first)
2. SRTT' = (1-1/8)x300 + (1/8)x250 = 293.8 ms
3. RTO = SRTT' + max(G, 4 RTTVAR') = 293.8 + 290 = 583.8 ms
4. A real stack would then apply its minimum RTO policy (RFC 6298 recommends 1 s), which is a separate step from the raw calculation.

**Answer: 583.8 ms**

**C05-25 (P151) - TCP retransmission timer (RFC 6298) [Advanced, PG extension]**

RFC 6298 estimator with alpha = 1/8, beta = 1/4, K = 4 and clock granularity G = 1 ms. Current SRTT = 200 ms and RTTVAR = 40 ms. A new RTT sample R = 120 ms arrives. Compute the new RAW RTO in ms (before applying the RFC's recommended 1-second lower bound).

*Solution*

1. RTTVAR' = (1-1/4)x40 + (1/4)|200 - 120| = 50 ms   (uses the OLD SRTT, so update RTTVAR first)
2. SRTT' = (1-1/8)x200 + (1/8)x120 = 190 ms
3. RTO = SRTT' + max(G, 4 RTTVAR') = 190 + 200 = 390 ms
4. A real stack would then apply its minimum RTO policy (RFC 6298 recommends 1 s), which is a separate step from the raw calculation.

**Answer: 390 ms**

**C05-26 (P152) - TCP retransmission timer (RFC 6298) [Advanced, PG extension]**

RFC 6298 estimator with alpha = 1/8, beta = 1/4, K = 4 and clock granularity G = 1 ms. Current SRTT = 200 ms and RTTVAR = 10 ms. A new RTT sample R = 900 ms arrives. Compute the new RAW RTO in ms (before applying the RFC's recommended 1-second lower bound).

*Solution*

1. RTTVAR' = (1-1/4)x10 + (1/4)|200 - 900| = 182.5 ms   (uses the OLD SRTT, so update RTTVAR first)
2. SRTT' = (1-1/8)x200 + (1/8)x900 = 287.5 ms
3. RTO = SRTT' + max(G, 4 RTTVAR') = 287.5 + 730 = 1018 ms
4. A real stack would then apply its minimum RTO policy (RFC 6298 recommends 1 s), which is a separate step from the raw calculation.

**Answer: 1018 ms**

**C05-27 (P153) - TCP slow start and congestion avoidance [Advanced, PG extension]**

A TCP connection starts with cwnd = 2 MSS and ssthresh = 64 MSS, with no loss. Model: at the end of each RTT, if cwnd < ssthresh it doubles (capped at ssthresh); otherwise it grows by 1 MSS. What is cwnd (in MSS) after 9 RTTs?

*Solution*

1. cwnd by RTT: 0:2, 1:4, 2:8, 3:16, 4:32, 5:64, 6:65, 7:66, 8:67, 9:68
2. After 9 RTTs, cwnd = 68 MSS

**Answer: 68**

**C05-28 (P154) - TCP slow start and congestion avoidance [Advanced, PG extension]**

A TCP connection starts with cwnd = 4 MSS and ssthresh = 64 MSS, with no loss. Model: at the end of each RTT, if cwnd < ssthresh it doubles (capped at ssthresh); otherwise it grows by 1 MSS. What is cwnd (in MSS) after 8 RTTs?

*Solution*

1. cwnd by RTT: 0:4, 1:8, 2:16, 3:32, 4:64, 5:65, 6:66, 7:67, 8:68
2. After 8 RTTs, cwnd = 68 MSS

**Answer: 68**

**C05-29 (P155) - TCP slow start and congestion avoidance [Advanced, PG extension]**

A TCP connection starts with cwnd = 2 MSS and ssthresh = 16 MSS, with no loss. Model: at the end of each RTT, if cwnd < ssthresh it doubles (capped at ssthresh); otherwise it grows by 1 MSS. What is cwnd (in MSS) after 6 RTTs?

*Solution*

1. cwnd by RTT: 0:2, 1:4, 2:8, 3:16, 4:17, 5:18, 6:19
2. After 6 RTTs, cwnd = 19 MSS

**Answer: 19**

**C05-30 (P156) - TCP slow start and congestion avoidance [Advanced, PG extension]**

A TCP connection starts with cwnd = 2 MSS and ssthresh = 32 MSS, with no loss. Model: at the end of each RTT, if cwnd < ssthresh it doubles (capped at ssthresh); otherwise it grows by 1 MSS. What is cwnd (in MSS) after 5 RTTs?

*Solution*

1. cwnd by RTT: 0:2, 1:4, 2:8, 3:16, 4:32, 5:33
2. After 5 RTTs, cwnd = 33 MSS

**Answer: 33**

**C05-31 (P157) - RTO after the first two RTT samples [Advanced, PG extension]**

RFC 6298 estimator, alpha = 1/8, beta = 1/4, K = 4, granularity G = 10 ms. The first sample R1 = 60 ms initialises SRTT = R1 and RTTVAR = R1/2. A second sample R2 = 90 ms arrives. What is the RAW RTO (before the 1-second lower bound) after the second sample, in ms?

*Solution*

1. After sample 1: SRTT = 60, RTTVAR = 30, raw RTO = 180 ms
2. RTTVAR' = 0.75x30 + 0.25x|60-90| = 30 (old SRTT used)
3. SRTT' = 0.875x60 + 0.125x90 = 63.75
4. Raw RTO = 63.75 + max(10, 120) = 183.8 ms

**Answer: 183.8 ms**

**C05-32 (P158) - RTO after the first two RTT samples [Advanced, PG extension]**

RFC 6298 estimator, alpha = 1/8, beta = 1/4, K = 4, granularity G = 1 ms. The first sample R1 = 150 ms initialises SRTT = R1 and RTTVAR = R1/2. A second sample R2 = 90 ms arrives. What is the RAW RTO (before the 1-second lower bound) after the second sample, in ms?

*Solution*

1. After sample 1: SRTT = 150, RTTVAR = 75, raw RTO = 450 ms
2. RTTVAR' = 0.75x75 + 0.25x|150-90| = 71.25 (old SRTT used)
3. SRTT' = 0.875x150 + 0.125x90 = 142.5
4. Raw RTO = 142.5 + max(1, 285) = 427.5 ms

**Answer: 427.5 ms**

**C05-33 (P159) - RTO after the first two RTT samples [Advanced, PG extension]**

RFC 6298 estimator, alpha = 1/8, beta = 1/4, K = 4, granularity G = 10 ms. The first sample R1 = 100 ms initialises SRTT = R1 and RTTVAR = R1/2. A second sample R2 = 120 ms arrives. What is the RAW RTO (before the 1-second lower bound) after the second sample, in ms?

*Solution*

1. After sample 1: SRTT = 100, RTTVAR = 50, raw RTO = 300 ms
2. RTTVAR' = 0.75x50 + 0.25x|100-120| = 42.5 (old SRTT used)
3. SRTT' = 0.875x100 + 0.125x120 = 102.5
4. Raw RTO = 102.5 + max(10, 170) = 272.5 ms

**Answer: 272.5 ms**

## Chapter 6: Error Detection, Forward Correction and Feedback Control

**C06-01 (P160) - Parity bit [Basic, UG core]**

Append a odd-parity bit to the 7-bit data 1100110. Give the 8-bit codeword (parity bit last).

*Solution*

1. Number of 1s = 4
2. Odd parity makes the total number of 1s odd -> parity bit = 1
3. Codeword = 11001101

**Answer: 11001101**

**C06-02 (P161) - Parity bit [Basic, UG core]**

Append a odd-parity bit to the 7-bit data 0001100. Give the 8-bit codeword (parity bit last).

*Solution*

1. Number of 1s = 2
2. Odd parity makes the total number of 1s odd -> parity bit = 1
3. Codeword = 00011001

**Answer: 00011001**

**C06-03 (P162) - Parity detection capability [Basic, UG core]**

A single parity bit protects a codeword. During transmission exactly 5 bit(s) (data or parity) are flipped. Will the receiver detect the error? Answer 'detected' or 'undetected'.

*Solution*

1. Parity only notices a change in the number of 1s' parity; 5 flip(s) change it an odd number of times
2. Answer: detected

**Answer: detected**

**C06-04 (P163) - Parity detection capability [Basic, UG core]**

A single parity bit protects a codeword. During transmission exactly 1 bit(s) (data or parity) are flipped. Will the receiver detect the error? Answer 'detected' or 'undetected'.

*Solution*

1. Parity only notices a change in the number of 1s' parity; 1 flip(s) change it an odd number of times
2. Answer: detected

**Answer: detected**

**C06-05 (P164) - Number of Hamming check bits [Basic, UG core]**

How many check bits does a single-error-correcting Hamming code need for 8 data bits?

*Solution*

1. Need 2^r >= m + r + 1 with m = 8
2. r = 3: 2^3 = 8 < 12
3. r = 4: 2^4 = 16 >= 13 OK
4. Code length n = 12

**Answer: 4**

**C06-06 (P165) - Number of Hamming check bits [Basic, UG core]**

How many check bits does a single-error-correcting Hamming code need for 64 data bits?

*Solution*

1. Need 2^r >= m + r + 1 with m = 64
2. r = 6: 2^6 = 64 < 71
3. r = 7: 2^7 = 128 >= 72 OK
4. Code length n = 71

**Answer: 7**

**C06-07 (P166) - Block code parameters [Basic, UG core]**

A linear block code has n = 6, k = 3 and minimum distance 3. What is its code rate k/n (decimal)? (The solution also gives its detection/correction guarantees.)

*Solution*

1. Rate = 3/6 = 0.5
2. Guaranteed detection of up to d-1 = 2 errors; guaranteed correction of up to floor((d-1)/2) = 1 errors (correction and maximum detection are not obtained simultaneously)

**Answer: 0.5**

**C06-08 (P167) - Maximum ARQ window from sequence bits [Basic, UG core]**

A 6-bit sequence-number field is used. What is the maximum window size for Go-Back-N?

*Solution*

1. Go-Back-N: 2^6 - 1 = 63; Selective Repeat: 2^(6-1) = 32
2. Go-Back-N: 63

**Answer: 63**

**C06-09 (P168) - Two-dimensional parity [Intermediate, UG core]**

Even 2-D parity is used on this 4x5 block (rows listed top to bottom): 11011; 00000; 00101; 01100. Give the column-parity row (including the corner bit), as a bit string.

*Solution*

1. Row parities: 0000
2. Column parities: 10010
3. Corner = parity of the column-parity bits = 0
4. Parity row = 100100

**Answer: 100100**

**C06-10 (P169) - Two-dimensional parity [Intermediate, UG core]**

Even 2-D parity is used on this 3x4 block (rows listed top to bottom): 0001; 1111; 0001. Give the column-parity row (including the corner bit), as a bit string.

*Solution*

1. Row parities: 101
2. Column parities: 1111
3. Corner = parity of the column-parity bits = 0
4. Parity row = 11110

**Answer: 11110**

**C06-11 (P170) - Internet checksum [Intermediate, UG core]**

Compute the 16-bit Internet (one's-complement) checksum of the 16-bit words B764, 591B, 88E0, 6FB8 (hex). Give 4 hex digits.

*Solution*

1. Add words with end-around carry:
2. + B764 = B764
3. + 591B (carry wrapped) = 1080
4. + 88E0 = 9960
5. + 6FB8 (carry wrapped) = 0919
6. One's complement of 0919 = F6E6

**Answer: F6E6**

**C06-12 (P171) - Internet checksum [Intermediate, UG core]**

Compute the 16-bit Internet (one's-complement) checksum of the 16-bit words 6716, F697, AEA6, 13D1 (hex). Give 4 hex digits.

*Solution*

1. Add words with end-around carry:
2. + 6716 = 6716
3. + F697 (carry wrapped) = 5DAE
4. + AEA6 (carry wrapped) = 0C55
5. + 13D1 = 2026
6. One's complement of 2026 = DFD9

**Answer: DFD9**

**C06-13 (P172) - Verifying a checksum [Intermediate, UG core]**

A receiver gets the words 74DC, 436E, B472, 9242 (hex), the last being the Internet checksum. Is the block 'valid' or 'invalid'?

*Solution*

1. Sum with end-around carry = FEFF
2. A correct block sums to FFFF (all ones)
3. FEFF != FFFF -> invalid

**Answer: invalid**

**C06-14 (P173) - Verifying a checksum [Intermediate, UG core]**

A receiver gets the words 6308, 3EF9, 12C8, 6B36 (hex), the last being the Internet checksum. Is the block 'valid' or 'invalid'?

*Solution*

1. Sum with end-around carry = 2000
2. A correct block sums to FFFF (all ones)
3. 2000 != FFFF -> invalid

**Answer: invalid**

**C06-15 (P174) - Frame error probability [Intermediate, UG core]**

Frames are 12000 bits long and each bit is in error independently with probability 0.001. What is the probability that a frame contains at least one error?

*Solution*

1. P(frame OK) = (1-p)^L = 6.10743e-06
2. P(frame error) = 1 - 6.10743e-06 = 0.99999
3. Expected transmissions per frame with retry-until-good = 1/(1-P) = 163735

**Answer: 0.99999**

**C06-16 (P175) - Frame error probability [Intermediate, UG core]**

Frames are 1000 bits long and each bit is in error independently with probability 0.0001. What is the probability that a frame contains at least one error?

*Solution*

1. P(frame OK) = (1-p)^L = 0.904833
2. P(frame error) = 1 - 0.904833 = 0.095167
3. Expected transmissions per frame with retry-until-good = 1/(1-P) = 1.1052

**Answer: 0.095167**

**C06-17 (P176) - Hamming(7,4) encoding [Intermediate, UG core]**

Encode data bits d1d2d3d4 = 0001 with Hamming(7,4), even parity. Bit positions 1..7 are p1 p2 d1 p3 d2 d3 d4 (parity at positions 1, 2, 4). Give the 7-bit codeword.

*Solution*

1. Place data: positions 3,5,6,7 = 0,0,0,1
2. p1 = bits(3,5,7) = 0^0^1 = 1
3. p2 = bits(3,6,7) = 0^0^1 = 1
4. p3 = bits(5,6,7) = 0^0^1 = 1
5. Codeword = 1101001

**Answer: 1101001**

**C06-18 (P177) - Hamming(7,4) encoding [Intermediate, UG core]**

Encode data bits d1d2d3d4 = 0110 with Hamming(7,4), even parity. Bit positions 1..7 are p1 p2 d1 p3 d2 d3 d4 (parity at positions 1, 2, 4). Give the 7-bit codeword.

*Solution*

1. Place data: positions 3,5,6,7 = 0,1,1,0
2. p1 = bits(3,5,7) = 0^1^0 = 1
3. p2 = bits(3,6,7) = 0^1^0 = 1
4. p3 = bits(5,6,7) = 1^1^0 = 0
5. Codeword = 1100110

**Answer: 1100110**

**C06-19 (P178) - Hamming(7,4) decoding [Intermediate, UG core]**

A Hamming(7,4) receiver (even parity, layout p1 p2 d1 p3 d2 d3 d4) gets 0101000. Assuming at most one bit error, what are the 4 data bits after correction?

*Solution*

1. Syndrome s4 s2 s1 = 110 = 6
2. Syndrome 6 -> bit 6 is in error
3. Corrected word = 0101010
4. Data bits (positions 3,5,6,7) = 0010

**Answer: 0010**

**C06-20 (P179) - Hamming(7,4) decoding [Intermediate, UG core]**

A Hamming(7,4) receiver (even parity, layout p1 p2 d1 p3 d2 d3 d4) gets 1110010. Assuming at most one bit error, what are the 4 data bits after correction?

*Solution*

1. Syndrome s4 s2 s1 = 110 = 6
2. Syndrome 6 -> bit 6 is in error
3. Corrected word = 1110000
4. Data bits (positions 3,5,6,7) = 1000

**Answer: 1000**

**C06-21 (P180) - Minimum distance [Intermediate, UG core]**

A code has codewords 111001, 100111, 100100, 101010. What is its minimum Hamming distance?

*Solution*

1. d(111001,100111) = 4
2. d(111001,100100) = 4
3. d(111001,101010) = 3
4. d(100111,100100) = 2
5. d(100111,101010) = 3
6. d(100100,101010) = 3
7. d_min = 2
8. Detects up to 1 errors, corrects up to 0

**Answer: 2**

**C06-22 (P181) - Minimum distance [Intermediate, UG core]**

A code has codewords 00000010, 10100000, 11001111, 10111010. What is its minimum Hamming distance?

*Solution*

1. d(00000010,10100000) = 3
2. d(00000010,11001111) = 5
3. d(00000010,10111010) = 4
4. d(10100000,11001111) = 6
5. d(10100000,10111010) = 3
6. d(11001111,10111010) = 5
7. d_min = 3
8. Detects up to 2 errors, corrects up to 1

**Answer: 3**

**C06-23 (P182) - CRC generation [Intermediate, UG core]**

Compute the CRC for data 11010011001 using generator g(x) = x^3 + 1 (1001). Give the transmitted frame (data followed by CRC).

*Solution*

1. Append 3 zeros: 11010011001000
2. Divide by the generator using modulo-2 (XOR) long division
3. Remainder (CRC) = 011
4. Transmitted frame = 11010011001011

**Answer: 11010011001011**

**C06-24 (P183) - CRC generation [Intermediate, UG core]**

Compute the CRC for data 10101010111 using generator g(x) = x^3 + 1 (1001). Give the transmitted frame (data followed by CRC).

*Solution*

1. Append 3 zeros: 10101010111000
2. Divide by the generator using modulo-2 (XOR) long division
3. Remainder (CRC) = 010
4. Transmitted frame = 10101010111010

**Answer: 10101010111010**

**C06-25 (P184) - CRC checking [Intermediate, UG core]**

A receiver gets the frame 010101100101 protected by CRC with g(x) = x^4 + x^3 + 1 (11001). Divide the whole frame by g(x). Does the receiver 'accept' or 'reject' it?

*Solution*

1. Remainder of frame / g = 0101
2. Zero remainder -> accept; non-zero -> reject
3. Decision: reject
4. Note: 'accept' means no error was detected - an error pattern that is itself a multiple of g(x) would also give remainder 0.

**Answer: reject**

**C06-26 (P185) - CRC checking [Intermediate, UG core]**

A receiver gets the frame 111011001100 protected by CRC with g(x) = x^4 + x + 1 (10011). Divide the whole frame by g(x). Does the receiver 'accept' or 'reject' it?

*Solution*

1. Remainder of frame / g = 1000
2. Zero remainder -> accept; non-zero -> reject
3. Decision: reject
4. Note: 'accept' means no error was detected - an error pattern that is itself a multiple of g(x) would also give remainder 0.

**Answer: reject**

**C06-27 (P186) - Stop-and-wait utilisation [Intermediate, UG core]**

Stop-and-wait ARQ sends 500-byte frames over a 10 Mbit/s link of 5000 km (v = 2x10^8 m/s). Acknowledgements are negligibly short and processing time is zero. Find the link utilisation in percent.

*Solution*

1. t_f = L/R = 0.4 ms
2. t_p = d/v = 25 ms
3. U = t_f / (t_f + 2 t_p) = 0.4 / (0.4 + 50) = 0.7937 %

**Answer: 0.7937 %**

**C06-28 (P187) - Stop-and-wait utilisation [Intermediate, UG core]**

Stop-and-wait ARQ sends 1000-byte frames over a 10 Mbit/s link of 100 km (v = 2x10^8 m/s). Acknowledgements are negligibly short and processing time is zero. Find the link utilisation in percent.

*Solution*

1. t_f = L/R = 0.8 ms
2. t_p = d/v = 0.5 ms
3. U = t_f / (t_f + 2 t_p) = 0.8 / (0.8 + 1) = 44.44 %

**Answer: 44.44 %**

**C06-29 (P188) - ARQ efficiency with errors [Intermediate, UG core]**

Stop-and-wait ARQ has a = t_p/t_f = 5 and each frame is lost/corrupted independently with probability 0.1. With negligible ACK time, what is the efficiency in percent? (Efficiency = error-free utilisation x (1 - P).)

*Solution*

1. Error-free utilisation = 1/(1+2a) = 0.090909
2. x (1 - P) = x 0.9 = 0.081818
3. = 8.182 %
4. Expected transmissions per frame = 1/(1-P) = 1.111

**Answer: 8.182 %**

**C06-30 (P189) - ARQ efficiency with errors [Intermediate, UG core]**

Stop-and-wait ARQ has a = t_p/t_f = 0.1 and each frame is lost/corrupted independently with probability 0.05. With negligible ACK time, what is the efficiency in percent? (Efficiency = error-free utilisation x (1 - P).)

*Solution*

1. Error-free utilisation = 1/(1+2a) = 0.83333
2. x (1 - P) = x 0.95 = 0.79167
3. = 79.17 %
4. Expected transmissions per frame = 1/(1-P) = 1.053

**Answer: 79.17 %**

**C06-31 (P190) - Go-Back-N vs Selective Repeat transmissions [Intermediate, UG core]**

A sender transmits frames 0..14 using Go-Back-N with window 6. Frame 7 is lost on its first transmission only; everything else arrives. Assume the sender had already sent a full window before the timeout, and the receiver discards out-of-order frames. How many frame transmissions in total does GBN make? (Selective Repeat would need 16.)

*Solution*

1. Frames 8..12 are sent but discarded (out of order)
2. After timeout the sender resends frame 7 and the following 5 frame(s) in the window = 6 extra transmissions
3. Total = 15 + 6 = 21
4. Selective Repeat: 15 + 1 = 16

**Answer: 21**

**C06-32 (P191) - Go-Back-N vs Selective Repeat transmissions [Intermediate, UG core]**

A sender transmits frames 0..11 using Go-Back-N with window 5. Frame 4 is lost on its first transmission only; everything else arrives. Assume the sender had already sent a full window before the timeout, and the receiver discards out-of-order frames. How many frame transmissions in total does GBN make? (Selective Repeat would need 13.)

*Solution*

1. Frames 5..8 are sent but discarded (out of order)
2. After timeout the sender resends frame 4 and the following 4 frame(s) in the window = 5 extra transmissions
3. Total = 12 + 5 = 17
4. Selective Repeat: 12 + 1 = 13

**Answer: 17**

**C06-33 (P192) - ARQ delivery within k attempts [Intermediate, UG core]**

Each ARQ attempt succeeds independently with probability 0.5. What is the probability that a frame is delivered within 4 attempts?

*Solution*

1. P(all 4 fail) = (1-0.5)^4 = 0.0625
2. P(delivered) = 1 - 0.0625 = 0.9375
3. Expected attempts without a retry limit = 1/s = 2
4. Valid only for independent, identical attempts; burst noise breaks the model.

**Answer: 0.9375**

**C06-34 (P193) - Undetected-error probability of parity [Advanced, PG extension]**

A 8-bit codeword with one parity bit passes through a channel with independent bit-error probability 0.01. What is the probability that errors occur but parity fails to detect them?

*Solution*

1. Parity misses any non-zero EVEN number of bit errors
2. P(even number of errors) = (1 + (1-2p)^n)/2 = 0.92538151
3. P(no errors) = (1-p)^n = 0.92274469
4. P(undetected) = 0.92538151 - 0.92274469 = 0.002637
5. Dominant term: C(8,2) p^2 = 0.0028

**Answer: 0.002637**

**C06-35 (P194) - Undetected-error probability of parity [Advanced, PG extension]**

A 9-bit codeword with one parity bit passes through a channel with independent bit-error probability 0.001. What is the probability that errors occur but parity fails to detect them?

*Solution*

1. Parity misses any non-zero EVEN number of bit errors
2. P(even number of errors) = (1 + (1-2p)^n)/2 = 0.99107167
3. P(no errors) = (1-p)^n = 0.99103592
4. P(undetected) = 0.99107167 - 0.99103592 = 3.575e-05
5. Dominant term: C(9,2) p^2 = 3.6e-05

**Answer: 3.575e-05**

**C06-36 (P195) - Sliding window sizing [Advanced, PG extension]**

Frames are 1500 bytes on a 100 Mbit/s link, 500 km long (v = 2x10^8 m/s); ACKs are negligible. Using Go-Back-N, what is the minimum number of sequence-number bits needed to keep the link fully utilised? (GBN needs window <= 2^k - 1.)

*Solution*

1. a = t_p/t_f = 2.5 ms / 0.12 ms = 20.83
2. Window for 100% utilisation N = ceil(1 + 2a) = 43 frames
3. Need 2^k - 1 >= 43 -> k = 6 bits (2^6 - 1 = 63)

**Answer: 6**

**C06-37 (P196) - Sliding window sizing [Advanced, PG extension]**

Frames are 1000 bytes on a 10 Mbit/s link, 5000 km long (v = 2x10^8 m/s); ACKs are negligible. Using Go-Back-N, what is the minimum number of sequence-number bits needed to keep the link fully utilised? (GBN needs window <= 2^k - 1.)

*Solution*

1. a = t_p/t_f = 25 ms / 0.8 ms = 31.25
2. Window for 100% utilisation N = ceil(1 + 2a) = 64 frames
3. Need 2^k - 1 >= 64 -> k = 7 bits (2^7 - 1 = 127)

**Answer: 7**

**C06-38 (P197) - Exam practice: ARQ on a noisy link [Advanced, PG extension]**

Stop-and-wait ARQ on a 10 Mbit/s, 50 km link (v = 2x10^8 m/s) uses 1000-byte frames; the bit-error rate is 1e-05 (independent errors); ACKs are negligible and errors cause retransmission. What is the effective throughput in Mbit/s?

*Solution*

1. P(frame error) = 1 - (1-1e-05)^8000 = 0.076884
2. t_f = 0.8 ms, t_p = 0.25 ms; U0 = t_f/(t_f+2t_p) = 0.61538
3. U = U0 (1 - P) = 0.56807
4. Throughput = 0.56807 x 10 = 5.681 Mbit/s

**Answer: 5.681 Mbit/s**

**C06-39 (P198) - Exam practice: ARQ on a noisy link [Advanced, PG extension]**

Stop-and-wait ARQ on a 10 Mbit/s, 2000 km link (v = 2x10^8 m/s) uses 1000-byte frames; the bit-error rate is 0.0001 (independent errors); ACKs are negligible and errors cause retransmission. What is the effective throughput in Mbit/s?

*Solution*

1. P(frame error) = 1 - (1-0.0001)^8000 = 0.55069
2. t_f = 0.8 ms, t_p = 10 ms; U0 = t_f/(t_f+2t_p) = 0.038462
3. U = U0 (1 - P) = 0.017281
4. Throughput = 0.017281 x 10 = 0.1728 Mbit/s

**Answer: 0.1728 Mbit/s**

**C06-40 (P199) - Stop-and-wait goodput with different success and failure cycles [Advanced, PG extension]**

A stop-and-wait sender delivers P = 8000 payload bits per success. Each attempt succeeds independently with s = 0.9. A successful cycle lasts T_s = 0.04 s, a failed cycle T_f = 0.06 s. Find the goodput in kbit/s.

*Solution*

1. Expected failures before success = (1-s)/s = 0.11111
2. Expected time = T_s + ((1-s)/s) T_f = 0.0466667 s
3. G = P / E[time] = 171429 bit/s = 171.4 kbit/s

**Answer: 171.4 kbit/s**

## Chapter 7: Lossless Compression: Huffman and Adaptive Coding

**C07-01 (P200) - Run-length encoding [Basic, UG core]**

Apply run-length encoding (count followed by symbol) to GGAAAABBBBBBD. What is the encoded string?

*Solution*

1. Original: 13 characters
2. Encoded: 2G4A6B1D (8 characters)
3. Compression ratio = 13/8 = 1.625

**Answer: 2G4A6B1D**

**C07-02 (P201) - Run-length encoding [Basic, UG core]**

Apply run-length encoding (count followed by symbol) to DDDFFFFFFHAAAAA. What is the encoded string?

*Solution*

1. Original: 15 characters
2. Encoded: 3D6F1H5A (8 characters)
3. Compression ratio = 15/8 = 1.875

**Answer: 3D6F1H5A**

**C07-03 (P202) - Run-length encoding [Basic, UG core]**

Apply run-length encoding (count followed by symbol) to DDDDDGGGHHEEEEE. What is the encoded string?

*Solution*

1. Original: 15 characters
2. Encoded: 5D3G2H5E (8 characters)
3. Compression ratio = 15/8 = 1.875

**Answer: 5D3G2H5E**

**C07-04 (P203) - Static vs adaptive vs DEFLATE dynamic [Basic, UG core]**

Which Huffman variant makes two passes over the data (count, then encode) and must transmit its code table: static or adaptive?

*Solution*

1. Answer: static

**Answer: static**

**C07-05 (P204) - Static vs adaptive vs DEFLATE dynamic [Basic, UG core]**

Is Huffman coding lossless or lossy?

*Solution*

1. Answer: lossless

**Answer: lossless**

**C07-06 (P205) - Compression ratio and channel capacity [Basic, UG core]**

A raw stream of 1500 kbit/s is compressed 8:1. How many such compressed streams fit on a 100000 kbit/s link?

*Solution*

1. Compressed rate = 1500/8 = 187.5 kbit/s
2. Streams = floor(100000/187.5) = 533

**Answer: 533**

**C07-07 (P206) - Compression ratio and channel capacity [Basic, UG core]**

A raw stream of 1500 kbit/s is compressed 4:1. How many such compressed streams fit on a 45000 kbit/s link?

*Solution*

1. Compressed rate = 1500/4 = 375 kbit/s
2. Streams = floor(45000/375) = 120

**Answer: 120**

**C07-08 (P207) - Huffman tree structure [Basic, UG core]**

A Huffman tree is built for 36 distinct symbols. How many nodes (leaves plus internal nodes) does the finished tree contain?

*Solution*

1. Leaves = 36
2. Each merge removes 2 nodes and adds 1, so there are 35 merges = 35 internal nodes
3. Total = 36 + 35 = 71

**Answer: 71**

**C07-09 (P208) - Huffman tree structure [Basic, UG core]**

A Huffman tree is built for 11 distinct symbols. How many nodes (leaves plus internal nodes) does the finished tree contain?

*Solution*

1. Leaves = 11
2. Each merge removes 2 nodes and adds 1, so there are 10 merges = 10 internal nodes
3. Total = 11 + 10 = 21

**Answer: 21**

**C07-10 (P209) - Source entropy [Intermediate, UG core]**

A source emits 4 symbols with probabilities [0.7, 0.1, 0.1, 0.1]. Find the entropy in bits per symbol.

*Solution*

1. H = -sum p log2 p
2.   p=0.7: 0.3602
3.   p=0.1: 0.3322
4.   p=0.1: 0.3322
5.   p=0.1: 0.3322
6. H = 1.357 bits/symbol (a fixed-length code needs 2 bits/symbol)

**Answer: 1.357 bits/symbol**

**C07-11 (P210) - Source entropy [Intermediate, UG core]**

A source emits 4 symbols with probabilities [0.4, 0.3, 0.2, 0.1]. Find the entropy in bits per symbol.

*Solution*

1. H = -sum p log2 p
2.   p=0.4: 0.5288
3.   p=0.3: 0.5211
4.   p=0.2: 0.4644
5.   p=0.1: 0.3322
6. H = 1.846 bits/symbol (a fixed-length code needs 2 bits/symbol)

**Answer: 1.846 bits/symbol**

**C07-12 (P211) - Source entropy [Intermediate, UG core]**

A source emits 3 symbols with probabilities [0.9, 0.05, 0.05]. Find the entropy in bits per symbol.

*Solution*

1. H = -sum p log2 p
2.   p=0.9: 0.1368
3.   p=0.05: 0.2161
4.   p=0.05: 0.2161
5. H = 0.569 bits/symbol (a fixed-length code needs 2 bits/symbol)

**Answer: 0.569 bits/symbol**

**C07-13 (P212) - Huffman coding: total encoded size [Intermediate, UG core]**

Symbol counts in a message: A=2, B=29, E=12, G=27, H=18. Build a Huffman code. How many bits does the whole message take when encoded? (The total is the same whichever way ties are broken.)

*Solution*

1. Repeatedly merge the two smallest weights: 14 , 32 , 56 , 88
2. Total bits = sum of all merge weights = 190
3. One valid code: A=000, B=11, E=001, G=10, H=01
4. Fixed-length code would need 264 bits -> saving 28.03 %

**Answer: 190**

**C07-14 (P213) - Huffman coding: total encoded size [Intermediate, UG core]**

Symbol counts in a message: B=30, C=2, D=23, E=26, G=7, H=16. Build a Huffman code. How many bits does the whole message take when encoded? (The total is the same whichever way ties are broken.)

*Solution*

1. Repeatedly merge the two smallest weights: 9 , 25 , 48 , 56 , 104
2. Total bits = sum of all merge weights = 242
3. One valid code: B=11, C=0100, D=00, E=10, G=0101, H=011
4. Fixed-length code would need 312 bits -> saving 22.44 %

**Answer: 242**

**C07-15 (P214) - Huffman coding: total encoded size [Intermediate, UG core]**

Symbol counts in a message: A=17, B=7, D=28, F=26, H=12. Build a Huffman code. How many bits does the whole message take when encoded? (The total is the same whichever way ties are broken.)

*Solution*

1. Repeatedly merge the two smallest weights: 19 , 36 , 54 , 90
2. Total bits = sum of all merge weights = 199
3. One valid code: A=00, B=010, D=11, F=10, H=011
4. Fixed-length code would need 270 bits -> saving 26.3 %

**Answer: 199**

**C07-16 (P215) - Kraft inequality [Intermediate, UG core]**

A binary prefix code is proposed with codeword lengths [3, 3, 3, 4, 4, 4]. Compute the Kraft sum (sum of 2^-l). Give a decimal; recall a prefix code with these lengths exists only if the sum is <= 1.

*Solution*

1. 1/8 + 1/8 + 1/8 + 1/16 + 1/16 + 1/16 = 9/16 = 0.5625
2. <= 1: a prefix code with these lengths exists

**Answer: 0.5625**

**C07-17 (P216) - Kraft inequality [Intermediate, UG core]**

A binary prefix code is proposed with codeword lengths [1, 3, 3, 3, 3, 3]. Compute the Kraft sum (sum of 2^-l). Give a decimal; recall a prefix code with these lengths exists only if the sum is <= 1.

*Solution*

1. 1/2 + 1/8 + 1/8 + 1/8 + 1/8 + 1/8 = 9/8 = 1.125
2. > 1: no prefix code with these lengths can exist

**Answer: 1.125**

**C07-18 (P217) - Kraft inequality [Intermediate, UG core]**

A binary prefix code is proposed with codeword lengths [2, 3, 3, 3, 4]. Compute the Kraft sum (sum of 2^-l). Give a decimal; recall a prefix code with these lengths exists only if the sum is <= 1.

*Solution*

1. 1/4 + 1/8 + 1/8 + 1/8 + 1/16 = 11/16 = 0.6875
2. <= 1: a prefix code with these lengths exists

**Answer: 0.6875**

**C07-19 (P218) - Decoding a Huffman stream [Intermediate, UG core]**

A Huffman code table is A=11, B=10, C=000, E=001, G=01. Decode the bit stream 000000001111001.

*Solution*

1. 000 -> C
2. 000 -> C
3. 001 -> E
4. 11 -> A
5. 10 -> B
6. 01 -> G
7. Message = CCEABG

**Answer: CCEABG**

**C07-20 (P219) - Decoding a Huffman stream [Intermediate, UG core]**

A Huffman code table is A=00, D=01, E=110, F=10, G=111. Decode the bit stream 1110011110100011001.

*Solution*

1. 111 -> G
2. 00 -> A
3. 111 -> G
4. 10 -> F
5. 10 -> F
6. 00 -> A
7. 110 -> E
8. 01 -> D
9. Message = GAGFFAED

**Answer: GAGFFAED**

**C07-21 (P220) - Decoding a Huffman stream [Intermediate, UG core]**

A Huffman code table is B=11, C=100, E=101, F=00, G=01. Decode the bit stream 0100101100011101.

*Solution*

1. 01 -> G
2. 00 -> F
3. 101 -> E
4. 100 -> C
5. 01 -> G
6. 11 -> B
7. 01 -> G
8. Message = GFECGBG

**Answer: GFECGBG**

**C07-22 (P221) - Entropy bound on compression [Intermediate, UG core]**

A memoryless source with symbol probabilities [0.4, 0.3, 0.2, 0.1] produces 100000 symbols. What is the theoretical minimum size in bytes for lossless coding (N x H / 8)?

*Solution*

1. H = 1.8464 bits/symbol
2. Minimum bits = 100000 x 1.8464 = 184644
3. Minimum bytes = 23080

**Answer: 23080 bytes**

**C07-23 (P222) - Entropy bound on compression [Intermediate, UG core]**

A memoryless source with symbol probabilities [0.4, 0.3, 0.2, 0.1] produces 20000 symbols. What is the theoretical minimum size in bytes for lossless coding (N x H / 8)?

*Solution*

1. H = 1.8464 bits/symbol
2. Minimum bits = 20000 x 1.8464 = 36929
3. Minimum bytes = 4616

**Answer: 4616 bytes**

**C07-24 (P223) - Smallest message that compression shortens (strict integer) [Intermediate, UG core]**

A coder has a 400-bit header, raw symbols of 8 bits and encoded symbols averaging 5.5 bits. What is the smallest number of symbols for which the compressed message (header included) is strictly shorter than raw?

*Solution*

1. Need 5.5n + 400 < 8n  ->  n > 400/(8-5.5) = 160
2. Smallest integer = floor(160) + 1 = 161  (when the quotient is an integer the boundary itself is NOT shorter)

**Answer: 161**

**C07-25 (P224) - Smallest message that compression shortens (strict integer) [Intermediate, UG core]**

A coder has a 400-bit header, raw symbols of 8 bits and encoded symbols averaging 5 bits. What is the smallest number of symbols for which the compressed message (header included) is strictly shorter than raw?

*Solution*

1. Need 5n + 400 < 8n  ->  n > 400/(8-5) = 133.33
2. Smallest integer = floor(133.33) + 1 = 134  (when the quotient is an integer the boundary itself is NOT shorter)

**Answer: 134**

**C07-26 (P225) - Huffman efficiency vs entropy [Advanced, PG extension]**

A source's symbol counts are A=20, B=20, C=10, D=20. Find the efficiency H / L_avg (as a percent) of its Huffman code, where H is the entropy and L_avg the average code length.

*Solution*

1. Total = 70; Huffman total bits = 140; L_avg = 140/70 = 2 bits/symbol
2. H = 1.9502 bits/symbol (lower bound)
3. Efficiency = 1.9502/2 = 97.51 %
4. Check: H <= L_avg < H + 1 -> 1.95 <= 2 < 2.95

**Answer: 97.51 %**

**C07-27 (P226) - Huffman efficiency vs entropy [Advanced, PG extension]**

A source's symbol counts are A=19, B=11, C=11, D=11. Find the efficiency H / L_avg (as a percent) of its Huffman code, where H is the entropy and L_avg the average code length.

*Solution*

1. Total = 52; Huffman total bits = 104; L_avg = 104/52 = 2 bits/symbol
2. H = 1.9529 bits/symbol (lower bound)
3. Efficiency = 1.9529/2 = 97.65 %
4. Check: H <= L_avg < H + 1 -> 1.953 <= 2 < 2.953

**Answer: 97.65 %**

**C07-28 (P227) - Huffman efficiency vs entropy [Advanced, PG extension]**

A source's symbol counts are A=18, B=1, C=20, D=1, E=14. Find the efficiency H / L_avg (as a percent) of its Huffman code, where H is the entropy and L_avg the average code length.

*Solution*

1. Total = 54; Huffman total bits = 106; L_avg = 106/54 = 1.963 bits/symbol
2. H = 1.7771 bits/symbol (lower bound)
3. Efficiency = 1.7771/1.963 = 90.53 %
4. Check: H <= L_avg < H + 1 -> 1.777 <= 1.963 < 2.777

**Answer: 90.53 %**

**C07-29 (P228) - Table overhead and break-even [Advanced, PG extension]**

A static Huffman coder averages 6.5 bits/character on a text, versus 8 bits/character raw, but must send a 300-byte code table. How many characters must the file contain before compression (including the table) breaks even?

*Solution*

1. Saving per character = (8 - 6.5) / 8 = 0.1875 bytes
2. Break-even: N x 0.1875 = 300
3. N = 1600 characters; below this the table costs more than it saves

**Answer: 1600**

**C07-30 (P229) - Table overhead and break-even [Advanced, PG extension]**

A static Huffman coder averages 4.0 bits/character on a text, versus 8 bits/character raw, but must send a 128-byte code table. How many characters must the file contain before compression (including the table) breaks even?

*Solution*

1. Saving per character = (8 - 4.0) / 8 = 0.5 bytes
2. Break-even: N x 0.5 = 128
3. N = 256 characters; below this the table costs more than it saves

**Answer: 256**

**C07-31 (P230) - Compression speed break-even (serial model) [Advanced, PG extension]**

An object of 40 Mbit compresses to a fraction f = 0.4 of its size, and coding takes 0.2 s in total (compress first, then send, serial processing, no other overhead). Below what link rate (Mbit/s) is compress-then-send faster than sending the raw object?

*Solution*

1. Raw time = S/R; compressed time = t_c + fS/R
2. Compressing wins when S/R > t_c + fS/R  ->  R < (1-f)S/t_c
3. Threshold = 0.6 x 40 / 0.2 = 120 Mbit/s

**Answer: 120 Mbit/s**

**C07-32 (P231) - Compression speed break-even (serial model) [Advanced, PG extension]**

An object of 100 Mbit compresses to a fraction f = 0.6 of its size, and coding takes 0.5 s in total (compress first, then send, serial processing, no other overhead). Below what link rate (Mbit/s) is compress-then-send faster than sending the raw object?

*Solution*

1. Raw time = S/R; compressed time = t_c + fS/R
2. Compressing wins when S/R > t_c + fS/R  ->  R < (1-f)S/t_c
3. Threshold = 0.4 x 100 / 0.5 = 80 Mbit/s

**Answer: 80 Mbit/s**

## Chapter 8: Local Area Networks, Medium Access and Metropolitan Networks

**C08-01 (P232) - Hub vs switch capacity [Basic, UG core]**

48 stations connect to a 100 Mbit/s hub (one shared collision domain) or to a non-blocking full-duplex switch. With 24 simultaneous disjoint conversations, each at full duplex, what total traffic (Mbit/s, both directions counted) can the switch carry? (The hub can never exceed 100 Mbit/s in total.)

*Solution*

1. Each conversation = 2 x 100 = 200 Mbit/s (one rate per direction)
2. 24 conversations x 200 = 4800 Mbit/s
3. Hub total = 100 Mbit/s -> switch is 48x better

**Answer: 4800 Mbit/s**

**C08-02 (P233) - Hub vs switch capacity [Basic, UG core]**

16 stations connect to a 10 Mbit/s hub (one shared collision domain) or to a non-blocking full-duplex switch. With 8 simultaneous disjoint conversations, each at full duplex, what total traffic (Mbit/s, both directions counted) can the switch carry? (The hub can never exceed 10 Mbit/s in total.)

*Solution*

1. Each conversation = 2 x 10 = 20 Mbit/s (one rate per direction)
2. 8 conversations x 20 = 160 Mbit/s
3. Hub total = 10 Mbit/s -> switch is 16x better

**Answer: 160 Mbit/s**

**C08-03 (P234) - Switch port planning [Basic, UG core]**

A design has 40 client PCs, 2 printers, 2 servers and 8 wireless access points, each on its own switch port. Provision 20 % spare ports on the device ports, plus 2 uplink ports. How many 24-port switches are needed?

*Solution*

1. Device ports = 52; with 20 % spare = ceil(62.4) = 63
2. Add 2 uplinks -> 65 ports
3. Switches = ceil(65/24) = 3

**Answer: 3**

**C08-04 (P235) - Switch port planning [Basic, UG core]**

A design has 120 client PCs, 2 printers, 3 servers and 8 wireless access points, each on its own switch port. Provision 20 % spare ports on the device ports, plus 4 uplink ports. How many 48-port switches are needed?

*Solution*

1. Device ports = 133; with 20 % spare = ceil(159.6) = 160
2. Add 4 uplinks -> 164 ports
3. Switches = ceil(164/48) = 4

**Answer: 4**

**C08-05 (P236) - Cable bill of materials [Basic, UG core]**

120 twisted-pair runs average 50 m each. Add 10 % for slack and waste. Cable is sold in 305 m boxes. How many boxes?

*Solution*

1. Cable = 120 x 50 x 1.1 = 6600 m
2. Boxes = ceil(6600/305) = 22
3. Check that every run is <= 100 m for twisted-pair Ethernet.

**Answer: 22**

**C08-06 (P237) - Cable bill of materials [Basic, UG core]**

120 twisted-pair runs average 25 m each. Add 10 % for slack and waste. Cable is sold in 305 m boxes. How many boxes?

*Solution*

1. Cable = 120 x 25 x 1.1 = 3300 m
2. Boxes = ceil(3300/305) = 11
3. Check that every run is <= 100 m for twisted-pair Ethernet.

**Answer: 11**

**C08-07 (P238) - ALOHA throughput [Intermediate, UG core]**

In slotted ALOHA the offered load is G = 0.5 frames per frame-time. What is the throughput S (successful frames per frame-time)? Give a decimal.

*Solution*

1. S = G e^(-G)
2. S = 0.5 x e^(-0.5) = 0.30327
3. (Maximum for slotted ALOHA is 0.3679 at G = 1)

**Answer: 0.30327**

**C08-08 (P239) - ALOHA throughput [Intermediate, UG core]**

In pure ALOHA the offered load is G = 0.5 frames per frame-time. What is the throughput S (successful frames per frame-time)? Give a decimal.

*Solution*

1. S = G e^(-2G)
2. S = 0.5 x e^(-1.0) = 0.18394
3. (Maximum for pure ALOHA is 0.1839 at G = 0.5)

**Answer: 0.18394**

**C08-09 (P240) - ALOHA throughput [Intermediate, UG core]**

In pure ALOHA the offered load is G = 1.5 frames per frame-time. What is the throughput S (successful frames per frame-time)? Give a decimal.

*Solution*

1. S = G e^(-2G)
2. S = 1.5 x e^(-3.0) = 0.074681
3. (Maximum for pure ALOHA is 0.1839 at G = 0.5)

**Answer: 0.074681**

**C08-10 (P241) - CSMA/CD minimum frame size [Intermediate, UG core]**

For collision detection a station must still be transmitting when a collision signal returns from the far end. On a 500 m segment (v = 2x10^8 m/s) at 1000 Mbit/s, what is the minimum frame size in bits (ignore repeater/electronics delay)?

*Solution*

1. One-way delay = 500/2x10^8 = 2.5 us
2. Round trip = 5 us
3. L_min = 2 t_p R = 5000 bits (625 bytes)
4. (IEEE 802.3 fixes the slot time at 512 bit-times for 10/100 Mbit/s so that the worst-case 2500 m budget with repeaters is covered.)

**Answer: 5000 bits**

**C08-11 (P242) - CSMA/CD minimum frame size [Intermediate, UG core]**

For collision detection a station must still be transmitting when a collision signal returns from the far end. On a 1000 m segment (v = 2x10^8 m/s) at 10 Mbit/s, what is the minimum frame size in bits (ignore repeater/electronics delay)?

*Solution*

1. One-way delay = 1000/2x10^8 = 5 us
2. Round trip = 10 us
3. L_min = 2 t_p R = 100 bits (12.5 bytes)
4. (IEEE 802.3 fixes the slot time at 512 bit-times for 10/100 Mbit/s so that the worst-case 2500 m budget with repeaters is covered.)

**Answer: 100 bits**

**C08-12 (P243) - CSMA/CD minimum frame size [Intermediate, UG core]**

For collision detection a station must still be transmitting when a collision signal returns from the far end. On a 1000 m segment (v = 2x10^8 m/s) at 1000 Mbit/s, what is the minimum frame size in bits (ignore repeater/electronics delay)?

*Solution*

1. One-way delay = 1000/2x10^8 = 5 us
2. Round trip = 10 us
3. L_min = 2 t_p R = 10000 bits (1250 bytes)
4. (IEEE 802.3 fixes the slot time at 512 bit-times for 10/100 Mbit/s so that the worst-case 2500 m budget with repeaters is covered.)

**Answer: 10000 bits**

**C08-13 (P244) - Binary exponential backoff [Intermediate, UG core]**

After 12 successive collisions an Ethernet station picks a random wait of 0..2^n - 1 slot-times, with n = min(k, 10); one slot-time is 512 bit-times. At 10 Mbit/s, what is the MAXIMUM possible wait in microseconds?

*Solution*

1. n = min(12, 10) = 10
2. Max slots = 2^10 - 1 = 1023
3. Slot time = 512/10 = 51.2 us
4. Max wait = 1023 x 51.2 = 52378 us
5. Probability two stations pick the same slot after a first collision = 1/2

**Answer: 52378 us**

**C08-14 (P245) - Binary exponential backoff [Intermediate, UG core]**

After 12 successive collisions an Ethernet station picks a random wait of 0..2^n - 1 slot-times, with n = min(k, 10); one slot-time is 512 bit-times. At 100 Mbit/s, what is the MAXIMUM possible wait in microseconds?

*Solution*

1. n = min(12, 10) = 10
2. Max slots = 2^10 - 1 = 1023
3. Slot time = 512/100 = 5.12 us
4. Max wait = 1023 x 5.12 = 5238 us
5. Probability two stations pick the same slot after a first collision = 1/2

**Answer: 5238 us**

**C08-15 (P246) - Binary exponential backoff [Intermediate, UG core]**

After 2 successive collisions an Ethernet station picks a random wait of 0..2^n - 1 slot-times, with n = min(k, 10); one slot-time is 512 bit-times. At 100 Mbit/s, what is the MAXIMUM possible wait in microseconds?

*Solution*

1. n = min(2, 10) = 2
2. Max slots = 2^2 - 1 = 3
3. Slot time = 512/100 = 5.12 us
4. Max wait = 3 x 5.12 = 15.36 us
5. Probability two stations pick the same slot after a first collision = 1/2

**Answer: 15.36 us**

**C08-16 (P247) - Token ring rotation time [Intermediate, UG core]**

A ring has 16 stations, 1 km of cable (v = 2x10^8 m/s), 2 bit-times of delay per station and a 4 Mbit/s rate. Each station may hold the token for at most 2 ms. What is the worst-case token rotation time in milliseconds (all stations use their full holding time)?

*Solution*

1. Ring latency = propagation 0.005 ms + station delay 0.008 ms = 0.013 ms
2. Holding time total = 16 x 2 = 32 ms
3. Rotation time = 32.013 ms

**Answer: 32.013 ms**

**C08-17 (P248) - Token ring rotation time [Intermediate, UG core]**

A ring has 16 stations, 5 km of cable (v = 2x10^8 m/s), 2 bit-times of delay per station and a 4 Mbit/s rate. Each station may hold the token for at most 0.5 ms. What is the worst-case token rotation time in milliseconds (all stations use their full holding time)?

*Solution*

1. Ring latency = propagation 0.025 ms + station delay 0.008 ms = 0.033 ms
2. Holding time total = 16 x 0.5 = 8 ms
3. Rotation time = 8.033 ms

**Answer: 8.033 ms**

**C08-18 (P249) - Token ring rotation time [Intermediate, UG core]**

A ring has 32 stations, 5 km of cable (v = 2x10^8 m/s), 2 bit-times of delay per station and a 100 Mbit/s rate. Each station may hold the token for at most 0.5 ms. What is the worst-case token rotation time in milliseconds (all stations use their full holding time)?

*Solution*

1. Ring latency = propagation 0.025 ms + station delay 0.00064 ms = 0.02564 ms
2. Holding time total = 32 x 0.5 = 16 ms
3. Rotation time = 16.026 ms

**Answer: 16.026 ms**

**C08-19 (P250) - Line coding rate (FDDI, Gigabit) [Intermediate, UG core]**

A link using 4B/5B (FDDI, 100BASE-X) carries 100 Mbit/s of data. What is the signalling rate on the line in Mbaud?

*Solution*

1. Every 4 data bits become 5 line bits
2. Line rate = 100 x 5/4 = 125 Mbaud
3. Coding efficiency = 80 %

**Answer: 125 Mbaud**

**C08-20 (P251) - Line coding rate (FDDI, Gigabit) [Intermediate, UG core]**

A link using 64B/66B (10GBASE-R) carries 10000 Mbit/s of data. What is the signalling rate on the line in Mbaud?

*Solution*

1. Every 64 data bits become 66 line bits
2. Line rate = 10000 x 66/64 = 10312 Mbaud
3. Coding efficiency = 96.97 %

**Answer: 10312 Mbaud**

**C08-21 (P252) - Line coding rate (FDDI, Gigabit) [Intermediate, UG core]**

A link using 8B/10B (1000BASE-X) carries 1000 Mbit/s of data. What is the signalling rate on the line in Mbaud?

*Solution*

1. Every 8 data bits become 10 line bits
2. Line rate = 1000 x 10/8 = 1250 Mbaud
3. Coding efficiency = 80 %

**Answer: 1250 Mbaud**

**C08-22 (P253) - Metropolitan ring delay [Intermediate, UG core]**

A single-direction metropolitan fibre ring has a 200 km circumference and 4 nodes, each adding 5 us of delay. In the worst case a frame travels almost the whole ring, passing 3 nodes. What is the one-way delay in microseconds? (Fibre speed 2x10^8 m/s.)

*Solution*

1. Propagation = 200x10^3 / 2x10^8 = 1000 us (5 us per km)
2. Node delays = 3 x 5 = 15 us
3. Total = 1015 us

**Answer: 1015 us**

**C08-23 (P254) - Metropolitan ring delay [Intermediate, UG core]**

A single-direction metropolitan fibre ring has a 20 km circumference and 4 nodes, each adding 10 us of delay. In the worst case a frame travels almost the whole ring, passing 3 nodes. What is the one-way delay in microseconds? (Fibre speed 2x10^8 m/s.)

*Solution*

1. Propagation = 20x10^3 / 2x10^8 = 100 us (5 us per km)
2. Node delays = 3 x 10 = 30 us
3. Total = 130 us

**Answer: 130 us**

**C08-24 (P255) - Metropolitan ring delay [Intermediate, UG core]**

A single-direction metropolitan fibre ring has a 100 km circumference and 6 nodes, each adding 10 us of delay. In the worst case a frame travels almost the whole ring, passing 5 nodes. What is the one-way delay in microseconds? (Fibre speed 2x10^8 m/s.)

*Solution*

1. Propagation = 100x10^3 / 2x10^8 = 500 us (5 us per km)
2. Node delays = 5 x 10 = 50 us
3. Total = 550 us

**Answer: 550 us**

**C08-25 (P256) - Slotted contention success probability [Intermediate, UG core]**

In a slotted contention system, each of 5 stations transmits in a slot with probability 0.5, independently. What is the probability that exactly one station transmits (a successful slot)?

*Solution*

1. P = n p (1-p)^(n-1) = 5 x 0.5 x 0.5^4 = 0.15625
2. The success probability is maximised at p = 1/n = 0.2, giving 0.4096

**Answer: 0.15625**

**C08-26 (P257) - Slotted contention success probability [Intermediate, UG core]**

In a slotted contention system, each of 3 stations transmits in a slot with probability 0.5, independently. What is the probability that exactly one station transmits (a successful slot)?

*Solution*

1. P = n p (1-p)^(n-1) = 3 x 0.5 x 0.5^2 = 0.375
2. The success probability is maximised at p = 1/n = 0.333, giving 0.4444

**Answer: 0.375**

**C08-27 (P258) - Uplink capacity planning [Intermediate, UG core]**

2000 users each need 1 Mbit/s when active; 30 % are active at once. Add 25 % headroom. What is the smallest standard Ethernet rate (100, 1000, 10000, 40000 or 100000 Mbit/s) that carries the aggregate?

*Solution*

1. Aggregate = 2000 x 1 x 0.3 = 600 Mbit/s
2. With headroom x1.25 = 750 Mbit/s
3. Smallest standard rate >= 750: 1000 Mbit/s

**Answer: 1000**

**C08-28 (P259) - Uplink capacity planning [Intermediate, UG core]**

800 users each need 1 Mbit/s when active; 10 % are active at once. Add 25 % headroom. What is the smallest standard Ethernet rate (100, 1000, 10000, 40000 or 100000 Mbit/s) that carries the aggregate?

*Solution*

1. Aggregate = 800 x 1 x 0.1 = 80 Mbit/s
2. With headroom x1.25 = 100 Mbit/s
3. Smallest standard rate >= 100: 100 Mbit/s

**Answer: 100**

**C08-29 (P260) - VLAN-scoped switch learning replay [Intermediate, UG core]**

A switch starts with an empty MAC table that is scoped per VLAN. Hosts attach as A: port 1, VLAN 10, B: port 4, VLAN 10, C: port 5, VLAN 10, D: port 6, VLAN 20, E: port 3, VLAN 20. Frames (VLAN, source -> destination) arrive in order: 1) 20, D->E; 2) 20, E->D; 3) 10, A->C; 4) 20, E->D; 5) 10, A->C; 6) 20, D->E; 7) 10, B->C; 8) 20, D->E. The switch learns the source on ingress, then floods unknown destinations. How many frames are flooded?

*Solution*

1. 1) VLAN 20 D->E: flood
2. 2) VLAN 20 E->D: forward to port 6
3. 3) VLAN 10 A->C: flood
4. 4) VLAN 20 E->D: forward to port 6
5. 5) VLAN 10 A->C: flood
6. 6) VLAN 20 D->E: forward to port 3
7. 7) VLAN 10 B->C: flood
8. 8) VLAN 20 D->E: forward to port 3
9. Flooded frames = 4

**Answer: 4**

**C08-30 (P261) - VLAN-scoped switch learning replay [Intermediate, UG core]**

A switch starts with an empty MAC table that is scoped per VLAN. Hosts attach as A: port 3, VLAN 10, B: port 2, VLAN 10, C: port 4, VLAN 10, D: port 6, VLAN 20, E: port 1, VLAN 20. Frames (VLAN, source -> destination) arrive in order: 1) 10, C->A; 2) 20, E->D; 3) 10, C->B; 4) 20, E->D; 5) 20, D->E; 6) 10, C->A; 7) 10, A->C; 8) 10, A->B. The switch learns the source on ingress, then floods unknown destinations. How many frames are flooded?

*Solution*

1. 1) VLAN 10 C->A: flood
2. 2) VLAN 20 E->D: flood
3. 3) VLAN 10 C->B: flood
4. 4) VLAN 20 E->D: flood
5. 5) VLAN 20 D->E: forward to port 1
6. 6) VLAN 10 C->A: flood
7. 7) VLAN 10 A->C: forward to port 4
8. 8) VLAN 10 A->B: flood
9. Flooded frames = 6

**Answer: 6**

**C08-31 (P262) - Ethernet efficiency with minimum-payload padding [Intermediate, UG core]**

Untagged Ethernet carries 46 bytes of useful payload; payloads below 46 bytes are padded to 46. Each frame adds 18 bytes header+FCS, 8 bytes preamble/SFD and a 12 byte-time gap. What percentage of wire time carries useful payload?

*Solution*

1. Data field = max(46, 46) = 46 bytes
2. Wire bytes = 46 + 18 + 8 + 12 = 84
3. Efficiency = 46/84 = 54.76 %  (padding bytes are not useful payload)

**Answer: 54.76 %**

**C08-32 (P263) - Ethernet efficiency with minimum-payload padding [Intermediate, UG core]**

Untagged Ethernet carries 100 bytes of useful payload; payloads below 46 bytes are padded to 46. Each frame adds 18 bytes header+FCS, 8 bytes preamble/SFD and a 12 byte-time gap. What percentage of wire time carries useful payload?

*Solution*

1. Data field = max(100, 46) = 100 bytes
2. Wire bytes = 100 + 18 + 8 + 12 = 138
3. Efficiency = 100/138 = 72.46 %  (padding bytes are not useful payload)

**Answer: 72.46 %**

**C08-33 (P264) - CSMA/CD efficiency [Advanced, PG extension]**

A shared Ethernet segment carries 1024-byte frames at 10 Mbit/s over 2000 m (v = 2x10^8 m/s). Using the classical large-population CSMA/CD approximation S = 1/(1 + 6.44a), with a = t_p/t_f, what is the maximum efficiency in percent?

*Solution*

1. t_f = 819.2 us, t_p = 10 us, a = 0.01221
2. S = 1/(1 + 6.44 x 0.01221) = 0.92712 = 92.71 %

**Answer: 92.71 %**

**C08-34 (P265) - CSMA/CD efficiency [Advanced, PG extension]**

A shared Ethernet segment carries 1500-byte frames at 100 Mbit/s over 1000 m (v = 2x10^8 m/s). Using the classical large-population CSMA/CD approximation S = 1/(1 + 6.44a), with a = t_p/t_f, what is the maximum efficiency in percent?

*Solution*

1. t_f = 120 us, t_p = 5 us, a = 0.04167
2. S = 1/(1 + 6.44 x 0.04167) = 0.78844 = 78.84 %

**Answer: 78.84 %**

**C08-35 (P266) - CSMA/CD efficiency [Advanced, PG extension]**

A shared Ethernet segment carries 1500-byte frames at 100 Mbit/s over 500 m (v = 2x10^8 m/s). Using the classical large-population CSMA/CD approximation S = 1/(1 + 6.44a), with a = t_p/t_f, what is the maximum efficiency in percent?

*Solution*

1. t_f = 120 us, t_p = 2.5 us, a = 0.02083
2. S = 1/(1 + 6.44 x 0.02083) = 0.8817 = 88.17 %

**Answer: 88.17 %**

**C08-36 (P267) - Token passing efficiency [Advanced, PG extension]**

A token ring with N = 10 active stations, each sending one 4000-byte frame per token capture, runs at 4 Mbit/s over 20 km (v = 2x10^8 m/s). Use S = 1/(1 + a/N) for a < 1 and S = 1/[a(1 + 1/N)] for a > 1, with a = t_p/t_f. Find the efficiency in percent.

*Solution*

1. t_f = 8000 us, t_p = 100 us, a = 0.0125
2. a < 1 -> S = 0.99875 = 99.88 %

**Answer: 99.88 %**

**C08-37 (P268) - Token passing efficiency [Advanced, PG extension]**

A token ring with N = 50 active stations, each sending one 1000-byte frame per token capture, runs at 16 Mbit/s over 20 km (v = 2x10^8 m/s). Use S = 1/(1 + a/N) for a < 1 and S = 1/[a(1 + 1/N)] for a > 1, with a = t_p/t_f. Find the efficiency in percent.

*Solution*

1. t_f = 500 us, t_p = 100 us, a = 0.2
2. a < 1 -> S = 0.99602 = 99.6 %

**Answer: 99.6 %**

**C08-38 (P269) - Token passing efficiency [Advanced, PG extension]**

A token ring with N = 20 active stations, each sending one 4000-byte frame per token capture, runs at 16 Mbit/s over 1 km (v = 2x10^8 m/s). Use S = 1/(1 + a/N) for a < 1 and S = 1/[a(1 + 1/N)] for a > 1, with a = t_p/t_f. Find the efficiency in percent.

*Solution*

1. t_f = 2000 us, t_p = 5 us, a = 0.0025
2. a < 1 -> S = 0.99988 = 99.99 %

**Answer: 99.99 %**

## Chapter 9: IPv4, IPv6 and Subnet Design

**C09-01 (P270) - IPv4 header fields [Basic, UG core]**

An IPv4 header has IHL = 8 and Total Length = 1280. How many bytes of payload does the datagram carry?

*Solution*

1. Header length = IHL x 4 = 32 bytes
2. Payload = 1280 - 32 = 1248 bytes

**Answer: 1248**

**C09-02 (P271) - IPv4 header fields [Basic, UG core]**

An IPv4 header has IHL = 5 and Total Length = 1000. How many bytes of payload does the datagram carry?

*Solution*

1. Header length = IHL x 4 = 20 bytes
2. Payload = 1000 - 20 = 980 bytes

**Answer: 980**

**C09-03 (P272) - IPv4 header fields [Basic, UG core]**

An IPv4 header has IHL = 7 and Total Length = 1000. How many bytes of payload does the datagram carry?

*Solution*

1. Header length = IHL x 4 = 28 bytes
2. Payload = 1000 - 28 = 972 bytes

**Answer: 972**

**C09-04 (P273) - Network address from IP and prefix [Basic, UG core]**

Find the network address of the host 172.220.3.113/16.

*Solution*

1. Mask = 255.255.0.0
2. Network = IP AND mask = 172.220.0.0
3. Broadcast = 172.220.255.255; usable hosts = 65534

**Answer: 172.220.0.0**

**C09-05 (P274) - Network address from IP and prefix [Basic, UG core]**

Find the network address of the host 172.224.51.83/16.

*Solution*

1. Mask = 255.255.0.0
2. Network = IP AND mask = 172.224.0.0
3. Broadcast = 172.224.255.255; usable hosts = 65534

**Answer: 172.224.0.0**

**C09-06 (P275) - Network address from IP and prefix [Basic, UG core]**

Find the network address of the host 10.98.144.224/29.

*Solution*

1. Mask = 255.255.255.248
2. Network = IP AND mask = 10.98.144.224
3. Broadcast = 10.98.144.231; usable hosts = 6

**Answer: 10.98.144.224**

**C09-07 (P276) - Prefix length and dotted mask [Basic, UG core]**

Write /12 as a dotted-decimal subnet mask.

*Solution*

1. 12 ones followed by 20 zeros = 255.240.0.0

**Answer: 255.240.0.0**

**C09-08 (P277) - Prefix length and dotted mask [Basic, UG core]**

Write /18 as a dotted-decimal subnet mask.

*Solution*

1. 18 ones followed by 14 zeros = 255.255.192.0

**Answer: 255.255.192.0**

**C09-09 (P278) - Prefix length and dotted mask [Basic, UG core]**

Write /19 as a dotted-decimal subnet mask.

*Solution*

1. 19 ones followed by 13 zeros = 255.255.224.0

**Answer: 255.255.224.0**

**C09-10 (P279) - Hosts per subnet [Basic, UG core]**

A /16 block is divided into equal /22 subnets. How many usable host addresses does each subnet have? (The solution also gives the number of subnets.)

*Solution*

1. Subnets = 2^(22-16) = 64
2. Host bits = 32 - 22 = 10
3. Usable hosts = 2^10 - 2 = 1022

**Answer: 1022**

**C09-11 (P280) - Hosts per subnet [Basic, UG core]**

A /20 block is divided into equal /26 subnets. How many usable host addresses does each subnet have? (The solution also gives the number of subnets.)

*Solution*

1. Subnets = 2^(26-20) = 64
2. Host bits = 32 - 26 = 6
3. Usable hosts = 2^6 - 2 = 62

**Answer: 62**

**C09-12 (P281) - Hosts per subnet [Basic, UG core]**

A /22 block is divided into equal /24 subnets. How many usable host addresses does each subnet have? (The solution also gives the number of subnets.)

*Solution*

1. Subnets = 2^(24-22) = 4
2. Host bits = 32 - 24 = 8
3. Usable hosts = 2^8 - 2 = 254

**Answer: 254**

**C09-13 (P282) - IPv6 subnet counts [Basic, UG core]**

An organisation receives an IPv6 /56 prefix. How many /64 subnets can it create?

*Solution*

1. 2^(64 - 56) = 2^8 = 256

**Answer: 256**

**C09-14 (P283) - IPv6 subnet counts [Basic, UG core]**

An organisation receives an IPv6 /32 prefix. How many /56 subnets can it create?

*Solution*

1. 2^(56 - 32) = 2^24 = 16777216

**Answer: 16777216**

**C09-15 (P284) - IPv6 subnet counts [Basic, UG core]**

An organisation receives an IPv6 /48 prefix. How many /56 subnets can it create?

*Solution*

1. 2^(56 - 48) = 2^8 = 256

**Answer: 256**

**C09-16 (P285) - Private (RFC 1918) addresses [Basic, UG core]**

Is 8.8.4.4 inside the RFC 1918 private IPv4 ranges (10/8, 172.16/12, 192.168/16)? Answer yes or no.

*Solution*

1. RFC 1918 ranges: 10.0.0.0-10.255.255.255, 172.16.0.0-172.31.255.255, 192.168.0.0-192.168.255.255
2. Answer: no

**Answer: no**

**C09-17 (P286) - Private (RFC 1918) addresses [Basic, UG core]**

Is 172.16.5.9 inside the RFC 1918 private IPv4 ranges (10/8, 172.16/12, 192.168/16)? Answer yes or no.

*Solution*

1. RFC 1918 ranges: 10.0.0.0-10.255.255.255, 172.16.0.0-172.31.255.255, 192.168.0.0-192.168.255.255
2. Answer: yes

**Answer: yes**

**C09-18 (P287) - Private (RFC 1918) addresses [Basic, UG core]**

Is 192.168.100.2 inside the RFC 1918 private IPv4 ranges (10/8, 172.16/12, 192.168/16)? Answer yes or no.

*Solution*

1. RFC 1918 ranges: 10.0.0.0-10.255.255.255, 172.16.0.0-172.31.255.255, 192.168.0.0-192.168.255.255
2. Answer: yes

**Answer: yes**

**C09-19 (P288) - Which subnet does a host belong to? [Intermediate, UG core]**

The /24 network 192.168.148.0/24 is split into /27 subnets, numbered from 0. Which subnet number contains the host 192.168.148.163?

*Solution*

1. Block size = 2^5 = 32
2. Host part = 163; subnet index = floor(163/32) = 5
3. That subnet is 192.168.148.160/27 (usable 192.168.148.161 - 192.168.148.190)

**Answer: 5**

**C09-20 (P289) - Which subnet does a host belong to? [Intermediate, UG core]**

The /24 network 192.168.85.0/24 is split into /28 subnets, numbered from 0. Which subnet number contains the host 192.168.85.98?

*Solution*

1. Block size = 2^4 = 16
2. Host part = 98; subnet index = floor(98/16) = 6
3. That subnet is 192.168.85.96/28 (usable 192.168.85.97 - 192.168.85.110)

**Answer: 6**

**C09-21 (P290) - Which subnet does a host belong to? [Intermediate, UG core]**

The /24 network 192.168.149.0/24 is split into /27 subnets, numbered from 0. Which subnet number contains the host 192.168.149.27?

*Solution*

1. Block size = 2^5 = 32
2. Host part = 27; subnet index = floor(27/32) = 0
3. That subnet is 192.168.149.0/27 (usable 192.168.149.1 - 192.168.149.30)

**Answer: 0**

**C09-22 (P291) - Route summarisation [Intermediate, UG core]**

Summarise these contiguous networks into ONE route: 10.1.104.0/24, 10.1.105.0/24. Give the summary in CIDR notation.

*Solution*

1. 2 contiguous /24s starting on a multiple of 2 aggregate by borrowing log2(2) = 1 bits
2. Summary = 10.1.104.0/23

**Answer: 10.1.104.0/23**

**C09-23 (P292) - Route summarisation [Intermediate, UG core]**

Summarise these contiguous networks into ONE route: 10.124.132.0/24, 10.124.133.0/24, 10.124.134.0/24, 10.124.135.0/24. Give the summary in CIDR notation.

*Solution*

1. 4 contiguous /24s starting on a multiple of 4 aggregate by borrowing log2(4) = 2 bits
2. Summary = 10.124.132.0/22

**Answer: 10.124.132.0/22**

**C09-24 (P293) - Route summarisation [Intermediate, UG core]**

Summarise these contiguous networks into ONE route: 10.139.18.0/24, 10.139.19.0/24. Give the summary in CIDR notation.

*Solution*

1. 2 contiguous /24s starting on a multiple of 2 aggregate by borrowing log2(2) = 1 bits
2. Summary = 10.139.18.0/23

**Answer: 10.139.18.0/23**

**C09-25 (P294) - Longest-prefix-match forwarding [Intermediate, UG core]**

A router has routes: 10.0.0.0/8 via R4; 10.132.0.0/16 via R1; 10.132.80.0/24 via R2; 10.132.80.128/25 via R3; 0.0.0.0/0 via R0. Which next hop is used for a packet to 10.141.57.9?

*Solution*

1. Matching routes: 10.0.0.0/8, 0.0.0.0/0
2. Longest prefix wins: 10.0.0.0/8 -> R4

**Answer: R4**

**C09-26 (P295) - Longest-prefix-match forwarding [Intermediate, UG core]**

A router has routes: 10.0.0.0/8 via R4; 10.26.0.0/16 via R3; 10.26.112.0/24 via R2; 10.26.112.128/25 via R1; 0.0.0.0/0 via R0. Which next hop is used for a packet to 10.26.112.223?

*Solution*

1. Matching routes: 10.0.0.0/8, 10.26.0.0/16, 10.26.112.0/24, 10.26.112.128/25, 0.0.0.0/0
2. Longest prefix wins: 10.26.112.128/25 -> R1

**Answer: R1**

**C09-27 (P296) - Longest-prefix-match forwarding [Intermediate, UG core]**

A router has routes: 10.0.0.0/8 via R3; 10.96.0.0/16 via R2; 10.96.165.0/24 via R1; 10.96.165.128/25 via R4; 0.0.0.0/0 via R0. Which next hop is used for a packet to 10.96.172.35?

*Solution*

1. Matching routes: 10.0.0.0/8, 10.96.0.0/16, 0.0.0.0/0
2. Longest prefix wins: 10.96.0.0/16 -> R2

**Answer: R2**

**C09-28 (P297) - IPv6 address compression [Intermediate, UG core]**

Write the shortest valid compressed form of the IPv6 address 2001:0db8:8786:8c64:0000:0000:0000:487b (lower-case hex).

*Solution*

1. Drop leading zeros in each group
2. Replace the longest run of all-zero groups with :: (only once)
3. Result: 2001:db8:8786:8c64::487b

**Answer: 2001:db8:8786:8c64::487b**

**C09-29 (P298) - IPv6 address compression [Intermediate, UG core]**

Write the shortest valid compressed form of the IPv6 address 2001:0db8:c7fd:7764:0000:0000:0000:6261 (lower-case hex).

*Solution*

1. Drop leading zeros in each group
2. Replace the longest run of all-zero groups with :: (only once)
3. Result: 2001:db8:c7fd:7764::6261

**Answer: 2001:db8:c7fd:7764::6261**

**C09-30 (P299) - IPv6 address compression [Intermediate, UG core]**

Write the shortest valid compressed form of the IPv6 address 2001:0db8:6b24:393a:0000:0000:0000:3962 (lower-case hex).

*Solution*

1. Drop leading zeros in each group
2. Replace the longest run of all-zero groups with :: (only once)
3. Result: 2001:db8:6b24:393a::3962

**Answer: 2001:db8:6b24:393a::3962**

**C09-31 (P300) - Same subnet or not [Intermediate, UG core]**

With mask /24, are hosts 192.168.194.88 and 192.168.194.79 on the same subnet (can talk directly without a router)? Answer yes or no.

*Solution*

1. 192.168.194.88/24 -> network 192.168.194.0
2. 192.168.194.79/24 -> network 192.168.194.0
3. Same network -> yes

**Answer: yes**

**C09-32 (P301) - Same subnet or not [Intermediate, UG core]**

With mask /24, are hosts 192.168.161.207 and 192.168.161.198 on the same subnet (can talk directly without a router)? Answer yes or no.

*Solution*

1. 192.168.161.207/24 -> network 192.168.161.0
2. 192.168.161.198/24 -> network 192.168.161.0
3. Same network -> yes

**Answer: yes**

**C09-33 (P302) - Department prefix sizing [Intermediate, UG core]**

A department has 60 hosts now and expects 25 % growth. What is the longest prefix length (smallest subnet) that holds the grown population plus the network and broadcast addresses? Give the number after the slash.

*Solution*

1. Hosts needed = ceil(60 x 1.25) = 75
2. /25 gives 2^7 - 2 = 126 usable >= 75
3. /26 would give only 62

**Answer: 25**

**C09-34 (P303) - Department prefix sizing [Intermediate, UG core]**

A department has 30 hosts now and expects 20 % growth. What is the longest prefix length (smallest subnet) that holds the grown population plus the network and broadcast addresses? Give the number after the slash.

*Solution*

1. Hosts needed = ceil(30 x 1.2) = 36
2. /26 gives 2^6 - 2 = 62 usable >= 36
3. /27 would give only 30

**Answer: 26**

**C09-35 (P304) - Exam practice: default gateway check [Intermediate, UG core]**

A host is configured 192.168.160.140/28 with default gateway 192.168.160.145. Can the host reach its default gateway directly on its own subnet? Answer yes or no.

*Solution*

1. Host subnet = 192.168.160.128/28 (usable 192.168.160.129 - 192.168.160.142)
2. Gateway 192.168.160.145 is outside (or a network/broadcast address of) that range
3. no - fix the gateway or the mask

**Answer: no**

**C09-36 (P305) - Exam practice: default gateway check [Intermediate, UG core]**

A host is configured 192.168.180.248/28 with default gateway 192.168.181.32. Can the host reach its default gateway directly on its own subnet? Answer yes or no.

*Solution*

1. Host subnet = 192.168.180.240/28 (usable 192.168.180.241 - 192.168.180.254)
2. Gateway 192.168.181.32 is outside (or a network/broadcast address of) that range
3. no - fix the gateway or the mask

**Answer: no**

**C09-37 (P306) - VLSM allocation [Advanced, PG extension]**

Allocate VLSM subnets from 192.168.27.0/24 for four departments needing [100, 50, 25, 12] hosts (largest first, no gaps). Give the NETWORK address (without prefix) of the smallest/last subnet allocated.

*Solution*

1. Dept1: 100 hosts -> 192.168.27.0/25 (usable 126)
2. Dept2: 50 hosts -> 192.168.27.128/26 (usable 62)
3. Dept3: 25 hosts -> 192.168.27.192/27 (usable 30)
4. Dept4: 12 hosts -> 192.168.27.224/28 (usable 14)
5. Last subnet network address = 192.168.27.224

**Answer: 192.168.27.224**

**C09-38 (P307) - VLSM allocation [Advanced, PG extension]**

Allocate VLSM subnets from 192.168.23.0/24 for four departments needing [50, 10, 6, 6] hosts (largest first, no gaps). Give the NETWORK address (without prefix) of the smallest/last subnet allocated.

*Solution*

1. Dept1: 50 hosts -> 192.168.23.0/26 (usable 62)
2. Dept2: 10 hosts -> 192.168.23.64/28 (usable 14)
3. Dept3: 6 hosts -> 192.168.23.80/29 (usable 6)
4. Dept4: 6 hosts -> 192.168.23.88/29 (usable 6)
5. Last subnet network address = 192.168.23.88

**Answer: 192.168.23.88**

**C09-39 (P308) - VLSM allocation [Advanced, PG extension]**

Allocate VLSM subnets from 192.168.66.0/24 for four departments needing [50, 25, 14, 2] hosts (largest first, no gaps). Give the NETWORK address (without prefix) of the smallest/last subnet allocated.

*Solution*

1. Dept1: 50 hosts -> 192.168.66.0/26 (usable 62)
2. Dept2: 25 hosts -> 192.168.66.64/27 (usable 30)
3. Dept3: 14 hosts -> 192.168.66.96/28 (usable 14)
4. Dept4: 2 hosts -> 192.168.66.112/30 (usable 2)
5. Last subnet network address = 192.168.66.112

**Answer: 192.168.66.112**

**C09-40 (P309) - IPv4 fragmentation [Advanced, PG extension]**

An IPv4 datagram of total length 5000 bytes (20-byte header, no options) crosses a link with MTU 1500. Fragment payloads must be multiples of 8 bytes except the last. What is the Fragment Offset field (in 8-byte units) of the LAST fragment?

*Solution*

1. Data = 5000 - 20 = 4980 bytes
2. Max data per fragment = floor((1500-20)/8) x 8 = 1480
3. Fragments = ceil(4980/1480) = 4
4.   fragment 1: data 1480 bytes, offset 0, MF=1
5.   fragment 2: data 1480 bytes, offset 185, MF=1
6.   fragment 3: data 1480 bytes, offset 370, MF=1
7.   fragment 4: data 540 bytes, offset 555, MF=0

**Answer: 555**

**C09-41 (P310) - IPv4 fragmentation [Advanced, PG extension]**

An IPv4 datagram of total length 8000 bytes (20-byte header, no options) crosses a link with MTU 1280. Fragment payloads must be multiples of 8 bytes except the last. What is the Fragment Offset field (in 8-byte units) of the LAST fragment?

*Solution*

1. Data = 8000 - 20 = 7980 bytes
2. Max data per fragment = floor((1280-20)/8) x 8 = 1256
3. Fragments = ceil(7980/1256) = 7
4.   fragment 1: data 1256 bytes, offset 0, MF=1
5.   fragment 2: data 1256 bytes, offset 157, MF=1
6.   fragment 3: data 1256 bytes, offset 314, MF=1
7.   fragment 4: data 1256 bytes, offset 471, MF=1
8.   fragment 5: data 1256 bytes, offset 628, MF=1
9.   fragment 6: data 1256 bytes, offset 785, MF=1
10.   fragment 7: data 444 bytes, offset 942, MF=0

**Answer: 942**

**C09-42 (P311) - IPv4 fragmentation [Advanced, PG extension]**

An IPv4 datagram of total length 2700 bytes (20-byte header, no options) crosses a link with MTU 1500. Fragment payloads must be multiples of 8 bytes except the last. What is the Fragment Offset field (in 8-byte units) of the LAST fragment?

*Solution*

1. Data = 2700 - 20 = 2680 bytes
2. Max data per fragment = floor((1500-20)/8) x 8 = 1480
3. Fragments = ceil(2680/1480) = 2
4.   fragment 1: data 1480 bytes, offset 0, MF=1
5.   fragment 2: data 1200 bytes, offset 185, MF=0

**Answer: 185**

**C09-43 (P312) - Parent block for a VLSM plan [Advanced, PG extension]**

A plan needs subnets for [25, 100, 25, 50, 2] hosts. Each subnet is the smallest power-of-two block holding hosts + 2. Assuming aligned, largest-first allocation with no wasted gaps beyond block rounding, what is the longest prefix length of the parent block that can contain them all?

*Solution*

1. Blocks = [32, 128, 32, 64, 4] (sum = 260 addresses)
2. Next power of two >= 260 is 512 -> parent /23

**Answer: 23**

**C09-44 (P313) - Parent block for a VLSM plan [Advanced, PG extension]**

A plan needs subnets for [50, 6, 2, 200, 50] hosts. Each subnet is the smallest power-of-two block holding hosts + 2. Assuming aligned, largest-first allocation with no wasted gaps beyond block rounding, what is the longest prefix length of the parent block that can contain them all?

*Solution*

1. Blocks = [64, 8, 4, 256, 64] (sum = 396 addresses)
2. Next power of two >= 396 is 512 -> parent /23

**Answer: 23**

## Chapter 10: Routing, Name Services and Automatic Configuration

**C10-01 (P314) - DHCP timers [Basic, UG core]**

A DHCP lease is 8 hours. By default the client starts renewing at T1 = 50 % of the lease and rebinding at T2 = 87.5 %. At what time, in hours after the lease began, is T2?

*Solution*

1. T2 = 0.875 x 8 = 7 h

**Answer: 7 h**

**C10-02 (P315) - DHCP timers [Basic, UG core]**

A DHCP lease is 2 hours. By default the client starts renewing at T1 = 50 % of the lease and rebinding at T2 = 87.5 %. At what time, in hours after the lease began, is T2?

*Solution*

1. T2 = 0.875 x 2 = 1.75 h

**Answer: 1.75 h**

**C10-03 (P316) - DHCP timers [Basic, UG core]**

A DHCP lease is 72 hours. By default the client starts renewing at T1 = 50 % of the lease and rebinding at T2 = 87.5 %. At what time, in hours after the lease began, is T1?

*Solution*

1. T1 = 0.5 x 72 = 36 h

**Answer: 36 h**

**C10-04 (P317) - DHCP timers [Basic, UG core]**

A DHCP lease is 1 hours. By default the client starts renewing at T1 = 50 % of the lease and rebinding at T2 = 87.5 %. At what time, in hours after the lease began, is T2?

*Solution*

1. T2 = 0.875 x 1 = 0.875 h

**Answer: 0.875 h**

**C10-05 (P318) - Valid static-route next hop [Basic, UG core]**

Router interface G0/1 is 10.0.103.1/30. Is 10.0.103.0 a valid next hop for a static route out of that interface? (It must be a usable host address inside the connected subnet and not the router's own address.) Answer yes or no.

*Solution*

1. Connected subnet = 10.0.103.0/30; usable hosts .1 and .2
2. 10.0.103.0: network -> invalid

**Answer: no**

**C10-06 (P319) - Valid static-route next hop [Basic, UG core]**

Router interface G0/1 is 10.0.164.1/30. Is 10.0.164.1 a valid next hop for a static route out of that interface? (It must be a usable host address inside the connected subnet and not the router's own address.) Answer yes or no.

*Solution*

1. Connected subnet = 10.0.164.0/30; usable hosts .1 and .2
2. 10.0.164.1: own -> invalid

**Answer: no**

**C10-07 (P320) - Valid static-route next hop [Basic, UG core]**

Router interface G0/1 is 10.0.166.1/30. Is 10.0.167.2 a valid next hop for a static route out of that interface? (It must be a usable host address inside the connected subnet and not the router's own address.) Answer yes or no.

*Solution*

1. Connected subnet = 10.0.166.0/30; usable hosts .1 and .2
2. 10.0.167.2: outside -> invalid

**Answer: no**

**C10-08 (P321) - RIP metric reachability [Basic, UG core]**

A RIP router receives a route advertised with metric 2. Is the destination usable (reachable) under RIP? Answer yes or no.

*Solution*

1. RIP counts hops; 16 means unreachable. 2 <= 15 -> yes

**Answer: yes**

**C10-09 (P322) - RIP metric reachability [Basic, UG core]**

A RIP router receives a route advertised with metric 1. Is the destination usable (reachable) under RIP? Answer yes or no.

*Solution*

1. RIP counts hops; 16 means unreachable. 1 <= 15 -> yes

**Answer: yes**

**C10-10 (P323) - RIP metric reachability [Basic, UG core]**

A RIP router receives a route advertised with metric 5. Is the destination usable (reachable) under RIP? Answer yes or no.

*Solution*

1. RIP counts hops; 16 means unreachable. 5 <= 15 -> yes

**Answer: yes**

**C10-11 (P324) - Static routes needed for a router chain [Basic, UG core]**

4 routers R1..R4 are chained by point-to-point links; each router has one directly connected LAN. Using only static routes to every LAN that is not directly connected, how many static routes are needed in total across all routers?

*Solution*

1. Each router needs a route to the other 3 LANs: 4 x 3 = 12
2. A default route at the end routers or route summarisation can reduce this.

**Answer: 12**

**C10-12 (P325) - Static routes needed for a router chain [Basic, UG core]**

5 routers R1..R5 are chained by point-to-point links; each router has one directly connected LAN. Using only static routes to every LAN that is not directly connected, how many static routes are needed in total across all routers?

*Solution*

1. Each router needs a route to the other 4 LANs: 5 x 4 = 20
2. A default route at the end routers or route summarisation can reduce this.

**Answer: 20**

**C10-13 (P326) - Static routes needed for a router chain [Basic, UG core]**

7 routers R1..R7 are chained by point-to-point links; each router has one directly connected LAN. Using only static routes to every LAN that is not directly connected, how many static routes are needed in total across all routers?

*Solution*

1. Each router needs a route to the other 6 LANs: 7 x 6 = 42
2. A default route at the end routers or route summarisation can reduce this.

**Answer: 42**

**C10-14 (P327) - DHCP pool size after exclusions [Basic, UG core]**

A DHCPv4 pool covers 192.168.10.0/24 with the range .1-.50 excluded and 2 further addresses statically assigned. How many addresses can the DHCP server hand out? (If 250 clients ask at once, the solution also says how many go unserved.)

*Solution*

1. /24 has 254 usable hosts
2. Pool = 254 - 50 excluded - 2 static = 202
3. With 250 clients: unserved = 48

**Answer: 202**

**C10-15 (P328) - DHCP pool size after exclusions [Basic, UG core]**

A DHCPv4 pool covers 192.168.10.0/24 with the range .1-.10 excluded and 2 further addresses statically assigned. How many addresses can the DHCP server hand out? (If 250 clients ask at once, the solution also says how many go unserved.)

*Solution*

1. /24 has 254 usable hosts
2. Pool = 254 - 10 excluded - 2 static = 242
3. With 250 clients: unserved = 8

**Answer: 242**

**C10-16 (P329) - DHCP pool size after exclusions [Basic, UG core]**

A DHCPv4 pool covers 192.168.10.0/24 with the range .1-.30 excluded and 6 further addresses statically assigned. How many addresses can the DHCP server hand out? (If 250 clients ask at once, the solution also says how many go unserved.)

*Solution*

1. /24 has 254 usable hosts
2. Pool = 254 - 30 excluded - 6 static = 218
3. With 250 clients: unserved = 32

**Answer: 218**

**C10-17 (P330) - DNS caching and TTL [Intermediate, UG core]**

A resolver caches an answer for TTL = 30 s (an entry is valid while t < fetch time + TTL). Clients ask for the same name at these times (s): [33, 101, 177, 226, 251, 260, 463, 569]. How many times does the resolver have to query the authoritative server?

*Solution*

1. t=33: MISS -> cache until 63
2. t=101: MISS -> cache until 131
3. t=177: MISS -> cache until 207
4. t=226: MISS -> cache until 256
5. t=251: hit
6. t=260: MISS -> cache until 290
7. t=463: MISS -> cache until 493
8. t=569: MISS -> cache until 599
9. Authoritative queries = 7

**Answer: 7**

**C10-18 (P331) - DNS caching and TTL [Intermediate, UG core]**

A resolver caches an answer for TTL = 120 s (an entry is valid while t < fetch time + TTL). Clients ask for the same name at these times (s): [125, 287, 332, 431, 488, 575]. How many times does the resolver have to query the authoritative server?

*Solution*

1. t=125: MISS -> cache until 245
2. t=287: MISS -> cache until 407
3. t=332: hit
4. t=431: MISS -> cache until 551
5. t=488: hit
6. t=575: MISS -> cache until 695
7. Authoritative queries = 4

**Answer: 4**

**C10-19 (P332) - DNS caching and TTL [Intermediate, UG core]**

A resolver caches an answer for TTL = 30 s (an entry is valid while t < fetch time + TTL). Clients ask for the same name at these times (s): [31, 35, 72, 351, 422, 477, 566]. How many times does the resolver have to query the authoritative server?

*Solution*

1. t=31: MISS -> cache until 61
2. t=35: hit
3. t=72: MISS -> cache until 102
4. t=351: MISS -> cache until 381
5. t=422: MISS -> cache until 452
6. t=477: MISS -> cache until 507
7. t=566: MISS -> cache until 596
8. Authoritative queries = 6

**Answer: 6**

**C10-20 (P333) - DNS caching and TTL [Intermediate, UG core]**

A resolver caches an answer for TTL = 30 s (an entry is valid while t < fetch time + TTL). Clients ask for the same name at these times (s): [50, 78, 300, 356, 400, 440, 495]. How many times does the resolver have to query the authoritative server?

*Solution*

1. t=50: MISS -> cache until 80
2. t=78: hit
3. t=300: MISS -> cache until 330
4. t=356: MISS -> cache until 386
5. t=400: MISS -> cache until 430
6. t=440: MISS -> cache until 470
7. t=495: MISS -> cache until 525
8. Authoritative queries = 6

**Answer: 6**

**C10-21 (P334) - DNS resolution message count [Intermediate, UG core]**

A client asks its recursive resolver for www.example.com. The resolver works iteratively (root -> TLD -> authoritative), and the TLD name servers are already cached. Count every DNS message, including the client's query and the resolver's reply to the client and each query/response with other servers.

*Solution*

1. Client <-> resolver: 2 messages
2. Resolver <-> other servers: 2 query/response pairs = 4 messages
3. Total = 6

**Answer: 6**

**C10-22 (P335) - DNS resolution message count [Intermediate, UG core]**

A client asks its recursive resolver for www.example.com. The resolver works iteratively (root -> TLD -> authoritative), and nothing is cached (cold cache). Count every DNS message, including the client's query and the resolver's reply to the client and each query/response with other servers.

*Solution*

1. Client <-> resolver: 2 messages
2. Resolver <-> other servers: 3 query/response pairs = 6 messages
3. Total = 8

**Answer: 8**

**C10-23 (P336) - DNS resolution message count [Intermediate, UG core]**

A client asks its recursive resolver for www.example.com. The resolver works iteratively (root -> TLD -> authoritative), and the final answer is cached. Count every DNS message, including the client's query and the resolver's reply to the client and each query/response with other servers.

*Solution*

1. Client <-> resolver: 2 messages
2. Resolver <-> other servers: 0 query/response pairs = 0 messages
3. Total = 2

**Answer: 2**

**C10-24 (P337) - DNS resolution message count [Intermediate, UG core]**

A client asks its recursive resolver for www.example.com. The resolver works iteratively (root -> TLD -> authoritative), and the authoritative name servers are already cached. Count every DNS message, including the client's query and the resolver's reply to the client and each query/response with other servers.

*Solution*

1. Client <-> resolver: 2 messages
2. Resolver <-> other servers: 1 query/response pairs = 2 messages
3. Total = 4

**Answer: 4**

**C10-25 (P338) - Least-cost path (Dijkstra model) [Intermediate, UG core]**

Undirected link costs: R1-R2=5, R2-R3=4, R2-R4=2, R3-R4=1, R3-R5=5, R4-R5=8. What is the least cost from R1 to R5? (Graph model of a link-state computation, not an OSPF validation.)

*Solution*

1. Settle order (node, cost): R1:0, R2:5, R4:7, R3:8, R5:13
2. Least cost R1 -> R5 = 13

**Answer: 13**

**C10-26 (P339) - Least-cost path (Dijkstra model) [Intermediate, UG core]**

Undirected link costs: R1-R2=3, R2-R3=7, R2-R5=8, R3-R4=5, R4-R5=1. What is the least cost from R1 to R5? (Graph model of a link-state computation, not an OSPF validation.)

*Solution*

1. Settle order (node, cost): R1:0, R2:3, R3:10, R5:11, R4:12
2. Least cost R1 -> R5 = 11

**Answer: 11**

**C10-27 (P340) - Least-cost path (Dijkstra model) [Intermediate, UG core]**

Undirected link costs: R1-R2=8, R1-R4=4, R2-R3=7, R3-R4=8, R4-R5=8. What is the least cost from R1 to R5? (Graph model of a link-state computation, not an OSPF validation.)

*Solution*

1. Settle order (node, cost): R1:0, R4:4, R2:8, R3:12, R5:12
2. Least cost R1 -> R5 = 12

**Answer: 12**

**C10-28 (P341) - Least-cost path (Dijkstra model) [Intermediate, UG core]**

Undirected link costs: R1-R2=3, R2-R3=3, R2-R4=7, R3-R4=5, R4-R5=1. What is the least cost from R1 to R5? (Graph model of a link-state computation, not an OSPF validation.)

*Solution*

1. Settle order (node, cost): R1:0, R2:3, R3:6, R4:10, R5:11
2. Least cost R1 -> R5 = 11

**Answer: 11**

**C10-29 (P342) - OSPF-style cost from bandwidth [Intermediate, UG core]**

Link cost = max(1, 100 Mbit/s reference bandwidth // link bandwidth) (integer division). A three-link path has links of [100, 10, 1000] Mbit/s; a direct link is 50 Mbit/s. Which path is preferred: 'three-link', 'direct' or 'equal' (tie)?

*Solution*

1. Three-link costs = [1, 10, 1] -> total 12
2. Direct cost = 2
3. Preferred: direct. (Real devices may differ in rounding and reference-bandwidth configuration.)

**Answer: direct**

**C10-30 (P343) - OSPF-style cost from bandwidth [Intermediate, UG core]**

Link cost = max(1, 1000 Mbit/s reference bandwidth // link bandwidth) (integer division). A three-link path has links of [10, 20, 1000] Mbit/s; a direct link is 20 Mbit/s. Which path is preferred: 'three-link', 'direct' or 'equal' (tie)?

*Solution*

1. Three-link costs = [100, 50, 1] -> total 151
2. Direct cost = 50
3. Preferred: direct. (Real devices may differ in rounding and reference-bandwidth configuration.)

**Answer: direct**

**C10-31 (P344) - OSPF-style cost from bandwidth [Intermediate, UG core]**

Link cost = max(1, 1000 Mbit/s reference bandwidth // link bandwidth) (integer division). A three-link path has links of [50, 50, 1000] Mbit/s; a direct link is 100 Mbit/s. Which path is preferred: 'three-link', 'direct' or 'equal' (tie)?

*Solution*

1. Three-link costs = [20, 20, 1] -> total 41
2. Direct cost = 10
3. Preferred: direct. (Real devices may differ in rounding and reference-bandwidth configuration.)

**Answer: direct**

**C10-32 (P345) - Synchronous distance-vector rounds to converge [Advanced, PG extension]**

Link costs: R1-R2=7, R2-R3=2, R2-R5=1, R2-R6=4, R3-R4=7, R3-R5=4, R4-R5=6, R5-R6=1. Each router starts knowing only itself (cost 0) and in every synchronous round recomputes each distance as min over neighbours of (link cost + neighbour's previous distance). How many rounds change at least one table entry before the tables stop changing? (A graph model, not measured RIP time.)

*Solution*

1. After r rounds every entry equals the cheapest path using at most r links
2. The last round that changes any entry is the largest number of links on the preferred paths: 3
3. Round 4 changes nothing -> converged

**Answer: 3**

**C10-33 (P346) - Synchronous distance-vector rounds to converge [Advanced, PG extension]**

Link costs: R1-R2=8, R2-R3=2, R3-R4=5. Each router starts knowing only itself (cost 0) and in every synchronous round recomputes each distance as min over neighbours of (link cost + neighbour's previous distance). How many rounds change at least one table entry before the tables stop changing? (A graph model, not measured RIP time.)

*Solution*

1. After r rounds every entry equals the cheapest path using at most r links
2. The last round that changes any entry is the largest number of links on the preferred paths: 3
3. Round 4 changes nothing -> converged

**Answer: 3**

**C10-34 (P347) - Synchronous distance-vector rounds to converge [Advanced, PG extension]**

Link costs: R1-R2=9, R2-R3=1, R3-R4=7, R4-R5=1, R4-R6=1, R5-R6=8. Each router starts knowing only itself (cost 0) and in every synchronous round recomputes each distance as min over neighbours of (link cost + neighbour's previous distance). How many rounds change at least one table entry before the tables stop changing? (A graph model, not measured RIP time.)

*Solution*

1. After r rounds every entry equals the cheapest path using at most r links
2. The last round that changes any entry is the largest number of links on the preferred paths: 4
3. Round 5 changes nothing -> converged

**Answer: 4**

## Chapter 11: Peer Systems, Client-Server Design and Transactions

**C11-01 (P348) - Multi-tier bottleneck [Basic, UG core]**

A 3-tier system can process: web 1000, application 900, database 600 requests/s (each request touches every tier once). What is the maximum sustainable request rate?

*Solution*

1. System rate = min of tier capacities = 600 req/s
2. Bottleneck tier: database; the web tier would then run at 60 % utilisation

**Answer: 600 req/s**

**C11-02 (P349) - Multi-tier bottleneck [Basic, UG core]**

A 3-tier system can process: web 800, application 700, database 600 requests/s (each request touches every tier once). What is the maximum sustainable request rate?

*Solution*

1. System rate = min of tier capacities = 600 req/s
2. Bottleneck tier: database; the web tier would then run at 75 % utilisation

**Answer: 600 req/s**

**C11-03 (P350) - Multi-tier bottleneck [Basic, UG core]**

A 3-tier system can process: web 1500, application 500, database 200 requests/s (each request touches every tier once). What is the maximum sustainable request rate?

*Solution*

1. System rate = min of tier capacities = 200 req/s
2. Bottleneck tier: database; the web tier would then run at 13.33 % utilisation

**Answer: 200 req/s**

**C11-04 (P351) - Multi-tier bottleneck [Basic, UG core]**

A 3-tier system can process: web 1000, application 900, database 800 requests/s (each request touches every tier once). What is the maximum sustainable request rate?

*Solution*

1. System rate = min of tier capacities = 800 req/s
2. Bottleneck tier: database; the web tier would then run at 80 % utilisation

**Answer: 800 req/s**

**C11-05 (P352) - Multi-tier bottleneck [Basic, UG core]**

A 3-tier system can process: web 1000, application 700, database 200 requests/s (each request touches every tier once). What is the maximum sustainable request rate?

*Solution*

1. System rate = min of tier capacities = 200 req/s
2. Bottleneck tier: database; the web tier would then run at 20 % utilisation

**Answer: 200 req/s**

**C11-06 (P353) - Caching and effective access time [Basic, UG core]**

A proxy cache answers hits in 1 ms; misses go to the server and take 200 ms. With hit ratio 0.9, what is the mean access time in ms?

*Solution*

1. EAT = h x t_cache + (1-h) x t_server = 0.9x1 + 0.1x200 = 20.9 ms
2. Speed-up vs no cache = 200/20.9 = 9.569x

**Answer: 20.9 ms**

**C11-07 (P354) - Caching and effective access time [Basic, UG core]**

A proxy cache answers hits in 2 ms; misses go to the server and take 100 ms. With hit ratio 0.5, what is the mean access time in ms?

*Solution*

1. EAT = h x t_cache + (1-h) x t_server = 0.5x2 + 0.5x100 = 51 ms
2. Speed-up vs no cache = 100/51 = 1.961x

**Answer: 51 ms**

**C11-08 (P355) - Caching and effective access time [Basic, UG core]**

A proxy cache answers hits in 5 ms; misses go to the server and take 500 ms. With hit ratio 0.5, what is the mean access time in ms?

*Solution*

1. EAT = h x t_cache + (1-h) x t_server = 0.5x5 + 0.5x500 = 252.5 ms
2. Speed-up vs no cache = 500/252.5 = 1.98x

**Answer: 252.5 ms**

**C11-09 (P356) - Caching and effective access time [Basic, UG core]**

A proxy cache answers hits in 1 ms; misses go to the server and take 500 ms. With hit ratio 0.9, what is the mean access time in ms?

*Solution*

1. EAT = h x t_cache + (1-h) x t_server = 0.9x1 + 0.1x500 = 50.9 ms
2. Speed-up vs no cache = 500/50.9 = 9.823x

**Answer: 50.9 ms**

**C11-10 (P357) - Caching and effective access time [Basic, UG core]**

A proxy cache answers hits in 2 ms; misses go to the server and take 100 ms. With hit ratio 0.95, what is the mean access time in ms?

*Solution*

1. EAT = h x t_cache + (1-h) x t_server = 0.95x2 + 0.05x100 = 6.9 ms
2. Speed-up vs no cache = 100/6.9 = 14.49x

**Answer: 6.9 ms**

**C11-11 (P358) - ACID properties [Basic, UG core]**

Which ACID property is described? 'Either all operations of a transaction take effect or none do (a transfer cannot debit without crediting).'

*Solution*

1. Atomicity. (Note: an in-memory dictionary does not give durability by itself; a write-ahead log or database such as SQLite does.)

**Answer: Atomicity**

**C11-12 (P359) - ACID properties [Basic, UG core]**

Which ACID property is described? 'Once a commit is acknowledged, the result survives a crash or power failure (it is on stable storage).'

*Solution*

1. Durability. (Note: an in-memory dictionary does not give durability by itself; a write-ahead log or database such as SQLite does.)

**Answer: Durability**

**C11-13 (P360) - ACID properties [Basic, UG core]**

Which ACID property is described? 'Concurrent transactions behave as if they ran one after another; partial results are not visible to others.'

*Solution*

1. Isolation. (Note: an in-memory dictionary does not give durability by itself; a write-ahead log or database such as SQLite does.)

**Answer: Isolation**

**C11-14 (P361) - ACID properties [Basic, UG core]**

Which ACID property is described? 'A transaction takes the database from one valid state to another, preserving constraints such as non-negative balances.'

*Solution*

1. Consistency. (Note: an in-memory dictionary does not give durability by itself; a write-ahead log or database such as SQLite does.)

**Answer: Consistency**

**C11-15 (P362) - Idempotent transactions with unique keys [Intermediate, UG core]**

A server stores each request's unique key with its first result. A repeated key with identical content returns the stored result without re-applying it; a repeated key with different content is rejected. Opening balance 1000. Requests in order (key, type, amount): (K2, deposit, 20); (K1, deposit, 20); (K3, deposit, 50); (K2, withdraw, 25); (K1, withdraw, 50); (K1, withdraw, 50); (K2, deposit, 20). What is the final balance?

*Solution*

1. K2 deposit 20: new key -> APPLIED, balance 1020
2. K1 deposit 20: new key -> APPLIED, balance 1040
3. K3 deposit 50: new key -> APPLIED, balance 1090
4. K2 withdraw 25: same key, different content -> REJECTED, balance 1090
5. K1 withdraw 50: same key, different content -> REJECTED, balance 1090
6. K1 withdraw 50: same key, different content -> REJECTED, balance 1090
7. K2 deposit 20: repeat of the same request -> replayed result, NOT applied again, balance 1090
8. Final balance = 1090

**Answer: 1090**

**C11-16 (P363) - Idempotent transactions with unique keys [Intermediate, UG core]**

A server stores each request's unique key with its first result. A repeated key with identical content returns the stored result without re-applying it; a repeated key with different content is rejected. Opening balance 1000. Requests in order (key, type, amount): (K3, withdraw, 40); (K3, withdraw, 40); (K2, deposit, 10); (K3, withdraw, 10); (K2, deposit, 10); (K2, withdraw, 40); (K2, deposit, 10). What is the final balance?

*Solution*

1. K3 withdraw 40: new key -> APPLIED, balance 960
2. K3 withdraw 40: repeat of the same request -> replayed result, NOT applied again, balance 960
3. K2 deposit 10: new key -> APPLIED, balance 970
4. K3 withdraw 10: same key, different content -> REJECTED, balance 970
5. K2 deposit 10: repeat of the same request -> replayed result, NOT applied again, balance 970
6. K2 withdraw 40: same key, different content -> REJECTED, balance 970
7. K2 deposit 10: repeat of the same request -> replayed result, NOT applied again, balance 970
8. Final balance = 970

**Answer: 970**

**C11-17 (P364) - Idempotent transactions with unique keys [Intermediate, UG core]**

A server stores each request's unique key with its first result. A repeated key with identical content returns the stored result without re-applying it; a repeated key with different content is rejected. Opening balance 500. Requests in order (key, type, amount): (K4, withdraw, 50); (K1, withdraw, 50); (K1, withdraw, 50); (K4, withdraw, 50); (K4, withdraw, 50); (K3, withdraw, 40); (K4, deposit, 75). What is the final balance?

*Solution*

1. K4 withdraw 50: new key -> APPLIED, balance 450
2. K1 withdraw 50: new key -> APPLIED, balance 400
3. K1 withdraw 50: repeat of the same request -> replayed result, NOT applied again, balance 400
4. K4 withdraw 50: repeat of the same request -> replayed result, NOT applied again, balance 400
5. K4 withdraw 50: repeat of the same request -> replayed result, NOT applied again, balance 400
6. K3 withdraw 40: new key -> APPLIED, balance 360
7. K4 deposit 75: same key, different content -> REJECTED, balance 360
8. Final balance = 360

**Answer: 360**

**C11-18 (P365) - Idempotent transactions with unique keys [Intermediate, UG core]**

A server stores each request's unique key with its first result. A repeated key with identical content returns the stored result without re-applying it; a repeated key with different content is rejected. Opening balance 2000. Requests in order (key, type, amount): (K3, deposit, 75); (K1, withdraw, 50); (K4, deposit, 75); (K3, deposit, 75); (K1, withdraw, 50); (K1, withdraw, 50); (K1, deposit, 25). What is the final balance?

*Solution*

1. K3 deposit 75: new key -> APPLIED, balance 2075
2. K1 withdraw 50: new key -> APPLIED, balance 2025
3. K4 deposit 75: new key -> APPLIED, balance 2100
4. K3 deposit 75: repeat of the same request -> replayed result, NOT applied again, balance 2100
5. K1 withdraw 50: repeat of the same request -> replayed result, NOT applied again, balance 2100
6. K1 withdraw 50: repeat of the same request -> replayed result, NOT applied again, balance 2100
7. K1 deposit 25: same key, different content -> REJECTED, balance 2100
8. Final balance = 2100

**Answer: 2100**

**C11-19 (P366) - Connection pool sizing [Intermediate, UG core]**

A server handles 400 requests/s and each request holds a database connection for 120 ms on average. By Little's law, how many pooled connections give 50 % headroom? (Round up.)

*Solution*

1. Mean busy connections = 400 x 120/1000 = 48
2. With headroom x1.5 = 72 -> 72

**Answer: 72**

**C11-20 (P367) - Connection pool sizing [Intermediate, UG core]**

A server handles 100 requests/s and each request holds a database connection for 120 ms on average. By Little's law, how many pooled connections give 20 % headroom? (Round up.)

*Solution*

1. Mean busy connections = 100 x 120/1000 = 12
2. With headroom x1.2 = 14.4 -> 15

**Answer: 15**

**C11-21 (P368) - Connection pool sizing [Intermediate, UG core]**

A server handles 50 requests/s and each request holds a database connection for 20 ms on average. By Little's law, how many pooled connections give 25 % headroom? (Round up.)

*Solution*

1. Mean busy connections = 50 x 20/1000 = 1
2. With headroom x1.25 = 1.25 -> 2

**Answer: 2**

**C11-22 (P369) - Connection pool sizing [Intermediate, UG core]**

A server handles 200 requests/s and each request holds a database connection for 50 ms on average. By Little's law, how many pooled connections give 20 % headroom? (Round up.)

*Solution*

1. Mean busy connections = 200 x 50/1000 = 10
2. With headroom x1.2 = 12 -> 12

**Answer: 12**

**C11-23 (P370) - Server response time (M/M/1) [Advanced, PG extension]**

A server handles 500 requests/s and receives Poisson arrivals at 300 requests/s (M/M/1 queue). What is the mean time in the system (queue + service) in milliseconds?

*Solution*

1. Utilisation rho = lambda/mu = 0.6
2. W = 1/(mu - lambda) = 1/(500 - 300) = 0.005 s = 5 ms
3. Mean number in system L = rho/(1-rho) = 1.5  (Little: L = lambda W)

**Answer: 5 ms**

**C11-24 (P371) - Server response time (M/M/1) [Advanced, PG extension]**

A server handles 50 requests/s and receives Poisson arrivals at 40 requests/s (M/M/1 queue). What is the mean time in the system (queue + service) in milliseconds?

*Solution*

1. Utilisation rho = lambda/mu = 0.8
2. W = 1/(mu - lambda) = 1/(50 - 40) = 0.1 s = 100 ms
3. Mean number in system L = rho/(1-rho) = 4  (Little: L = lambda W)

**Answer: 100 ms**

**C11-25 (P372) - Server response time (M/M/1) [Advanced, PG extension]**

A server handles 100 requests/s and receives Poisson arrivals at 50 requests/s (M/M/1 queue). What is the mean time in the system (queue + service) in milliseconds?

*Solution*

1. Utilisation rho = lambda/mu = 0.5
2. W = 1/(mu - lambda) = 1/(100 - 50) = 0.02 s = 20 ms
3. Mean number in system L = rho/(1-rho) = 1  (Little: L = lambda W)

**Answer: 20 ms**

**C11-26 (P373) - Server response time (M/M/1) [Advanced, PG extension]**

A server handles 50 requests/s and receives Poisson arrivals at 25 requests/s (M/M/1 queue). What is the mean time in the system (queue + service) in milliseconds?

*Solution*

1. Utilisation rho = lambda/mu = 0.5
2. W = 1/(mu - lambda) = 1/(50 - 25) = 0.04 s = 40 ms
3. Mean number in system L = rho/(1-rho) = 1  (Little: L = lambda W)

**Answer: 40 ms**

**C11-27 (P374) - Server response time (M/M/1) [Advanced, PG extension]**

A server handles 100 requests/s and receives Poisson arrivals at 70 requests/s (M/M/1 queue). What is the mean time in the system (queue + service) in milliseconds?

*Solution*

1. Utilisation rho = lambda/mu = 0.7
2. W = 1/(mu - lambda) = 1/(100 - 70) = 0.033333 s = 33.33 ms
3. Mean number in system L = rho/(1-rho) = 2.333  (Little: L = lambda W)

**Answer: 33.33 ms**

**C11-28 (P375) - Client-server vs peer-to-peer distribution [Advanced, PG extension]**

A server with 50 Mbit/s upload sends a 1 Gbit file to 100 peers. Each peer uploads at 5 Mbit/s and downloads at 20 Mbit/s. Using D_P2P = max(F/u_s, F/d_min, N F/(u_s + N u)), how many MINUTES does peer-to-peer distribution take? (The solution also gives the client-server time.)

*Solution*

1. F = 1000 Mbit
2. Client-server: max(N F/u_s, F/d_min) = max(2000, 50) = 2000 s = 33.33 min
3. P2P: max(20, 50, 181.8) = 181.8 s = 3.03 min

**Answer: 3.03 min**

**C11-29 (P376) - Client-server vs peer-to-peer distribution [Advanced, PG extension]**

A server with 50 Mbit/s upload sends a 8 Gbit file to 100 peers. Each peer uploads at 1 Mbit/s and downloads at 10 Mbit/s. Using D_P2P = max(F/u_s, F/d_min, N F/(u_s + N u)), how many MINUTES does peer-to-peer distribution take? (The solution also gives the client-server time.)

*Solution*

1. F = 8000 Mbit
2. Client-server: max(N F/u_s, F/d_min) = max(16000, 800) = 16000 s = 266.7 min
3. P2P: max(160, 800, 5333) = 5333 s = 88.89 min

**Answer: 88.89 min**

**C11-30 (P377) - Client-server vs peer-to-peer distribution [Advanced, PG extension]**

A server with 30 Mbit/s upload sends a 1 Gbit file to 300 peers. Each peer uploads at 2 Mbit/s and downloads at 5 Mbit/s. Using D_P2P = max(F/u_s, F/d_min, N F/(u_s + N u)), how many MINUTES does peer-to-peer distribution take? (The solution also gives the client-server time.)

*Solution*

1. F = 1000 Mbit
2. Client-server: max(N F/u_s, F/d_min) = max(10000, 200) = 10000 s = 166.7 min
3. P2P: max(33.33, 200, 476.2) = 476.2 s = 7.937 min

**Answer: 7.937 min**

**C11-31 (P378) - Client-server vs peer-to-peer distribution [Advanced, PG extension]**

A server with 30 Mbit/s upload sends a 1 Gbit file to 300 peers. Each peer uploads at 5 Mbit/s and downloads at 10 Mbit/s. Using D_P2P = max(F/u_s, F/d_min, N F/(u_s + N u)), how many MINUTES does peer-to-peer distribution take? (The solution also gives the client-server time.)

*Solution*

1. F = 1000 Mbit
2. Client-server: max(N F/u_s, F/d_min) = max(10000, 100) = 10000 s = 166.7 min
3. P2P: max(33.33, 100, 196.1) = 196.1 s = 3.268 min

**Answer: 3.268 min**

## Chapter 12: Network Operating Systems and Shared Services

**C12-01 (P379) - Unix permission notation [Basic, UG core]**

Give the three-digit octal mode for the permissions rwxrwxrwx (r=4, w=2, x=1).

*Solution*

1. Add r=4, w=2, x=1 per class: rwx=7, rwx=7, rwx=7

**Answer: 777**

**C12-02 (P380) - Unix permission notation [Basic, UG core]**

Give the three-digit octal mode for the permissions rw-rw-r-- (r=4, w=2, x=1).

*Solution*

1. Add r=4, w=2, x=1 per class: rw-=6, rw-=6, r--=4

**Answer: 664**

**C12-03 (P381) - Unix permission notation [Basic, UG core]**

Give the symbolic form (nine characters such as rwxr-xr-x) of the Unix mode 644.

*Solution*

1. 644: owner 6 = rw-, group 4 = r--, others 4 = r--

**Answer: rw-r--r--**

**C12-04 (P382) - Unix permission notation [Basic, UG core]**

Give the three-digit octal mode for the permissions rw-r--r-- (r=4, w=2, x=1).

*Solution*

1. Add r=4, w=2, x=1 per class: rw-=6, r--=4, r--=4

**Answer: 644**

**C12-05 (P383) - Network operating systems (historical and current) [Basic, UG core]**

Which historical network operating system popularised the IPX/SPX protocols and the NetWare Core Protocol (NCP)?

*Solution*

1. Answer: NetWare (these platforms are taught as history; current labs use maintained Linux/Windows Server)

**Answer: NetWare**

**C12-06 (P384) - Network operating systems (historical and current) [Basic, UG core]**

Which 1990s Microsoft server family introduced domain-based administration with NTFS and SMB file sharing (NT 3.x/4.0)?

*Solution*

1. Answer: Windows NT (these platforms are taught as history; current labs use maintained Linux/Windows Server)

**Answer: Windows NT**

**C12-07 (P385) - Network operating systems (historical and current) [Basic, UG core]**

Which IBM PC operating system was paired with LAN Server in the early 1990s?

*Solution*

1. Answer: OS/2 (these platforms are taught as history; current labs use maintained Linux/Windows Server)

**Answer: OS/2**

**C12-08 (P386) - Effective file access [Intermediate, UG core]**

A file has owner alice, group staff and mode 604. User bob belongs to groups ['staff', 'dev']. Unix applies only the FIRST matching class (owner, then group, then others). Can bob read the file? Answer yes or no.

*Solution*

1. bob matches class: group
2. Class bits = 000 -> ---
3. read needs bit 4: denied

**Answer: no**

**C12-09 (P387) - Effective file access [Intermediate, UG core]**

A file has owner alice, group staff and mode 604. User carol belongs to groups ['dev']. Unix applies only the FIRST matching class (owner, then group, then others). Can carol execute the file? Answer yes or no.

*Solution*

1. carol matches class: others
2. Class bits = 100 -> r--
3. execute needs bit 1: denied

**Answer: no**

**C12-10 (P388) - Effective file access [Intermediate, UG core]**

A file has owner alice, group staff and mode 604. User dave belongs to groups none. Unix applies only the FIRST matching class (owner, then group, then others). Can dave execute the file? Answer yes or no.

*Solution*

1. dave matches class: others
2. Class bits = 100 -> r--
3. execute needs bit 1: denied

**Answer: no**

**C12-11 (P389) - Effective file access [Intermediate, UG core]**

A file has owner alice, group staff and mode 444. User bob belongs to groups ['staff', 'dev']. Unix applies only the FIRST matching class (owner, then group, then others). Can bob write the file? Answer yes or no.

*Solution*

1. bob matches class: group
2. Class bits = 100 -> r--
3. write needs bit 2: denied

**Answer: no**

**C12-12 (P390) - umask [Intermediate, UG core]**

With umask 002, what mode does a newly created file get? (Default before masking: 666.) Give three octal digits.

*Solution*

1. mode = 666 AND NOT 002
2. 110110110 bit-by-bit cleared where umask has 1s -> 664
3. Symbolic: rw-rw-r--

**Answer: 664**

**C12-13 (P391) - umask [Intermediate, UG core]**

With umask 027, what mode does a newly created file get? (Default before masking: 666.) Give three octal digits.

*Solution*

1. mode = 666 AND NOT 027
2. 110110110 bit-by-bit cleared where umask has 1s -> 640
3. Symbolic: rw-r-----

**Answer: 640**

**C12-14 (P392) - umask [Intermediate, UG core]**

With umask 027, what mode does a newly created directory get? (Default before masking: 777.) Give three octal digits.

*Solution*

1. mode = 777 AND NOT 027
2. 111111111 bit-by-bit cleared where umask has 1s -> 750
3. Symbolic: rwxr-x---

**Answer: 750**

**C12-15 (P393) - umask [Intermediate, UG core]**

With umask 022, what mode does a newly created directory get? (Default before masking: 777.) Give three octal digits.

*Solution*

1. mode = 777 AND NOT 022
2. 111111111 bit-by-bit cleared where umask has 1s -> 755
3. Symbolic: rwxr-xr-x

**Answer: 755**

**C12-16 (P394) - Share + NTFS permissions [Intermediate, UG core]**

A folder is shared with share permission 'change' and its NTFS permission for the same user is 'read'. When the user connects over the network, the MOST RESTRICTIVE of the two applies. What is the effective access: read, change or full control?

*Solution*

1. min(change, read) = read
2. Local (console) access ignores the share and uses NTFS only.

**Answer: read**

**C12-17 (P395) - Share + NTFS permissions [Intermediate, UG core]**

A folder is shared with share permission 'change' and its NTFS permission for the same user is 'change'. When the user connects over the network, the MOST RESTRICTIVE of the two applies. What is the effective access: read, change or full control?

*Solution*

1. min(change, change) = change
2. Local (console) access ignores the share and uses NTFS only.

**Answer: change**

**C12-18 (P396) - Share + NTFS permissions [Intermediate, UG core]**

A folder is shared with share permission 'read' and its NTFS permission for the same user is 'read'. When the user connects over the network, the MOST RESTRICTIVE of the two applies. What is the effective access: read, change or full control?

*Solution*

1. min(read, read) = read
2. Local (console) access ignores the share and uses NTFS only.

**Answer: read**

**C12-19 (P397) - Share + NTFS permissions [Intermediate, UG core]**

A folder is shared with share permission 'read' and its NTFS permission for the same user is 'full control'. When the user connects over the network, the MOST RESTRICTIVE of the two applies. What is the effective access: read, change or full control?

*Solution*

1. min(read, full control) = read
2. Local (console) access ignores the share and uses NTFS only.

**Answer: read**

**C12-20 (P398) - Storage growth planning [Intermediate, UG core]**

A file server serves 200 users, each allocated 10 GB. Allocation demand grows 10 % per year (compound). How many TB (1 TB = 1000 GB) are needed after 5 years?

*Solution*

1. Today = 200 x 10 = 2000 GB
2. After 5 years = 2000 x (1 + 0.1)^5 = 3221 GB
3. = 3.221 TB

**Answer: 3.221 TB**

**C12-21 (P399) - Storage growth planning [Intermediate, UG core]**

A file server serves 200 users, each allocated 5 GB. Allocation demand grows 50 % per year (compound). How many TB (1 TB = 1000 GB) are needed after 5 years?

*Solution*

1. Today = 200 x 5 = 1000 GB
2. After 5 years = 1000 x (1 + 0.5)^5 = 7594 GB
3. = 7.594 TB

**Answer: 7.594 TB**

**C12-22 (P400) - Storage growth planning [Intermediate, UG core]**

A file server serves 500 users, each allocated 5 GB. Allocation demand grows 20 % per year (compound). How many TB (1 TB = 1000 GB) are needed after 4 years?

*Solution*

1. Today = 500 x 5 = 2500 GB
2. After 4 years = 2500 x (1 + 0.2)^4 = 5184 GB
3. = 5.184 TB

**Answer: 5.184 TB**

**C12-23 (P401) - Shared-storage utilisation [Intermediate, UG core]**

A shared file store needs 0.008 s of storage service per request and receives 60 requests/s. What is the utilisation of that single resource? (Give a decimal; 1.0 means saturated.)

*Solution*

1. Service rate mu = 1/0.008 = 125 /s
2. rho = lambda/mu = 60 x 0.008 = 0.48
3. Adding network bandwidth alone does not remove the storage demand.

**Answer: 0.48**

**C12-24 (P402) - Shared-storage utilisation [Intermediate, UG core]**

A shared file store needs 0.0125 s of storage service per request and receives 20 requests/s. What is the utilisation of that single resource? (Give a decimal; 1.0 means saturated.)

*Solution*

1. Service rate mu = 1/0.0125 = 80 /s
2. rho = lambda/mu = 20 x 0.0125 = 0.25
3. Adding network bandwidth alone does not remove the storage demand.

**Answer: 0.25**

**C12-25 (P403) - Shared-storage utilisation [Intermediate, UG core]**

A shared file store needs 0.02 s of storage service per request and receives 20 requests/s. What is the utilisation of that single resource? (Give a decimal; 1.0 means saturated.)

*Solution*

1. Service rate mu = 1/0.02 = 50 /s
2. rho = lambda/mu = 20 x 0.02 = 0.4
3. Adding network bandwidth alone does not remove the storage demand.

**Answer: 0.4**

**C12-26 (P404) - Users who can write a shared file [Intermediate, UG core]**

A file has owner alice, group staff and mode 660. Users and groups: alice in ['staff']; bob in ['staff', 'dev']; carol in ['dev']; dave in none; erin in ['staff']. Unix applies only the first matching class (owner, then group, then others). How many users can write the file?

*Solution*

1. alice: owner -> write
2. bob: group -> write
3. carol: others -> no write
4. dave: others -> no write
5. erin: group -> write
6. Writers = 3

**Answer: 3**

**C12-27 (P405) - Users who can write a shared file [Intermediate, UG core]**

A file has owner alice, group staff and mode 060. Users and groups: alice in ['staff']; bob in ['staff', 'dev']; carol in ['dev']; dave in none; erin in ['staff']. Unix applies only the first matching class (owner, then group, then others). How many users can write the file?

*Solution*

1. alice: owner -> no write
2. bob: group -> write
3. carol: others -> no write
4. dave: others -> no write
5. erin: group -> write
6. Writers = 2

**Answer: 2**

**C12-28 (P406) - Users who can write a shared file [Intermediate, UG core]**

A file has owner alice, group staff and mode 640. Users and groups: alice in ['staff']; bob in ['staff', 'dev']; carol in ['dev']; dave in none; erin in ['staff']. Unix applies only the first matching class (owner, then group, then others). How many users can write the file?

*Solution*

1. alice: owner -> write
2. bob: group -> no write
3. carol: others -> no write
4. dave: others -> no write
5. erin: group -> no write
6. Writers = 1

**Answer: 1**

## Chapter 13: Internet, Intranet Services and Network Programming

**C13-01 (P407) - Socket API calls [Basic, UG core]**

Which call blocks until a client connects and returns a NEW connected socket (TCP server)?

*Solution*

1. Answer: accept() - TCP server order: socket, bind, listen, accept, recv/send, close; client: socket, connect, send/recv, close

**Answer: accept**

**C13-02 (P408) - Socket API calls [Basic, UG core]**

Which call marks a TCP socket as passive so it can queue incoming connections?

*Solution*

1. Answer: listen() - TCP server order: socket, bind, listen, accept, recv/send, close; client: socket, connect, send/recv, close

**Answer: listen**

**C13-03 (P409) - Socket API calls [Basic, UG core]**

Which call assigns a local IP address and port to a socket?

*Solution*

1. Answer: bind() - TCP server order: socket, bind, listen, accept, recv/send, close; client: socket, connect, send/recv, close

**Answer: bind**

**C13-04 (P410) - Socket API calls [Basic, UG core]**

Which call does a TCP client use to start the three-way handshake?

*Solution*

1. Answer: connect() - TCP server order: socket, bind, listen, accept, recv/send, close; client: socket, connect, send/recv, close

**Answer: connect**

**C13-05 (P411) - HTTP status codes [Basic, UG core]**

Which HTTP status code means the resource was not found?

*Solution*

1. 404: the resource was not found

**Answer: 404**

**C13-06 (P412) - HTTP status codes [Basic, UG core]**

Which HTTP status code means the request succeeded?

*Solution*

1. 200: the request succeeded

**Answer: 200**

**C13-07 (P413) - HTTP status codes [Basic, UG core]**

Which HTTP status code means the service is temporarily unavailable?

*Solution*

1. 503: the service is temporarily unavailable

**Answer: 503**

**C13-08 (P414) - HTTP status codes [Basic, UG core]**

Which HTTP status code means the server hit an internal error?

*Solution*

1. 500: the server hit an internal error

**Answer: 500**

**C13-09 (P415) - E-mail attachment encoding [Basic, UG core]**

A mail server rejects messages larger than 25 MB. Attachments are Base64-encoded (4 output bytes for every 3 input bytes; ignore line breaks and headers). What is the largest raw attachment in MB that fits?

*Solution*

1. Encoded size = raw x 4/3 <= 25
2. raw <= 25 x 3/4 = 18.75 MB

**Answer: 18.75 MB**

**C13-10 (P416) - E-mail attachment encoding [Basic, UG core]**

A mail server rejects messages larger than 35 MB. Attachments are Base64-encoded (4 output bytes for every 3 input bytes; ignore line breaks and headers). What is the largest raw attachment in MB that fits?

*Solution*

1. Encoded size = raw x 4/3 <= 35
2. raw <= 35 x 3/4 = 26.25 MB

**Answer: 26.25 MB**

**C13-11 (P417) - E-mail attachment encoding [Basic, UG core]**

A mail server rejects messages larger than 50 MB. Attachments are Base64-encoded (4 output bytes for every 3 input bytes; ignore line breaks and headers). What is the largest raw attachment in MB that fits?

*Solution*

1. Encoded size = raw x 4/3 <= 50
2. raw <= 50 x 3/4 = 37.5 MB

**Answer: 37.5 MB**

**C13-12 (P418) - E-mail attachment encoding [Basic, UG core]**

A mail server rejects messages larger than 10 MB. Attachments are Base64-encoded (4 output bytes for every 3 input bytes; ignore line breaks and headers). What is the largest raw attachment in MB that fits?

*Solution*

1. Encoded size = raw x 4/3 <= 10
2. raw <= 10 x 3/4 = 7.5 MB

**Answer: 7.5 MB**

**C13-13 (P419) - Length-prefix framing (big-endian) [Basic, UG core]**

A four-byte big-endian length prefix reads 00 00 FF FF (hex). What payload length does it announce?

*Solution*

1. Weighted sum = 0x256^3 + 0x256^2 + 255x256^1 + 255x256^0 = 65535

**Answer: 65535**

**C13-14 (P420) - Length-prefix framing (big-endian) [Basic, UG core]**

Write the four-byte big-endian length prefix for a 65535-byte payload as hexadecimal bytes separated by spaces.

*Solution*

1. 65535 = 0xFFFF
2. Pad to four bytes: 00 00 FF FF
3. Validate the received length against the application limit before allocating memory.

**Answer: 00 00 FF FF**

**C13-15 (P421) - Length-prefix framing (big-endian) [Basic, UG core]**

Write the four-byte big-endian length prefix for a 1000-byte payload as hexadecimal bytes separated by spaces.

*Solution*

1. 1000 = 0x3E8
2. Pad to four bytes: 00 00 03 E8
3. Validate the received length against the application limit before allocating memory.

**Answer: 00 00 03 E8**

**C13-16 (P422) - HTTP fetch time: persistent vs non-persistent [Intermediate, UG core]**

A page has 5 objects of 500 kB each (1 kB = 1000 bytes) fetched over a 1 Mbit/s link with RTT 200 ms. Opening a TCP connection costs 1 RTT and each request/response costs 1 RTT plus transmission time. Ignoring all other delays, how long (ms) does a NON-persistent HTTP/1.0 client (one new connection per object, no parallelism) take?

*Solution*

1. Per-object transmission time T = 500x8000 / 1x10^6 = 4000 ms
2. Non-persistent: n x (2 RTT + T) = 5 x (2x200 + 4000) = 22000 ms
3. Persistent (no pipelining): 2 RTT + nT + (n-1) RTT = 21200 ms -> saves 800 ms

**Answer: 22000 ms**

**C13-17 (P423) - HTTP fetch time: persistent vs non-persistent [Intermediate, UG core]**

A page has 2 objects of 50 kB each (1 kB = 1000 bytes) fetched over a 1 Mbit/s link with RTT 50 ms. Opening a TCP connection costs 1 RTT and each request/response costs 1 RTT plus transmission time. Ignoring all other delays, how long (ms) does a NON-persistent HTTP/1.0 client (one new connection per object, no parallelism) take?

*Solution*

1. Per-object transmission time T = 50x8000 / 1x10^6 = 400 ms
2. Non-persistent: n x (2 RTT + T) = 2 x (2x50 + 400) = 1000 ms
3. Persistent (no pipelining): 2 RTT + nT + (n-1) RTT = 950 ms -> saves 50 ms

**Answer: 1000 ms**

**C13-18 (P424) - HTTP fetch time: persistent vs non-persistent [Intermediate, UG core]**

A page has 2 objects of 500 kB each (1 kB = 1000 bytes) fetched over a 10 Mbit/s link with RTT 200 ms. Opening a TCP connection costs 1 RTT and each request/response costs 1 RTT plus transmission time. Ignoring all other delays, how long (ms) does a NON-persistent HTTP/1.0 client (one new connection per object, no parallelism) take?

*Solution*

1. Per-object transmission time T = 500x8000 / 10x10^6 = 400 ms
2. Non-persistent: n x (2 RTT + T) = 2 x (2x200 + 400) = 1600 ms
3. Persistent (no pipelining): 2 RTT + nT + (n-1) RTT = 1400 ms -> saves 200 ms

**Answer: 1600 ms**

**C13-19 (P425) - HTTP fetch time: persistent vs non-persistent [Intermediate, UG core]**

A page has 10 objects of 100 kB each (1 kB = 1000 bytes) fetched over a 2 Mbit/s link with RTT 50 ms. Opening a TCP connection costs 1 RTT and each request/response costs 1 RTT plus transmission time. Ignoring all other delays, how long (ms) does a NON-persistent HTTP/1.0 client (one new connection per object, no parallelism) take?

*Solution*

1. Per-object transmission time T = 100x8000 / 2x10^6 = 400 ms
2. Non-persistent: n x (2 RTT + T) = 10 x (2x50 + 400) = 5000 ms
3. Persistent (no pipelining): 2 RTT + nT + (n-1) RTT = 4550 ms -> saves 450 ms

**Answer: 5000 ms**

**C13-20 (P426) - Web server bandwidth sizing [Intermediate, UG core]**

A site serves 50 requests/s with an average response of 20 kB (1 kB = 1000 bytes). Protocol overhead adds 5 %. What outgoing bandwidth in Mbit/s is needed?

*Solution*

1. Payload rate = 50 x 20x1000 x 8 = 8 Mbit/s
2. With overhead x 1.05 = 8.4 Mbit/s

**Answer: 8.4 Mbit/s**

**C13-21 (P427) - Web server bandwidth sizing [Intermediate, UG core]**

A site serves 250 requests/s with an average response of 100 kB (1 kB = 1000 bytes). Protocol overhead adds 15 %. What outgoing bandwidth in Mbit/s is needed?

*Solution*

1. Payload rate = 250 x 100x1000 x 8 = 200 Mbit/s
2. With overhead x 1.15 = 230 Mbit/s

**Answer: 230 Mbit/s**

**C13-22 (P428) - Web server bandwidth sizing [Intermediate, UG core]**

A site serves 50 requests/s with an average response of 20 kB (1 kB = 1000 bytes). Protocol overhead adds 10 %. What outgoing bandwidth in Mbit/s is needed?

*Solution*

1. Payload rate = 50 x 20x1000 x 8 = 8 Mbit/s
2. With overhead x 1.1 = 8.8 Mbit/s

**Answer: 8.8 Mbit/s**

**C13-23 (P429) - Web server bandwidth sizing [Intermediate, UG core]**

A site serves 100 requests/s with an average response of 20 kB (1 kB = 1000 bytes). Protocol overhead adds 10 %. What outgoing bandwidth in Mbit/s is needed?

*Solution*

1. Payload rate = 100 x 20x1000 x 8 = 16 Mbit/s
2. With overhead x 1.1 = 17.6 Mbit/s

**Answer: 17.6 Mbit/s**

**C13-24 (P430) - Tunnel overhead and MSS [Intermediate, UG core]**

A path carries traffic through VXLAN (outer IPv4/UDP/VXLAN), which adds 50 bytes inside a 1500-byte link MTU. Inner packets are IPv4 with a 20-byte IP header and 20-byte TCP header (no options). What is the largest TCP MSS that avoids fragmentation?

*Solution*

1. Inner MTU = 1500 - 50 = 1450
2. MSS = 1450 - 20 - 20 = 1410 bytes

**Answer: 1410**

**C13-25 (P431) - Tunnel overhead and MSS [Intermediate, UG core]**

A path carries traffic through GRE over IPv4, which adds 24 bytes inside a 1500-byte link MTU. Inner packets are IPv4 with a 20-byte IP header and 20-byte TCP header (no options). What is the largest TCP MSS that avoids fragmentation?

*Solution*

1. Inner MTU = 1500 - 24 = 1476
2. MSS = 1476 - 20 - 20 = 1436 bytes

**Answer: 1436**

**C13-26 (P432) - Tunnel overhead and MSS [Intermediate, UG core]**

A path carries traffic through an IPsec ESP tunnel (assumed overhead for this exercise), which adds 58 bytes inside a 1500-byte link MTU. Inner packets are IPv4 with a 20-byte IP header and 20-byte TCP header (no options). What is the largest TCP MSS that avoids fragmentation?

*Solution*

1. Inner MTU = 1500 - 58 = 1442
2. MSS = 1442 - 20 - 20 = 1402 bytes

**Answer: 1402**

**C13-27 (P433) - Tunnel overhead and MSS [Intermediate, UG core]**

A path carries traffic through IPv6-in-IPv4 (6in4), which adds 20 bytes inside a 1500-byte link MTU. Inner packets are IPv4 with a 20-byte IP header and 20-byte TCP header (no options). What is the largest TCP MSS that avoids fragmentation?

*Solution*

1. Inner MTU = 1500 - 20 = 1480
2. MSS = 1480 - 20 - 20 = 1440 bytes

**Answer: 1440**

**C13-28 (P434) - Records completed in a byte stream [Intermediate, UG core]**

A TCP byte stream carries length-prefixed records (4-byte prefix + payload) with payload lengths [10, 30, 20, 20, 20]. A receiver has read exactly the first 73 bytes of the stream. How many records are completely available?

*Solution*

1. Record sizes on the wire = [14, 34, 24, 24, 24] (total 120)
2. Cumulative ends: [14, 48, 72, 96, 120]
3. Records ending at or before byte 73: 3

**Answer: 3**

**C13-29 (P435) - Records completed in a byte stream [Intermediate, UG core]**

A TCP byte stream carries length-prefixed records (4-byte prefix + payload) with payload lengths [12, 40, 5, 5, 12]. A receiver has read exactly the first 36 bytes of the stream. How many records are completely available?

*Solution*

1. Record sizes on the wire = [16, 44, 9, 9, 16] (total 94)
2. Cumulative ends: [16, 60, 69, 78, 94]
3. Records ending at or before byte 36: 1

**Answer: 1**

**C13-30 (P436) - Records completed in a byte stream [Intermediate, UG core]**

A TCP byte stream carries length-prefixed records (4-byte prefix + payload) with payload lengths [30, 20, 30, 12]. A receiver has read exactly the first 101 bytes of the stream. How many records are completely available?

*Solution*

1. Record sizes on the wire = [34, 24, 34, 16] (total 108)
2. Cumulative ends: [34, 58, 92, 108]
3. Records ending at or before byte 101: 3

**Answer: 3**

## Chapter 14: System Administration, Security, Backup and Recovery

**C14-01 (P437) - Series availability [Basic, UG core]**

A service needs ALL of these components in series, with availabilities [0.999, 0.9995]. Find the expected downtime in hours per year (8760 h).

*Solution*

1. A_total = 0.999 x 0.9995 = 0.998501
2. Unavailability = 0.0014995
3. Downtime = 0.0014995 x 8760 = 13.14 h/year

**Answer: 13.14 h/year**

**C14-02 (P438) - Series availability [Basic, UG core]**

A service needs ALL of these components in series, with availabilities [0.995, 0.995, 0.9995]. Find the expected downtime in hours per year (8760 h).

*Solution*

1. A_total = 0.995 x 0.995 x 0.9995 = 0.98953
2. Unavailability = 0.01047
3. Downtime = 0.01047 x 8760 = 91.72 h/year

**Answer: 91.72 h/year**

**C14-03 (P439) - Series availability [Basic, UG core]**

A service needs ALL of these components in series, with availabilities [0.99, 0.999, 0.9995]. Find the expected downtime in hours per year (8760 h).

*Solution*

1. A_total = 0.99 x 0.999 x 0.9995 = 0.988515
2. Unavailability = 0.011485
3. Downtime = 0.011485 x 8760 = 100.6 h/year

**Answer: 100.6 h/year**

**C14-04 (P440) - Availability 'nines' [Basic, UG core]**

A service promises 99.5% availability. How many minutes of downtime per (365-day) year does that allow?

*Solution*

1. Unavailability = 0.005
2. 0.005 x 525,600 min = 2628 min = 43.8 h

**Answer: 2628 min**

**C14-05 (P441) - Availability 'nines' [Basic, UG core]**

A service promises 99.999% availability. How many minutes of downtime per (365-day) year does that allow?

*Solution*

1. Unavailability = 1e-05
2. 1e-05 x 525,600 min = 5.256 min = 0.0876 h

**Answer: 5.256 min**

**C14-06 (P442) - Availability 'nines' [Basic, UG core]**

A service promises 99.95% availability. How many minutes of downtime per (365-day) year does that allow?

*Solution*

1. Unavailability = 0.0005
2. 0.0005 x 525,600 min = 262.8 min = 4.38 h

**Answer: 262.8 min**

**C14-07 (P443) - RAID capacity [Basic, UG core]**

A RAID 0 array uses 8 disks of 2 TB each. What is the usable capacity in TB?

*Solution*

1. RAID 0 usable capacity: n x S
2. = 16 TB
3. Failure tolerance: none. RAID is not a backup.

**Answer: 16 TB**

**C14-08 (P444) - RAID capacity [Basic, UG core]**

A RAID 6 array uses 9 disks of 1 TB each. What is the usable capacity in TB?

*Solution*

1. RAID 6 usable capacity: (n-2) x S
2. = 7 TB
3. Failure tolerance: any 2 disks. RAID is not a backup.

**Answer: 7 TB**

**C14-09 (P445) - RAID capacity [Basic, UG core]**

A RAID 1 array uses 2 disks of 12 TB each. What is the usable capacity in TB?

*Solution*

1. RAID 1 usable capacity: S (mirror)
2. = 12 TB
3. Failure tolerance: 1 disk. RAID is not a backup.

**Answer: 12 TB**

**C14-10 (P446) - Hash digest length [Basic, UG core]**

How many hexadecimal characters are in a MD5 digest?

*Solution*

1. MD5 output = 128 bits
2. 1 hex character = 4 bits -> 128/4 = 32
3. Note: MD5 and SHA-1 have known collision attacks and should not be used for security.

**Answer: 32**

**C14-11 (P447) - Hash digest length [Basic, UG core]**

How many hexadecimal characters are in a SHA-256 digest?

*Solution*

1. SHA-256 output = 256 bits
2. 1 hex character = 4 bits -> 256/4 = 64

**Answer: 64**

**C14-12 (P448) - Integrity vs authentication [Basic, UG core]**

Which can reveal DELIBERATE tampering by an attacker who does not know the secret key: CRC-32 or HMAC-SHA-256?

*Solution*

1. Answer: HMAC-SHA-256. CRCs are linear and can be recomputed by anyone, so they do not authenticate a sender.

**Answer: HMAC-SHA-256**

**C14-13 (P449) - Integrity vs authentication [Basic, UG core]**

Which security property does a digital signature provide in addition to integrity: authenticity or availability?

*Solution*

1. Answer: authenticity. CRCs are linear and can be recomputed by anyone, so they do not authenticate a sender.

**Answer: authenticity**

**C14-14 (P450) - Mean data-loss exposure of periodic backups [Basic, UG core]**

Backups run every 6 h and a failure strikes at a uniformly random time. What is the mean data-loss exposure (age of the newest backup) in hours? (The worst case approaches 6 h.)

*Solution*

1. E[age] = (1/6) integral_0^6 u du = 6/2 = 3 h
2. Excludes failed backups and any recoverable logs.

**Answer: 3 h**

**C14-15 (P451) - Mean data-loss exposure of periodic backups [Basic, UG core]**

Backups run every 4 h and a failure strikes at a uniformly random time. What is the mean data-loss exposure (age of the newest backup) in hours? (The worst case approaches 4 h.)

*Solution*

1. E[age] = (1/4) integral_0^4 u du = 4/2 = 2 h
2. Excludes failed backups and any recoverable logs.

**Answer: 2 h**

**C14-16 (P452) - Parallel (redundant) availability [Intermediate, UG core]**

Redundant servers with availabilities [0.99, 0.98] are in parallel; the service works if at least one is up. Find the expected downtime in minutes per year (525,600 min).

*Solution*

1. Unavailability = 0.01 x 0.02 = 0.0002
2. A_total = 0.9998
3. Downtime = 0.0002 x 525600 = 105.1 min/year

**Answer: 105.1 min/year**

**C14-17 (P453) - Parallel (redundant) availability [Intermediate, UG core]**

Redundant servers with availabilities [0.99, 0.95] are in parallel; the service works if at least one is up. Find the expected downtime in minutes per year (525,600 min).

*Solution*

1. Unavailability = 0.01 x 0.05 = 0.0005
2. A_total = 0.9995
3. Downtime = 0.0005 x 525600 = 262.8 min/year

**Answer: 262.8 min/year**

**C14-18 (P454) - Parallel (redundant) availability [Intermediate, UG core]**

Redundant servers with availabilities [0.95, 0.95, 0.95] are in parallel; the service works if at least one is up. Find the expected downtime in minutes per year (525,600 min).

*Solution*

1. Unavailability = 0.05 x 0.05 x 0.05 = 0.000125
2. A_total = 0.999875
3. Downtime = 0.000125 x 525600 = 65.7 min/year

**Answer: 65.7 min/year**

**C14-19 (P455) - Incremental vs differential backup [Intermediate, UG core]**

A weekly scheme takes a full backup of 1000 GB on Sunday and a backup each day Monday to Saturday. Each day 2 GB of NEW data changes (different data each day). Incremental backups store only the changes since the previous backup; differential backups store all changes since Sunday's full backup. How many more GB per week do differentials use than incrementals?

*Solution*

1. Incremental week = 1000 + 6 x 2 = 1012 GB
2. Differential week = 1000 + 2(1+2+3+4+5+6) = 1000 + 21x2 = 1042 GB
3. Difference = 30 GB
4. Trade-off: a Saturday restore needs the full + 6 incrementals (slower, more media) versus the full + 1 differential.

**Answer: 30 GB**

**C14-20 (P456) - Incremental vs differential backup [Intermediate, UG core]**

A weekly scheme takes a full backup of 200 GB on Sunday and a backup each day Monday to Saturday. Each day 2 GB of NEW data changes (different data each day). Incremental backups store only the changes since the previous backup; differential backups store all changes since Sunday's full backup. How many more GB per week do differentials use than incrementals?

*Solution*

1. Incremental week = 200 + 6 x 2 = 212 GB
2. Differential week = 200 + 2(1+2+3+4+5+6) = 200 + 21x2 = 242 GB
3. Difference = 30 GB
4. Trade-off: a Saturday restore needs the full + 6 incrementals (slower, more media) versus the full + 1 differential.

**Answer: 30 GB**

**C14-21 (P457) - RPO and RTO [Intermediate, UG core]**

Backups run every 24 hours. After a failure, 500 GB must be restored at 200 MB/s (1 GB = 1000 MB) after 30 minutes of set-up. What is the recovery time (RTO component) in minutes? (The worst-case data-loss window, the RPO, is 24 hours.)

*Solution*

1. Restore time = 500x1000/200 = 2500 s = 41.67 min
2. RTO = 30 + 41.67 = 71.67 min
3. RPO (worst case) = 24 h
4. Matching file hashes after restore prove the bytes are right; they do not prove permissions, application consistency or that RPO/RTO targets were met.

**Answer: 71.67 min**

**C14-22 (P458) - RPO and RTO [Intermediate, UG core]**

Backups run every 12 hours. After a failure, 100 GB must be restored at 50 MB/s (1 GB = 1000 MB) after 10 minutes of set-up. What is the recovery time (RTO component) in minutes? (The worst-case data-loss window, the RPO, is 12 hours.)

*Solution*

1. Restore time = 100x1000/50 = 2000 s = 33.33 min
2. RTO = 10 + 33.33 = 43.33 min
3. RPO (worst case) = 12 h
4. Matching file hashes after restore prove the bytes are right; they do not prove permissions, application consistency or that RPO/RTO targets were met.

**Answer: 43.33 min**

**C14-23 (P459) - Brute-force search time [Intermediate, UG core]**

Passwords are 8 characters drawn uniformly from an alphabet of 10 symbols. An attacker tests 10,000,000,000 guesses per second. What is the AVERAGE time to find the password (half the key space), in seconds? (1 year = 365.25 days.)

*Solution*

1. Key space = 10^8 = 100,000,000
2. Average guesses = half = 50,000,000
3. Time = 50,000,000 / 10,000,000,000 = 0.005 s = 0.005 seconds

**Answer: 0.005 seconds**

**C14-24 (P460) - Brute-force search time [Intermediate, UG core]**

Passwords are 9 characters drawn uniformly from an alphabet of 10 symbols. An attacker tests 1,000,000,000 guesses per second. What is the AVERAGE time to find the password (half the key space), in seconds? (1 year = 365.25 days.)

*Solution*

1. Key space = 10^9 = 1,000,000,000
2. Average guesses = half = 500,000,000
3. Time = 500,000,000 / 1,000,000,000 = 0.5 s = 0.5 seconds

**Answer: 0.5 seconds**

**C14-25 (P461) - Firewall ACL evaluation [Intermediate, UG core]**

An ACL is evaluated top to bottom, first match wins, with an implicit 'deny' at the end. Rules: 1) deny tcp any -> port 80; 2) deny tcp 10.2.0.0/16 -> port 22; 3) deny tcp 10.1.0.0/16 -> port 23; 4) deny udp any -> port 53; 5) permit tcp 10.2.0.0/16 -> port 22. Packets (protocol, source, destination port): (udp, 10.9.9.9, 53); (tcp, 10.9.0.1, 443); (tcp, 10.9.0.1, 80); (tcp, 10.1.4.4, 23); (tcp, 10.2.3.3, 22); (tcp, 10.1.1.1, 22). How many packets are permitted?

*Solution*

1. udp from 10.9.9.9 to port 53: deny (rule 4)
2. tcp from 10.9.0.1 to port 443: deny (implicit deny (no rule matched))
3. tcp from 10.9.0.1 to port 80: deny (rule 1)
4. tcp from 10.1.4.4 to port 23: deny (rule 3)
5. tcp from 10.2.3.3 to port 22: deny (rule 2)
6. tcp from 10.1.1.1 to port 22: deny (implicit deny (no rule matched))
7. Permitted = 0

**Answer: 0**

**C14-26 (P462) - Firewall ACL evaluation [Intermediate, UG core]**

An ACL is evaluated top to bottom, first match wins, with an implicit 'deny' at the end. Rules: 1) permit tcp 10.1.0.0/16 -> port 80; 2) deny tcp 10.1.0.0/16 -> port 23; 3) permit udp 10.2.0.0/16 -> port 53; 4) permit tcp 10.2.0.0/16 -> port 22; 5) deny tcp 10.2.0.0/16 -> port 22. Packets (protocol, source, destination port): (udp, 10.9.9.9, 53); (tcp, 10.9.0.1, 443); (tcp, 10.9.0.1, 80); (tcp, 10.2.5.5, 80); (tcp, 10.1.4.4, 80); (tcp, 10.1.4.4, 23). How many packets are permitted?

*Solution*

1. udp from 10.9.9.9 to port 53: deny (implicit deny (no rule matched))
2. tcp from 10.9.0.1 to port 443: deny (implicit deny (no rule matched))
3. tcp from 10.9.0.1 to port 80: deny (implicit deny (no rule matched))
4. tcp from 10.2.5.5 to port 80: deny (implicit deny (no rule matched))
5. tcp from 10.1.4.4 to port 80: permit (rule 1)
6. tcp from 10.1.4.4 to port 23: deny (rule 2)
7. Permitted = 1

**Answer: 1**

**C14-27 (P463) - MTBF/MTTR availability [Intermediate, UG core]**

A path crosses devices in series with (MTBF h, MTTR h) = [(20000, 24), (100000, 4), (20000, 4), (50000, 24)]. Using A = MTBF/(MTBF+MTTR), what is the expected path downtime in hours per year (8760 h)?

*Solution*

1. A_i = 0.9988014, 0.99996, 0.9998, 0.9995202
2. A_path = product = 0.9980827
3. Downtime = (1 - 0.9980827) x 8760 = 16.8 h/year

**Answer: 16.8 h/year**

**C14-28 (P464) - MTBF/MTTR availability [Intermediate, UG core]**

A path crosses devices in series with (MTBF h, MTTR h) = [(100000, 24), (100000, 2), (20000, 2), (50000, 2)]. Using A = MTBF/(MTBF+MTTR), what is the expected path downtime in hours per year (8760 h)?

*Solution*

1. A_i = 0.9997601, 0.99998, 0.9999, 0.99996
2. A_path = product = 0.99960011
3. Downtime = (1 - 0.99960011) x 8760 = 3.503 h/year

**Answer: 3.503 h/year**

**C14-29 (P465) - RPO / RTO event check [Intermediate, UG core]**

Targets: RPO 30 min, RTO 120 min. Four recovery events give (backup age, restore duration) in minutes: [(15, 110), (90, 150), (60, 100), (30, 100)]. A target is met when the value is not greater than it. How many events miss at least one target?

*Solution*

1. Event 1: age 15 ok, restore 110 ok
2. Event 2: age 90 > RPO, restore 150 > RTO
3. Event 3: age 60 > RPO, restore 100 ok
4. Event 4: age 30 ok, restore 100 ok
5. Events failing at least one target: 2

**Answer: 2**

**C14-30 (P466) - RPO / RTO event check [Intermediate, UG core]**

Targets: RPO 30 min, RTO 120 min. Four recovery events give (backup age, restore duration) in minutes: [(30, 60), (30, 110), (30, 150), (30, 110)]. A target is met when the value is not greater than it. How many events miss at least one target?

*Solution*

1. Event 1: age 30 ok, restore 60 ok
2. Event 2: age 30 ok, restore 110 ok
3. Event 3: age 30 ok, restore 150 > RTO
4. Event 4: age 30 ok, restore 110 ok
5. Events failing at least one target: 1

**Answer: 1**

**C14-31 (P467) - Dual-stack policy gap [Intermediate, UG core]**

A policy intends to block students (VLAN 10) from management (VLAN 30). An IPv4 access list does this. No IPv6 list is attached. Flows (IP version, source VLAN, destination VLAN): [(4, 10, 30), (6, 10, 20), (6, 10, 30), (4, 20, 30)]. How many flows are permitted?

*Solution*

1. IPv4 VLAN 10->30: denied
2. IPv6 VLAN 10->20: permitted
3. IPv6 VLAN 10->30: permitted
4. IPv4 VLAN 20->30: permitted
5. Permitted = 3
6. An IPv4-only filter does not constrain IPv6 (and ND must still be allowed).

**Answer: 3**

**C14-32 (P468) - Dual-stack policy gap [Intermediate, UG core]**

A policy intends to block students (VLAN 10) from management (VLAN 30). An IPv4 access list does this. An equivalent IPv6 list is also attached. Flows (IP version, source VLAN, destination VLAN): [(4, 10, 30), (4, 20, 30), (6, 20, 30), (6, 10, 20)]. How many flows are permitted?

*Solution*

1. IPv4 VLAN 10->30: denied
2. IPv4 VLAN 20->30: permitted
3. IPv6 VLAN 20->30: permitted
4. IPv6 VLAN 10->20: permitted
5. Permitted = 3
6. An IPv4-only filter does not constrain IPv6 (and ND must still be allowed).

**Answer: 3**

**C14-33 (P469) - Merging outage intervals [Advanced, PG extension]**

During one day (1440 minutes) these outage windows (start, end minute) were logged by different monitors: [(616, 732), (617, 644), (389, 408), (969, 984), (894, 955)]. Overlapping reports describe the same outage. What is the total downtime in minutes?

*Solution*

1. Sorted: [(389, 408), (616, 732), (617, 644), (894, 955), (969, 984)]
2. Merged union: [(389, 408), (616, 732), (894, 955), (969, 984)]
3. Downtime = 211 min
4. Availability that day = 85.347 %  (adding raw lengths would give 238 min - double counting)

**Answer: 211 min**

**C14-34 (P470) - Merging outage intervals [Advanced, PG extension]**

During one day (1440 minutes) these outage windows (start, end minute) were logged by different monitors: [(1131, 1191), (91, 110), (529, 581), (208, 222), (585, 626), (520, 611)]. Overlapping reports describe the same outage. What is the total downtime in minutes?

*Solution*

1. Sorted: [(91, 110), (208, 222), (520, 611), (529, 581), (585, 626), (1131, 1191)]
2. Merged union: [(91, 110), (208, 222), (520, 626), (1131, 1191)]
3. Downtime = 199 min
4. Availability that day = 86.181 %  (adding raw lengths would give 277 min - double counting)

**Answer: 199 min**

**C14-35 (P471) - Toy RSA [Advanced, PG extension]**

Toy RSA: p = 17, q = 23, public exponent e = 3. Encrypt the message m = 163; give the ciphertext c = m^e mod n. (Educational only: real RSA uses 2048+ bit moduli with padding.)

*Solution*

1. n = 17x23 = 391; phi = (17-1)(23-1) = 352
2. Private d = e^-1 mod phi = 235 (check: 3x235 mod 352 = 1)
3. c = 163^3 mod 391 = 31
4. Decrypt check: 31^235 mod 391 = 163 = m

**Answer: 31**

**C14-36 (P472) - Toy RSA [Advanced, PG extension]**

Toy RSA: p = 31, q = 23, public exponent e = 7. Encrypt the message m = 399; give the ciphertext c = m^e mod n. (Educational only: real RSA uses 2048+ bit moduli with padding.)

*Solution*

1. n = 31x23 = 713; phi = (31-1)(23-1) = 660
2. Private d = e^-1 mod phi = 283 (check: 7x283 mod 660 = 1)
3. c = 399^7 mod 713 = 449
4. Decrypt check: 449^283 mod 713 = 399 = m

**Answer: 449**

## Chapter 15: Performance, Troubleshooting, Emerging Trends and Design Project

**C15-01 (P473) - Little's law [Basic, UG core]**

A router receives 1000 packets/s and each packet spends on average 5 ms in the router. By Little's law, what is the average number of packets in the router?

*Solution*

1. L = lambda W = 1000 x 5/1000 = 5 packets

**Answer: 5 packets**

**C15-02 (P474) - Little's law [Basic, UG core]**

A router receives 4000 packets/s and each packet spends on average 100 ms in the router. By Little's law, what is the average number of packets in the router?

*Solution*

1. L = lambda W = 4000 x 100/1000 = 400 packets

**Answer: 400 packets**

**C15-03 (P475) - Systematic troubleshooting [Basic, UG core]**

A technician observes that ping 127.0.0.1 fails. Which fault domain is the most likely first suspect? (Answer in a few words, e.g. DNS, routing, local link or addressing, local TCP/IP stack, application or firewall.)

*Solution*

1. The loopback test never leaves the host: fault is in the local TCP/IP stack or NIC driver.
2. Most likely: local TCP/IP stack

**Answer: local TCP/IP stack**

**C15-04 (P476) - Systematic troubleshooting [Basic, UG core]**

A technician observes that the gateway answers, but a remote IP address does not. Which fault domain is the most likely first suspect? (Answer in a few words, e.g. DNS, routing, local link or addressing, local TCP/IP stack, application or firewall.)

*Solution*

1. Local delivery works, so the problem is beyond the gateway: routes, NAT or the upstream link.
2. Most likely: routing

**Answer: routing**

**C15-05 (P477) - Reading traceroute [Basic, UG core]**

A traceroute shows these round-trip times (ms) per hop, hops 1..9: [2.1, 5.3, 116.2, 118.3, 120.7, 122.2, 122.7, 124.9, 126.8]. Which hop adds the largest increase in RTT over the previous hop? Give the hop number.

*Solution*

1. Increments: [2.1, 3.2, 110.9, 2.1, 2.4, 1.5, 0.5, 2.2, 1.9]
2. Largest at hop 3 - suspect the link between hop 2 and hop 3 (a long-haul or congested link)

**Answer: 3**

**C15-06 (P478) - Reading traceroute [Basic, UG core]**

A traceroute shows these round-trip times (ms) per hop, hops 1..6: [3.5, 5.5, 89.7, 90.8, 93.6, 96.6]. Which hop adds the largest increase in RTT over the previous hop? Give the hop number.

*Solution*

1. Increments: [3.5, 2.0, 84.2, 1.1, 2.8, 3.0]
2. Largest at hop 3 - suspect the link between hop 2 and hop 3 (a long-haul or congested link)

**Answer: 3**

**C15-07 (P479) - End-to-end latency budget [Basic, UG core]**

A voice call has one-way delay components (ms): {'codec': 10, 'access network': 10, 'core network': 80, 'jitter buffer': 60, 'propagation': 60}. A commonly used one-way target for interactive voice is 150 ms (ITU-T G.114 guidance). How many ms of margin remain (negative if over budget)?

*Solution*

1. Total = 220 ms
2. Margin = 150 - 220 = -70 ms

**Answer: -70 ms**

**C15-08 (P480) - End-to-end latency budget [Basic, UG core]**

A voice call has one-way delay components (ms): {'codec': 30, 'access network': 5, 'core network': 60, 'jitter buffer': 40, 'propagation': 90}. A commonly used one-way target for interactive voice is 150 ms (ITU-T G.114 guidance). How many ms of margin remain (negative if over budget)?

*Solution*

1. Total = 225 ms
2. Margin = 150 - 225 = -75 ms

**Answer: -75 ms**

**C15-09 (P481) - Project cost estimate [Basic, UG core]**

Hypothetical equipment list (unit price in USD x quantity): 48-port switch 600 x 3; router 500 x 2; access point 220 x 9; rack server 1500 x 3. Add 10 % contingency. What is the total in USD?

*Solution*

1. 48-port switch: 600 x 3 = 1800
2. router: 500 x 2 = 1000
3. access point: 220 x 9 = 1980
4. rack server: 1500 x 3 = 4500
5. Subtotal = 9280
6. Total with 10 % contingency = 10208 USD

**Answer: 10208 USD**

**C15-10 (P482) - Project cost estimate [Basic, UG core]**

Hypothetical equipment list (unit price in USD x quantity): 48-port switch 600 x 3; router 800 x 2; access point 150 x 3; rack server 1500 x 2. Add 10 % contingency. What is the total in USD?

*Solution*

1. 48-port switch: 600 x 3 = 1800
2. router: 800 x 2 = 1600
3. access point: 150 x 3 = 450
4. rack server: 1500 x 2 = 3000
5. Subtotal = 6850
6. Total with 10 % contingency = 7535 USD

**Answer: 7535 USD**

**C15-11 (P483) - Practical assessment arithmetic [Basic, UG core]**

The practical component is worth 20 marks and is the average of 6 lab scores. Each lab is scored 70 % report + 30 % demonstration. (report %, demo %) for the labs: [(78, 52), (89, 73), (54, 94), (60, 72), (51, 77), (56, 64)]. What is the practical mark out of 20?

*Solution*

1. Lab 1: 0.7x78 + 0.3x52 = 70.2 %
2. Lab 2: 0.7x89 + 0.3x73 = 84.2 %
3. Lab 3: 0.7x54 + 0.3x94 = 66 %
4. Lab 4: 0.7x60 + 0.3x72 = 63.6 %
5. Lab 5: 0.7x51 + 0.3x77 = 58.8 %
6. Lab 6: 0.7x56 + 0.3x64 = 58.4 %
7. Average = 66.87 %
8. Mark = 20 x 66.87/100 = 13.37

**Answer: 13.37**

**C15-12 (P484) - Practical assessment arithmetic [Basic, UG core]**

The practical component is worth 20 marks and is the average of 5 lab scores. Each lab is scored 70 % report + 30 % demonstration. (report %, demo %) for the labs: [(54, 66), (72, 79), (57, 96), (69, 42), (51, 89)]. What is the practical mark out of 20?

*Solution*

1. Lab 1: 0.7x54 + 0.3x66 = 57.6 %
2. Lab 2: 0.7x72 + 0.3x79 = 74.1 %
3. Lab 3: 0.7x57 + 0.3x96 = 68.7 %
4. Lab 4: 0.7x69 + 0.3x42 = 60.9 %
5. Lab 5: 0.7x51 + 0.3x89 = 62.4 %
6. Average = 64.74 %
7. Mark = 20 x 64.74/100 = 12.95

**Answer: 12.95**

**C15-13 (P485) - Goodput and missing fraction [Basic, UG core]**

A 25 MB (decimal) payload transfers in 10 s; separately a probe test sends 1000 datagrams and receives 980 unique ones. What is the payload goodput in Mbit/s? (The solution also gives the missing fraction.)

*Solution*

1. Goodput = 25x8/10 = 20 Mbit/s
2. Missing = (1000-980)/1000 = 2 % (a separate denominator; not automatically application data loss)

**Answer: 20 Mbit/s**

**C15-14 (P486) - Goodput and missing fraction [Basic, UG core]**

A 100 MB (decimal) payload transfers in 4 s; separately a probe test sends 2000 datagrams and receives 1980 unique ones. What is the payload goodput in Mbit/s? (The solution also gives the missing fraction.)

*Solution*

1. Goodput = 100x8/4 = 200 Mbit/s
2. Missing = (2000-1980)/2000 = 1 % (a separate denominator; not automatically application data loss)

**Answer: 200 Mbit/s**

**C15-15 (P487) - Sample standard deviation of trials [Basic, UG core]**

Trial results are [30, 21, 22, 18]. Find the mean and the sample standard deviation (n-1 denominator); give the standard deviation.

*Solution*

1. mean = 22.75
2. sum of squared deviations = 78.75
3. s = sqrt(SS/(n-1)) = 5.1235

**Answer: 5.1235**

**C15-16 (P488) - Sample standard deviation of trials [Basic, UG core]**

Trial results are [14, 8, 20]. Find the mean and the sample standard deviation (n-1 denominator); give the standard deviation.

*Solution*

1. mean = 14
2. sum of squared deviations = 72
3. s = sqrt(SS/(n-1)) = 6

**Answer: 6**

**C15-17 (P489) - Ping statistics and jitter [Intermediate, UG core]**

Ten pings returned RTTs (ms): [27.5, 30.2, 18.1, 18.2, 23.6, 24.1, 26.6, 'timeout', 35.5, 26.7]. Define jitter as the mean absolute difference between consecutive SUCCESSFUL replies. What is the jitter in ms?

*Solution*

1. Successful replies (9): [27.5, 30.2, 18.1, 18.2, 23.6, 24.1, 26.6, 35.5, 26.7]
2. Differences: 2.7, 12.1, 0.1, 5.4, 0.5, 2.5, 8.9, 8.8
3. Jitter = 5.125 ms
4. Loss = 1/10 = 10 %; mean RTT = 25.61 ms

**Answer: 5.125 ms**

**C15-18 (P490) - Ping statistics and jitter [Intermediate, UG core]**

Ten pings returned RTTs (ms): [19.7, 33.8, 38.2, 20.8, 39.8, 26.6, 38.0, 25.3, 29.9, 37.3]. Define jitter as the mean absolute difference between consecutive SUCCESSFUL replies. What is the jitter in ms?

*Solution*

1. Successful replies (10): [19.7, 33.8, 38.2, 20.8, 39.8, 26.6, 38.0, 25.3, 29.9, 37.3]
2. Differences: 14.1, 4.4, 17.4, 19.0, 13.2, 11.4, 12.7, 4.6, 7.4
3. Jitter = 11.58 ms
4. Loss = 0/10 = 0 %; mean RTT = 30.94 ms

**Answer: 11.58 ms**

**C15-19 (P491) - Probability of loss-free delivery [Intermediate, UG core]**

Each packet is lost independently with probability 0.02. What is the probability that ALL 1000 packets of a transfer arrive on the first attempt? Give a decimal.

*Solution*

1. P = (1-p)^N = 0.98^1000 = 1.683e-09
2. Expected packets lost = 20

**Answer: 1.683e-09**

**C15-20 (P492) - Probability of loss-free delivery [Intermediate, UG core]**

Each packet is lost independently with probability 0.05. What is the probability that ALL 500 packets of a transfer arrive on the first attempt? Give a decimal.

*Solution*

1. P = (1-p)^N = 0.95^500 = 7.2745e-12
2. Expected packets lost = 25

**Answer: 7.2745e-12**

**C15-21 (P493) - IoT duty-cycle battery life [Intermediate, UG core]**

An IoT node has a 1000 mAh battery, draws 40 mA when transmitting/active and 0.005 mA asleep, and is active 0.5 % of the time. Ignoring battery self-discharge, how many days will it run?

*Solution*

1. Average current = 40x0.005 + 0.005x0.995 = 0.20498 mA
2. Life = 1000/0.20498 = 4879 h = 203.3 days

**Answer: 203.3 days**

**C15-22 (P494) - IoT duty-cycle battery life [Intermediate, UG core]**

An IoT node has a 2000 mAh battery, draws 40 mA when transmitting/active and 0.005 mA asleep, and is active 2 % of the time. Ignoring battery self-discharge, how many days will it run?

*Solution*

1. Average current = 40x0.02 + 0.005x0.98 = 0.8049 mA
2. Life = 2000/0.8049 = 2485 h = 103.5 days

**Answer: 103.5 days**

**C15-23 (P495) - Queue length (M/M/1) [Advanced, PG extension]**

An M/M/1 router queue has utilisation rho = 0.7 and service rate 5000 packets/s. What is the mean number of packets WAITING (not counting the one in service)?

*Solution*

1. Lq = rho^2/(1 - rho) = 0.7^2/0.3 = 1.633
2. Mean in system L = rho/(1-rho) = 2.333
3. Mean waiting time Wq = Lq/lambda = 0.4667 ms

**Answer: 1.633 packets**

**C15-24 (P496) - Queue length (M/M/1) [Advanced, PG extension]**

An M/M/1 router queue has utilisation rho = 0.95 and service rate 1000 packets/s. What is the mean number of packets WAITING (not counting the one in service)?

*Solution*

1. Lq = rho^2/(1 - rho) = 0.95^2/0.05 = 18.05
2. Mean in system L = rho/(1-rho) = 19
3. Mean waiting time Wq = Lq/lambda = 19 ms

**Answer: 18.05 packets**

**C15-25 (P497) - Confidence interval for measured throughput [Advanced, PG extension]**

Repeated throughput tests (Mbit/s) gave [90.9, 91.0, 92.3, 93.9, 90.4, 94.9, 84.6, 86.4, 86.0, 89.3, 90.8]. Using the normal approximation (z = 1.96) and the sample standard deviation, what is the half-width of the 95 % confidence interval for the mean, in Mbit/s?

*Solution*

1. n = 11, mean = 90.045, sample s = 3.2513
2. half-width = 1.96 s/sqrt(n) = 1.921 Mbit/s
3. Interval = 88.124 to 91.967 Mbit/s (a t-value would be slightly wider for small n)

**Answer: 1.921 Mbit/s**

**C15-26 (P498) - Confidence interval for measured throughput [Advanced, PG extension]**

Repeated throughput tests (Mbit/s) gave [888.0, 992.0, 890.3, 951.5, 967.7, 974.1, 960.5, 966.4]. Using the normal approximation (z = 1.96) and the sample standard deviation, what is the half-width of the 95 % confidence interval for the mean, in Mbit/s?

*Solution*

1. n = 8, mean = 948.81, sample s = 38.612
2. half-width = 1.96 s/sqrt(n) = 26.76 Mbit/s
3. Interval = 922.06 to 975.57 Mbit/s (a t-value would be slightly wider for small n)

**Answer: 26.76 Mbit/s**

**C15-27 (P499) - Paired-difference confidence interval [Advanced, PG extension]**

Paired improvements (Mbit/s) from 6 trials are [0, 1, 5, 4, 5, 5]. Using t(0.975, 5) = 2.5706, what is the half-width of the 95 % confidence interval for the mean improvement?

*Solution*

1. mean = 3.333, sample SD = 2.2509
2. SE = s/sqrt(n) = 0.91894
3. half-width = 2.5706 x 0.91894 = 2.3622
4. Interval = [0.97111, 5.6956]; assumes independent, roughly normal differences (synthetic data)

**Answer: 2.3622**

**C15-28 (P500) - Paired-difference confidence interval [Advanced, PG extension]**

Paired improvements (Mbit/s) from 6 trials are [0, 5, 1, 1, 0, -1]. Using t(0.975, 5) = 2.5706, what is the half-width of the 95 % confidence interval for the mean improvement?

*Solution*

1. mean = 1, sample SD = 2.0976
2. SE = s/sqrt(n) = 0.85635
3. half-width = 2.5706 x 0.85635 = 2.2013
4. Interval = [-1.2013, 3.2013]; assumes independent, roughly normal differences (synthetic data)

**Answer: 2.2013**
