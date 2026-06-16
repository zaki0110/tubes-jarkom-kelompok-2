import socket
import threading
import hashlib
import time

SERVER_IP = "192.168.18.248"
SERVER_PORT = 8000
PROXY_PORT = 8080

cache = {}
cache_lock = threading.Lock()


def cache_key(path):

    return hashlib.md5(path.encode()).hexdigest()


def send_error(client, code):

    if code == 502:
        page = "templates/status/502.html"

    elif code == 504:
        page = "templates/status/504.html"

    with open(page, "rb") as f:
        body = f.read() 
        
    status = {
        502: " Bad Gateway",
        504: " Gateway Timeout"
    }    

    header = (
        f"HTTP/1.1 {code}{status[code]}\r\n"
        "Content-Type:text/html\r\n"
        f"Content-Length:{len(body)}\r\n\r\n"
    )

    client.sendall(header.encode() + body)


def handle_client(client, addr):

    start = time.time()

    try:

        request = client.recv(4096)

        line = request.decode().split("\r\n")[0]

        method, path, version = line.split()

        key = cache_key(path)

        if key in cache:

            response = cache[key]

            client.sendall(response)

            print(
                f"[HIT] [{threading.current_thread().name}] {addr[0]} {path}"
            )

        else:

            server = socket.socket(
                socket.AF_INET,
                socket.SOCK_STREAM
            )

            server.settimeout(5)

            try:

                server.connect(
                    (SERVER_IP, SERVER_PORT)
                )

            except socket.timeout:

                send_error(
                    client,
                    504
                )
                return

            server.sendall(request)

            response = b""

            while True:

                data = server.recv(4096)

                if not data:
                    break

                response += data

            if b"200 OK" in response:
                with cache_lock:
                    cache[key] = response

            client.sendall(response)

            server.close()

            print(
                f"[MISS] [{threading.current_thread().name}] {addr[0]} {path}"
            )

    except:

        send_error(
            client,
            502
        )

    finally:

        elapsed = (
            time.time() - start
        ) * 1000

        print(
            f"Response Time = {elapsed:.2f} ms"
        )

        client.close()


def start_proxy():

    proxy = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    proxy.bind(("0.0.0.0", PROXY_PORT))

    proxy.listen(20)

    print(f"Proxy Port {PROXY_PORT}")

    while True:

        client, addr = proxy.accept()

        threading.Thread(
            target=handle_client,
            args=(client, addr),
            daemon=True
        ).start()


start_proxy()