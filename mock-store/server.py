"""Ultra-minimal 10-product mock e-commerce store compatible with CustomRestAdapter."""

import json
import os
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

PORT = int(os.environ.get("MOCK_STORE_PORT", "8090"))
EXPECTED_API_KEY = os.environ.get("MOCK_STORE_API_KEY", "").strip()
HTML_PATH = Path(__file__).parent / "index.html"
LOCK = threading.Lock()

INITIAL_PRODUCTS = [
    {"sku": "NAR-500", "product_sku": "NAR", "product_name": "Ev Yapımı Nar Ekşisi", "variant_label": "500 ml Şişe", "size_tag": "500ml", "category": "Sos & Ekşi", "description": "%100 doğal katkısız ev yapımı nar ekşisi (500 ml cam şişe)", "name": "Ev Yapımı Nar Ekşisi 500 ml", "price": 260.0, "currency": "TRY", "stock": 15},
    {"sku": "NAR-250", "product_sku": "NAR", "product_name": "Ev Yapımı Nar Ekşisi", "variant_label": "250 ml Şişe", "size_tag": "250ml", "category": "Sos & Ekşi", "description": "%100 doğal katkısız ev yapımı nar ekşisi (250 ml cam şişe)", "name": "Ev Yapımı Nar Ekşisi 250 ml", "price": 150.0, "currency": "TRY", "stock": 20},
    {"sku": "ELM-500", "product_sku": "ELM-500", "product_name": "Doğal Elma Sirkesi", "variant_label": "500 ml Şişe", "size_tag": "500ml", "category": "Sirke", "description": "Doğal fermantasyon ev yapımı elma sirkesi", "name": "Doğal Elma Sirkesi 500 ml", "price": 95.0, "currency": "TRY", "stock": 30},
    {"sku": "ALC-500", "product_sku": "ALC-500", "product_name": "Doğal Alıç Sirkesi", "variant_label": "500 ml Şişe", "size_tag": "500ml", "category": "Sirke", "description": "Doğal fermantasyon alıç sirkesi", "name": "Doğal Alıç Sirkesi 500 ml", "price": 120.0, "currency": "TRY", "stock": 12},
    {"sku": "UZM-500", "product_sku": "UZM-500", "product_name": "Üzüm Sirkesi", "variant_label": "500 ml Şişe", "size_tag": "500ml", "category": "Sirke", "description": "Geleneksel doğal üzüm sirkesi", "name": "Üzüm Sirkesi 500 ml", "price": 90.0, "currency": "TRY", "stock": 25},
    {"sku": "ZEY-1L", "product_sku": "ZEY", "product_name": "Soğuk Sıkım Zeytinyağı", "variant_label": "1 L Şişe", "size_tag": "1L", "category": "Zeytinyağı", "description": "Erken hasat soğuk sıkım sızma zeytinyağı (1 litre)", "name": "Soğuk Sıkım Zeytinyağı 1 L", "price": 480.0, "currency": "TRY", "stock": 10},
    {"sku": "ZEY-500", "product_sku": "ZEY", "product_name": "Soğuk Sıkım Zeytinyağı", "variant_label": "500 ml Şişe", "size_tag": "500ml", "category": "Zeytinyağı", "description": "Erken hasat soğuk sıkım sızma zeytinyağı (500 ml)", "name": "Soğuk Sıkım Zeytinyağı 500 ml", "price": 260.0, "currency": "TRY", "stock": 18},
    {"sku": "BAL-850", "product_sku": "BAL-850", "product_name": "Çiçek Balı", "variant_label": "850 g Kavanoz", "size_tag": "850g", "category": "Bal & Kahvaltılık", "description": "Yüksek yayla doğal süzme çiçek balı", "name": "Çiçek Balı 850 g", "price": 390.0, "currency": "TRY", "stock": 8},
    {"sku": "TAH-500", "product_sku": "TAH-500", "product_name": "Taş Değirmen Tahin", "variant_label": "500 g Kavanoz", "size_tag": "500g", "category": "Bal & Kahvaltılık", "description": "Yerli susamdan taş değirmen çifte kavrulmuş tahin", "name": "Taş Değirmen Tahin 500 g", "price": 165.0, "currency": "TRY", "stock": 14},
    {"sku": "PEK-700", "product_sku": "PEK-700", "product_name": "Keçiboynuzu Pekmezi", "variant_label": "700 g Kavanoz", "size_tag": "700g", "category": "Bal & Kahvaltılık", "description": "Soğuk pres doğal keçiboynuzu (harnup) pekmezi", "name": "Keçiboynuzu Pekmezi 700 g", "price": 180.0, "currency": "TRY", "stock": 5},
]

PRODUCTS = [dict(p) for p in INITIAL_PRODUCTS]
ORDERS: dict[str, dict] = {}


def _find_product(sku: str) -> dict | None:
    sku_norm = unquote(sku or "").strip().lower()
    return next((p for p in PRODUCTS if p["sku"].lower() == sku_norm), None)


