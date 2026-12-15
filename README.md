# StayGold

**StayGold** is a lightweight command-line steganography tool written in Python. It hides secret text messages or files (up to 1 GiB) inside existing carrier files without corrupting them. The hidden data is encrypted with **AES-256-CTR** and processed in chunks, so memory use stays low.

## Members

| Name                     | NRP        |
|--------------------------|------------|
| Luke Otnielz Soegyartono | 5053261004 |
| Dean Satrio Arung Gesang | 5053261010 |

## How to use

### Prerequisites

You need:

* **Python 3.10 or newer**, because the code uses structural `match-case` statements
* **Three libraries:**

  ```bash
  pip install cryptography pathvalidate rich
  ```

### Running the application

Start the interactive shell from your terminal:

```bash
python src/app.py
```

### Available commands

* **Embed a text message:**

  ```shell
  encode <carrier_path> -m "<message>" <output_path>
  ```

  You can leave out `-m`, since message mode is the default:
  `encode <carrier_path> "<message>" <output_path>`

* **Embed a file:**

  ```shell
  encode <carrier_path> -f <payload_path> <output_path>
  ```

* **Extract hidden data:**

  ```shell
  decode <carrier_path> <output_path>
  ```

  The shell asks for the AES decryption key that was generated during encoding.

* **Other commands:**
  * `help` shows the command reference.
  * `exit` quits the application.

## Examples

### 1. Hiding a secret message

```shell
>> encode src.jpg -m "Hello World" out.jpg
SUCCESS: Data embedded into 'out.jpg' in 0.012s.
Save this key to decode later:
<YOUR_AES_DECRYPTION_CODE>
```

### 2. Hiding a secret message from a file

```shell
>> encode src.jpg -f secret_notes.txt out.jpg
SUCCESS: Data embedded into 'out.jpg' in 0.045s.
Save this key to decode later:
<YOUR_AES_DECRYPTION_CODE>
```

### 3. Extracting hidden data

```shell
>> decode out.jpg secret_notes.txt
Enter decryption key: <YOUR_AES_DECRYPTION_CODE>
SUCCESS: Extracted 245120 bytes to 'secret_notes.txt' in 0.038s.
```