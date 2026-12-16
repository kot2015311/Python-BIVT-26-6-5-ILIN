"""Стек на list, очередь на deque и задачи на стек."""

from collections import deque
from operator import add, mul, sub, truediv
from typing import Any


def stack_push(st: list, item: Any) -> None:
    st.append(item)


def stack_pop(st: list) -> Any:
    if not st:
        raise IndexError("Стек пуст")
    return st.pop()


def stack_peek(st: list) -> Any | None:
    return st[-1] if st else None


def stack_is_empty(st: list) -> bool:
    return not st


def queue_enqueue(q: deque, item: Any) -> None:
    q.append(item)


def queue_dequeue(q: deque) -> Any:
    if not q:
        raise IndexError("Очередь пуста")
    return q.popleft()


def queue_peek(q: deque) -> Any | None:
    return q[0] if q else None


def queue_is_empty(q: deque) -> bool:
    return not q


def is_balanced(s: str) -> bool:
    """Проверяет (), [] и {}, игнорируя остальные символы."""
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for char in s:
        if char in "([{":
            stack_push(stack, char)
        elif char in pairs:
            if stack_peek(stack) != pairs[char]:
                return False
            stack_pop(stack)
    return stack_is_empty(stack)


def rpn(expr: str) -> float:
    """Вычисляет выражение с операциями +, -, * и / в постфиксной записи."""
    operations = {"+": add, "-": sub, "*": mul, "/": truediv}
    stack = []
    for token in expr.split():
        if token in operations:
            if len(stack) < 2:
                raise ValueError(f"Не хватает операндов для {token}")
            right = stack_pop(stack)
            left = stack_pop(stack)
            stack_push(stack, operations[token](left, right))
        else:
            stack_push(stack, float(token))
    if len(stack) != 1:
        raise ValueError("В стеке должно остаться ровно одно число")
    return stack_pop(stack)


if __name__ == "__main__":
    stack = []
    queue = deque()
    for item in ("A", "B", "C"):
        stack_push(stack, item)
        queue_enqueue(queue, item)

    print("Стек LIFO:", [stack_pop(stack) for _ in range(3)])
    print("Очередь FIFO:", [queue_dequeue(queue) for _ in range(3)])
    for example in ("([]{})", "([)]", "((", ""):
        print(f"is_balanced({example!r}) = {is_balanced(example)}")
    print("rpn('3 4 + 2 *') =", rpn("3 4 + 2 *"))
