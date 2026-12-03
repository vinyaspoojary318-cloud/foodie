"""Unit tests for FIFOQueue, MinHeapPriorityQueue, and ZomatoOrderSystem."""

import unittest

from food_order_system import FIFOQueue, MinHeapPriorityQueue, ZomatoOrderSystem


class TestFIFOQueue(unittest.TestCase):
    def test_enqueue_dequeue_fifo_order(self) -> None:
        q: FIFOQueue[str] = FIFOQueue()
        self.assertTrue(q.is_empty())
        self.assertIsNone(q.peek())

        q.enqueue("Order-1")
        q.enqueue("Order-2")
        q.enqueue("Order-3")

        self.assertFalse(q.is_empty())
        self.assertEqual(q.size(), 3)
        self.assertEqual(q.peek(), "Order-1")
        self.assertEqual(q.to_list(), ["Order-1", "Order-2", "Order-3"])

        self.assertEqual(q.dequeue(), "Order-1")
        self.assertEqual(q.dequeue(), "Order-2")
        self.assertEqual(q.dequeue(), "Order-3")
        self.assertTrue(q.is_empty())
        self.assertEqual(q.size(), 0)

    def test_dequeue_empty_raises(self) -> None:
        q: FIFOQueue[int] = FIFOQueue()
        with self.assertRaises(IndexError):
            q.dequeue()


class TestMinHeapPriorityQueue(unittest.TestCase):
    def test_priority_ordering_and_fifo_tie_breaking(self) -> None:
        pq: MinHeapPriorityQueue[str] = MinHeapPriorityQueue()
        self.assertTrue(pq.is_empty())
        self.assertIsNone(pq.peek())

        pq.push((3, 1), "Prepaid-1")
        pq.push((1, 2), "UrgentPrepaid-1")
        pq.push((2, 3), "UrgentCOD-1")
        pq.push((1, 4), "UrgentPrepaid-2")
        pq.push((3, 5), "Prepaid-2")

        self.assertEqual(pq.size(), 5)
        self.assertEqual(pq.peek(), "UrgentPrepaid-1")

        served = [pq.pop() for _ in range(5)]
        self.assertEqual(
            served,
            [
                "UrgentPrepaid-1",
                "UrgentPrepaid-2",
                "UrgentCOD-1",
                "Prepaid-1",
                "Prepaid-2",
            ],
        )
        self.assertTrue(pq.is_empty())

    def test_pop_empty_raises(self) -> None:
        pq: MinHeapPriorityQueue[str] = MinHeapPriorityQueue()
        with self.assertRaises(IndexError):
            pq.pop()


class TestZomatoOrderSystem(unittest.TestCase):
    def test_dispatch_order_priority_and_sequential_standard(self) -> None:
        system = ZomatoOrderSystem()

        o1 = system.place_order("User1", "RestA", ["Biryani"], 250, is_prepaid=False, is_urgent=False)
        o2 = system.place_order("User2", "RestB", ["Pizza"], 400, is_prepaid=True, is_urgent=False)
        o3 = system.place_order("User3", "RestC", ["Burger"], 200, is_prepaid=False, is_urgent=True)
        o4 = system.place_order("User4", "RestD", ["Thali"], 300, is_prepaid=False, is_urgent=False)
        o5 = system.place_order("User5", "RestE", ["Sushi"], 650, is_prepaid=True, is_urgent=True)
        o6 = system.place_order("User6", "RestF", ["Pasta"], 350, is_prepaid=True, is_urgent=False)

        # Expected dispatch: P1 (o5) -> P2 (o3) -> P3 (o2, o6) -> P4 (o1, o4)
        expected_ids = [o5.order_id, o3.order_id, o2.order_id, o6.order_id, o1.order_id, o4.order_id]

        self.assertEqual([o.order_id for o in system.get_pending_orders()], expected_ids)
        self.assertEqual(system.peek_next_order().order_id, o5.order_id)

        served_ids = []
        while system.pending_count() > 0:
            served = system.serve_next_order()
            self.assertIsNotNone(served)
            self.assertEqual(served.status, "DELIVERED")
            served_ids.append(served.order_id)

        self.assertEqual(served_ids, expected_ids)
        self.assertIsNone(system.serve_next_order())

        stats = system.get_stats()
        self.assertEqual(stats["total_placed"], 6)
        self.assertEqual(stats["total_served"], 6)
        self.assertEqual(stats["total_pending"], 0)

    def test_invalid_order_inputs_raise(self) -> None:
        system = ZomatoOrderSystem()
        with self.assertRaises(ValueError):
            system.place_order("", "RestA", ["Item"], 100)
        with self.assertRaises(ValueError):
            system.place_order("User", "", ["Item"], 100)
        with self.assertRaises(ValueError):
            system.place_order("User", "RestA", [], 100)
        with self.assertRaises(ValueError):
            system.place_order("User", "RestA", ["Item"], -50)


if __name__ == "__main__":
    unittest.main()
