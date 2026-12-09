"""Least-connections TCP proxy in front of several llama.cpp servers that share one GPU.

One llama.cpp server samples the next token of every slot on a single thread. On a 96 GB card that thread is the limit:
measured 2026-12-06 with 64 busy slots of Gemma 4 12B, the thread sat at 100% of a core and the GPU at about half load.
Several servers on the same card remove that limit. This proxy hands each new connection to the server with the fewest
open connections per slot; the runners open one connection per request, so every server gets as many requests as it
has slots. It changes nothing in a request or an answer.

  python lb.py 8100 127.0.0.1:8081:64 127.0.0.1:8082:64      # listen port, then host:port:slots per server
"""
import asyncio
import sys

BACKENDS = []
for spec in sys.argv[2:]:
    host, port, slots = spec.rsplit(":", 2)
    BACKENDS.append((host, int(port), int(slots)))
OPEN = {b: 0 for b in BACKENDS}


async def pipe(reader, writer):
    try:
        while True:
            data = await reader.read(1 << 16)
            if not data:
                break
            writer.write(data)
            await writer.drain()
    except Exception:  # noqa: BLE001  either side went away
        pass
    finally:
        try:
            writer.close()
        except Exception:  # noqa: BLE001
            pass


async def handle(client_r, client_w):
    # least loaded first; a server that refuses the connection is skipped
    for b in sorted(BACKENDS, key=lambda x: OPEN[x] / x[2]):
        try:
            back_r, back_w = await asyncio.open_connection(b[0], b[1])
        except OSError:
            continue
        OPEN[b] += 1
        try:
            await asyncio.gather(pipe(client_r, back_w), pipe(back_r, client_w))
        finally:
            OPEN[b] -= 1
        return
    client_w.close()


async def main():
    server = await asyncio.start_server(handle, "127.0.0.1", int(sys.argv[1]), backlog=1024)
    async with server:
        await server.serve_forever()


asyncio.run(main())
