"""Hand-rolled binary heaps — no heapq."""

from __future__ import annotations

from typing import Any


class MinHeap:
    """Array-backed min-heap (binary heap). Comparable elements only."""

    def __init__(self) -> None:
        self.a: list[Any] = []

    def __len__(self) -> int:
        return len(self.a)

    def peek(self) -> Any:
        if not self.a:
            raise IndexError("peek from empty heap")
        return self.a[0]

    def _up(self, i: int) -> None:
        while i > 0:
            p = (i - 1) // 2
            if self.a[i] >= self.a[p]:
                break
            self.a[i], self.a[p] = self.a[p], self.a[i]
            i = p

    def _down(self, i: int) -> None:
        n = len(self.a)
        while True:
            l, r, m = 2 * i + 1, 2 * i + 2, i
            if l < n and self.a[l] < self.a[m]:
                m = l
            if r < n and self.a[r] < self.a[m]:
                m = r
            if m == i:
                break
            self.a[i], self.a[m] = self.a[m], self.a[i]
            i = m

    def push(self, x: Any) -> None:
        self.a.append(x)
        self._up(len(self.a) - 1)

    def pop(self) -> Any:
        if not self.a:
            raise IndexError("pop from empty heap")
        m = self.a[0]
        last = self.a.pop()
        if self.a:
            self.a[0] = last
            self._down(0)
        return m


class MaxHeap:
    """Max-heap via negated values over MinHeap (numeric elements)."""

    def __init__(self) -> None:
        self._h = MinHeap()

    def __len__(self) -> int:
        return len(self._h)

    def peek(self) -> Any:
        return -self._h.peek()

    def push(self, x: Any) -> None:
        self._h.push(-x)

    def pop(self) -> Any:
        return -self._h.pop()
