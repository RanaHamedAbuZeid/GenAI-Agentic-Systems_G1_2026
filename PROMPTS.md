# PROMPTS.md — every Copilot prompt used

Tool: GitHub Copilot in VS Code. Model picker: Copilot Fusion (Standard), the only option on the free plan.
Fusion picks the model itself; the model it actually used is shown under each answer and logged below.

| # | Mode | Model | Prompt (as typed) | Outcome |
|---|---|---|---|---|
| 1 | Agent (Agents window, Interactive, manual permissions) | Copilot Fusion → gpt-6-luna | Create make_data.py in the project root. It must write orders.csv (UTF-8) with columns order_id, customer, governorate, weight_kg, order_total. Use random.seed(42) so every run gives the same file. Generate 30 made-up orders with a mix of Arabic and English customer names, governorates from all three zones in SPEC.md, weights between 0.5 and 8 kg, and order totals between 50 and 3000 EGP with 2 decimals. Also add these tricky rows on purpose, with fixed values: weight exactly 2.0; weight 2.01; order total exactly 1500.00; governorate "  gIZa " with odd spacing and case; an unknown governorate "Tanta"; weight 0. Then run it. | **Accepted** as is. Created make_data.py (+65 lines), ran it twice and compared SHA256 hashes. I checked orders.csv myself: 36 rows, all 6 tricky rows present with the exact values (ORDER-031 to ORDER-036), same hash on a second run. |
