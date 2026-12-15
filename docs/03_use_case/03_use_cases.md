# 03. Use Cases

From the requirements defined earlier, we identified the core use cases for the application. 


## UC1: Encode Hidden Data to a File
**Actors:** User <br>
**Requirements:** R1 <br>

**Main steps:** <br>
1. *User* enters `encode <carrier_path> (-m <message> | -f <payload_path>) <output_path>` into the terminal.
2. *App* locates the host/carrier file from the file path.
3. According to the flags used:     <br>
    `-m` : *App* parses the message which will be embedded into the host file. <br>
    `-f` : *App* locates the payload file that would be embedded into the host file.
4. *App* encodes the payload into the host file while showing the encoding progress to *User*.
5. *App* saves the data into the output path.

**Wrong input/exceptions:** <br>
| **Errors** | **Output** |
|------------|------------|
| Not enough arguments | *ERROR: Not enough arguments for 'encode'* |
| Too many arguments | *ERROR: Too many arguments for 'encode'* |
| Quotation marks not closed | *ERROR: Unclosed quotes on command.*|
| Invalid carrier path | *ERROR: Invalid carrier path* |
| Invalid payload path | *ERROR: Invalid payload path* |
| Invalid output path | *ERROR: Invalid output path*   |
| Carrier file doesn't exist | *ERROR: Carrier does not exist* |
| Payload file doesn't exist | *ERROR: Payload does not exist* |
| Payload is empty | *ERROR: Payload cannot be empty.* |
| Invalid flags entered | *ERROR: Invalid flags used* |
| Output file already exists | *WARNING: Output file already exist <br>Overwrite? Y/N*|
| Payload size exceeds carrier's capacity | *ERROR: Payload size exceeds maximum capacity* |

## UC2: Decode Hidden Data From a File
**Actors:** User <br>
**Requirements:** R2 <br>

**Main steps:** <br>
1. *User* enters `decode <carrier_path> <output_path>` into the terminal.
2. *App* locates the host/carrier file from the file path.
3. *App* decodes the embedded data inside the carrier file while showing the decoding process to *User*.
4. *App* writes the decoded data into the output file.

**Wrong input/exceptions:** <br>
| **Errors** | **Output** |
|------------|------------|
| Not enough arguments | *ERROR: Not enough arguments for 'decode'* |
| Too many arguments | *ERROR: Too many arguments for 'decode'* |
| Quotation marks not closed | *ERROR: Unclosed quotes on command.*|
| Invalid carrier file path | *ERROR: Invalid carrier path* |
| Invalid output path | *ERROR: Invalid output path*   |
| Carrier file doesn't exist | *ERROR: Carrier does not exist* |
| Output file already exists | *WARNING: Output file already exist <br>Overwrite? Y/N*|
| Empty encryption key | *ERROR: Encryption key cannot be empty.* |
| Invalid encryption key | *ERROR: Invalid Encryption key.* |
| No embedded data inside the file | *ERROR: No data can be found* |

