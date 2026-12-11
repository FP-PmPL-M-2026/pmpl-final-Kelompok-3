import shlex
from pathvalidate import is_valid_filepath
from pathlib import Path
from typing import Any
from rich.console import Console
from rich.panel import Panel


class App(Console):
    def __init__(self):
        self.is_running:bool = True

        super().__init__(highlight=False)
        self.clear()
        self.print(Panel.fit((
            "[bold cyan]STAY-GOLD[/bold cyan]\n"
            "A CLI-based steganography app\n\n"
            "Type [yellow]help[/yellow] for commands or [yellow]exit[/yellow] to quit."
        )))

    def run(self):
        while self.is_running:
            try:
                input_ = shlex.split(self.input("[bold]>> [/bold]"))
                if not input_:
                    continue
                self.match_inputs(input_)
            except ValueError:
                self.print_error("UNCLOSED_QUOTE")
            except (KeyboardInterrupt, EOFError):
                self.is_running = False

    def print_error(self, code:str, args:Any = None):
        msg = ''
        match code:
            case 'UNCLOSED_QUOTE':
                msg = f"Unclosed quotes on command ([italic]module dependency[/italic])."
            case 'NOT_ENOUGH_ARGS':
                msg = f"Not enough arguments for '{args}'."
            case 'TOO_MANY_ARGS':
                msg = f"Too many arguments for '{args}'."
            case 'INVALID_ARGS':
                msg = f"Invalid command '{args}'."
            case 'INVALID_CARRIER':
                msg = "Invalid carrier path."
            case 'INVALID_PAYLOAD':
                msg = "Invalid payload path."
            case 'INVALID_OUTPUT':
                msg = "Invalid output path."
            case 'INVALID_FLAG':
                msg = "Invalid flags used."
            case 'NO_CARRIER':
                msg = "Carrier does not exist."
            case 'NO_PAYLOAD':
                msg = "Payload does not exist."
            case 'EMPTY_PAYLOAD':
                msg = "Payload cannot be empty."
            case 'EXCEEDED_SIZE':
                msg = f"Payload size exceeds carrier's capacity ({args[0]} > {args[1]})."
            

        self.print(f"[bold red]ERROR: {msg}[/bold red]\n")


    def match_inputs(self, inputs:list[str]):
        command = inputs[0].lower()
        match command:
            case 'encode':
                self.handle_encode(inputs)
            case 'decode':
                self.handle_decode(inputs)
            case 'help':
                self.show_help()
            case 'exit':
                self.is_running = False
            case _:
                self.print_error('INVALID_ARGS', command)

    def show_help(self):
        self.print(Panel.fit((
            "[bold]COMMAND LIST[/bold]\n"
            "Here are the list of commands used in [cyan bold]STAY-GOLD[/cyan bold]\n\n"
            "Encode file:\n"
            '[magenta]encode[/magenta] [yellow]<carrier_path>[/yellow] ([cyan]-m[/cyan] [yellow]"<message>"[/yellow] | [cyan]-f[/cyan] [yellow]<payload_path>[/yellow]) [yellow]<output_path>[/yellow]\n\n'
            "Decode file:\n"
            "[magenta]decode[/magenta] [yellow]<carrier_path>[/yellow] [yellow]<output_path>[/yellow]"
        )))

    def handle_encode(self, inputs:list[str]):

        #exception handling kayak badag
        if len(inputs) < 5:
            self.print_error('NOT_ENOUGH_ARGS', 'encode')
            return

        if len(inputs) > 5:
            self.print_error('TOO_MANY_ARGS', 'encode')
            return

        if not is_valid_filepath(inputs[1], platform="auto"):
            self.print_error('INVALID_CARRIER')
            return

        if not Path(inputs[1]).is_file():
            self.print_error('NO_CARRIER')
            return

        match inputs[2]:
            case "-m":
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

        if not is_valid_filepath(inputs[4], platform="auto"):
            self.print_error('INVALID_OUTPUT')
            return

        out_path = Path(inputs[4])
        if not out_path.parent.is_dir():
            self.print_error('INVALID_OUTPUT')
            return

        if out_path.is_file():
            self.print((
                "[yellow bold]WARNING: Output file already exists![/yellow bold]"
            ))

            while True:
                yn = self.input("[yellow]Overwrite? (Y/N): [/yellow]").strip().upper()
                match yn:
                    case "Y":
                        break
                    case "N":
                        return
                    case _:
                        self.print("[red bold]ERROR: Invalid input![/red bold]")


        #call encode or smth..
    
    def handle_decode(self, inputs:list[str]):
    
            #exception handling kayak badag
            if len(inputs) < 3:
                self.print_error('NOT_ENOUGH_ARGS', 'encode')
                return
    
            if len(inputs) > 3:
                self.print_error('TOO_MANY_ARGS', 'encode')
                return
    
            if not is_valid_filepath(inputs[1], platform="auto"):
                self.print_error('INVALID_CARRIER')
                return
    
            if not Path(inputs[1]).is_file():
                self.print_error('NO_CARRIER')
                return
    
    
            if not is_valid_filepath(inputs[2], platform="auto"):
                self.print_error('INVALID_OUTPUT')
                return
    
            out_path = Path(inputs[2])
            if not out_path.parent.is_dir():
                self.print_error('INVALID_OUTPUT')
                return
    
            if out_path.is_file():
                self.print((
                    "[yellow bold]WARNING: Output file already exists![/yellow bold]"
                ))
    
                while True:
                    yn = self.input("[yellow]Overwrite? (Y/N): [/yellow]").strip().upper()
                    match yn:
                        case "Y":
                            break
                        case "N":
                            return
                        case _:
                            self.print("[red bold]ERROR: Invalid input![/red bold]")
    
    
            #call encode or smth..





        

        
    

consolas = App()
consolas.run()
