import socket
import argparse
import time
import threading
import statistics

PROXY_IP = "127.0.0.1"
PROXY_PORT = 8080

SERVER_IP = "127.0.0.1"
UDP_PORT = 9000


def tcp_request(path="/index.html"):

    request = (
        f"GET {path} HTTP/1.1\r\n"
        "Host: proxy\r\n\r\n"
    )

    client = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    client.connect(
        (PROXY_IP, PROXY_PORT)
    )

    start = time.perf_counter()

    client.send(request.encode())

    response = b""

    while True:

        data = client.recv(4096)

        if not data:
            break

        response += data

    elapsed = (time.perf_counter() - start) * 1000

    print(response.decode(errors="ignore"))
    print(f"\nResponse Time: {elapsed:.2f} ms")

    client.close()


def udp_qos():

    sock = socket.socket(
        socket.AF_INET,
        socket.SOCK_DGRAM
    )

    sock.settimeout(1)

    rtts = []

    sent = 10
    received = 0
    total_bytes = 0

    for seq in range(sent):

        timestamp = time.time()

        payload = (
            f"Ping {seq} {timestamp}"
        )

        try:

            start = time.time()

            sock.sendto(
                payload.encode(),
                (SERVER_IP, UDP_PORT)
            )

            data, _ = sock.recvfrom(1024)

            end = time.time()

            rtt = (
                end - start
            ) * 1000

            rtts.append(rtt)

            total_bytes += len(data)

            received += 1

            print(
                f"Ping {seq}: {rtt:.2f} ms"
            )

        except:

            print(
                f"Ping {seq}: timeout"
            )

    loss = (
        (sent - received) / sent
    ) * 100

    duration = sum(rtts) / 1000

    throughput = (
        total_bytes / duration
    ) if duration > 0 else 0

    print("\n===== QoS =====")

    print(
        f"Min RTT : {min(rtts):.2f}"
    )

    print(
        f"Avg RTT : {statistics.mean(rtts):.2f}"
    )

    print(
        f"Max RTT : {max(rtts):.2f}"
    )

    print(
        f"Packet Loss : {loss:.2f}%"
    )

    if len(rtts) > 1:

        jitter = statistics.stdev(rtts)

        print(
            f"Jitter : {jitter:.2f}"
        )

    print(
        f"Throughput : {throughput:.2f} Bps"
    )


def concurrent_mode():

    paths = [
        "/index.html",
        "/implementation.html",
        "/osi.html",
        "/qos.html",
        "/tcpip.html"
    ]

    threads = []

    for p in paths:

        t = threading.Thread(
            target=tcp_request,
            args=(p,)
        )

        threads.append(t)

        t.start()

    for t in threads:
        t.join()


parser = argparse.ArgumentParser()

parser.add_argument(
    "--mode",
    choices=[
        "tcp",
        "udp",
        "concurrent"
    ],
    required=True
)

parser.add_argument(
    "--path",
    default="/index.html",
    help="Path to request in TCP mode (e.g. /implementation.html)"
)

args = parser.parse_args()

if args.mode == "tcp":
    tcp_request(args.path)

elif args.mode == "udp":
    udp_qos()

elif args.mode == "concurrent":
    concurrent_mode()