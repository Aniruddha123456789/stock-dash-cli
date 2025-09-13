# Stock-Dash CLI

A command-line tool to check stock prices and manage a personal watchlist, built with Python.

## Features
- Fetch live stock prices for multiple symbols.
- Create and manage a personal watchlist (`add`, `show`, `remove`).
- Clean, tabular data presentation.

## Installation
1. Clone the repository.
2. Install the dependencies: `pip install -r requirements.txt`
3. Create a `.env` file with your Alpha Vantage API key: `API_KEY="YOUR_KEY_HERE"`

## Usage
`python main.py price "AAPL" "TCS.BSE"`
`python main.py watchlist show`