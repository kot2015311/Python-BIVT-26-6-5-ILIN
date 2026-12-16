"""Операции над одно- и двусвязным списками."""

from __future__ import annotations

from typing import Any


class Node:
    def __init__(self, value: Any, next: Node | None = None):
        self.value = value
        self.next = next


def ll_from_list(values: list) -> Node | None:
    head = None
    for value in reversed(values):
        head = ll_prepend(head, value)
    return head


def ll_to_list(head: Node | None) -> list:
    values = []
    cur = head
    while cur is not None:
        values.append(cur.value)
        cur = cur.next
    return values


def ll_length(head: Node | None) -> int:
    length = 0
    cur = head
    while cur is not None:
        length += 1
        cur = cur.next
    return length


def ll_prepend(head: Node | None, value: Any) -> Node:
    return Node(value, head)


def ll_append(head: Node | None, value: Any) -> Node:
    if head is None:
        return Node(value)
    tail = head
    while tail.next is not None:
        tail = tail.next
    tail.next = Node(value)
    return head


def ll_insert(head: Node | None, idx: int, value: Any) -> Node:
    if idx < 0:
        raise IndexError("Индекс вставки вне диапазона")
    if idx == 0:
        return ll_prepend(head, value)
    if head is None:
        raise IndexError("Индекс вставки вне диапазона")

    prev = head
    for _ in range(idx - 1):
        if prev.next is None:
            raise IndexError("Индекс вставки вне диапазона")
        prev = prev.next
    prev.next = Node(value, prev.next)
    return head


def ll_remove(head: Node | None, value: Any) -> Node | None:
    prev = None
    cur = head
    while cur is not None:
        if cur.value == value:
            if prev is None:
                return cur.next
            prev.next = cur.next
            return head
        prev = cur
        cur = cur.next
    raise ValueError(f"Значение {value!r} отсутствует в списке")


def ll_reverse(head: Node | None) -> Node | None:
    prev = None
    cur = head
    while cur is not None:
        nxt = cur.next
        cur.next = prev
        prev = cur
        cur = nxt
    return prev


def ll_repr(head: Node | None) -> str:
    parts = []
    cur = head
    while cur is not None:
        parts.append(f"[{cur.value}]")
        cur = cur.next
    parts.append("None")
    return " -> ".join(parts)


def ll_middle(head: Node | None) -> Node | None:
    """При чётной длине возвращает второй из двух средних узлов."""
    slow = fast = head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
    return slow


def ll_has_cycle(head: Node | None) -> bool:
    slow = fast = head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            return True
    return False


class DoublyNode:
    def __init__(
        self,
        value: Any,
        prev: DoublyNode | None = None,
        next: DoublyNode | None = None,
    ):
        self.value = value
        self.prev = prev
        self.next = next


def dll_from_list(values: list) -> DoublyNode | None:
    head = None
    for value in reversed(values):
        node = DoublyNode(value, next=head)
        if head is not None:
            head.prev = node
        head = node
    return head


def dll_append(head: DoublyNode | None, value: Any) -> DoublyNode:
    if head is None:
        return DoublyNode(value)
    tail = head
    while tail.next is not None:
        tail = tail.next
    tail.next = DoublyNode(value, prev=tail)
    return head


def dll_repr(head: DoublyNode | None) -> str:
    if head is None:
        return "None"
    parts = []
    cur = head
    while cur is not None:
        parts.append(f"[{cur.value}]")
        cur = cur.next
    return "None <- " + " <-> ".join(parts) + " -> None"


if __name__ == "__main__":
    head = ll_from_list([1, 2, 3])
    print("До ll_reverse:   ", ll_repr(head))
    head = ll_reverse(head)
    print("После ll_reverse:", ll_repr(head))
    print("Длина:", ll_length(head))
    print("Обычный список:", ll_to_list(head))
    print("Среднее значение:", ll_middle(head).value)
    print("Цикл:", ll_has_cycle(head))
    print("Двусвязный:", dll_repr(dll_from_list(["A", "B", "C"])))
