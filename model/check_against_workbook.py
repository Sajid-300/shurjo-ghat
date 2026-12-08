"""Check that the Python replica reproduces the Greenovation 2026 workbook (full ghat, 18 boats).

Reads the cached values of docs/Shurjo_Ghat_Greenovation_Model.xlsx (Summary sheet, column D) and compares them with ghat().
Needs openpyxl.  Run: python model/check_against_workbook.py
Only the full-ghat case is checked; the 12-boat Phase 2 column of the workbook uses inputs that this replica does not copy.
"""
import sys
from pathlib import Path
from ghat_model import ghat

XLSX = Path(__file__).resolve().parents[1] / "docs" / "Shurjo_Ghat_Greenovation_Model.xlsx"
CHECKS = [("D6", "Total investment (Tk)", "capex"), ("D7", "Revenue per year (Tk)", "rev"),
          ("D8", "Running costs per year (Tk)", "cost"), ("D9", "EBITDA (Tk/yr)", "ebitda"),
          ("D13", "Payback before tax (yr)", "pb_pre"), ("D14", "Payback after tax (yr)", "pb_tax"),
          ("D16", "Loan cover", "cover"), ("D19", "Diesel replaced (L/yr)", "diesel_L"),
          ("D20", "Net CO2 avoided (t/yr)", "co2")]

def main():
    try:
        import openpyxl
    except ImportError:
        sys.exit("pip install openpyxl first")
    ws = openpyxl.load_workbook(XLSX, data_only=True)["Summary"]
    r, bad = ghat(), 0
    print(f"{'item':32s} {'workbook':>14s} {'python':>14s} {'diff':>8s}")
    for cell, name, key in CHECKS:
        a, b = ws[cell].value, r[key]
        diff = abs(a - b) / abs(a)
        bad += diff > 0.001
        print(f"{name:32s} {a:14,.2f} {b:14,.2f} {diff:8.4%}")
    print("OK: replica matches the workbook within 0.1%" if not bad else f"{bad} item(s) differ by more than 0.1%")
    return bad

if __name__ == "__main__":
    sys.exit(1 if main() else 0)
