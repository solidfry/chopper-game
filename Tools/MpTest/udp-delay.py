"""UDP relay that adds delay: python udp-delay.py LISTEN_PORT TARGET_PORT ROUND_TRIP_MS  (127.0.0.1 only)

Makes a local server as far away as an online one. Each client gets its own socket to the server. Half of the delay is
added in each direction; order is kept. Runs until it is killed. Used by local-match.ps1 (-DelayMs).
"""
import collections
import select
import socket
import sys
import time

listen_port, target_port, round_trip = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
one_way = round_trip / 2000.0
target = ("127.0.0.1", target_port)


def udp():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 1 << 20)
    if hasattr(socket, "SIO_UDP_CONNRESET"):
        s.ioctl(socket.SIO_UDP_CONNRESET, False)
    s.setblocking(False)
    return s


front = udp()
front.bind(("127.0.0.1", listen_port))
by_client, by_socket = {}, {}
queue = collections.deque()  # (due, socket, data, address): the same delay for all, so it stays sorted
print(f"relay {listen_port} -> {target_port}, +{round_trip} ms round trip", flush=True)

while True:
    now = time.perf_counter()
    while queue and queue[0][0] <= now:
        _, out, data, address = queue.popleft()
        try:
            out.sendto(data, address)
        except OSError:
            pass
    ready, _, _ = select.select([front, *by_socket], [], [], 0.0005 if queue else 0.05)
    due = time.perf_counter() + one_way
    for s in ready:
        while True:
            try:
                data, address = s.recvfrom(65535)
            except BlockingIOError:
                break
            except OSError:
                # Windows reports "port unreachable" here while the server is not up yet.
                break
            if s is front:
                if address not in by_client:
                    back = udp()
                    back.bind(("127.0.0.1", 0))
                    by_client[address], by_socket[back] = back, address
                queue.append((due, by_client[address], data, target))
            else:
                queue.append((due, front, data, by_socket[s]))
