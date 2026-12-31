# Order reconciliation (Shopify/WooCommerce vs platform)

Platform-reported conversions often disagree with real orders. `reconcile_orders` joins a daily order export with a platform conversions CSV and shows the per-day gap.

## Input files

- **Orders CSV** — a Shopify or WooCommerce order export with a date column, a total/revenue column and (optionally) a status column.
- **Platform CSV** — a daily export from Google Ads, GA4 or another platform with a date column and conversion count/value columns.

TrackProof auto-detects common headings. Pass column names explicitly when your export differs:

- `order_date_column`, `order_total_column`, `order_status_column`
- `platform_date_column`, `platform_conversions_column`, `platform_value_column`

Orders whose status is `cancelled`, `refunded`, `voided`, `failed` or `trash` are ignored. Days present in only one file still appear in the table with zero on the other side.

## Running it

Ask your AI client to call `reconcile_orders` with both file paths:

```
reconcile_orders(
  orders_csv_path="/path/to/orders.csv",
  platform_csv_path="/path/to/platform.csv",
)
```

The result contains:

- `totals` — orders, order value, platform conversions and platform value.
- `columns` — the columns TrackProof detected, so you can verify the join.
- `daily` — one object per day with both sides and the difference.
- `insights` — plain-language notes; a difference of 20% or more adds a warning.
- `skipped_rows` — rows that had no usable date.

## Reading the gap

- **Orders higher than platform conversions** — tracking missed purchases (consent, ad blockers, broken event, failed import) or the platform attributes to another day/time zone.
- **Platform conversions higher than orders** — duplicate purchases, test orders, refunds not excluded, or counting a non-purchase event.
- **Values differ but counts match** — currency, tax, shipping or discount handling differs between the export and the platform.

Fix tracking before optimizing budgets when the gap is large and persistent.
