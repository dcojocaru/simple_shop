from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Protocol


class PaymentProvider(Protocol):
    name: str

    def create_payment(self, order_id: int, amount: float) -> "PaymentResponse": ...

    def confirm_payment(self, provider_reference: str) -> "PaymentResponse": ...


@dataclass
class PaymentResponse:
    provider_reference: str
    status: str


class DummyPaymentProvider:
    name = "dummy"

    def create_payment(self, order_id: int, amount: float) -> PaymentResponse:
        reference = f"dummy-{order_id}-{uuid.uuid4().hex[:8]}"
        return PaymentResponse(provider_reference=reference, status="initiated")

    def confirm_payment(self, provider_reference: str) -> PaymentResponse:
        return PaymentResponse(provider_reference=provider_reference, status="paid")


class PaymentProviderRegistry:
    def __init__(self) -> None:
        self._providers: dict[str, PaymentProvider] = {}

    def register(self, provider: PaymentProvider) -> None:
        self._providers[provider.name] = provider

    def get(self, name: str) -> PaymentProvider:
        if name not in self._providers:
            raise KeyError(f"Payment provider '{name}' is not registered")
        return self._providers[name]


def build_registry() -> PaymentProviderRegistry:
    registry = PaymentProviderRegistry()
    registry.register(DummyPaymentProvider())
    return registry
