"""
Zomato-Style Online Food Order System - Interactive CLI & Automated Simulation.

Run with:
    python main.py          # Interactive menu
    python main.py --demo   # Run automated demonstration directly
"""

import argparse
from typing import List

from food_order_system import FoodOrder, ZomatoOrderSystem


def print_header(title: str) -> None:
    print("\n" + "=" * 75)
    print(f"  {title}")
    print("=" * 75)


def display_queues(system: ZomatoOrderSystem) -> None:
    """Display current state of both Priority Queue (Min-Heap) and Standard Queue (FIFO)."""
    print_header("CURRENT QUEUE STATUS")

    priority_orders = system.priority_queue.to_sorted_list()
    print(f"\n[1] Priority Queue (Min-Heap) - {len(priority_orders)} order(s):")
    if not priority_orders:
        print("    (empty)")
    else:
        for idx, order in enumerate(priority_orders, start=1):
            print(f"    {idx}. {order.summary()}")

    standard_orders = system.standard_queue.to_list()
    print(f"\n[2] Standard Queue (FIFO Linked List) - {len(standard_orders)} order(s):")
    if not standard_orders:
        print("    (empty)")
    else:
        for idx, order in enumerate(standard_orders, start=1):
            print(f"    {idx}. {order.summary()}")


def display_served_history(system: ZomatoOrderSystem) -> None:
    print_header("SERVED ORDER HISTORY")
    if not system.served_history:
        print("  No orders have been served yet.")
        return
    for idx, order in enumerate(system.served_history, start=1):
        print(f"  {idx}. {order.summary()} | Served at {order.served_at}")


def display_stats(system: ZomatoOrderSystem) -> None:
    stats = system.get_stats()
    print_header("SYSTEM STATISTICS")
    print(f"  Total Orders Placed   : {stats['total_placed']}")
    print(f"  Pending (Priority)    : {stats['pending_priority']}")
    print(f"  Pending (Standard)    : {stats['pending_standard']}")
    print(f"  Total Pending         : {stats['total_pending']}")
    print(f"  Total Served          : {stats['total_served']}")


def load_sample_orders(system: ZomatoOrderSystem) -> List[FoodOrder]:
    """Load a realistic batch of Zomato-style orders covering all priority levels."""
    sample_data = [
        ("Aarav Sharma", "Biryani Blues", ["Hyderabadi Chicken Biryani", "Raita"], 349.0, False, False),
        ("Priya Nair", "Domino's Pizza", ["Farmhouse Pizza", "Garlic Bread"], 520.0, True, False),
        ("Rohan Verma", "Burger King", ["Whopper Meal", "Fries"], 299.0, False, True),
        ("Sneha Iyer", "Haldiram's", ["Chole Bhature", "Lassi"], 240.0, False, False),
        ("Kabir Mehta", "Truffles", ["All American Cheese Burger"], 410.0, True, True),
        ("Ananya Rao", "Meghana Foods", ["Paneer Biryani"], 310.0, True, False),
        ("Vikram Singh", "KFC", ["Zinger Box"], 380.0, True, True),
    ]
    placed = []
    for name, restaurant, items, amount, prepaid, urgent in sample_data:
        placed.append(
            system.place_order(
                customer_name=name,
                restaurant_name=restaurant,
                items=items,
                total_amount=amount,
                is_prepaid=prepaid,
                is_urgent=urgent,
            )
        )
    return placed


def run_automated_demo() -> None:
    """Run a step-by-step automated simulation showing FIFO & Priority Queue behavior."""
    system = ZomatoOrderSystem()
    print_header("ZOMATO ONLINE FOOD ORDER SYSTEM - AUTOMATED SIMULATION")

    print("\nPlacing 7 incoming orders...")
    placed_orders = load_sample_orders(system)
    for order in placed_orders:
        queue_type = "Priority Min-Heap" if order.priority_level < 4 else "Standard FIFO Queue"
        print(f"  + Placed -> {order.summary()}  ==> Routed to [{queue_type}]")

    display_queues(system)

    print_header("SERVING ORDERS IN DISPATCH ORDER")
    step = 1
    while system.pending_count() > 0:
        order = system.serve_next_order()
        assert order is not None
        source = "Priority Min-Heap" if order.priority_level < 4 else "Standard FIFO Queue"
        print(f"  Step {step}: Served {order.order_id} ({order.customer_name}) | {order.priority_label} | from {source}")
        step += 1

    display_stats(system)
    print("\nSimulation complete: Urgent + Pre-paid orders were prioritized,")
    print("equal-priority orders preserved FIFO order, and Standard COD orders")
    print("were served sequentially after priority orders.\n")


def prompt_yes_no(prompt_text: str) -> bool:
    while True:
        choice = input(prompt_text).strip().lower()
        if choice in ("y", "yes"):
            return True
        if choice in ("n", "no"):
            return False
        print("  Please enter 'y' or 'n'.")


def interactive_place_order(system: ZomatoOrderSystem) -> None:
    print("\n--- Place New Zomato Order ---")
    customer = input("Customer Name: ").strip()
    restaurant = input("Restaurant Name: ").strip()
    raw_items = input("Items (comma-separated): ").strip()
    items = [item.strip() for item in raw_items.split(",") if item.strip()]

    try:
        amount = float(input("Total Amount (Rs.): ").strip())
        is_prepaid = prompt_yes_no("Is the order Pre-paid? (y/n): ")
        is_urgent = prompt_yes_no("Is this an Urgent / Express order? (y/n): ")
        order = system.place_order(
            customer_name=customer,
            restaurant_name=restaurant,
            items=items,
            total_amount=amount,
            is_prepaid=is_prepaid,
            is_urgent=is_urgent,
        )
        print(f"\n  Order placed successfully: {order.summary()}")
    except ValueError as exc:
        print(f"\n  Error placing order: {exc}")


def run_interactive_cli() -> None:
    system = ZomatoOrderSystem()
    while True:
        print_header("ZOMATO ONLINE FOOD ORDER SYSTEM (DSA SIMULATION)")
        print("  1. Place a new order")
        print("  2. Serve next order")
        print("  3. Peek next order to be served")
        print("  4. View pending queues (Priority & Standard)")
        print("  5. View served order history")
        print("  6. View system statistics")
        print("  7. Load sample Zomato orders")
        print("  8. Run full automated demo")
        print("  0. Exit")

        choice = input("\nSelect an option (0-8): ").strip()
        if choice == "1":
            interactive_place_order(system)
        elif choice == "2":
            order = system.serve_next_order()
            if order is None:
                print("\n  No pending orders to serve.")
            else:
                print(f"\n  Served -> {order.summary()}")
        elif choice == "3":
            order = system.peek_next_order()
            if order is None:
                print("\n  No pending orders.")
            else:
                print(f"\n  Next to serve -> {order.summary()}")
        elif choice == "4":
            display_queues(system)
        elif choice == "5":
            display_served_history(system)
        elif choice == "6":
            display_stats(system)
        elif choice == "7":
            orders = load_sample_orders(system)
            print(f"\n  Loaded {len(orders)} sample orders.")
        elif choice == "8":
            run_automated_demo()
        elif choice == "0":
            print("\nExiting Zomato Order Simulation. Goodbye!")
            break
        else:
            print("\n  Invalid option. Please choose between 0 and 8.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Zomato-style Online Food Order System Simulation")
    parser.add_argument("--demo", action="store_true", help="Run automated simulation and exit")
    args = parser.parse_args()

    if args.demo:
        run_automated_demo()
    else:
        run_interactive_cli()


if __name__ == "__main__":
    main()
