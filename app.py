"""
Web Server for the Zomato-Style Online Food Order System Simulation.

Serves static frontend files from ./static and exposes a JSON REST API
backed by ZomatoOrderSystem (MinHeapPriorityQueue + FIFOQueue).

Run with:
    python app.py
Then open http://127.0.0.1:8000 in your browser.
"""

import json
import os
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, List
from urllib.parse import urlparse

from food_order_system import FoodOrder, ZomatoOrderSystem

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")

order_system = ZomatoOrderSystem()

RESTAURANT_MENU = [
    {
        "id": "biryani-blues",
        "name": "Biryani Blues",
        "cuisine": "Biryani, Mughlai, North Indian",
        "rating": 4.4,
        "eta": "28 mins",
        "items": [
            {"id": "bb-1", "name": "Hyderabadi Chicken Biryani", "price": 349, "veg": False, "desc": "Slow-cooked basmati rice with aromatic spices"},
            {"id": "bb-2", "name": "Paneer Dum Biryani", "price": 310, "veg": True, "desc": "Spiced cottage cheese layered with saffron rice"},
            {"id": "bb-3", "name": "Chicken 65 Starter", "price": 249, "veg": False, "desc": "Crispy fried spiced chicken bites"},
            {"id": "bb-4", "name": "Burani Raita", "price": 69, "veg": True, "desc": "Chilled yogurt with roasted cumin and garlic"},
        ],
    },
    {
        "id": "dominos",
        "name": "Domino's Pizza",
        "cuisine": "Pizza, Italian, Fast Food",
        "rating": 4.3,
        "eta": "25 mins",
        "items": [
            {"id": "dm-1", "name": "Farmhouse Pizza (Medium)", "price": 429, "veg": True, "desc": "Crisp capsicum, mushroom, tomato & mozzarella"},
            {"id": "dm-2", "name": "Pepper Barbecue Chicken Pizza", "price": 479, "veg": False, "desc": "Smoky BBQ chicken with melted cheese"},
            {"id": "dm-3", "name": "Garlic Breadsticks & Dip", "price": 149, "veg": True, "desc": "Freshly baked herb garlic breadsticks"},
            {"id": "dm-4", "name": "Choco Lava Cake", "price": 109, "veg": True, "desc": "Warm chocolate cake with molten center"},
        ],
    },
    {
        "id": "burger-king",
        "name": "Burger King",
        "cuisine": "Burgers, American, Beverages",
        "rating": 4.2,
        "eta": "22 mins",
        "items": [
            {"id": "bk-1", "name": "Crispy Veg Whopper Meal", "price": 259, "veg": True, "desc": "Signature veg whopper with medium fries & cola"},
            {"id": "bk-2", "name": "Chicken Whopper", "price": 229, "veg": False, "desc": "Flame-grilled chicken patty with fresh veggies"},
            {"id": "bk-3", "name": "Peri Peri Fries (Large)", "price": 139, "veg": True, "desc": "Crispy golden fries tossed in peri-peri spice"},
            {"id": "bk-4", "name": "Chocolate Thick Shake", "price": 159, "veg": True, "desc": "Rich creamy Belgian chocolate shake"},
        ],
    },
    {
        "id": "haldirams",
        "name": "Haldiram's",
        "cuisine": "North Indian, Street Food, Sweets",
        "rating": 4.5,
        "eta": "30 mins",
        "items": [
            {"id": "hd-1", "name": "Chole Bhature", "price": 190, "veg": True, "desc": "Fluffy bhature served with spiced Amritsari chole"},
            {"id": "hd-2", "name": "Special Veg Thali", "price": 295, "veg": True, "desc": "Dal makhani, paneer, 2 rotis, rice, gulab jamun"},
            {"id": "hd-3", "name": "Raj Kachori", "price": 145, "veg": True, "desc": "Crispy stuffed kachori with curd & chutneys"},
            {"id": "hd-4", "name": "Sweet Mango Lassi", "price": 85, "veg": True, "desc": "Traditional churned mango yogurt drink"},
        ],
    },
]


def serialize_order(order: FoodOrder) -> Dict[str, Any]:
    """Convert a FoodOrder instance into a JSON-serializable dictionary."""
    return {
        "order_id": order.order_id,
        "customer_name": order.customer_name,
        "restaurant_name": order.restaurant_name,
        "items": order.items,
        "total_amount": order.total_amount,
        "is_prepaid": order.is_prepaid,
        "is_urgent": order.is_urgent,
        "priority_level": order.priority_level,
        "priority_label": order.priority_label,
        "payment_mode": order.payment_mode,
        "sequence_number": order.sequence_number,
        "created_at": order.created_at,
        "served_at": order.served_at,
        "status": order.status,
        "queue_source": "Priority Min-Heap" if order.priority_level < 4 else "Standard FIFO Queue",
    }


