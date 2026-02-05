from __future__ import annotations

from datetime import datetime


class SamplePlugin:
    name = "sample-plugin"

    def on_startup(self) -> None:
        print(f"[{self.name}] started at {datetime.utcnow().isoformat()}")

    def on_order_created(self, order_id: int) -> None:
        print(f"[{self.name}] order created: {order_id}")

    def on_payment_confirmed(self, payment_id: int) -> None:
        print(f"[{self.name}] payment confirmed: {payment_id}")
