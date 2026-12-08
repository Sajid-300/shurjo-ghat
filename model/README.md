# Economics model (Python)

`ghat_model.py` reproduces the full-ghat (18 boats) result of the Excel model so thousands of cases can be run quickly.

| Script | What it does | Output |
|---|---|---|
| `check_against_workbook.py` | Compares the replica with the Summary sheet of `docs/Shurjo_Ghat_Greenovation_Model.xlsx` (nine figures, all within 0.1%) | printed table |
| `monte_carlo.py` | 10,000 draws, seed 7, triangular ranges on diesel price, share of diesel replaced, operating days, LFP price, kit price, tariff | `out/mc_new.json`, `pb.npy`, `kf.npy` |
| `limits.py` | Break-even limits: operating days, LFP and kit price at which payback or loan cover fails; smallest viable ghat | `out/lim.json` |
| `irr_12yr.py` | 12-year project IRR with pack replacement every 8 or 6 years | `out/irr6.json` |
| `financial_views.py` | Year-by-year cash flow (from the workbook's 12-Year View) and the one-at-a-time payback sensitivity shown on the portfolio page; prints how far the Python replica is from the workbook (IRR about 4.8% against 5.2%) | `out/financial_views.json` |

Run each from any folder, for example `python model/monte_carlo.py`.

**Reading the results.** The Monte Carlo ranges are desk assumptions, so the output shows how sensitive the result is, not how likely it is to happen. Operating days drive payback most, then battery price. Only the full-ghat case is checked against the workbook; the 12-boat Phase 2 column uses inputs this replica does not copy.
