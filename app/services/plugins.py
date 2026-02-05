from __future__ import annotations

import importlib
import os
from dataclasses import dataclass
from typing import Protocol


class Plugin(Protocol):
    name: str

    def on_startup(self) -> None: ...

    def on_order_created(self, order_id: int) -> None: ...

    def on_payment_confirmed(self, payment_id: int) -> None: ...


@dataclass
class PluginRegistry:
    plugins: list[Plugin]

    def run_startup(self) -> None:
        for plugin in self.plugins:
            plugin.on_startup()

    def notify_order_created(self, order_id: int) -> None:
        for plugin in self.plugins:
            plugin.on_order_created(order_id)

    def notify_payment_confirmed(self, payment_id: int) -> None:
        for plugin in self.plugins:
            plugin.on_payment_confirmed(payment_id)


class NoopPlugin:
    name = "noop"

    def on_startup(self) -> None:
        return None

    def on_order_created(self, order_id: int) -> None:
        return None

    def on_payment_confirmed(self, payment_id: int) -> None:
        return None


def load_plugins() -> PluginRegistry:
    plugin_paths = [
        path.strip()
        for path in os.getenv("SHOP_PLUGINS", "").split(",")
        if path.strip()
    ]
    plugins: list[Plugin] = []

    for plugin_path in plugin_paths:
        module_path, _, attr = plugin_path.partition(":")
        if not module_path or not attr:
            continue
        module = importlib.import_module(module_path)
        plugin_cls = getattr(module, attr)
        plugins.append(plugin_cls())

    if not plugins:
        plugins.append(NoopPlugin())

    return PluginRegistry(plugins=plugins)
