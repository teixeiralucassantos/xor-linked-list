"""An XOR-based doubly linked list - built from scratch: each node
stores a single combined field, `both = id(prev) ^ id(next)`,
instead of two separate pointers. Traversing forward through a
node computes the next node's id as `both ^ id(previous_node)`,
and traversing backward works the same way in reverse - the
classic trick that lets a doubly linked list use one pointer-sized
field per node instead of two.

Python objects are not addressable the way C pointers are: there
is no safe way to turn an arbitrary integer back into the object
it identifies, and `id()` values can be reused once an object is
garbage collected. This implementation therefore keeps its own
`{id(node): node}` registry alongside the XOR field, purely so
that a computed id can be turned back into the actual node object
- the registry is an honest concession to Python's object model,
not a backdoor around it: the traversal logic itself genuinely
walks the list using only the single combined `both` field, with
the registry used only for the final id-to-object lookup that a
real pointer dereference would do for free in C.
"""

from __future__ import annotations

__all__ = ["XorLinkedList"]


class _Node:
    __slots__ = ("value", "both")

    def __init__(self, value: object) -> None:
        self.value = value
        self.both = 0


class XorLinkedList:
    """A doubly traversable list of values, where each node holds
    a single XOR-combined neighbor field rather than two separate
    `prev`/`next` pointers."""

    def __init__(self) -> None:
        self._head: "_Node | None" = None
        self._tail: "_Node | None" = None
        self._nodes_by_id: dict[int, _Node] = {}
        self._size = 0

    def __len__(self) -> int:
        return self._size

    def _node_at(self, node_id: int) -> "_Node | None":
        return self._nodes_by_id.get(node_id, None) if node_id != 0 else None

    def append(self, value: object) -> None:
        node = _Node(value)
        self._nodes_by_id[id(node)] = node

        if self._tail is None:
            self._head = node
            self._tail = node
            self._size += 1
            return

        node.both = id(self._tail)
        self._tail.both ^= id(node)
        self._tail = node
        self._size += 1

    def prepend(self, value: object) -> None:
        node = _Node(value)
        self._nodes_by_id[id(node)] = node

        if self._head is None:
            self._head = node
            self._tail = node
            self._size += 1
            return

        node.both = id(self._head)
        self._head.both ^= id(node)
        self._head = node
        self._size += 1

    def to_list_forward(self) -> list[object]:
        """Returns every value from head to tail."""
        values = []
        previous_id = 0
        current = self._head
        while current is not None:
            values.append(current.value)
            next_id = current.both ^ previous_id
            previous_id = id(current)
            current = self._node_at(next_id)
        return values

    def to_list_backward(self) -> list[object]:
        """Returns every value from tail to head."""
        values = []
        next_id = 0
        current = self._tail
        while current is not None:
            values.append(current.value)
            previous_id = current.both ^ next_id
            next_id = id(current)
            current = self._node_at(previous_id)
        return values

    def remove_first(self) -> object:
        """Removes and returns the value at the head of the
        list."""
        if self._head is None:
            raise IndexError("remove_first on an empty list")

        removed = self._head
        next_id = removed.both ^ 0
        new_head = self._node_at(next_id)

        if new_head is not None:
            new_head.both ^= id(removed)

        del self._nodes_by_id[id(removed)]
        self._head = new_head
        if self._head is None:
            self._tail = None
        self._size -= 1
        return removed.value

    def remove_last(self) -> object:
        """Removes and returns the value at the tail of the
        list."""
        if self._tail is None:
            raise IndexError("remove_last on an empty list")

        removed = self._tail
        previous_id = removed.both ^ 0
        new_tail = self._node_at(previous_id)

        if new_tail is not None:
            new_tail.both ^= id(removed)

        del self._nodes_by_id[id(removed)]
        self._tail = new_tail
        if self._tail is None:
            self._head = None
        self._size -= 1
        return removed.value
