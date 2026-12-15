import os
import base64
import struct
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

FOOTER_FORMAT = ">Q"  
FOOTER_SIZE = 8
IV_SIZE = 16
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
    # Validate size dari payload + IV agar tetap sesuai dengan R4 & R5
    is_valid = (payload_size + IV_SIZE) <= MAX_CAPACITY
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
        raise OverflowError(f"{payload_size + IV_SIZE}:{max_cap}")

    # Siapkan key dan mesin enkripsi AES
    raw_key = os.urandom(32)
    iv = os.urandom(IV_SIZE)
    cipher = Cipher(algorithms.AES(raw_key), modes.CTR(iv))
    encryptor = cipher.encryptor()

    embedded_size = IV_SIZE + payload_size
    total_bytes = carrier_path.stat().st_size + embedded_size + FOOTER_SIZE
    written = 0

    with open(output_path, "wb") as out:
        # 1. Copy file carrier
        for chunk in read_file_stream(carrier_path):
            out.write(chunk)
            written += len(chunk)
            if progress_callback:
                progress_callback(written, total_bytes)

        # 2. Write IV sebelum payload
        out.write(iv)
        written += IV_SIZE
        if progress_callback:
            progress_callback(written, total_bytes)

        # 3. Encrypt & Write payload
        if is_file:
            for chunk in read_file_stream(Path(payload)):
                encrypted_chunk = encryptor.update(chunk)
                out.write(encrypted_chunk)
                written += len(encrypted_chunk)
                if progress_callback:
                    progress_callback(written, total_bytes)
        else:
            encrypted_msg = encryptor.update(message_bytes)
            out.write(encrypted_msg)
            written += len(encrypted_msg)
            if progress_callback:
                progress_callback(written, total_bytes)

        out.write(encryptor.finalize())

        # 4. Write footer ukuran total sisipan
        out.write(struct.pack(FOOTER_FORMAT, embedded_size))
        written += FOOTER_SIZE
        if progress_callback:
            progress_callback(written, total_bytes)

    return base64.urlsafe_b64encode(raw_key).decode("utf-8")


def decode(carrier_path: Path, output_path: Path, key_str: str, progress_callback=None):
    total_size = carrier_path.stat().st_size
    if total_size <= FOOTER_SIZE + IV_SIZE:
        raise ValueError("NO_DATA")

    # Validasi dan ubah teks key ke bytes
    try:
        raw_key = base64.urlsafe_b64decode(key_str.encode("utf-8"))
        if len(raw_key) != 32:
            raise ValueError("INVALID_KEY")
    except Exception:
        raise ValueError("INVALID_KEY")

    with open(carrier_path, "rb") as f:
        f.seek(-FOOTER_SIZE, os.SEEK_END)
        raw_footer = f.read(FOOTER_SIZE)
        embedded_size = struct.unpack(FOOTER_FORMAT, raw_footer)[0]

        max_payload = total_size - FOOTER_SIZE
        if embedded_size <= IV_SIZE or embedded_size > max_payload or embedded_size > MAX_CAPACITY:
            raise ValueError("NO_DATA")

        start_pos = max_payload - embedded_size
        f.seek(start_pos, os.SEEK_SET)
        iv = f.read(IV_SIZE)

        cipher = Cipher(algorithms.AES(raw_key), modes.CTR(iv))
        decryptor = cipher.decryptor()

        payload_size = embedded_size - IV_SIZE
        remaining = payload_size
        extracted = 0

        with open(output_path, "wb") as out:
            while remaining > 0:
                chunk = f.read(min(CHUNK_SIZE, remaining))
                if not chunk:
                    break

                decrypted_chunk = decryptor.update(chunk)
                out.write(decrypted_chunk)

                remaining -= len(chunk)
                extracted += len(chunk)

                if progress_callback:
                    progress_callback(extracted, payload_size)

            out.write(decryptor.finalize())

    return payload_size