def build_state_payload() -> Dict[str, Any]:
    """Build full simulation state for the frontend dashboard."""
    next_order = order_system.peek_next_order()
    return {
        "stats": order_system.get_stats(),
        "next_order": serialize_order(next_order) if next_order else None,
        "priority_queue": [serialize_order(o) for o in order_system.priority_queue.to_sorted_list()],
        "standard_queue": [serialize_order(o) for o in order_system.standard_queue.to_list()],
        "served_history": [serialize_order(o) for o in reversed(order_system.served_history)],
    }


def load_sample_batch() -> List[FoodOrder]:
    """Add a realistic batch of Zomato-style orders covering P1-P4."""
    sample_data = [
        ("Aarav Sharma", "Biryani Blues", ["Hyderabadi Chicken Biryani", "Raita"], 349.0, False, False),
        ("Priya Nair", "Domino's Pizza", ["Farmhouse Pizza", "Garlic Bread"], 520.0, True, False),
        ("Rohan Verma", "Burger King", ["Whopper Meal", "Fries"], 299.0, False, True),
        ("Sneha Iyer", "Haldiram's", ["Chole Bhature", "Lassi"], 240.0, False, False),
        ("Kabir Mehta", "Truffles", ["All American Cheese Burger"], 410.0, True, True),
        ("Ananya Rao", "Meghana Foods", ["Paneer Biryani"], 310.0, True, False),
        ("Vikram Singh", "KFC", ["Zinger Box"], 380.0, True, True),
    ]
    created: List[FoodOrder] = []
    for name, restaurant, items, amount, prepaid, urgent in sample_data:
        created.append(
            order_system.place_order(
                customer_name=name,
                restaurant_name=restaurant,
                items=items,
                total_amount=amount,
                is_prepaid=prepaid,
                is_urgent=urgent,
            )
        )
    return created


class OrderSystemHandler(SimpleHTTPRequestHandler):
    """HTTP request handler serving the REST API and static frontend."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, directory=STATIC_DIR, **kwargs)

    def _send_json(self, payload: Dict[str, Any], status: int = HTTPStatus.OK) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> Dict[str, Any]:
        content_length = int(self.headers.get("Content-Length", "0"))
        if content_length == 0:
            return {}
        raw = self.rfile.read(content_length)
        return json.loads(raw.decode("utf-8"))

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/menu":
            self._send_json({"restaurants": RESTAURANT_MENU})
            return
        if parsed.path == "/api/state":
            self._send_json(build_state_payload())
            return
        if parsed.path == "/":
            self.path = "/index.html"
        super().do_GET()

    def do_POST(self) -> None:
        global order_system
        parsed = urlparse(self.path)

        try:
            if parsed.path == "/api/orders":
                data = self._read_json_body()
                raw_items = data.get("items", [])
                if isinstance(raw_items, str):
                    items = [x.strip() for x in raw_items.split(",") if x.strip()]
                else:
                    items = [str(x).strip() for x in raw_items if str(x).strip()]

                order = order_system.place_order(
                    customer_name=str(data.get("customer_name", "")),
                    restaurant_name=str(data.get("restaurant_name", "")),
                    items=items,
                    total_amount=float(data.get("total_amount", 0)),
                    is_prepaid=bool(data.get("is_prepaid", False)),
                    is_urgent=bool(data.get("is_urgent", False)),
                )
                self._send_json(
                    {
                        "message": f"Order {order.order_id} placed into { 'Priority Min-Heap' if order.priority_level < 4 else 'Standard FIFO Queue' }.",
                        "order": serialize_order(order),
                        "state": build_state_payload(),
                    },
                    status=HTTPStatus.CREATED,
                )
                return

            if parsed.path == "/api/orders/serve":
                served = order_system.serve_next_order()
                if served is None:
                    self._send_json(
                        {
                            "message": "No pending orders to serve.",
                            "served_order": None,
                            "state": build_state_payload(),
                        }
                    )
                    return
                self._send_json(
                    {
                        "message": f"Served {served.order_id} ({served.customer_name}) from { 'Priority Min-Heap' if served.priority_level < 4 else 'Standard FIFO Queue' }.",
                        "served_order": serialize_order(served),
                        "state": build_state_payload(),
                    }
                )
                return

            if parsed.path == "/api/orders/sample":
                added = load_sample_batch()
                self._send_json(
                    {
                        "message": f"Loaded {len(added)} sample Foodie orders.",
                        "state": build_state_payload(),
                    }
                )
                return

            if parsed.path == "/api/reset":
                order_system = ZomatoOrderSystem()
                self._send_json(
                    {
                        "message": "Simulation reset.",
                        "state": build_state_payload(),
                    }
                )
                return

            self._send_json({"error": "Endpoint not found."}, status=HTTPStatus.NOT_FOUND)
        except (ValueError, json.JSONDecodeError) as exc:
            self._send_json({"error": str(exc)}, status=HTTPStatus.BAD_REQUEST)

    def log_message(self, format: str, *args: Any) -> None:
        # Keep console output clean
        pass


def run_server(host: str = "127.0.0.1", port: int = 8000) -> None:
    server = ThreadingHTTPServer((host, port), OrderSystemHandler)
    print(f"Foodie Order System Web UI running at http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server.")
    finally:
        server.server_close()


if __name__ == "__main__":
    run_server()
