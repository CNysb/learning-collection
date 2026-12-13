import socket


HOST, PORT = "127.0.0.1", 8080


def handle(conn: socket.socket) -> None:
    data = b""
    while b"\r\n\r\n" not in data:
        chunk = conn.recv(4096)
        if not chunk:
            return
        data += chunk

    request = data.decode("utf-8")
    print(f"Received request:\n{request}")
    print(f"Request line: {request.splitlines()[0]}")
    print(f"Headers: {request.splitlines()[1:]}")

    request_body = b"Hello, World!"
    content_length = len(request_body)
    conn.sendall(
        f"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: {content_length}\r\nConnection: close\r\n\r\n".encode(
            "utf-8"
        )
        + request_body
    )

    # decode 并打印原始请求,看清request line和headers

    # 解析第一行,拿到method和path
    # 构造body, 并计算content length
    # 拼出完整响应
    # 发送


def main() -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((HOST, PORT))
        srv.listen(5)
        print(f"Listening on {HOST}:{PORT}...")
        while True:
            conn, addr = srv.accept()
            print(f"Connection from {addr}")
            with conn:
                handle(conn)


if __name__ == "__main__":
    main()
