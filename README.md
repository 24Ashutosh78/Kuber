# Kuber (कुबेर)

A voice-first stock and customer-demand assistant for kirana shops. A shopkeeper says or types what
happened at the counter in Hindi or Hinglish, reviews what Kuber understood, and confirms. Only then
does stock change. Requests for products that were out of stock are recorded as **unmet demand** and
feed the restock list.

This is a working **prototype** (Round 2), not a finished product. See [Scope](#scope) for what is and
is not included.

## Run it

You need Docker Desktop (or Docker Engine with Compose) and Git.

```bash
git clone https://github.com/24Ashutosh78/Kuber.git
cd Kuber
docker compose up --build
```

Copying `.env.example` to `.env` is optional; the compose file has local defaults.

| What | Where |
|---|---|
| App | http://localhost:8080 |
| API docs (Swagger) | http://localhost:8000/docs |
| Health check | http://localhost:8000/api/v1/health |

No API keys or secrets are needed. The app starts and works without any.

The first build downloads the Postgres, Python, Node and nginx images, so it takes longer than later builds.

```bash
docker compose down        # stop
docker compose down -v     # stop and delete the database volume (resets all data)
```

## How to use it

1. Open **Voice Assistant**.
2. Choose what you are recording. **Auto-detect** is the default. You can also pick
   **Stock out** (sale or used stock), **Stock in** (purchase received) or **Customer demand** (product unavailable).
3. Speak with the microphone button, or type or dictate into the text box.
4. Press **Interpret command**.
5. Review the table. Fix the product, quantity or unit with the dropdowns, pick a suggested product, or remove a row.
6. Press **Confirm and update**. Kuber speaks a short Hinglish confirmation.
7. Made a mistake? Use **Undo** on the last confirmed transaction.

### Try these

| Action | Say or type | Result |
|---|---|---|
| Stock out | `2 kilo chini, nahi dedh kilo chini, 2 Rin sabun aur 1 Bikaneri Bhujia aur 1 Haldiram Bhujia` | Sugar 1.5 kg (the correction wins), Rin Soap 2, Bikaneri Bhujia 1, Haldiram Bhujia 1 |
| Stock out | `1 Bhujia` | Kuber will not guess. It suggests Bikaneri Bhujia and Haldiram Bhujia for you to choose |
| Auto-detect | `do customers ne Haldiram Bhujia manga, stock nahi tha` | Recorded as unmet demand. Stock is unchanged |
| Auto-detect | `aaj dhai kilo chini aayi` | Stock in: Sugar 2.5 kg |
| Stock out | `paav kilo dal aur aadha kilo chawal` | Dal 0.25 kg, Rice 0.5 kg |
| Stock out | `डेढ़ किलो चीनी` | Sugar 1.5 kg (Devanagari works) |

Prices are not tracked. If you speak one (for example "16 rupaye kilo"), it can appear as an extra row to remove.

## Voice and text input

- **Microphone:** the built-in Chrome (or Edge) speech recognition through the browser's Web Speech API, set to `hi-IN`.
  It is tap-to-speak, one phrase at a time. No key or paid service is involved.
  It needs `localhost` or HTTPS and microphone permission.
- **Text:** the command box is a normal text field. You can type, or use a dictation tool such as
  **Wispr Flow** to dictate into it. Kuber has no Wispr-specific code; the tool simply types the words.
- **Spoken replies:** after a confirmation, Kuber speaks a Hinglish summary using the browser's speech synthesis.
  Whether a Hindi voice is available depends on the device.

## What it understands

- **Hindi quantity words:** dedh (1.5), dhai (2.5), aadha (0.5), paav (0.25), plus Hindi number words.
- **Units:** kg, gram, litre, ml, packet and piece. Grams and millilitres are converted to kg and litres.
- **Devanagari and Roman text**, mixed in one sentence.
- **Self-corrections:** "2 kilo chini, **nahi** dedh kilo chini" keeps only 1.5 kg.
  A correction replaces a quantity only when both mentions are the same known product. Otherwise both are kept for review.
- **Products:** matched by name and aliases (comma, semicolon or pipe separated, in English, Hinglish and Devanagari).
  Unclear names get ranked suggestions. A suggestion is never selected automatically.
- **Action words** for Auto-detect: for example aaya or aayi (stock in), diya or becha (stock out),
  manga or "stock nahi tha" (unmet demand), and "add karo".
  If the wording gives no clear signal, Kuber asks you to pick the action.
- **Missing quantity or unit:** the item is marked as needing review and you fix it with the dropdowns in the review table.

## Safety rules

- Interpreting a command **never changes stock**. Only **Confirm** does.
- Every confirm and undo carries an **idempotency key**, so a retry cannot apply twice.
- Selling more than the stock on hand is rejected. A unit that does not match the product's unit is rejected.
- Stock changes are written to a **ledger** (stock movements). Undo adds a reversing transaction, so history is never deleted.
- **Unmet demand** is stored separately and never reduces stock.
- Stock is not editable directly. It only changes through confirmed transactions.

## Offline

If the browser is offline, or the server is unreachable, the command is saved on the device as a **Pending Sync** draft
(IndexedDB). When the connection is back, load the draft, interpret it and review it before confirming.
Nothing in a draft changes inventory until you confirm.

## Screens

| Screen | Purpose |
|---|---|
| Overview | Stock summary and products at or below their minimum |
| Stock | All products with current stock and minimum level |
| Products | Add products, edit names, aliases, unit, minimum and purchase cost |
| Voice Assistant | Speak or type, review, confirm, undo, and the Pending Sync queue |
| Customer Demand | Unmet requests grouped by product |
| Restock & Reports | Restock recommendations, daily and monthly reports, inventory valuation |

**Restock recommendations** list products at or below their minimum, or requested repeatedly while unavailable
(two or more recorded requests), with a suggested quantity.
**Reports** (India time) show stock movements and unmet demand for a chosen day or month, plus the estimated value of stock
that has a purchase cost.

## API

All routes are under `/api/v1`. Full details are at `/docs`.

| Method and route | Purpose |
|---|---|
| `GET /health` | Service and database check |
| `GET /products`, `POST /products`, `PATCH /products/{id}` | Catalogue |
| `GET /dashboard` | Product and low-stock summary |
| `POST /voice/interpret` | Turn text into reviewable items. **Does not change stock** |
| `POST /voice/quantity` | Parse a quantity from text (debug helper) |
| `POST /transactions/confirm` | Save reviewed items (needs an idempotency key) |
| `POST /transactions/{id}/undo` | Reverse a transaction |
| `GET /transactions/{id}` | Movements and demand for one transaction |
| `GET /demand` | Unmet demand by product |
| `GET /restock/recommendations` | Restock list |
| `GET /reports/daily?report_date=`, `GET /reports/monthly?year=&month=` | Movement and demand reports |
| `GET /reports/inventory-valuation` | Stock value from purchase cost |

## Demo data

Six products are seeded on first start, with English, Hinglish and Devanagari aliases: Sugar, Rin Soap,
Bikaneri Bhujia, Haldiram Bhujia, Rice and Dal. Restarting refreshes aliases only. It never resets stock.

## Tests

```bash
cd backend
pip install -r requirements-dev.txt
pytest
```

The current tests cover the Hindi quantity parser and correction handling.

## Project layout

```
backend/
  app/main.py                      API routes
  app/models.py  schemas.py        database tables and request/response shapes
  app/services/quantity_parser.py  Hindi quantity words, units, corrections
  app/services/voice_interpreter.py  product matching and item interpretation
  app/services/stock_ledger.py     confirm and undo (idempotent, ledger based)
  app/routers/reports.py           reports and inventory valuation
  app/seed.py                      demo products
frontend/
  src/App.tsx                      all screens, voice input and offline queue
docker-compose.yml                 db (Postgres 16), backend (FastAPI), frontend (React + nginx)
```

## Scope

**Included in this prototype**
- Hinglish voice and text capture, review, confirm and undo
- Stock in, stock out and unmet customer demand with a full ledger
- Restock recommendations, reports and inventory valuation
- Offline Pending Sync drafts
- Runs from one Docker command with no keys

**Not included, by decision**
- Selling prices, revenue, discounts and profit. Kuber tracks quantities only.
  The only price field is an optional purchase cost, used for stock valuation.
- Checks for fractional quantities of countable items (for example 1.5 soap bars).
  The shopkeeper fixes these in the review table.

**Not built yet**
- Setting minimum stock by voice. Edit minimums in the Products tab for now.
- A "Kuber" wake word and hands-free listening. Voice is tap-to-speak.
- Saving unclear or noisy speech to a server-side scratchpad. Only the offline drafts are saved.
- Login and multiple shops.

## Known limits

- The interpreter is rule-based. It is predictable, but it can miss phrasing it has not seen.
- Speech recognition accuracy in a noisy shop has not been tested.
- Speech recognition works in Chrome-based browsers and depends on Google's browser service.
- Hindi voice replies depend on the voices installed on the device.

## Troubleshooting

- **Microphone does nothing:** use Chrome or Edge on `localhost`, allow microphone access, or type or dictate into the box.
- **Port already in use:** change `8080` or `8000` in `docker-compose.yml`.
- **Backend not connecting:** run `docker compose logs backend`. The app waits for the database to be healthy.
- **Slow first build:** the base images download once. Later builds reuse the cache.

## Security

Never commit `.env` or real shop or customer data. The default database password in `docker-compose.yml`
is for local development only. Set your own in `.env`.
