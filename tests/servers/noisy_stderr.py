"""This server writes more to stderr than a pipe buffer holds before it answers."""

import sys

from pygls.protocol import JsonRPCProtocol, default_converter
from pygls.server import JsonRPCServer

# With stderr=PIPE and no reader, asyncio buffers up to ~128 KiB on top of the
# 64 KiB pipe on Linux; a writer blocked between 256 KiB and 512 KiB when measured.
STDERR_BYTES = 1024 * 1024

server = JsonRPCServer(JsonRPCProtocol, default_converter)


@server.feature("get/answer")
def get_answer(*args):
    # bytes, so Windows does not turn "\n" into "\r\n" and change the size
    sys.stderr.buffer.write(b"x" * (STDERR_BYTES - 1) + b"\n")
    sys.stderr.buffer.flush()
    return dict(answer=42)


@server.feature("exit")
def exit(*args):
    sys.exit(0)


if __name__ == "__main__":
    server.start_io()
