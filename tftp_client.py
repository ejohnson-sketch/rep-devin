#!/usr/bin/env python3
"""
Simple TFTP client (RFC 1350)
Supports:
- Downloading a file from a TFTP server (RRQ)
- Uploading a file to a TFTP server (WRQ)

Usage:
  Download:
    python tftp_client.py get <server_ip> <remote_filename> <local_filename>

  Upload:
    python tftp_client.py put <server_ip> <local_filename> <remote_filename>
"""

import socket
import struct
import sys
import os

TFTP_PORT = 69
BLOCK_SIZE = 512
TIMEOUT = 5

OP_RRQ = 1
OP_WRQ = 2
OP_DATA = 3
OP_ACK = 4
OP_ERROR = 5

def send_rrq(sock, server, filename, mode="octet"):
    packet = struct.pack("!H", OP_RRQ) + filename.encode() + b"\0" + mode.encode() + b"\0"
    sock.sendto(packet, (server, TFTP_PORT))

def send_wrq(sock, server, filename, mode="octet"):
    packet = struct.pack("!H", OP_WRQ) + filename.encode() + b"\0" + mode.encode() + b"\0"
    sock.sendto(packet, (server, TFTP_PORT))

def send_ack(sock, addr, block):
    packet = struct.pack("!HH", OP_ACK, block)
    sock.sendto(packet, addr)

def send_data(sock, addr, block, data):
    packet = struct.pack("!HH", OP_DATA, block) + data
    sock.sendto(packet, addr)

def tftp_get(server, remote_file, local_file):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(TIMEOUT)

    send_rrq(sock, server, remote_file)

    expected_block = 1
    with open(local_file, "wb") as f:
        while True:
            data, addr = sock.recvfrom(4 + BLOCK_SIZE)
            opcode, block = struct.unpack("!HH", data[:4])

            if opcode == OP_DATA and block == expected_block:
                f.write(data[4:])
                send_ack(sock, addr, block)
                expected_block += 1
                if len(data[4:]) < BLOCK_SIZE:
                    break
            elif opcode == OP_ERROR:
                raise RuntimeError(data[4:].decode(errors="ignore"))

    sock.close()

def tftp_put(server, local_file, remote_file):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(TIMEOUT)

    send_wrq(sock, server, remote_file)

    block = 0
    data, addr = sock.recvfrom(4)
    opcode, _ = struct.unpack("!HH", data)

    if opcode != OP_ACK:
        raise RuntimeError("Did not receive ACK for WRQ")

    with open(local_file, "rb") as f:
        block = 1
        while True:
            chunk = f.read(BLOCK_SIZE)
            send_data(sock, addr, block, chunk)
            ack, _ = sock.recvfrom(4)
            op, ack_block = struct.unpack("!HH", ack)
            if op != OP_ACK or ack_block != block:
                raise RuntimeError("ACK error")
            if len(chunk) < BLOCK_SIZE:
                break
            block += 1

    sock.close()

if __name__ == "__main__":
    if len(sys.argv) != 5:
        print(__doc__)
        sys.exit(1)

    action = sys.argv[1].lower()
    server = sys.argv[2]

    if action == "get":
        tftp_get(server, sys.argv[3], sys.argv[4])
        print("Download completed")
    elif action == "put":
        tftp_put(server, sys.argv[3], sys.argv[4])
        print("Upload completed")
    else:
        print("Unknown action")
