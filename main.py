import sys

def run():
    # If no arguments are passed, or just 'gui', launch the GUI
    if len(sys.argv) == 1 or sys.argv[1].lower() == "gui":
        from src.gui import main as gui_main
        print("Launching GUI mode...")
        gui_main()
    else:
        # Passed 'cli' or just calling commands
        # Example: python main.py cli encode-text ...
        # If 'cli' is provided, let's remove it so argparse works correctly
        if sys.argv[1].lower() == "cli":
            sys.argv.pop(1)
            
        from src.cli import main as cli_main
        cli_main()

if __name__ == "__main__":
    run()
