"""Tool bridge: detect and communicate with Wireshark, GNS3, Dynamips, VPCS, ubridge, Docker and Packet Tracer, and read CPU
virtualization, RAM and free disk on Windows, macOS and Linux.

Design rules (see docs/SECURITY.md): no shell, fixed allow-listed commands, validated inputs, timeouts and output caps, files only in a
per-user sandbox, GNS3/console/hypervisor connections to loopback unless the administrator allow-lists hosts, every action audited.
Tool actions run on the machine hosting the app: CPE451_TOOL_MODE=local (default) lets any signed-in user use them in the Lab 0 section;
CPE451_TOOL_MODE=server (shared hosted server) limits actions to administrators."""
