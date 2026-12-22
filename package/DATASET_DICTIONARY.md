# Chapter dataset dictionary

All records are synthetic. Each CSV has a header. The JSON manifest preserves exact field names, units and provenance. Identifiers and coded strings should remain text.

## Chapter 1: Departmental telemetry aggregation

File: `datasets/ch01_traffic.csv`. Rows: 30.

Compute per-source payload and overhead rates, total offered rate and a 25 percent margin. Compare a simultaneous burst with the average requirement.

Fields: `source_id`, `payload_bytes`, `overhead_bytes`, `period_s`.

Units: {"payload_bytes": "bytes", "overhead_bytes": "bytes", "period_s": "seconds"}.

Method: inspect the input, calculate one row by hand, run the supplied analysis, compare actual results, then alter one assumption in a saved copy. Record the effect and its explanation.

Postgraduate extension: Derive an average-rate and worst-burst bound for heterogeneous periodic sensors.

## Chapter 2: Comparing channel conditions

File: `datasets/ch02_channel.csv`. Rows: 6.

Convert every SNR from dB, compute AWGN bounds and compare raw M-state proposals with the appropriate theoretical limits.

Fields: `channel_id`, `bandwidth_hz`, `snr_db`, `states`.

Units: {"bandwidth_hz": "hertz", "snr_db": "decibels", "states": "dimensionless"}.

Method: inspect the input, calculate one row by hand, run the supplied analysis, compare actual results, then alter one assumption in a saved copy. Record the effect and its explanation.

Postgraduate extension: Derive the SNR necessary for a target spectral efficiency of 6 bits/s/Hz.

## Chapter 3: Framing overhead experiment

File: `datasets/ch03_uart.csv`. Rows: 12.

Compute useful rate with and without the supplied idle gap and separate per-character overhead from elapsed idle time.

Fields: `format`, `line_bps`, `data_bits`, `start_bits`, `parity_bits`, `stop_bits`, `idle_us`.

Units: {"line_bps": "bits per second", "idle_us": "microseconds"}.

Method: inspect the input, calculate one row by hand, run the supplied analysis, compare actual results, then alter one assumption in a saved copy. Record the effect and its explanation.

Postgraduate extension: Derive UART goodput including parity, stop bits and a variable idle interval.

## Chapter 4: Packet size and overhead accounting

File: `datasets/ch04_packets.csv`. Rows: 6.

Reconstruct defined packet sizes, compare efficiencies and identify which packets exceed the given MTU.

Fields: `packet_id`, `payload_bytes`, `ip_header_bytes`, `tcp_header_bytes`, `link_overhead_bytes`, `mtu_bytes`.

Units: {"all size fields": "bytes"}.

Method: inspect the input, calculate one row by hand, run the supplied analysis, compare actual results, then alter one assumption in a saved copy. Record the effect and its explanation.

Postgraduate extension: Derive fragmentation layout for a 3020-byte IPv4 datagram with 20-byte header and MTU 1000.

## Chapter 5: RTT estimator and window study

File: `datasets/ch05_rtt.csv`. Rows: 8.

Update SRTT and RTTVAR in the correct order, retain raw and lower-bounded RTO values and calculate a window-derived rate bound.

Fields: `sample_id`, `rtt_ms`, `window_bytes`, `clock_granularity_ms`.

Units: {"rtt_ms": "milliseconds", "window_bytes": "bytes", "clock_granularity_ms": "milliseconds"}.

Method: inspect the input, calculate one row by hand, run the supplied analysis, compare actual results, then alter one assumption in a saved copy. Record the effect and its explanation.

Postgraduate extension: Derive the flight-size requirement for 250 Mb/s and RTT 40 ms.

## Chapter 6: Error-pattern testing

File: `datasets/ch06_errors.csv`. Rows: 32.

For each original and corrupted CRC word, compare actual bit flips with receiver detection. Count valid, detected and any undetected cases without claiming universal proof.

Fields: `trial_id`, `data`, `generator`, `codeword`, `received`, `flipped_bits`, `remainder`.

Units: {"flipped_bits": "count"}.

Method: inspect the input, calculate one row by hand, run the supplied analysis, compare actual results, then alter one assumption in a saved copy. Record the effect and its explanation.

Postgraduate extension: Prove the unique-decoding bound from disjoint Hamming balls.

## Chapter 7: Empirical symbol coding

File: `datasets/ch07_symbols.csv`. Rows: 6.

Build a Huffman model from the supplied counts, compute H and L, include the stated metadata cost and verify exact decoding.

Fields: `symbol`, `count`, `raw_bits_per_symbol`, `metadata_bits`.

Units: {"count": "symbols", "metadata_bits": "bits"}.

Method: inspect the input, calculate one row by hand, run the supplied analysis, compare actual results, then alter one assumption in a saved copy. Record the effect and its explanation.

Postgraduate extension: Derive the header break-even rule including the strict integer boundary.

## Chapter 8: Switch learning and VLAN scope

