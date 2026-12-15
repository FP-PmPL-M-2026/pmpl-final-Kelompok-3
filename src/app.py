import shlex
import time
from pathlib import Path
from pathvalidate import is_valid_filepath
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress
from stego import decode, encode


class App(Console):
    def __init__(self):
        self.is_running = True

        super().__init__(highlight=False)
        self.clear()
        self.print(Panel.fit(
            "[bold cyan]STAY-GOLD[/bold cyan]\n"
            "A CLI-based steganography app\n\n"
            "Type [yellow]help[/yellow] for commands or [yellow]exit[/yellow] to quit."
        ))

    def run(self):
        while self.is_running:
            try:
                user_input = shlex.split(self.input("[bold]>> [/bold]"))
                if not user_input:
                    continue
                self.match_inputs(user_input)
            except ValueError:
                self.print_error("UNCLOSED_QUOTE")
            except (KeyboardInterrupt, EOFError):
                self.is_running = False

    def print_error(self, code: str, args=None):
        msg = ""
        match code:
            case "INVALID_INPUT":
                msg = "Invalid input!"
            case "UNCLOSED_QUOTE":
                msg = "Unclosed quotes on command."
            case "NOT_ENOUGH_ARGS":
                msg = f"Not enough arguments for '{args}'."
            case "TOO_MANY_ARGS":
                msg = f"Too many arguments for '{args}'."
            case "INVALID_COMMAND":
                msg = f"Invalid command '{args}'."
            case "INVALID_CARRIER":
                msg = "Invalid carrier path."
            case "INVALID_PAYLOAD":
                msg = "Invalid payload path."
            case "INVALID_OUTPUT":
                msg = "Invalid output path."
            case "INVALID_FLAG":
                msg = "Invalid flags used."
            case "NO_CARRIER":
                msg = "Carrier does not exist."
            case "NO_PAYLOAD":
                msg = "Payload does not exist."
            case "EMPTY_PAYLOAD":
                msg = "Payload cannot be empty."
            case "EXCEEDED_SIZE":
                msg = f"Payload size exceeds maximum capacity ({args[0]} bytes > {args[1]} bytes)."
            case "NO_DATA":
                msg = "No data can be extracted."
            case "EMPTY_KEY":
                msg = "Encryption key cannot be empty."
            case "INVALID_KEY":
                msg = "Invalid Encryption key."

        self.print(f"[bold red]ERROR: {msg}[/bold red]\n")

    def print_status(self, message: str):
        self.print(f"[bold green]SUCCESS: {message}[/bold green]")

    def match_inputs(self, inputs: list[str]):
        command = inputs[0].lower()
        match command:
            case "encode":
                self.handle_encode(inputs)
            case "decode":
                self.handle_decode(inputs)
            case "help":
                self.show_help()
            case "exit":
                self.is_running = False
            case _:
                self.print_error("INVALID_COMMAND", command)

    def show_help(self):
        self.print(Panel.fit(
            "[bold]COMMAND LIST[/bold]\n"
            "Here are the list of commands used in [cyan bold]STAY-GOLD[/cyan bold]\n\n"
            "Encode file:\n"
            '[magenta]encode[/magenta] [yellow]<carrier_path>[/yellow] ([cyan]-m[/cyan] [yellow]"<message>"[/yellow] | [cyan]-f[/cyan] [yellow]<payload_path>[/yellow]) [yellow]<output_path>[/yellow]\n\n'
            "Decode file:\n"
            "[magenta]decode[/magenta] [yellow]<carrier_path>[/yellow] [yellow]<output_path>[/yellow]\n\n"
            "[italic]NOTE: When dealing with space-separated values, surround it in single/double quotes.[/italic]"

        ))

    def ask_overwrite(self, out_path: Path) -> bool:
        if not out_path.is_file():
            return True

        self.print("[yellow bold]WARNING: Output file already exists![/yellow bold]")
        while True:
            yn = self.input("[yellow]Overwrite? (Y/N): [/yellow]").strip().upper()
            if yn == "Y":
                return True
            if yn == "N":
                return False
            self.print_error("INVALID_INPUT")

    def handle_encode(self, inputs: list[str]):

        # checks if length of args is the right amount
        if len(inputs) < 5:
            self.print_error("NOT_ENOUGH_ARGS", "encode")
            return
        if len(inputs) > 5:
            self.print_error("TOO_MANY_ARGS", "encode")
            return


        # checks if the carrier is a valid file
        if not is_valid_filepath(inputs[1], platform="auto"):
            self.print_error("INVALID_CARRIER")
            return
        
        carrier_path = Path(inputs[1])
        if not carrier_path.is_file():
            self.print_error("NO_CARRIER")
            return

        
        # matches the payload flag and checks the payload
        is_file:bool = True
        match inputs[2]:
            case "-m":
                is_file = False
                if not inputs[3]:
                    self.print_error('EMPTY_PAYLOAD')
                    return

            case "-f":
                if not is_valid_filepath(inputs[3], platform="auto"):
                    self.print_error('INVALID_PAYLOAD')
                    return
                payload = Path(inputs[3])
                if not payload.is_file():
                    self.print_error('NO_PAYLOAD')
                    return
                if payload.stat().st_size == 0:
                    self.print_error('EMPTY_PAYLOAD')
                    return
                
            case _:
                self.print_error('INVALID_FLAG')
                return


        # checks if output a valid path
        if not is_valid_filepath(inputs[4], platform="auto"):
            self.print_error('INVALID_OUTPUT')
            return

        out_path = Path(inputs[4])
        if not out_path.parent.is_dir():
            self.print_error('INVALID_OUTPUT')
            return


        # asks to overwrite output if already exists
        if not self.ask_overwrite(out_path):
            return


        start_time = time.perf_counter()
        try:
            with Progress(console=self, transient=True) as progress:
                task = progress.add_task("[cyan]Encoding...", total=100)
                
                def update_bar(done, total):
                    progress.update(task, completed=int((done / total) * 100))

                payload_input = Path(inputs[3]) if is_file else inputs[3]
                secret_key = encode(carrier_path, payload_input, out_path, is_file, update_bar)


            elapsed = time.perf_counter() - start_time
            self.print_status(f"Embedded data into '{out_path}' in {elapsed:.3f}s.")
            self.print(f"[cyan]Encryption key (SAVE THIS):[/cyan]\n{secret_key}\n")

        except OverflowError as err:
            sizes = str(err).split(":")
            self.print_error("EXCEEDED_SIZE", (sizes[0], sizes[1]))

    def handle_decode(self, inputs: list[str]):

        # checks if length of args is the right amount
        if len(inputs) < 3:
            self.print_error("NOT_ENOUGH_ARGS", "decode")
            return
        if len(inputs) > 3:
            self.print_error("TOO_MANY_ARGS", "decode")
            return


        # checks if the carrier is a valid file
        if not is_valid_filepath(inputs[1], platform="auto"):
            self.print_error("INVALID_CARRIER")
            return
        
        carrier_path = Path(inputs[1])
        if not carrier_path.is_file():
            self.print_error("NO_CARRIER")
            return


        # checks if the output is a valid path
        if not is_valid_filepath(inputs[2], platform="auto"):
            self.print_error("INVALID_OUTPUT")
            return
        out_path = Path(inputs[2])
        if not out_path.parent.is_dir():
            self.print_error("INVALID_OUTPUT")
            return


        # asks to overwrite output if already exists
        if not self.ask_overwrite(out_path):
            return


        # asks for encryption key
        key_str = self.input("[cyan]Enter encryption key: [/cyan]").strip()
        if not key_str:
            self.print_error("EMPTY_KEY")
            return

        start_time = time.perf_counter()
        try:
            with Progress(console=self, transient=True) as progress:
                task = progress.add_task("[cyan]Decoding...", total=100)

                def update_bar(done, total):
                    progress.update(task, completed=int((done / total) * 100))

                extracted_size = decode(carrier_path, out_path, key_str, update_bar)

            elapsed = time.perf_counter() - start_time
            self.print_status(f"Extracted data to '{out_path}' in {elapsed:.3f}s.")
        except ValueError as err:
            self.print_error(str(err))


if __name__ == "__main__":
    app = App()
    app.run()