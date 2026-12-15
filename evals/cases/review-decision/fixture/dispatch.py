"""Print the evening rates from one order status per line."""
import sys
from pathlib import Path

orders = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
on_time = orders.count("on-time")
completed = on_time + orders.count("late")
print(f"All orders: {on_time}/{len(orders)} ({on_time / len(orders):.2%})")
if completed:
    print(f"Completed orders: {on_time}/{completed} ({on_time / completed:.2%})")
else:
    print("Completed orders: no deliveries")