File: `datasets/ch08_frames.csv`. Rows: 8.

Replay the source and destination events into a VLAN-scoped learning table and classify each action as known forwarding, flooding or same-port filtering.

Fields: `event`, `vlan`, `ingress`, `source`, `destination`.

Units: {"ingress": "logical port number"}.

Method: inspect the input, calculate one row by hand, run the supplied analysis, compare actual results, then alter one assumption in a saved copy. Record the effect and its explanation.

Postgraduate extension: Derive Ethernet efficiency with padding and compare short and long payloads.

## Chapter 9: Address-plan validation

File: `datasets/ch09_hosts.csv`. Rows: 5.

Check each host prefix, gateway membership and reserved addresses. Identify deliberately faulty rows and repair the plan without introducing duplicate addresses.

Fields: `host`, `address`, `prefix`, `gateway`.

Units: {"prefix": "bits"}.

Method: inspect the input, calculate one row by hand, run the supplied analysis, compare actual results, then alter one assumption in a saved copy. Record the effect and its explanation.

Postgraduate extension: Derive the smallest conventional IPv4 subnet for 125 hosts including a gateway.

## Chapter 10: Route selection before and after failure

File: `datasets/ch10_edges.csv`. Rows: 5.

Run shortest-path and synchronous distance-vector models, remove a specified edge, recompute reachability and contrast cost choice with hop-count choice.

Fields: `source`, `target`, `cost`, `delay_ms`, `active`.

Units: {"cost": "configured dimensionless weight", "delay_ms": "illustrative one-way milliseconds"}.

Method: inspect the input, calculate one row by hand, run the supplied analysis, compare actual results, then alter one assumption in a saved copy. Record the effect and its explanation.

Postgraduate extension: Derive the Bellman-Ford update and identify its information dependency.

## Chapter 11: Idempotent transaction replay

File: `datasets/ch11_requests.csv`. Rows: 6.

Replay repeated operation keys into a durable SQLite transaction with payload matching and uniqueness. Distinguish replayed results from new effects and rejected mismatched reuse.

Fields: `request`, `client`, `operation_key`, `amount_units`.

Units: {"amount_units": "exact integer teaching units"}.

Method: inspect the input, calculate one row by hand, run the supplied analysis, compare actual results, then alter one assumption in a saved copy. Record the effect and its explanation.

Postgraduate extension: Derive the conservation invariant for a transfer and identify missing safety conditions.

## Chapter 12: Permission and identity audit

File: `datasets/ch12_permissions.csv`. Rows: 6.

Decode modes and evaluate supplied read/traverse requests using the simplified owner/group/other model. List controls the model omits, such as ACLs and privileged capabilities.

Fields: `resource`, `mode_octal`, `owner`, `group`, `actor`, `member`, `operation`.

Units: {"mode_octal": "octal string; not decimal"}.

Method: inspect the input, calculate one row by hand, run the supplied analysis, compare actual results, then alter one assumption in a saved copy. Record the effect and its explanation.

Postgraduate extension: Derive permission-triplet extraction and test 0640.

## Chapter 13: HTTP response and framing analysis

File: `datasets/ch13_http.csv`. Rows: 6.

Calculate status categories and payload goodput, test record lengths in UTF-8 bytes and keep connection failures separate from received status responses.

Fields: `request`, `status`, `payload_bytes`, `elapsed_ms`, `transport_error`.

Units: {"payload_bytes": "bytes", "elapsed_ms": "milliseconds"}.

Method: inspect the input, calculate one row by hand, run the supplied analysis, compare actual results, then alter one assumption in a saved copy. Record the effect and its explanation.

Postgraduate extension: Derive four-byte big-endian encoding for 70000 and recover it.

## Chapter 14: Service outages and recovery evidence

File: `datasets/ch14_outages.csv`. Rows: 3.

Compute union downtime from start and end times, compare backup age and restoration duration with the stated RPO/RTO and identify cases that fail objectives.

Fields: `event`, `start_min`, `end_min`, `backup_age_min`, `restore_duration_min`, `rpo_target_min`, `rto_target_min`.

Units: {"all time fields": "minutes from common observation start or duration as named"}.

Method: inspect the input, calculate one row by hand, run the supplied analysis, compare actual results, then alter one assumption in a saved copy. Record the effect and its explanation.

Postgraduate extension: Derive availability from overlapping outage intervals.

## Chapter 15: Paired topology performance comparison

File: `datasets/ch15_trials.csv`. Rows: 5.

Compute descriptive results and paired differences for the synthetic trial data, report the mean interval assumptions and identify the independent trial as the experimental unit.

Fields: `trial`, `topology_A_mbps`, `topology_B_mbps`, `load_percent`.

Units: {"throughput fields": "megabits per second", "load_percent": "percent"}.

Method: inspect the input, calculate one row by hand, run the supplied analysis, compare actual results, then alter one assumption in a saved copy. Record the effect and its explanation.

Postgraduate extension: Derive the n−1 sample-variance denominator and explain its limitation.
