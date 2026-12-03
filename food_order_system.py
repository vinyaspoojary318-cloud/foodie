"""
Online Food Order System (Zomato-style) - Core Data Structures & Simulation Logic.

Demonstrates:
1. FIFO Queue (Singly Linked List implementation) for sequential standard orders.
2. Priority Queue (Binary Min-Heap implementation) for urgent and pre-paid orders,
   with FIFO tie-breaking via a monotonic sequence number.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Generic, List, Optional, Tuple, TypeVar

T = TypeVar("T")


# ---------------------------------------------------------------------------
# 1. FIFO Queue (Singly Linked List) - O(1) enqueue & dequeue
# ---------------------------------------------------------------------------

class _QueueNode(Generic[T]):
    """Internal node for the linked-list-based FIFO Queue."""

    def __init__(self, data: T) -> None:
        self.data: T = data
        self.next: Optional[_QueueNode[T]] = None


class FIFOQueue(Generic[T]):
    """
    First-In, First-Out (FIFO) Queue implemented using a singly linked list.

    Time Complexities:
        - enqueue:  O(1)
        - dequeue:  O(1)
        - peek:     O(1)
        - is_empty: O(1)
        - size:     O(1)
    """

    def __init__(self) -> None:
        self._front: Optional[_QueueNode[T]] = None
        self._rear: Optional[_QueueNode[T]] = None
        self._size: int = 0

    def enqueue(self, item: T) -> None:
        """Add an item to the rear of the queue."""
        node = _QueueNode(item)
        if self._rear is None:
            self._front = self._rear = node
        else:
            self._rear.next = node
            self._rear = node
        self._size += 1

    def dequeue(self) -> T:
        """Remove and return the item at the front of the queue."""
        if self._front is None:
            raise IndexError("Cannot dequeue from an empty FIFOQueue.")
        item = self._front.data
        self._front = self._front.next
        if self._front is None:
            self._rear = None
        self._size -= 1
        return item

    def peek(self) -> Optional[T]:
        """Return the front item without removing it, or None if empty."""
        return self._front.data if self._front is not None else None

    def is_empty(self) -> bool:
        """Return True if the queue has no elements."""
        return self._size == 0

    def size(self) -> int:
        """Return the number of elements in the queue."""
        return self._size

    def to_list(self) -> List[T]:
        """Return a list of items from front to rear without modifying the queue."""
        items: List[T] = []
        current = self._front
        while current is not None:
            items.append(current.data)
            current = current.next
        return items

    def __len__(self) -> int:
        return self._size


# ---------------------------------------------------------------------------
# 2. Priority Queue (Binary Min-Heap) - O(log n) push & pop
# ---------------------------------------------------------------------------

class MinHeapPriorityQueue(Generic[T]):
    """
    Priority Queue implemented using a binary min-heap stored in a dynamic list.

    Each entry is stored as (priority_key, item) where a smaller priority_key
    represents higher priority. Using a tuple like (priority_level, sequence_number)
    guarantees FIFO ordering among items with equal priority.

    Time Complexities:
        - push:     O(log n)
        - pop:      O(log n)
        - peek:     O(1)
        - is_empty: O(1)
        - size:     O(1)
    """

    def __init__(self) -> None:
        self._heap: List[Tuple[Any, T]] = []

    def push(self, priority_key: Any, item: T) -> None:
        """Insert an item with the given priority key and restore heap order."""
        self._heap.append((priority_key, item))
        self._sift_up(len(self._heap) - 1)

    def pop(self) -> T:
        """Remove and return the item with the smallest priority key."""
        if not self._heap:
            raise IndexError("Cannot pop from an empty MinHeapPriorityQueue.")
        top_item = self._heap[0][1]
        last_entry = self._heap.pop()
        if self._heap:
            self._heap[0] = last_entry
            self._sift_down(0)
        return top_item

    def peek(self) -> Optional[T]:
        """Return the highest-priority item without removing it, or None if empty."""
        return self._heap[0][1] if self._heap else None

    def is_empty(self) -> bool:
        """Return True if the priority queue is empty."""
        return len(self._heap) == 0

    def size(self) -> int:
        """Return the number of items in the priority queue."""
        return len(self._heap)

    def to_sorted_list(self) -> List[T]:
        """Return items ordered by priority without mutating the heap."""
        return [item for _, item in sorted(self._heap, key=lambda entry: entry[0])]

    def _sift_up(self, index: int) -> None:
        while index > 0:
            parent = (index - 1) // 2
            if self._heap[index][0] < self._heap[parent][0]:
                self._heap[index], self._heap[parent] = self._heap[parent], self._heap[index]
                index = parent
            else:
                break

    def _sift_down(self, index: int) -> None:
        n = len(self._heap)
        while True:
            smallest = index
            left = 2 * index + 1
            right = 2 * index + 2

            if left < n and self._heap[left][0] < self._heap[smallest][0]:
                smallest = left
            if right < n and self._heap[right][0] < self._heap[smallest][0]:
                smallest = right

            if smallest != index:
                self._heap[index], self._heap[smallest] = self._heap[smallest], self._heap[index]
                index = smallest
            else:
                break

    def __len__(self) -> int:
        return len(self._heap)


# ---------------------------------------------------------------------------
# 3. Domain Model & Zomato-Style Online Food Order System
# ---------------------------------------------------------------------------

PRIORITY_LABELS = {
    1: "P1 - Urgent + Pre-paid",
    2: "P2 - Urgent (COD)",
    3: "P3 - Pre-paid (Standard)",
    4: "P4 - Standard (COD)",
}


@dataclass
class FoodOrder:
    """Represents a single food delivery order."""

    order_id: str
    customer_name: str
    restaurant_name: str
    items: List[str]
    total_amount: float
    is_prepaid: bool
    is_urgent: bool
    sequence_number: int
    created_at: str = field(default_factory=lambda: datetime.now().strftime("%H:%M:%S"))
    served_at: Optional[str] = None
    status: str = "PLACED"

    @property
    def priority_level(self) -> int:
        """
        Compute dispatch priority:
            1: Urgent + Pre-paid (highest)
            2: Urgent + Cash on Delivery
            3: Pre-paid (non-urgent)
            4: Standard Cash on Delivery (lowest)
        """
        if self.is_urgent and self.is_prepaid:
            return 1
        if self.is_urgent:
            return 2
        if self.is_prepaid:
            return 3
        return 4

    @property
    def priority_label(self) -> str:
        return PRIORITY_LABELS[self.priority_level]

    @property
    def payment_mode(self) -> str:
        return "Pre-paid" if self.is_prepaid else "COD"

    def summary(self) -> str:
        items_str = ", ".join(self.items)
        return (
            f"[{self.order_id}] {self.customer_name} | {self.restaurant_name} | "
            f"Items: {items_str} (Rs.{self.total_amount:.2f}) | "
            f"{self.priority_label} | Seq #{self.sequence_number}"
        )


class ZomatoOrderSystem:
    """
    Simulates an online food order dispatch system (like Zomato).

    - Urgent or Pre-paid orders (P1, P2, P3) are placed in a MinHeapPriorityQueue
      so they are dispatched ahead of standard orders, with FIFO tie-breaking.
    - Standard COD orders (P4) are placed in a FIFOQueue and served sequentially
      once no priority orders are waiting.
    """

    def __init__(self) -> None:
        self.priority_queue: MinHeapPriorityQueue[FoodOrder] = MinHeapPriorityQueue()
        self.standard_queue: FIFOQueue[FoodOrder] = FIFOQueue()
        self.served_history: List[FoodOrder] = []
        self._sequence_counter: int = 0

    def place_order(
        self,
        customer_name: str,
        restaurant_name: str,
        items: List[str],
        total_amount: float,
        is_prepaid: bool = False,
        is_urgent: bool = False,
    ) -> FoodOrder:
        """Create a new food order and route it to the appropriate queue."""
        if not customer_name.strip():
            raise ValueError("Customer name cannot be empty.")
        if not restaurant_name.strip():
            raise ValueError("Restaurant name cannot be empty.")
        if not items:
            raise ValueError("Order must contain at least one item.")
        if total_amount <= 0:
            raise ValueError("Total amount must be greater than zero.")

        self._sequence_counter += 1
        order_id = f"ZOM-{1000 + self._sequence_counter}"
        order = FoodOrder(
            order_id=order_id,
            customer_name=customer_name.strip(),
            restaurant_name=restaurant_name.strip(),
            items=list(items),
            total_amount=total_amount,
            is_prepaid=is_prepaid,
            is_urgent=is_urgent,
            sequence_number=self._sequence_counter,
        )

        if order.priority_level < 4:
            # Key = (priority_level, sequence_number) ensures FIFO within same priority
            self.priority_queue.push((order.priority_level, order.sequence_number), order)
        else:
            self.standard_queue.enqueue(order)

        return order

    def serve_next_order(self) -> Optional[FoodOrder]:
        """
        Serve the next highest-priority order, or the next sequential standard
        order if the priority queue is empty.
        """
        if not self.priority_queue.is_empty():
            order = self.priority_queue.pop()
        elif not self.standard_queue.is_empty():
            order = self.standard_queue.dequeue()
        else:
            return None

        order.status = "DELIVERED"
        order.served_at = datetime.now().strftime("%H:%M:%S")
        self.served_history.append(order)
        return order

    def peek_next_order(self) -> Optional[FoodOrder]:
        """Inspect which order will be served next without removing it."""
        if not self.priority_queue.is_empty():
            return self.priority_queue.peek()
        return self.standard_queue.peek()

    def pending_count(self) -> int:
        """Return total number of pending orders across both queues."""
        return self.priority_queue.size() + self.standard_queue.size()

    def get_pending_orders(self) -> List[FoodOrder]:
        """Return all pending orders in exact dispatch order."""
        return self.priority_queue.to_sorted_list() + self.standard_queue.to_list()

    def get_stats(self) -> dict:
        """Return summary statistics for the simulation."""
        return {
            "total_placed": self._sequence_counter,
            "pending_priority": self.priority_queue.size(),
            "pending_standard": self.standard_queue.size(),
            "total_pending": self.pending_count(),
            "total_served": len(self.served_history),
        }
