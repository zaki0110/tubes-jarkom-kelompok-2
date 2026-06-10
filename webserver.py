import socket
import threading
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

TCP_PORT = 8000
UDP_PORT = 9000

HOST = "0.0.0.0"

CONTENT_TYPES = {
    ".html": "text/html",
    ".css": "text/css",
    ".js": "application/javascript",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif": "image/gif",
    ".svg": "image/svg+xml",
    ".mp4": "video/mp4",
    ".ico": "image/x-icon",
}


def log(client_ip, path, status):
    print(
        f"[{datetime.now().strftime('%H:%M:%S')}] "
        f"{client_ip} -> {path} [{status}]"
    )


def content_type(filename):
    _, ext = os.path.splitext(filename)
    return CONTENT_TYPES.get(ext.lower(), "application/octet-stream")

def load_error_page(file):
    with open(file, "rb") as f:
        return f.read()

def build_response(filename):
    try:
        # with open(filename, "rb") as f:
        with os.path.isfile(filename, "rb") as f:
            content = f.read()

        header = (
            "HTTP/1.1 200 OK\r\n"
            f"Content-Type: {content_type(filename)}\r\n"
            f"Content-Length: {len(content)}\r\n\r\n"
        )

        return header.encode() + content, 200

    except FileNotFoundError:
        body = load_error_page(os.path.join(BASE_DIR, "templates", "status", "404.html"))
        header = (
            "HTTP/1.1 404 Not Found\r\n"
            "Content-Type:text/html\r\n"
            f"Content-Length:{len(body)}\r\n\r\n"
        )
        return header.encode() + body, 404

    except Exception:
        body = load_error_page(os.path.join(BASE_DIR, "templates", "status", "500.html"))
        header = (
            "HTTP/1.1 500 Internal Server Error\r\n"
            "Content-Type:text/html\r\n"
            f"Content-Length:{len(body)}\r\n\r\n"
        )
        return header.encode() + body, 500


def handle_http(conn, addr):

    try:

        request = conn.recv(4096).decode()

        if not request:
            return

        first_line = request.split("\r\n")[0]

        parts = first_line.split()

        if len(parts) != 3:
            conn.send(
                b"HTTP/1.1 400 Bad Request\r\n\r\n"
            )
            return

        method, path, version = parts

        if path == "/":
            path = "/index.html"

        filename = os.path.join(BASE_DIR, path[1:])

        if not os.path.exists(filename):
            alt = os.path.join(BASE_DIR, "templates", path[1:])
            if os.path.exists(alt):
                filename = alt

        
        response, status = build_response(filename)

        conn.sendall(response)

        log(addr[0], path, status)

    finally:
        conn.close()


def tcp_server():

    server = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    server.bind((HOST, TCP_PORT))

    server.listen(20)

    print(f"Web Server TCP : {TCP_PORT}")

    while True:

        conn, addr = server.accept()

        threading.Thread(
            target=handle_http,
            args=(conn, addr),
            daemon=True
        ).start()


def udp_server():

    udp = socket.socket(
        socket.AF_INET,
        socket.SOCK_DGRAM
    )

    udp.bind((HOST, UDP_PORT))

    print(f"UDP Echo : {UDP_PORT}")

    while True:

        data, addr = udp.recvfrom(2048)

        udp.sendto(data, addr)


threading.Thread(
    target=tcp_server,
    daemon=True
).start()

threading.Thread(
    target=udp_server,
    daemon=True
).start()

while True:
    pass