# 05. Testing

Black-box testing was used to verify that the system meets all functional requirements, non-functional requirements, and input validation rules. The following tests cover both normal operation and error handling.

| ID | Req. | Input | Expected Result | Actual Result | Result |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **T1** | **R1, R6, R7** | `encode exists.jpg -m "hello" out.jpg` | Data embedded, AES decryption key displayed, and success message shown | Data embedded, AES decryption key displayed, and success message shown | <span style="color: green;">Success</span> |
| **T2** | **R1, R3, R6, R7** | `encode exists.jpg -f secret.txt out.jpg` | File embedded without corrupting `out.jpg`, decryption key displayed | File embedded without corrupting `out.jpg`, decryption key displayed | <span style="color: green;">Success</span> |
| **T3** | **R1, R6, R7** | `encode exists.jpg "hello" out.jpg` | Data embedded using default message mode (without `-m` flag) | Data embedded using default message mode | <span style="color: green;">Success</span> |
| **T4** | **R2, R6, R7** | `decode out.jpg extracted.txt` *(valid key)* | File extracted and decrypted accurately matching `secret.txt` | File extracted and decrypted accurately matching `secret.txt` | <span style="color: green;">Success</span> |
| **T5** | **R4, R5** | `encode exists.jpg -f data_100mb.txt out.jpg` | Execution finishes within 3s and memory usage stays below 256 MiB | Execution finishes under 3s and memory stays below 256 MiB | <span style="color: green;">Success</span> |
| **T6** | **R1, R2** | `encode exists.jpg -m "unclosed` | `ERROR: Unclosed quotes on command.` | `ERROR: Unclosed quotes on command.` | <span style="color: red;">Fail</span> |
| **T7** | **R1, R2** | `unknowncmd exists.jpg` | `ERROR: Invalid command 'unknowncmd'.` | `ERROR: Invalid command 'unknowncmd'.` | <span style="color: red;">Fail</span> |
| **T8** | **R1** | `encode exists.jpg out.jpg` | `ERROR: Not enough arguments for 'encode'.` | `ERROR: Not enough arguments for 'encode'.` | <span style="color: red;">Fail</span> |
| **T9** | **R1** | `encode exists.jpg -m "hi" out.jpg extra` | `ERROR: Too many arguments for 'encode'.` | `ERROR: Too many arguments for 'encode'.` | <span style="color: red;">Fail</span> |
| **T10** | **R1** | `encode invalid<>path.jpg -m "hi" out.jpg` | `ERROR: Invalid carrier path.` | `ERROR: Invalid carrier path.` | <span style="color: red;">Fail</span> |
| **T11** | **R1** | `encode missing.jpg -m "hi" out.jpg` | `ERROR: Carrier does not exist.` | `ERROR: Carrier does not exist.` | <span style="color: red;">Fail</span> |
| **T12** | **R1** | `encode exists.jpg -x "hi" out.jpg` | `ERROR: Invalid flags used.` | `ERROR: Invalid flags used.` | <span style="color: red;">Fail</span> |
| **T13** | **R1** | `encode exists.jpg -m "" out.jpg` | `ERROR: Payload cannot be empty.` | `ERROR: Payload cannot be empty.` | <span style="color: red;">Fail</span> |
| **T14** | **R1** | `encode exists.jpg -f empty.txt out.jpg` | `ERROR: Payload cannot be empty.` | `ERROR: Payload cannot be empty.` | <span style="color: red;">Fail</span> |
| **T15** | **R1** | `encode exists.jpg -f missing.txt out.jpg` | `ERROR: Payload does not exist.` | `ERROR: Payload does not exist.` | <span style="color: red;">Fail</span> |
| **T16** | **R1** | `encode exists.jpg -f invalid<>file.txt out.jpg` | `ERROR: Invalid payload path.` | `ERROR: Invalid payload path.` | <span style="color: red;">Fail</span> |
| **T17** | **R1** | `encode exists.jpg -m "hi" no_folder/out.jpg` | `ERROR: Invalid output path.` | `ERROR: Invalid output path.` | <span style="color: red;">Fail</span> |
| **T18** | **R1** | `encode exists.jpg -f over_1gb.txt out.jpg` *(1.2 GiB)* | `ERROR: Payload size exceeds carrier's capacity (1288490204 bytes > 1073741824 bytes).` | `ERROR: Payload size exceeds carrier's capacity (1288490204 bytes > 1073741824 bytes).` | <span style="color: red;">Fail</span> |
| **T19** | **R2** | `decode out.jpg` | `ERROR: Not enough arguments for 'decode'.` | `ERROR: Not enough arguments for 'decode'.` | <span style="color: red;">Fail</span> |
| **T20** | **R2** | `decode out.jpg extracted.txt extra` | `ERROR: Too many arguments for 'decode'.` | `ERROR: Too many arguments for 'decode'.` | <span style="color: red;">Fail</span> |
| **T21** | **R2** | `decode missing.jpg extracted.txt` | `ERROR: Carrier does not exist.` | `ERROR: Carrier does not exist.` | <span style="color: red;">Fail</span> |
| **T22** | **R2, R7** | `decode out.jpg extracted.txt` *(empty key)* | `ERROR: Decryption key cannot be empty.` | `ERROR: Decryption key cannot be empty.` | <span style="color: red;">Fail</span> |
| **T23** | **R2, R7** | `decode out.jpg extracted.txt` *(invalid key)* | `ERROR: Invalid decryption key format.` | `ERROR: Invalid decryption key format.` | <span style="color: red;">Fail</span> |
| **T24** | **R2** | `decode clean.jpg extracted.txt` *(valid key)* | `ERROR: No data can be extracted.` | `ERROR: No data can be extracted.` | <span style="color: red;">Fail</span> |