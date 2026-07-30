"""Singly-linked list helpers for catalog cases."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Node:
    """Singly-linked list node."""

    val: int
    next: Node | None = None


def from_list(values: list[int]) -> Node | None:
    """Build an acyclic list from integer values; empty → None."""
    if not values:
        return None
    head = Node(values[0])
    cur = head
    for v in values[1:]:
        cur.next = Node(v)
        cur = cur.next
    return head


def to_list(head: Node | None, *, max_nodes: int = 10_000) -> list[int]:
    """Walk list to values; stops on cycle or max_nodes."""
    out: list[int] = []
    seen: set[int] = set()
    cur = head
    while cur is not None and id(cur) not in seen and len(out) < max_nodes:
        seen.add(id(cur))
        out.append(cur.val)
        cur = cur.next
    return out


def wire_cycle(head: Node | None, cycle_at: int) -> Node | None:
    """Wire last.next → node at index cycle_at.

    cycle_at < 0 → leave acyclic (no-op). Returns head.
    """
    if head is None or cycle_at < 0:
        return head
    nodes: list[Node] = []
    cur: Node | None = head
    while cur is not None:
        nodes.append(cur)
        cur = cur.next
    if cycle_at >= len(nodes):
        raise ValueError(
            f"cycle_at {cycle_at} out of range for list length {len(nodes)}"
        )
    nodes[-1].next = nodes[cycle_at]
    return head
