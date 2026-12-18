#!/usr/bin/env python3
"""Read-only IPv4 WAN diagnosis; observations are not proof of ISP fault."""
import argparse, concurrent.futures, ipaddress, json, re, socket, subprocess, time

def command(args, timeout=4):
    try:
        return subprocess.run(args, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired):
        return None

def route(target, router):
    r = command(["ip", "-4", "route", "get", target])
    return bool(r and r.returncode == 0 and re.search(r"\bvia\s+" + re.escape(router) + r"\b", r.stdout))

def ping(router):
    r = command(["ping", "-n", "-c", "1", "-W", "1", router])
    return bool(r and r.returncode == 0)

def trace(target):
    r = command(["traceroute", "-n", "-m", "2", "-q", "1", "-w", "1", target])
    result = {}
    if r:
        for line in r.stdout.splitlines():
            m = re.match(r"^\s*([12])\s+(\d+\.\d+\.\d+\.\d+)\s+", line)
            if m:
                result[int(m[1])] = m[2]
    return result

def tcp(target, port):
    start = time.monotonic()
    try:
        with socket.create_connection((target, port), timeout=2):
            return {"ok": True, "ms": round((time.monotonic()-start)*1000, 1)}
    except OSError:
        return {"ok": False, "ms": None}

def dns(host):
    r = command(["getent", "ahostsv4", host])
    return None if r is None else r.returncode == 0 and bool(r.stdout.strip())

def classify(router, upstream, routed, ping_ok, hops, probes, failures, dns_ok):
    if not routed:
        return {"router":"UNKNOWN","upstream":"UNKNOWN","internet":"UNKNOWN","dns":"UNKNOWN",
                "diagnosis":"Expected IPv4 route not confirmed; check routing or VPN."}
    online = any(p["ok"] for p in probes)
    gateway_seen = upstream is not None and any(h.get(2) == upstream for h in hops)
    local_seen = ping_ok or any(h.get(1) == router for h in hops)
    local = "ONLINE" if local_seen or gateway_seen or online else "UNREACHABLE" if failures >= 2 else "CHECKING"
    gateway = "ONLINE" if gateway_seen else "UNCONFIRMED" if online or upstream is None else "UNREACHABLE" if local_seen and failures >= 2 else "UNKNOWN"
    internet = "ONLINE" if online else "PROBES_FAILED" if failures >= 2 else "CHECKING"
    dns_status = "ONLINE" if dns_ok is True else "LOOKUP_FAILED" if dns_ok is False else "UNKNOWN"
    if online and dns_ok is False:
        hint = "IP connectivity works; system name resolution failed."
    elif online:
        hint = "At least one TCP probe succeeded; upstream hop may ignore traceroute."
    elif failures < 2:
        hint = "One failed sample; confirmation required."
    elif not local_seen and not gateway_seen:
        hint = "Local router and external probes did not respond; inspect LAN, power and routing."
    elif gateway_seen:
        hint = "Both hops respond, external probes fail; investigate upstream connectivity or filtering."
    else:
        hint = "Local router responds, upstream unconfirmed; inspect WAN, modem and provider."
    return {"router":local,"upstream":gateway,"internet":internet,"dns":dns_status,"diagnosis":hint}

def sample(router, upstream, targets, port, hostname):
    routed = all(route(t, router) for t in targets)
    if not routed:
        return classify(router, upstream, False, False, [], [], 0, None)
    failures = 0
    for attempt in range(2):
        with concurrent.futures.ThreadPoolExecutor(max_workers=1+2*len(targets)) as pool:
            p = pool.submit(ping, router)
            hs = [pool.submit(trace, t) for t in targets]
            ts = [pool.submit(tcp, t, port) for t in targets]
            probes = [f.result() for f in ts]
            hops = [f.result() for f in hs]
            local = p.result()
        if any(x["ok"] for x in probes):
            failures = 0
            break
        failures += 1
        if attempt == 0:
            time.sleep(1)
    result = classify(router, upstream, routed, local, hops, probes, failures, dns(hostname))
    result["samples_failed"] = failures
    result["tcp_probes"] = dict(zip(targets, probes))
    return result

def ipv4(s):
    try:
        return str(ipaddress.IPv4Address(s))
    except ValueError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from exc

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--router", required=True, type=ipv4, help="Expected local IPv4 gateway")
    parser.add_argument("--upstream", type=ipv4, help="Optional expected second hop (modem)")
    parser.add_argument("--target", action="append", type=ipv4, help="External TCP probe IP; repeat for multiple targets")
    parser.add_argument("--port", type=int, default=443)
    parser.add_argument("--dns-name", default="example.com")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    targets = list(dict.fromkeys(args.target or ["1.1.1.1","8.8.8.8"]))
    if not 1 <= args.port <= 65535 or len(targets)>4 or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.-]{0,252}", args.dns_name):
        parser.error("Invalid port, target count or DNS name")
    result = sample(args.router,args.upstream,targets,args.port,args.dns_name)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("RGL WAN Doctor")
        for key in ("router","upstream","internet","dns"):
            print(f"{key:10s} {result[key]}")
        print(result["diagnosis"])
    return 0 if result["internet"] == "ONLINE" else 2 if result["internet"] == "PROBES_FAILED" else 3

if __name__ == "__main__":
    raise SystemExit(main())
