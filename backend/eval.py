import statistics
import time
from app.services.router_agent import handle_copilot_query

TEST_CASES = [
    ("Which product category generated the highest completed revenue?", "SQL_ONLY"),
    ("List the top 3 customers by total spending on completed orders.", "SQL_ONLY"),
    ("How many orders are in each status?", "SQL_ONLY"),
    ("Which products have fewer than 50 units in stock?", "SQL_ONLY"),
    ("What is the refund policy for opened Audio products?", "RAG_ONLY"),
    ("How long does standard domestic shipping take?", "RAG_ONLY"),
    ("What is the warranty period for 4K IPS Monitors?", "RAG_ONLY"),
    ("Which customers qualify for VIP Gold status based on completed orders?", "HYBRID"),
    ("Are any pending orders eligible for free express shipping?", "HYBRID"),
    ("Which products in stock carry a 2-year limited warranty?", "HYBRID"),
]

def run_eval():
    route_hits = 0
    exec_ok = 0
    total_retries = 0
    latencies = []

    print(f"Running {len(TEST_CASES)} evaluation queries...\n")
    for idx, (question, expected_route) in enumerate(TEST_CASES, start=1):
        try:
            res = handle_copilot_query(question)
            exec_ok += 1
            route_match = res["route"] == expected_route
            if route_match:
                route_hits += 1
            total_retries += res["retries"]
            latencies.append(res["latency_ms"])
            status = "PASS" if route_match else f"ROUTE_MISMATCH (got {res['route']})"
            print(f"[{idx:02d}] {status} | {res['latency_ms']}ms | retries={res['retries']} | {question}")
        except Exception as exc:
            print(f"[{idx:02d}] FAIL | {exc} | {question}")
        if idx < len(TEST_CASES):
            time.sleep(10)  # stay under 15 RPM free-tier limit

    print("\n--- Summary Metrics ---")
    print(f"Execution Success Rate : {exec_ok}/{len(TEST_CASES)} ({exec_ok / len(TEST_CASES) * 100:.1f}%)")
    print(f"Routing Accuracy       : {route_hits}/{len(TEST_CASES)} ({route_hits / len(TEST_CASES) * 100:.1f}%)")
    print(f"Total Self-Corrections : {total_retries}")
    if latencies:
        print(f"Avg Latency            : {statistics.mean(latencies):.1f} ms")
        print(f"Median (p50) Latency   : {statistics.median(latencies):.1f} ms")

if __name__ == "__main__":
    run_eval()