class MockStoreHandler(BaseHTTPRequestHandler):
    def _send_json(self, code: int, payload: object) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization, X-API-Key")
        self.end_headers()
        self.wfile.write(raw)

    def _check_auth(self) -> bool:
        if not EXPECTED_API_KEY:
            return True
        auth = (self.headers.get("Authorization") or self.headers.get("X-API-Key") or "").strip()
        if auth == EXPECTED_API_KEY or auth == f"Bearer {EXPECTED_API_KEY}":
            return True
        self._send_json(401, {"error": "Unauthorized"})
        return False

    def do_OPTIONS(self) -> None:
        self._send_json(204, {})

    def do_GET(self) -> None:
        path = urlparse(self.path).path.rstrip("/") or "/"
        if path in ("/", "/index.html"):
            raw = HTML_PATH.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return

        if path == "/health":
            self._send_json(200, {"status": "ok", "products": len(PRODUCTS), "orders": len(ORDERS)})
            return

        if path in ("/api/products", "/products"):
            if path == "/products" and not self._check_auth():
                return
            with LOCK:
                self._send_json(200, {"products": [dict(p) for p in PRODUCTS]})
            return

        if path in ("/api/orders", "/orders"):
            if path == "/orders" and not self._check_auth():
                return
            with LOCK:
                self._send_json(200, {"orders": list(ORDERS.values())})
            return

        # CustomRestAdapter: GET /stock/{sku}
        if path.startswith("/stock/"):
            if not self._check_auth():
                return
            sku = path.split("/stock/", 1)[1]
            with LOCK:
                prod = _find_product(sku)
                if not prod:
                    self._send_json(404, {"error": f"SKU not found: {sku}"})
                    return
                self._send_json(200, {"sku": prod["sku"], "stock_qty": prod["stock"], "stock": prod["stock"]})
            return

        # CustomRestAdapter: GET /price/{sku}
        if path.startswith("/price/"):
            if not self._check_auth():
                return
            sku = path.split("/price/", 1)[1]
            with LOCK:
                prod = _find_product(sku)
                if not prod:
                    self._send_json(404, {"error": f"SKU not found: {sku}"})
                    return
                self._send_json(200, {"sku": prod["sku"], "price": f"{prod['price']:.2f}", "currency": prod["currency"]})
            return

        if path.startswith("/api/products/"):
            sku = path.split("/api/products/", 1)[1]
            with LOCK:
                prod = _find_product(sku)
                if not prod:
                    self._send_json(404, {"error": "Product not found"})
                    return
                self._send_json(200, dict(prod))
            return

        # CustomRestAdapter: GET /orders/{external_order_id}
        if path.startswith("/orders/"):
            if not self._check_auth():
                return
            order_id = unquote(path.split("/orders/", 1)[1]).strip()
            with LOCK:
                order = ORDERS.get(order_id)
                if not order:
                    self._send_json(404, {"error": f"Order not found: {order_id}"})
                    return
                self._send_json(200, dict(order))
            return

        self._send_json(404, {"error": "Not found"})

    def do_POST(self) -> None:
        path = urlparse(self.path).path.rstrip("/")

        # Reset helper for repeatable testing
        if path == "/api/reset":
            with LOCK:
                PRODUCTS.clear()
                PRODUCTS.extend(dict(p) for p in INITIAL_PRODUCTS)
                ORDERS.clear()
            self._send_json(200, {"reset": True})
            return

        # CustomRestAdapter: POST /orders/{external_order_id}/cancel
        if path.startswith("/orders/") and path.endswith("/cancel"):
            if not self._check_auth():
                return
            order_id = unquote(path[len("/orders/") : -len("/cancel")]).strip("/")
            with LOCK:
                order = ORDERS.get(order_id)
                if not order:
                    self._send_json(404, {"error": f"Order not found: {order_id}"})
                    return
                if order["status"] != "CANCELLED":
                    for item in order["items"]:
                        prod = _find_product(item["sku"])
                        if prod:
                            prod["stock"] += int(item["quantity"])
                    order["status"] = "CANCELLED"
                self._send_json(200, dict(order))
            return

        # CustomRestAdapter: POST /orders  (also browser UI: POST /api/orders)
        if path in ("/orders", "/api/orders"):
            if path == "/orders" and not self._check_auth():
                return
            length = int(self.headers.get("Content-Length", "0") or 0)
            body = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
            items = body.get("items") or []
            if not items:
                self._send_json(400, {"error": "Cart is empty"})
                return

            with LOCK:
                # 1. Validate all items before mutating stock
                validated: list[tuple[dict, int]] = []
                for entry in items:
                    prod = _find_product(str(entry.get("sku", "")))
                    qty = int(entry.get("quantity", 0) or 0)
                    if not prod or qty <= 0 or prod["stock"] < qty:
                        self._send_json(400, {"error": f"Invalid or insufficient stock for SKU: {entry.get('sku')}"})
                        return
                    validated.append((prod, qty))

                # 2. Deduct stock atomically
                total = 0.0
                order_items = []
                for prod, qty in validated:
                    prod["stock"] -= qty
                    line_total = round(prod["price"] * qty, 2)
                    total = round(total + line_total, 2)
                    order_items.append(
                        {"sku": prod["sku"], "name": prod["name"], "quantity": qty, "unit_price": prod["price"]}
                    )

                ext_id = f"MOCK-{uuid.uuid4().hex[:6].upper()}"
                order = {
                    "id": ext_id,
                    "external_order_id": ext_id,
                    "source_order_number": str(body.get("order_number", "")).strip(),
                    "source": "ai_assistant" if path == "/orders" else "web_checkout",
                    "customer_name": str(body.get("customer_name", "")).strip(),
                    "phone": str(body.get("customer_phone") or body.get("phone") or "").strip(),
                    "address": str(body.get("shipping_address") or body.get("address") or "").strip(),
                    "payment_method": str(body.get("payment_method", "COD")).strip(),
                    "items": order_items,
                    "total": total,
                    "currency": "TRY",
                    "status": "CONFIRMED",
                }
                ORDERS[ext_id] = order
                self._send_json(201, dict(order))
            return

        self._send_json(404, {"error": "Not found"})

    def log_message(self, format: str, *args) -> None:
        print(f"[mock-store] {self.address_string()} - {format % args}", flush=True)


if __name__ == "__main__":
    print(f"Mock store running on http://127.0.0.1:{PORT}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORT), MockStoreHandler).serve_forever()
