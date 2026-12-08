"""Replace the GitHub placeholder everywhere once the repository exists.

    python scripts/set_repo_url.py <your-github-username>

Replaces '<your-username>' in README.md and gis/scripts/config.py, and '[GITHUB URL]' in the portfolio page, with the real address
https://github.com/<username>/shurjo-ghat. Then re-run:  python scripts/run_all.py --all  so the map and video show the link.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if len(sys.argv) != 2:
    sys.exit(__doc__)
user = sys.argv[1].strip()
url = f"https://github.com/{user}/shurjo-ghat"
for rel, old, new in [("README.md", "<your-username>", user), ("gis/scripts/config.py", "<your-username>", user),
                      ("gis/storymap_guide.md", "<your-username>", user),
                      ("docs/Shurjo_Ghat_Greenovation_Portfolio.html", "[GITHUB URL]", url)]:
    p = ROOT / rel
    t = p.read_text(encoding="utf-8")
    n = t.count(old)
    p.write_text(t.replace(old, new), encoding="utf-8")
    print(f"{rel}: replaced {n}")
