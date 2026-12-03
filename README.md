# Real-World Data Structures Simulation: Online Food Order System (Zomato)

## Assignment Objective
Apply fundamental data structure concepts in Python to solve a practical problem—managing and dispatching incoming online food orders—by selecting appropriate data structures, implementing their core operations from scratch, testing behavior, and presenting clear results.

## Selected Data Structures & Rationale

| Requirement | Data Structure Selected | Implementation | Why It Fits |
| :--- | :--- | :--- | :--- |
| **Add and serve standard orders sequentially** | **FIFO Queue** (`FIFOQueue`) | Singly Linked List (`_front`, `_rear`) | Guarantees strict First-In, First-Out ordering with $O(1)$ `enqueue` and `dequeue`. |
| **Prioritize urgent or pre-paid orders** | **Priority Queue** (`MinHeapPriorityQueue`) | Binary Min-Heap (`_sift_up`, `_sift_down`) | Efficiently extracts the highest-priority order in $O(\log n)$ time and peeks in $O(1)$. |
| **Fair tie-breaking within the same priority** | **Composite Key** `(priority_level, sequence_number)` | Tuple key in Min-Heap | Ensures that if two orders share the same priority level, the earlier order is served first (FIFO). |

### Priority Levels
1. **P1 (`1`)**: Urgent + Pre-paid *(highest priority)*
2. **P2 (`2`)**: Urgent (Cash on Delivery)
3. **P3 (`3`)**: Pre-paid (Standard)
4. **P4 (`4`)**: Standard (Cash on Delivery) *(routed to `FIFOQueue`)*

## Project Files
- `food_order_system.py`: Custom `FIFOQueue`, `MinHeapPriorityQueue`, `FoodOrder` model, and `ZomatoOrderSystem` engine.
- `app.py`: Python HTTP web server & JSON API (`http://127.0.0.1:8000`) serving the interactive Zomato-style dashboard in `static/`.
- `static/`: Frontend HTML, CSS, and JavaScript (`index.html`, `styles.css`, `app.js`).
- `main.py`: Interactive CLI menu and `--demo` automated simulation.
- `test_food_order_system.py`: Unit tests covering queue operations, heap ordering, FIFO tie-breaking, and input validation.

## How to Run

### 1. Run the Web Application (Recommended)
```bash
python app.py
```
Then open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser.

### 2. Run Automated CLI Simulation
```bash
python main.py --demo
```

### 2. Run Interactive CLI
```bash
python main.py
```

### 3. Run Unit Tests
```bash
python -m unittest -v test_food_order_system.py
```
