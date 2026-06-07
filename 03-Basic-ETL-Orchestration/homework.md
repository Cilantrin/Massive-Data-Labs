# Homework — Lab 3: Build Your Own ETL Pipeline

## The Mission

You've just learned how to build a streaming ETL pipeline that extracts
earthquake data from the USGS API and loads it into MongoDB. Now it's your turn.

**Your task:** Build a **new ETL pipeline** that extracts cryptocurrency
market data from the **CoinCap API**, transforms it, and loads it into
a **new collection** in the same MongoDB instance we set up in the lab.

---

## The API

**CoinCap API v2:** https://docs.coincap.io/

CoinCap provides real-time cryptocurrency market data: prices, volumes,
market caps, exchange information, and historical data. It is **free**
and requires **no API key** for basic usage.

**Useful endpoints:**

| Endpoint | Description | URL |
|----------|-------------|-----|
| All assets | List of top cryptocurrencies | `https://api.coincap.io/v2/assets` |
| Single asset | Details for one crypto | `https://api.coincap.io/v2/assets/bitcoin` |
| Asset history | Historical price data | `https://api.coincap.io/v2/assets/bitcoin/history?interval=d1` |
| All exchanges | List of crypto exchanges | `https://api.coincap.io/v2/exchanges` |
| Markets | Trading pairs and volumes | `https://api.coincap.io/v2/markets` |

> **Tip:** Open these URLs in your browser first to see the JSON structure.
> The `/assets` endpoint supports pagination with `limit` and `offset` parameters:
> `https://api.coincap.io/v2/assets?limit=20&offset=0`

---

## Requirements

### 1. Choose Your Dataset (Pick ONE)

| Option | Endpoint | What you'll extract |
|--------|----------|---------------------|
| **A — Cryptocurrencies** | `/v2/assets` | Top crypto assets (Bitcoin, Ethereum, etc.) |
| **B — Exchanges** | `/v2/exchanges` | Crypto exchanges (Binance, Coinbase, etc.) |
| **C — Markets** | `/v2/markets` | Trading pairs and their volumes |

### 2. Create Three Module Scripts

Following the same structure from the lab:

**`extract_crypto.py`** — Extracts data from CoinCap API

- The `/assets` endpoint supports pagination: use `limit` and `offset` parameters
  (e.g., `?limit=20&offset=0`, `?limit=20&offset=20`, etc.)
- Process at least **2 pages** (batches) of data
- Add a small delay between requests (like we did in the lab)

**`transform_crypto.py`** — Must include at least **3 transformations:**

- Clean or standardize at least one text field
- Create at least one **new calculated field** that doesn't exist in the raw API
- Add a `processed_at` timestamp and a `source` field (data lineage)

**`load_crypto.py`** — Loads data into MongoDB:

- Use the **same Docker setup** from the lab (it should still be running!)
- Database name: your choice (e.g., `crypto_db`)
- Collection name: your choice (e.g., `assets`, `exchanges`, or `markets`)
- Use **upsert** logic to avoid duplicates (like we did in the lab)

### 3. Create an Orchestrator

**`main_crypto.py`** — Connects and runs all three modules

- Must process at least **2 batches** of data
- Must print a summary at the end (total records loaded, time taken)

---

## Transformation Ideas

Here are some ideas to get you started. **Pick at least 3** or invent your own!

### For Cryptocurrencies (`/v2/assets`)

| Transformation | Description |
|----------------|-------------|
| String to float | `priceUsd`, `marketCapUsd`, `volumeUsd24Hr` arrive as strings — convert them to floats |
| Price tier | Classify coins: "penny" (<$1), "affordable" ($1-$100), "premium" ($100-$1000), "elite" ($1000+) |
| Market cap size | "micro" (<$1M), "small" ($1M-$1B), "mid" ($1B-$50B), "large" ($50B+) |
| Supply ratio | Calculate `circulating_supply / max_supply` — how much of the total supply is in circulation? |
| 24h change direction | Create a "trending" field: "up", "down", or "stable" based on `changePercent24Hr` |
| Volume to market cap ratio | `volumeUsd24Hr / marketCapUsd` — high ratio = high trading activity relative to size |
| Rank tier | Top 10, Top 50, Top 100, Rest |

### For Exchanges (`/v2/exchanges`)

| Transformation | Description |
|----------------|-------------|
| Volume to float | Convert `volumeUsd` from string to float |
| Exchange size | Classify by volume: "small", "medium", "large", "mega" |
| Trading pairs count | Convert `tradingPairs` string to integer |
| Active status | Boolean field based on whether the exchange has recent volume |
| Trust score | Calculate based on age + volume + number of trading pairs |

### For Markets (`/v2/markets`)

| Transformation | Description |
|----------------|-------------|
| Volume to float | Convert `volumeUsd24Hr` from string to float |
| Price to float | Convert `priceUsd` from string to float |
| Pair label | Create a clean "BTC/USD" style label from `baseSymbol` and `quoteSymbol` |
| High volume flag | Boolean for markets with volume > $1M in 24h |
| Quote currency category | "stablecoin" (USDT, USDC), "fiat" (USD, EUR), "crypto" (BTC, ETH) |

---

## Deliverables

Submit the following **4 Python files:**

```
homework/
├── extract_crypto.py
├── transform_crypto.py
├── load_crypto.py
└── main_crypto.py
```

Along with **2 screenshots:**

1. **Terminal output** — showing your pipeline running successfully with the final summary
2. **Mongo Express** — showing your new collection with the loaded documents
   (open http://localhost:8081, navigate to your database and collection)

---

## Grading Rubric

| Criteria | Points |
|----------|--------|
| **Extract** works correctly with pagination (at least 2 batches) | 20 |
| **Transform** has at least 3 meaningful transformations | 25 |
| **Load** successfully stores data in MongoDB with upsert | 25 |
| **Orchestrator** runs the full pipeline and prints a summary | 15 |
| **Screenshots** (terminal output + Mongo Express) | 10 |
| **Code quality** (comments, clear variable names) | 5 |
| **Total** | **100** |

---

## Bonus Points (+15)

| Bonus | Points | Description |
|-------|--------|-------------|
| Error handling | +5 | Add `try/except` blocks in all three modules with meaningful error messages |
| Process all data | +5 | Paginate through ALL available records (not just 2 pages) |
| Query summary | +5 | Add a function in `load_crypto.py` that queries MongoDB and prints a summary (e.g., "Total assets: 100, Most expensive: Bitcoin at $95,432, Average price: $1,234") |

---

## Tips

1. **Start by exploring the API** — open the endpoints in your browser or use a small test script to understand the JSON structure
2. **Print the raw JSON first** — use `json.dumps(data, indent=4)` to see the data before writing transforms
3. **Test each module separately** — make sure extract works before moving to transform, and transform before load
4. **Make sure Docker is running** — your MongoDB containers from the lab must be active. Run `docker compose ps` in the Scripts folder to check
5. **The CoinCap API uses `limit` and `offset`** — for pagination. The default limit is 100. Use `?limit=20&offset=0` for the first page, `?limit=20&offset=20` for the second, etc.
6. **Don't forget `source` and `processed_at`** — data lineage is part of the required transformations!

---

## Deadline

> To be announced by your professor.

Good luck, and may your pipeline run without errors on the first try!
