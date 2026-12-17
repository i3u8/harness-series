# E6: run Hermes' own keep-alive economics (agent/prompt_cache_lifecycle/economics.py) on a pricing stub.
import sys, types
from decimal import Decimal
sys.path.insert(0, sys.argv[1])
from agent.prompt_cache_lifecycle.economics import evaluate_economics
# Claude Sonnet-class list prices per 1M tokens: input 3, output 15, cache read 0.30, 1h cache write 6
P = types.SimpleNamespace(input_cost_per_million=Decimal("3"), output_cost_per_million=Decimal("15"),
    cache_read_cost_per_million=Decimal("0.30"), cache_write_cost_per_million=Decimal("6"), request_cost=None)
for cached in (800, 20_000, 100_000):
    spent, n = 0.0, 0
    first = evaluate_economics(P, cached)
    while True:
        d = evaluate_economics(P, cached, spent_usd=spent)
        if d.action != "warm": break
        spent += d.warm_cost; n += 1
    print(f"prefix {cached:>7,} tok | one refresh ${first.warm_cost:.4f} vs rewrite ${first.miss_cost:.4f} | first={first.action:<4} | refreshes before stop={n:>2} (spent ${spent:.3f}) | stop: {d.stop_reason}")
