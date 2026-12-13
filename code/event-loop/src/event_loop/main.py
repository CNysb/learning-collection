import selectors
import socket

HOST, PORT = "127.0.0.1", 8080
sel = selectors.DefaultSelector()


def main() -> None:
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((HOST, PORT))
    srv.listen()
    srv.setblocking(False)
    sel.register(srv, selectors.EVENT_READ, None)
    print(f"Server listening on {HOST}:{PORT}")

    while True:
        for key, mask in sel.select():
            client_socket = key.fileobj
            if not isinstance(client_socket, socket.socket):
                continue
            if key.data is None:
                conn, addr = client_socket.accept()
                print(f"Accepted connection from {addr}")
                conn.setblocking(False)
                sel.register(conn, selectors.EVENT_READ, data="CONN")

            else:
                data = client_socket.recv(4096)
                if data:
                    print(f"Received data: {data.decode()}")
                    client_socket.sendall(data)
                else:
                    print(f"Closing connection to {key.fileobj}")
                    sel.unregister(client_socket)
                    client_socket.close()


if __name__ == "__main__":
    main()
