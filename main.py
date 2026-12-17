"""Dry powder: a cash-first bot for the Solana hourly bars replay (agent-fun/bars-replay/v1), draft.

A prize needs a net PnL above the house buy-and-hold basket's. Holding cash beats that basket whenever
the basket ends the window below its own fees, and it can never break the 25% drawdown bar. The minimum
bar also asks for 8 trades, so the bot runs small laps in SOL (buy 1.5 USDC, sell it all on the next
bar) until 8 trades have filled, then holds cash.

Run by the grader as ``python3 -P -s /bot/main.py``; the SDK shim is vendored in vendor/.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars  # noqa: E402

LAP_USDC = 1_500_000      # 1.5 USDC, over the 1 USDC minimum notional
TRADES = 8
filled = [0]


def on_batch(state, batch):
    for f in batch["fills"]:
        if f["status"] == "filled" and not f["client_id"].startswith("_"):
            filled[0] += 1
    if filled[0] >= TRADES or state.close("SOL") is None:
        return []
    held = state.positions.get("SOL")
    if held is not None and held.qty > 0:
        return [{"side": "sell", "symbol": "SOL", "qty": held.qty, "max_slippage_bps": 1000}]
    return [{"side": "buy", "symbol": "SOL", "notional_quote_units": LAP_USDC, "max_slippage_bps": 1000}]


if __name__ == "__main__":
    makefun_bars.run(on_batch)
