import os
import struct
from pathlib import Path

FOOTER_FORMAT = ">Q"  
FOOTER_SIZE = 8
CHUNK_SIZE = 65536  
MAX_CAPACITY = 1024 * 1024 * 1024  


def read_file_stream(file_path: Path):
    # Jadi di sini dia bakalan read file secara bertahap, tidak langsung satu file utuh
    with open(file_path, "rb") as f:
        while True:
            chunk = f.read(CHUNK_SIZE)
            if not chunk:
                break
            yield chunk


def validate_capacity(carrier_path: Path, payload_size: int):
    # Validate size dari payload agar tetap sesuai dengan R4 & R5
    is_valid = payload_size <= MAX_CAPACITY
    return is_valid, MAX_CAPACITY


def encode(carrier_path: Path, payload, output_path: Path, is_file: bool = False, progress_callback=None):
    # Hitung ukuran payload terlebih dahulu
    if is_file:
        payload_size = Path(payload).stat().st_size
    else:
        message_bytes = str(payload).encode("utf-8")
        payload_size = len(message_bytes)

    # Cek kapasitas dari payload nya
    is_valid, max_cap = validate_capacity(carrier_path, payload_size)
    if not is_valid:
        raise OverflowError(f"{payload_size}:{max_cap}")

    total_bytes = carrier_path.stat().st_size + payload_size + FOOTER_SIZE
    written = 0

    with open(output_path, "wb") as out:
        # 1. Copy file carrier
        for chunk in read_file_stream(carrier_path):
            out.write(chunk)
            written += len(chunk)
            if progress_callback:
                progress_callback(written, total_bytes)

        # 2. Write payload
        if is_file:
            for chunk in read_file_stream(Path(payload)):
                out.write(chunk)
                written += len(chunk)
                if progress_callback:
                    progress_callback(written, total_bytes)
        else:
            out.write(message_bytes)
            written += payload_size
            if progress_callback:
                progress_callback(written, total_bytes)

        out.write(struct.pack(FOOTER_FORMAT, payload_size))
        written += FOOTER_SIZE
        if progress_callback:
            progress_callback(written, total_bytes)


def decode(carrier_path: Path, output_path: Path, progress_callback=None):
    total_size = carrier_path.stat().st_size
    if total_size <= FOOTER_SIZE:
        raise ValueError("NO_DATA")

    with open(carrier_path, "rb") as f:
        f.seek(-FOOTER_SIZE, os.SEEK_END)
        raw_footer = f.read(FOOTER_SIZE)
        payload_size = struct.unpack(FOOTER_FORMAT, raw_footer)[0]

        # Validasi payload size
        max_payload = total_size - FOOTER_SIZE
        if payload_size == 0 or payload_size > max_payload or payload_size > MAX_CAPACITY:
            raise ValueError("NO_DATA")

        start_pos = max_payload - payload_size
        f.seek(start_pos, os.SEEK_SET)

        remaining = payload_size
        extracted = 0

        with open(output_path, "wb") as out:
            while remaining > 0:
                chunk = f.read(min(CHUNK_SIZE, remaining))
                if not chunk:
                    break

                out.write(chunk)
                remaining -= len(chunk)
                extracted += len(chunk)

                if progress_callback:
                    progress_callback(extracted, payload_size)

    return payload_size