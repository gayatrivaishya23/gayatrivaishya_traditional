# Binance Futures Testnet – Trading Bot

## Setup & Run (Windows)

### Step 1 – Open PowerShell in project folder
Right-click inside the `trading_bot_final` folder → "Open in Terminal"

### Step 2 – Create virtual environment
```
python -m venv .venv
```

### Step 3 – Activate it
```
.venv\Scripts\activate
```

### Step 4 – Install dependencies
```
pip install -r requirements.txt
```

### Step 5 – Get API Keys
1. Go to https://testnet.binancefuture.com
2. Login with GitHub
3. Click "API Key" at top → Click "Generate"
4. Copy your API Key and Secret Key

### Step 6 – Place Orders

**Market BUY:**
```
python -m bot.cli --api-key "YOUR_KEY" --api-secret "YOUR_SECRET" --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

**Limit SELL:**
```
python -m bot.cli --api-key "YOUR_KEY" --api-secret "YOUR_SECRET" --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 70000
```

**Stop-Market (Bonus):**
```
python -m bot.cli --api-key "YOUR_KEY" --api-secret "YOUR_SECRET" --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --stop-price 58000
```

## Project Structure
```
trading_bot_final/
├── bot/
│   ├── client.py         # Binance REST API client
│   ├── orders.py         # Order placement logic
│   ├── validators.py     # Input validation
│   ├── logging_config.py # Logging setup
│   └── cli.py            # CLI entry point
├── logs/
│   └── trading_bot.log   # Auto-created on first run
├── requirements.txt
└── README.md
```
