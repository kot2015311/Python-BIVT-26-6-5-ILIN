"""Операции над одно- и двусвязным списками."""
# from __future__ import annotations — позволяет написать next: Node | None внутри самого класса Node. 
# Python откладывает обработку подсказки типа, потому что класс ещё создаётся.
from __future__ import annotations
# from typing import Any — позволяет написать 
# value: Any, то есть «в узле может лежать что угодно»: число, строка, None и так далее.
from typing import Any


class Node:
    # value — значение узла, next — ссылка на следующий узел или None.
    def __init__(self, value: Any, next: Node | None = None):
        self.value = value
        self.next = next

# Это сокращение от linked list, «связный список».
# ll_prepend возвращает созданный узел, и присваивание делает его новой головой. 
# Например, если head указывал на [30], после добавления 20 он указывает на [20] → [30].

def ll_from_list(values: list) -> Node | None:
    head = None
    for value in reversed(values):
        head = ll_prepend(head, value)
    return head


# cur.value добавляем в обычный список, а по cur.next переходим к следующему узлу.
def ll_to_list(head: Node | None) -> list:
    values = []
    cur = head
    while cur is not None:
        values.append(cur.value)
        cur = cur.next
    return values


# Проходим по next до конца. За каждый посещённый узел прибавляем единицу.
def ll_length(head: Node | None) -> int:
    length = 0
    cur = head
    while cur is not None:
        length += 1
        cur = cur.next
    return length


# Node(value, head) — создаём новую голову, у которой next указывает на старую.
def ll_prepend(head: Node | None, value: Any) -> Node:
    return Node(value, head)


# Идём до узла, у которого next равен None, и цепляем к нему новый узел.
# Если список пуст, новый узел сразу становится головой.
def ll_append(head: Node | None, value: Any) -> Node:
    if head is None:
        return Node(value)
    tail = head
    while tail.next is not None:
        tail = tail.next
    tail.next = Node(value)
    return head

# if idx == 0: — вставка в начало обрабатывается отдельно, 
# потому что при ней меняется голова.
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


# Ищем первое совпадение. prev.next = cur.next — соединяем соседей в обход найденного узла.
# Если удаляем голову, возвращаем следующий узел.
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


# nxt = cur.next — сохраняем следующий узел до того, как развернём ссылку.
# После cur.next = prev до остатка цепочки добираемся по nxt.
# В конце prev указывает на новую голову.
def ll_reverse(head: Node | None) -> Node | None:
    prev = None
    cur = head
    while cur is not None:
        nxt = cur.next
        cur.next = prev
        prev = cur
        cur = nxt
    return prev


# Собираем значения в квадратных скобках и соединяем их стрелками через join.
# Последний фрагмент — строка "None", чтобы показать конец цепочки.
def ll_repr(head: Node | None) -> str:
    parts = []
    cur = head
    while cur is not None:
        parts.append(f"[{cur.value}]")
        cur = cur.next
    parts.append("None")
    return " -> ".join(parts)

# slow = fast = head — обе ссылки начинают с головы. 
# slow будет двигаться на один узел за итерацию, fast — на два.
# while fast is not None and fast.next is not None: — проверяем, что fast стоит на узле и после него есть ещё узел. Python проверяет условия слева направо. 
# Если fast уже равен None, Python пропустит проверку fast.next.
def ll_middle(head: Node | None) -> Node | None:
    """При чётной длине возвращает второй из двух средних узлов."""
    slow = fast = head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
    return slow


# slow идёт на один узел, fast — на два. Внутри цикла fast догоняет slow на один узел за шаг.
# slow is fast проверяем после переходов. Ссылки должны указывать на один и тот же узел.
def ll_has_cycle(head: Node | None) -> bool:
    slow = fast = head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            return True
    return False


class DoublyNode:
    # Кроме значения храним prev и next, чтобы можно было идти в обе стороны.
    def __init__(
        self,
        value: Any,
        prev: DoublyNode | None = None,
        next: DoublyNode | None = None,
    ):
        self.value = value
        self.prev = prev
        self.next = next


# Перебираем значения с конца. У нового узла next смотрит на старую голову,
# а у старой головы prev — на новый узел.
def dll_from_list(values: list) -> DoublyNode | None:
    head = None
    for value in reversed(values):
        node = DoublyNode(value, next=head)
        if head is not None:
            head.prev = node
        head = node
    return head


# Находим хвост и соединяем его с новым узлом в обе стороны через next и prev.
def dll_append(head: DoublyNode | None, value: Any) -> DoublyNode:
    if head is None:
        return DoublyNode(value)
    tail = head
    while tail.next is not None:
        tail = tail.next
    tail.next = DoublyNode(value, prev=tail)
    return head


# Собираем значения в скобках. Между узлами ставим <->, чтобы показать связь в обе стороны.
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
