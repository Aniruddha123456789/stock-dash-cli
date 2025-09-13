import os
import argparse
import requests
import json
from rich import print
from rich.table import Table
from dotenv import load_dotenv

# --- NEW: Define the name of our file for storing watchlist data ---
WATCHLIST_FILE = "watchlist.json"

# --- Core Logic for Fetching Stock Prices (Unchanged) ---
def fetch_stock_price(symbol):
    # (The existing fetch_stock_price function goes here, no changes needed)
    # For brevity, I'm omitting the full function, but you should keep yours.
    load_dotenv()
    API_KEY = os.getenv("API_KEY")
    if not API_KEY:
        print("[bold red]Error: API_KEY not found in .env file.[/bold red]")
        return
    print(f"Fetching price for: [bold green]{symbol}[/bold green]")
    url = f'https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={symbol}&apikey={API_KEY}'
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        quote = data.get("Global Quote")
        if not quote or not quote.get('01. symbol'):
            print(f"[bold red]Error: Could not retrieve quote for {symbol}.[/bold red]")
            return
        table = Table(title=f"Live Price for {quote.get('01. symbol')}")
        table.add_column("Attribute", justify="right", style="cyan", no_wrap=True)
        table.add_column("Value", style="magenta")
        table.add_row("Price", quote.get('05. price'))
        table.add_row("Open", quote.get('02. open'))
        table.add_row("High", quote.get('03. high'))
        table.add_row("Low", quote.get('04. low'))
        table.add_row("Change %", quote.get('10. change percent'))
        print(table)
    except requests.exceptions.RequestException as e:
        print(f"[bold red]Error fetching data from API: {e}[/bold red]")


# --- NEW: Functions to manage the watchlist.json file ---
def load_watchlist():
    """Reads the watchlist from the JSON file."""
    if not os.path.exists(WATCHLIST_FILE):
        return []  # Return an empty list if the file doesn't exist
    with open(WATCHLIST_FILE, 'r') as f:
        return json.load(f)

def save_watchlist(watchlist):
    """Saves the watchlist to the JSON file."""
    with open(WATCHLIST_FILE, 'w') as f:
        json.dump(watchlist, f, indent=4)

def add_to_watchlist(symbols):
    """Adds one or more symbols to the watchlist."""
    watchlist = load_watchlist()
    added_count = 0
    for symbol in symbols:
        if symbol not in watchlist:
            watchlist.append(symbol)
            added_count += 1
    save_watchlist(watchlist)
    print(f"[green]Added {added_count} new symbol(s) to your watchlist.[/green]")

def remove_from_watchlist(symbols):
    """Removes one or more symbols from the watchlist."""
    watchlist = load_watchlist()
    original_count = len(watchlist)
    watchlist = [s for s in watchlist if s not in symbols]
    save_watchlist(watchlist)
    removed_count = original_count - len(watchlist)
    print(f"[yellow]Removed {removed_count} symbol(s) from your watchlist.[/yellow]")

def show_watchlist():
    """Fetches and displays prices for all stocks in the watchlist."""
    watchlist = load_watchlist()
    if not watchlist:
        print("[yellow]Your watchlist is empty. Add stocks with the 'watchlist add' command.[/yellow]")
        return
    
    print(f"--- Displaying {len(watchlist)} stocks from your watchlist ---")
    for symbol in watchlist:
        fetch_stock_price(symbol)
        print("-" * 50)

# --- This is the main entry point of the script ---
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="A command-line stock price checker.")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # The 'price' command parser (Unchanged)
    price_parser = subparsers.add_parser("price", help="Fetch the latest price for one or more stock symbols.")
    price_parser.add_argument("symbol", type=str, nargs='+', help="One or more stock symbols")

    # --- NEW: Create a new command called 'watchlist' ---
    watchlist_parser = subparsers.add_parser("watchlist", help="Manage your personal stock watchlist.")
    # Add sub-commands to the 'watchlist' command (add, show, remove)
    watchlist_subparsers = watchlist_parser.add_subparsers(dest="action", help="Watchlist actions")
    
    # Watchlist 'add' command
    add_parser = watchlist_subparsers.add_parser("add", help="Add one or more symbols to the watchlist.")
    add_parser.add_argument("symbols", type=str, nargs='+', help="The stock symbols to add.")
    
    # Watchlist 'show' command
    show_parser = watchlist_subparsers.add_parser("show", help="Show the prices of all stocks in the watchlist.")
    
    # Watchlist 'remove' command
    remove_parser = watchlist_subparsers.add_parser("remove", help="Remove one or more symbols from the watchlist.")
    remove_parser.add_argument("symbols", type=str, nargs='+', help="The stock symbols to remove.")

    args = parser.parse_args()

    # Check which command was run
    if args.command == "price":
        for stock_symbol in args.symbol:
            fetch_stock_price(stock_symbol)
            print("-" * 50)
    # --- NEW: Check if the 'watchlist' command was run ---
    elif args.command == "watchlist":
        if args.action == "add":
            add_to_watchlist(args.symbols)
        elif args.action == "show":
            show_watchlist()
        elif args.action == "remove":
            remove_from_watchlist(args.symbols)
        else:
            # If no action is specified for watchlist, show help
            watchlist_parser.print_help()
    else:
        parser.print_help()