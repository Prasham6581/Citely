"""Exercise actual HTTP parsing over a socket pair, without opening a port."""
import json
import socket
from http.client import HTTPResponse
from server import make_server


def request(api, route="/", data=None, origin="http://127.0.0.1:9999"):
    method = "GET" if data is None else "POST"
    body = b"" if data is None else json.dumps(data).encode()
    head = (f"{method} {route} HTTP/1.1\r\nHost: 127.0.0.1:9999\r\n"
            f"Origin: {origin}\r\nContent-Type: application/json\r\n"
            f"Content-Length: {len(body)}\r\n\r\n")
    client, peer = socket.socketpair()
    with make_server(9999, api, bind=False) as server, client, peer:
        server.server_port = 9999
        client.sendall(head.encode() + body)
        server.finish_request(peer, ("127.0.0.1", 5000))
        peer.shutdown(socket.SHUT_WR)
        with HTTPResponse(client) as response:
            response.begin()
            payload = response.read()
            if data is not None:
                payload = json.loads(payload)
            return response.status, payload
