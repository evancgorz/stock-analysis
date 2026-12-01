"""Archive primary fund documents and reproduce conditional allocation arithmetic.

Research only: these are deterministic illustrations, not a return backtest.
"""
import concurrent.futures
import datetime
import hashlib
import json
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parent
DOCS = {
    "stepstone-prospectus.pdf": "https://go.stepstonegroup.com/rs/664-QRQ-541/images/SPRIM_US_Prospectus.pdf",
    "stepstone-fact-card.pdf": "https://go.stepstonegroup.com/rs/664-QRQ-541/images/SPRIM_US_Fact_Card.pdf",
    "blackrock-fact-sheet.pdf": "https://www.blackrock.com/us/individual/literature/fact-sheet/blackrock-private-investments-fund-fact-sheet.pdf",
    "primark-prospectus.pdf": "https://primarkcapital.com/hubfs/MC%20Website%20Content/ea0298825-01_Primark%20Meketa%20Private%20Equity_486BPOS_Prospectus_WebReady.pdf?hsLang=en",
}

def archive(item):
    name, url = item
    result = {"file": name, "url": url, "retrieved_utc": datetime.datetime.now(datetime.timezone.utc).isoformat()}
    path = ROOT / name
    if path.exists():
        result["status"] = "existing evidence preserved"
        data = path.read_bytes()
    else:
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(request, timeout=40) as response:
                data = response.read()
            if not data.startswith(b"%PDF"):
                raise ValueError("Response was not a PDF")
            with path.open("xb") as stream:
                stream.write(data)
            result["status"] = "downloaded"
        except Exception as exc:
            result["status"] = "download failed"
            result["error"] = str(exc)
            return result
    result.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    return result

def save_once(name, data):
    path = ROOT / name
    if not path.exists():
        with path.open("x", encoding="utf-8") as stream:
            json.dump(data, stream, indent=2)
            stream.write("\n")

parameters = {
    "as_of": "2026-10-08", "revision": "8417a6f252b8706b291419a0c26c6d4c77c356ae",
    "method_version": "allocation-arithmetic-v1", "private_weight": 0.10,
    "benchmark_weight": 0.90, "voo_expense_ratio": 0.0003,
    "illustrative_private_expense_ratio": 0.03,
    "hypothetical_total_portfolio_dollars": 100000,
    "benchmark_net_return": 0.08,
    "sleeve_net_returns": [0.05, 0.08, 0.11],
    "stress_benchmark_net_return": -0.30,
    "stress_sleeve_net_returns": [-0.10, -0.30, -0.40],
    "hybrid_target_private_weight": 0.40,
    "scope": "One-period weighted net returns; no rebalancing, trading, taxes, cash-flow or prediction model. Expenses illustrated separately and not subtracted twice from net returns.",
}
save_once("parameters.json", parameters)
results = {
    "return_cases": [{"sleeve_net_return": r, "portfolio_net_return": 0.9 * 0.08 + 0.1 * r} for r in parameters["sleeve_net_returns"]],
    "stress_cases": [{"sleeve_net_return": r, "portfolio_net_return": 0.9 * -0.30 + 0.1 * r} for r in parameters["stress_sleeve_net_returns"]],
    "blended_expense_ratio": 0.9 * 0.0003 + 0.1 * 0.03,
    "blended_annual_expense_dollars": 100000 * (0.9 * 0.0003 + 0.1 * 0.03),
    "all_voo_annual_expense_dollars": 100000 * 0.0003,
    "hybrid_lookthrough_private_allocation": 0.1 * 0.4,
    "minimum_portfolio_for_25000_at_10_percent": 25000 / 0.1,
    "minimum_portfolio_for_5000_at_10_percent": 5000 / 0.1,
}
save_once("scenarios.json", results)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    sources = list(pool.map(archive, DOCS.items()))
save_once("source-downloads.json", sources)
manifest = []
for path in sorted(ROOT.iterdir()):
    if path.is_file() and path.name != "hashes.json":
        manifest.append({"file": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
save_once("hashes.json", manifest)
print(json.dumps({"sources": sources, "scenarios": results}, indent=2))
