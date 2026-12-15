# 04. Design

From the requirements and use cases defined earlier, we designed the CLI commands and code structure for StayGold as follows.

## Commands

| Command | What it does | Example |
| :--- | :--- | :--- |
| `encode <carrier_path> -m <message> <output_path>` | Embed a text message into a carrier file | `encode img.png -m "secret" out.png` |
| `encode <carrier_path> -f <payload_path> <output_path>` | Embed a payload file into a carrier file | `encode img.png -f data.txt out.png` |
| `decode <carrier_path> <output_path>` | Extract hidden data from a carrier file | `decode out.png extracted.txt` |

## Code Structure


| Function | Job | Req |
| :--- | :--- | :--- |
| `encode()` | Embed hidden message or payload file into the carrier | R1 |
| `decode()` | Extract hidden payload from the carrier file | R2 |
| `validate_capacity()` | Check if payload fits inside carrier without corrupting file structure | R3 |
| `read_file_stream()` | Read carrier/payload in chunks to stay under 256 MiB RAM and < 3s | R4, R5 |
| `print_status()` | Display progress, success confirmation, or error messages | R6 |
