"""Core data-structure and algorithm implementations for the teaching platform."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple


class Stack:
    def __init__(self, items: Optional[Sequence[Any]] = None):
        self.items: List[Any] = list(items or [])

    def push(self, value: Any) -> Dict[str, Any]:
        self.items.append(value)
        return {"operation": "PUSH", "value": value, "stack": self.items.copy(), "complexity": "O(1)"}

    def pop(self) -> Dict[str, Any]:
        if not self.items:
            raise IndexError("Stack is empty")
        value = self.items.pop()
        return {"operation": "POP", "value": value, "stack": self.items.copy(), "complexity": "O(1)"}

    def peek(self) -> Any:
        if not self.items:
            raise IndexError("Stack is empty")
        return self.items[-1]

    def is_empty(self) -> bool:
        return len(self.items) == 0


class Queue:
    def __init__(self, items: Optional[Sequence[Any]] = None):
        self.items: List[Any] = list(items or [])

    def enqueue(self, value: Any) -> Dict[str, Any]:
        self.items.append(value)
        return {"operation": "ENQUEUE", "value": value, "queue": self.items.copy(), "front": self.items[0] if self.items else None, "rear": self.items[-1] if self.items else None, "complexity": "O(1)"}

    def dequeue(self) -> Dict[str, Any]:
        if not self.items:
            raise IndexError("Queue is empty")
        value = self.items.pop(0)
        return {"operation": "DEQUEUE", "value": value, "queue": self.items.copy(), "front": self.items[0] if self.items else None, "rear": self.items[-1] if self.items else None, "complexity": "O(1)"}

    def front(self) -> Any:
        if not self.items:
            raise IndexError("Queue is empty")
        return self.items[0]

    def rear(self) -> Any:
        if not self.items:
            raise IndexError("Queue is empty")
        return self.items[-1]

    def is_empty(self) -> bool:
        return len(self.items) == 0


class LinkedListNode:
    def __init__(self, value: Any, next_node: Optional["LinkedListNode"] = None):
        self.value = value
        self.next = next_node

    def __repr__(self) -> str:
        return f"[{self.value} | next]"


class LinkedList:
    def __init__(self, values: Optional[Sequence[Any]] = None):
        self.head: Optional[LinkedListNode] = None
        for value in reversed(list(values or [])):
            self.head = LinkedListNode(value, self.head)

    def insert_at_beginning(self, value: Any) -> Dict[str, Any]:
        self.head = LinkedListNode(value, self.head)
        return {"operation": "INSERT_BEGINNING", "value": value, "linkedList": self.to_list(), "complexity": "O(1)"}

    def insert_at_end(self, value: Any) -> Dict[str, Any]:
        new_node = LinkedListNode(value)
        if self.head is None:
            self.head = new_node
        else:
            current = self.head
            while current.next is not None:
                current = current.next
            current.next = new_node
        return {"operation": "INSERT_END", "value": value, "linkedList": self.to_list(), "complexity": "O(n)"}

    def insert_at_position(self, position: int, value: Any) -> Dict[str, Any]:
        if position < 0:
            raise ValueError("Position cannot be negative")
        if position == 0:
            return self.insert_at_beginning(value)
        current = self.head
        index = 0
        while current is not None and index < position - 1:
            current = current.next
            index += 1
        if current is None:
            raise IndexError("Insert position is out of range")
        current.next = LinkedListNode(value, current.next)
        return {"operation": "INSERT_POSITION", "value": value, "position": position, "linkedList": self.to_list(), "complexity": "O(n)"}

    def delete(self, value: Any) -> Dict[str, Any]:
        if self.head is None:
            raise ValueError("Linked list is empty")
        if self.head.value == value:
            self.head = self.head.next
            return {"operation": "DELETE", "value": value, "linkedList": self.to_list(), "complexity": "O(1)"}
        previous = self.head
        current = self.head.next
        while current is not None:
            if current.value == value:
                previous.next = current.next
                return {"operation": "DELETE", "value": value, "linkedList": self.to_list(), "complexity": "O(n)"}
            previous = current
            current = current.next
        raise ValueError(f"Value {value} was not found in the linked list")

    def search(self, value: Any) -> Dict[str, Any]:
        current = self.head
        index = 0
        trace: List[Dict[str, Any]] = []
        while current is not None:
            found = current.value == value
            trace.append({"index": index, "value": current.value, "found": found})
            if found:
                return {"found": True, "index": index, "value": value, "trace": trace, "complexity": "O(n)"}
            current = current.next
            index += 1
        return {"found": False, "value": value, "trace": trace, "complexity": "O(n)"}

    def traverse(self) -> List[Any]:
        values: List[Any] = []
        current = self.head
        while current is not None:
            values.append(current.value)
            current = current.next
        return values

    def to_list(self) -> List[Any]:
        return self.traverse()


class BSTNode:
    def __init__(self, value: Any):
        self.value = value
        self.left: Optional[BSTNode] = None
        self.right: Optional[BSTNode] = None


class BinarySearchTree:
    def __init__(self, values: Optional[Sequence[Any]] = None):
        self.root: Optional[BSTNode] = None
        for value in values or []:
            self.insert(value)

    def insert(self, value: Any) -> Dict[str, Any]:
        trace: List[Dict[str, Any]] = []
        if self.root is None:
            self.root = BSTNode(value)
            return {"operation": "INSERT", "value": value, "tree": self.inorder(), "trace": trace, "complexity": "O(h)"}

        current = self.root
        while True:
            if value < current.value:
                trace.append({"node": current.value, "direction": "left", "inserted": False})
                if current.left is None:
                    current.left = BSTNode(value)
                    trace.append({"node": value, "direction": "insert", "inserted": True})
                    return {"operation": "INSERT", "value": value, "tree": self.inorder(), "trace": trace, "complexity": "O(h)"}
                current = current.left
            elif value > current.value:
                trace.append({"node": current.value, "direction": "right", "inserted": False})
                if current.right is None:
                    current.right = BSTNode(value)
                    trace.append({"node": value, "direction": "insert", "inserted": True})
                    return {"operation": "INSERT", "value": value, "tree": self.inorder(), "trace": trace, "complexity": "O(h)"}
                current = current.right
            else:
                trace.append({"node": current.value, "direction": "duplicate", "inserted": False})
                return {"operation": "INSERT", "value": value, "tree": self.inorder(), "trace": trace, "complexity": "O(h)"}

    def search(self, value: Any) -> Dict[str, Any]:
        current = self.root
        trace: List[Dict[str, Any]] = []
        while current is not None:
            if value == current.value:
                trace.append({"node": current.value, "direction": "found"})
                return {"found": True, "value": value, "trace": trace, "complexity": "O(h)"}
            if value < current.value:
                trace.append({"node": current.value, "direction": "left"})
                current = current.left
            else:
                trace.append({"node": current.value, "direction": "right"})
                current = current.right
        return {"found": False, "value": value, "trace": trace, "complexity": "O(h)"}

    def inorder(self) -> List[Any]:
        def walk(node: Optional[BSTNode]) -> List[Any]:
            if node is None:
                return []
            return walk(node.left) + [node.value] + walk(node.right)

        return walk(self.root)

    def preorder(self) -> List[Any]:
        def walk(node: Optional[BSTNode]) -> List[Any]:
            if node is None:
                return []
            return [node.value] + walk(node.left) + walk(node.right)

        return walk(self.root)

    def postorder(self) -> List[Any]:
        def walk(node: Optional[BSTNode]) -> List[Any]:
            if node is None:
                return []
            return walk(node.left) + walk(node.right) + [node.value]

        return walk(self.root)


class Graph:
    def __init__(self, directed: bool = False):
        self.directed = directed
        self.adjacency: Dict[str, List[str]] = {}

    def add_vertex(self, vertex: str) -> None:
        self.adjacency.setdefault(vertex, [])

    def add_edge(self, source: str, target: str) -> None:
        self.add_vertex(source)
        self.add_vertex(target)
        self.adjacency[source].append(target)
        if not self.directed:
            self.adjacency[target].append(source)

    def bfs(self, start: str) -> List[str]:
        if start not in self.adjacency:
            raise ValueError(f"Vertex '{start}' does not exist")
        visited = set([start])
        queue = [start]
        order: List[str] = []
        while queue:
            vertex = queue.pop(0)
            order.append(vertex)
            for neighbor in self.adjacency.get(vertex, []):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
        return order

    def dfs(self, start: str) -> List[str]:
        if start not in self.adjacency:
            raise ValueError(f"Vertex '{start}' does not exist")
        visited = set()
        order: List[str] = []

        def visit(vertex: str) -> None:
            visited.add(vertex)
            order.append(vertex)
            for neighbor in self.adjacency.get(vertex, []):
                if neighbor not in visited:
                    visit(neighbor)

        visit(start)
        return order


def bubble_sort(values: Sequence[int]) -> Dict[str, Any]:
    arr = list(values)
    comparisons = 0
    swaps = 0
    trace: List[Dict[str, Any]] = []
    for i in range(len(arr)):
        for j in range(0, len(arr) - i - 1):
            comparisons += 1
            left_value = arr[j]
            right_value = arr[j + 1]
            swapped = arr[j] > arr[j + 1]
            if swapped:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swaps += 1
            trace.append({"leftIndex": j, "rightIndex": j + 1, "leftValue": left_value, "rightValue": right_value, "swapped": swapped, "array": arr.copy()})
    return {"sortedArray": arr, "comparisons": comparisons, "swaps": swaps, "trace": trace, "complexity": "O(n^2)"}


def selection_sort(values: Sequence[int]) -> Dict[str, Any]:
    arr = list(values)
    comparisons = 0
    swaps = 0
    trace: List[Dict[str, Any]] = []
    for i in range(len(arr)):
        min_index = i
        for j in range(i + 1, len(arr)):
            comparisons += 1
            trace.append({"array": arr.copy(), "leftIndex": min_index, "rightIndex": j, "label": f"Compare {arr[min_index]} with {arr[j]}"})
            if arr[j] < arr[min_index]:
                min_index = j
        if min_index != i:
            arr[i], arr[min_index] = arr[min_index], arr[i]
            swaps += 1
            trace.append({"array": arr.copy(), "leftIndex": i, "rightIndex": min_index, "label": f"Place minimum {arr[i]} at position {i}"})
    return {"sortedArray": arr, "comparisons": comparisons, "swaps": swaps, "trace": trace, "complexity": "O(n^2)"}


def insertion_sort(values: Sequence[int]) -> Dict[str, Any]:
    arr = list(values)
    comparisons = 0
    swaps = 0
    trace: List[Dict[str, Any]] = []
    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1
        while j >= 0:
            comparisons += 1
            trace.append({"array": arr.copy(), "leftIndex": j, "rightIndex": i, "label": f"Compare {arr[j]} with key {key}"})
            if arr[j] > key:
                arr[j + 1] = arr[j]
                swaps += 1
                j -= 1
            else:
                break
        arr[j + 1] = key
        trace.append({"array": arr.copy(), "leftIndex": j + 1, "rightIndex": i, "label": f"Insert key {key} into the sorted section"})
    return {"sortedArray": arr, "comparisons": comparisons, "swaps": swaps, "trace": trace, "complexity": "O(n^2)"}


def merge_sort(values: Sequence[int]) -> Dict[str, Any]:
    arr = list(values)
    comparisons = 0
    trace: List[Dict[str, Any]] = []

    def merge(left: List[int], right: List[int]) -> List[int]:
        nonlocal comparisons
        merged: List[int] = []
        i = j = 0
        while i < len(left) and j < len(right):
            comparisons += 1
            if left[i] <= right[j]:
                merged.append(left[i])
                i += 1
            else:
                merged.append(right[j])
                j += 1
            trace.append({"array": merged + left[i:] + right[j:], "label": f"Merge next value: {merged[-1]}"})
        merged.extend(left[i:])
        merged.extend(right[j:])
        return merged

    def sort_internal(items: List[int]) -> List[int]:
        if len(items) <= 1:
            return items
        mid = len(items) // 2
        left = sort_internal(items[:mid])
        right = sort_internal(items[mid:])
        return merge(left, right)

    sorted_array = sort_internal(arr)
    trace.append({"array": sorted_array.copy(), "label": "All sorted sections are merged"})
    return {"sortedArray": sorted_array, "comparisons": comparisons, "swaps": "N/A", "trace": trace, "complexity": "O(n log n)"}


def quick_sort(values: Sequence[int]) -> Dict[str, Any]:
    arr = list(values)
    comparisons = 0
    trace: List[Dict[str, Any]] = []

    def sort_internal(items: List[int]) -> List[int]:
        nonlocal comparisons
        if len(items) < 2:
            return items
        pivot = items[len(items) // 2]
        left = [item for item in items if item < pivot]
        middle = [item for item in items if item == pivot]
        right = [item for item in items if item > pivot]
        for _ in left:
            comparisons += 1
        for _ in right:
            comparisons += 1
        trace.append({"array": items.copy(), "pivot": pivot, "label": f"Partition around pivot {pivot}"})
        result = sort_internal(left) + middle + sort_internal(right)
        trace.append({"array": result.copy(), "pivot": pivot, "label": f"Combine values around pivot {pivot}"})
        return result

    sorted_array = sort_internal(arr)
    trace.append({"array": sorted_array.copy(), "label": "All partitions are combined"})
    return {"sortedArray": sorted_array, "comparisons": comparisons, "swaps": "N/A", "trace": trace, "complexity": "O(n log n) average"}


def linear_search(values: Sequence[int], target: int) -> Dict[str, Any]:
    trace: List[Dict[str, Any]] = []
    for index, value in enumerate(values):
        trace.append({"index": index, "value": value, "found": value == target})
        if value == target:
            return {"found": True, "index": index, "comparisons": index + 1, "trace": trace, "complexity": "O(n)"}
    return {"found": False, "index": -1, "comparisons": len(values), "trace": trace, "complexity": "O(n)"}


def binary_search(values: Sequence[int], target: int) -> Dict[str, Any]:
    sorted_values = sorted(values)
    low = 0
    high = len(sorted_values) - 1
    comparisons = 0
    trace: List[Dict[str, Any]] = []
    while low <= high:
        mid = (low + high) // 2
        comparisons += 1
        comparison = "equal" if sorted_values[mid] == target else "lower" if sorted_values[mid] < target else "higher"
        trace.append({"low": low, "high": high, "mid": mid, "midValue": sorted_values[mid], "comparison": comparison})
        if sorted_values[mid] == target:
            return {"found": True, "index": mid, "comparisons": comparisons, "trace": trace, "sortedArray": sorted_values, "complexity": "O(log n)"}
        if sorted_values[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return {"found": False, "index": -1, "comparisons": comparisons, "trace": trace, "sortedArray": sorted_values, "complexity": "O(log n)"}
