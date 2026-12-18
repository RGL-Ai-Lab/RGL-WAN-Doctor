![RGL WAN Doctor](docs/banner.svg)

# RGL WAN Doctor

**Know which layer to investigate before restarting your network.**

[Polski](README.pl.md) · [License](LICENSE) · [Tests](test_wan_doctor.py)

A small, read-only Linux diagnostic tool derived from the WAN monitoring logic used in RGL AI Lab. It checks the expected local gateway, the optional modem hop, independent TCP endpoints and system DNS resolution.

![Example diagnostic flow](docs/diagnostic.svg)

*Illustration of the diagnostic model, not a live network capture.*

## Quick start

Requirements: Linux, Python 3.9+, iproute2, iputils-ping, traceroute and getent (glibc). No Python packages or router credentials are required.

    git clone https://github.com/RGL-Ai-Lab/RGL-WAN-Doctor.git
    cd RGL-WAN-Doctor
    python3 wan_doctor.py --router 192.0.2.1 --upstream 192.0.2.2

Replace the documentation-only addresses with your actual gateways. Omit the upstream argument if unknown. By default the tool probes TCP port 443 on 1.1.1.1 and 8.8.8.8 and resolves example.com using the system resolver. Supply your own targets with repeated --target flags.

    python3 wan_doctor.py --router YOUR_GATEWAY --json

## What the results mean

| Status | Meaning |
| --- | --- |
| ONLINE | Positive evidence from the configured probe |
| UNCONFIRMED | Upstream hop not verified; connectivity may still work |
| CHECKING | Failure not yet confirmed |
| PROBES_FAILED | Both consecutive samples failed; not proof of an ISP outage |
| UNKNOWN | Required evidence missing |

Exit codes: 0 = at least one external TCP probe worked; 2 = repeated probe failure; 3 = unknown/checking. DNS is reported separately. Traceroute can be filtered; TCP reachability does not prove all internet services work. IPv4 only. This tool cannot definitively attribute a failure to the provider.

## Test

    python3 -m unittest -v

Version 0.1.0: ten deterministic tests; public edition tested on Linux. No router settings changed, no telemetry uploads, no automatic repair. Probes send ordinary network traffic to the selected targets.

## RGL Open Source

[GitHub profile](https://github.com/RGL-Ai-Lab) · [YouTube](https://www.youtube.com/channel/UCF1jxJh6JCfRQazdSQlh79g) · [Patronite](https://patronite.pl/retrogaminglab)

MIT · Free tools. Real solutions.
