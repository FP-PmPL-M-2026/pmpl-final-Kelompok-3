import shlex, os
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
            case "INVALID_ARGS":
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
                msg = f"Payload size exceeds carrier's capacity ({args[0]} bytes > {args[1]} bytes)."
            case "NO_DATA":
                msg = "No data can be extracted."
            case "EMPTY_KEY":
                msg = "Decryption key cannot be empty."
            case "INVALID_KEY":
                msg = "Invalid decryption key format."

        self.print(f"[bold red]ERROR: {msg}[/bold red]\n")

    def print_status(self, message: str):
        self.print(f"[bold green]SUCCESS: {message}[/bold green]\n")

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
                self.print_error("INVALID_ARGS", command)

    def show_help(self):
        with self.status("Loading data...") as status:
            time.sleep(3)
            status.update("Almost done...")
            time.sleep(2)

        self.print(Panel.fit(
            "[bold]COMMAND LIST[/bold]\n"
            "Here are the list of commands used in [cyan bold]STAY-GOLD[/cyan bold]\n\n"
            "Encode file:\n"
            '[magenta]encode[/magenta] [yellow]<carrier_path>[/yellow] ([cyan]-m[/cyan] [yellow]"<message>"[/yellow] | [cyan]-f[/cyan] [yellow]<payload_path>[/yellow]) [yellow]<output_path>[/yellow]\n\n'
            "Decode file:\n"
            "[magenta]decode[/magenta] [yellow]<carrier_path>[/yellow] [yellow]<output_path>[/yellow]"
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
            self.print("[red bold]ERROR: Invalid input![/red bold]")

    def handle_encode(self, inputs: list[str]):
        if len(inputs) < 4:
            self.print_error("NOT_ENOUGH_ARGS", "encode")
            return
        if len(inputs) > 5:
            self.print_error("TOO_MANY_ARGS", "encode")
            return

        if not is_valid_filepath(inputs[1], platform="auto"):
            self.print_error("INVALID_CARRIER")
            return
        carrier_path = Path(inputs[1])
        if not carrier_path.is_file():
            self.print_error("NO_CARRIER")
            return

        is_file = False
        if len(inputs) == 4:
            payload_data = inputs[2]
            out_str = inputs[3]
            if not payload_data:
                self.print_error("EMPTY_PAYLOAD")
                return
        else:
            flag = inputs[2]
            payload_data = inputs[3]
            out_str = inputs[4]

            if flag == "-m":
                if not payload_data:
                    self.print_error("EMPTY_PAYLOAD")
                    return
            elif flag == "-f":
                is_file = True
                if not is_valid_filepath(payload_data, platform="auto"):
                    self.print_error("INVALID_PAYLOAD")
                    return
                payload_path = Path(payload_data)
                if not payload_path.is_file():
                    self.print_error("NO_PAYLOAD")
                    return
                if payload_path.stat().st_size == 0:
                    self.print_error("EMPTY_PAYLOAD")
                    return
            else:
                self.print_error("INVALID_FLAG")
                return

        if not is_valid_filepath(out_str, platform="auto"):
            self.print_error("INVALID_OUTPUT")
            return
        out_path = Path(out_str)
        if not out_path.parent.is_dir():
            self.print_error("INVALID_OUTPUT")
            return

        if not self.ask_overwrite(out_path):
            return

        start_time = time.perf_counter()
        try:
            with Progress(console=self, transient=True) as progress:
                task = progress.add_task("[cyan]Encoding...", total=100)
                
                def update_bar(done, total):
                    progress.update(task, completed=int((done / total) * 100))

                payload_input = Path(payload_data) if is_file else payload_data
                secret_key = encode(carrier_path, payload_input, out_path, is_file, update_bar)

            elapsed = time.perf_counter() - start_time
            self.print(Panel.fit(
                f"[bold green]Data embedded into '{out_path}' in {elapsed:.3f}s.[/bold green]\n"
                f"Save this key to decode later:\n[bold yellow]{secret_key}[/bold yellow]"
            ))
            self.print()
        except OverflowError as err:
            sizes = str(err).split(":")
            self.print_error("EXCEEDED_SIZE", (sizes[0], sizes[1]))

    def handle_decode(self, inputs: list[str]):
        if len(inputs) < 3:
            self.print_error("NOT_ENOUGH_ARGS", "decode")
            return
        if len(inputs) > 3:
            self.print_error("TOO_MANY_ARGS", "decode")
            return

        if not is_valid_filepath(inputs[1], platform="auto"):
            self.print_error("INVALID_CARRIER")
            return
        carrier_path = Path(inputs[1])
        if not carrier_path.is_file():
            self.print_error("NO_CARRIER")
            return

        if not is_valid_filepath(inputs[2], platform="auto"):
            self.print_error("INVALID_OUTPUT")
            return
        out_path = Path(inputs[2])
        if not out_path.parent.is_dir():
            self.print_error("INVALID_OUTPUT")
            return

        if not self.ask_overwrite(out_path):
            return

        key_str = self.input("[cyan]Enter decryption key: [/cyan]").strip()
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
            self.print_status(f"Extracted {extracted_size} bytes to '{out_path}' in {elapsed:.3f}s.")
        except ValueError as err:
            self.print_error(str(err))


if __name__ == "__main__":
    app = App()
    app.run()