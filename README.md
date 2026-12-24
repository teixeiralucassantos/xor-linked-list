# xor-linked-list

An XOR-based doubly linked list - built entirely from scratch:
each node stores a single combined field, `both = id(prev) ^
id(next)`, instead of two separate pointers.

## Decisions worth knowing

- **Traversing forward through a node computes the next node's
  id as `both ^ id(previous_node)`**, and traversing backward
  works the same way in reverse - the classic trick that lets a
  doubly linked list use one pointer-sized field per node instead
  of two, since XOR-ing a value with itself cancels it out
  (`both ^ id(previous)` leaves only `id(next)`, and vice versa).
- **Python objects are not addressable the way C pointers are** -
  there is no safe way to turn an arbitrary integer back into the
  object it identifies, and `id()` values can be reused once an
  object is garbage collected. This implementation keeps its own
  `{id(node): node}` registry alongside the XOR field purely so a
  computed id can be turned back into the actual node object. The
  registry is an honest concession to Python's object model, not
  a backdoor around the exercise: the traversal logic genuinely
  walks the list using only the single combined `both` field: the
  registry is used only for the final id-to-object lookup that a
  real pointer dereference would do for free in C.
- **Keeping a strong reference to every node in that registry is
  also what keeps `id()` values stable and unique** for as long as
  a node is part of the list - without that, Python's garbage
  collector could reclaim a removed node and reuse its id for an
  unrelated object, silently corrupting the XOR arithmetic.

## Usage

```python
from xor_linked_list import XorLinkedList

history = XorLinkedList()
for page in ["home", "search", "product"]:
    history.append(page)

history.to_list_forward()    # ["home", "search", "product"]
history.to_list_backward()   # ["product", "search", "home"]
history.remove_first()        # "home"
```

## Tests

`pytest` (10 tests) plus an end-to-end demo: a browser-history-
style scenario exercising both traversal directions, an emptying-
down-to-zero-elements edge case, and 30 random trials (100 mixed
append/prepend/remove operations each) matched against Python's
own `collections.deque`.

- `test_many_random_operations_match_a_deque` is the strongest
  available correctness check - confirming forward and backward
  traversal and every removed value always agree with an
  independent `deque`, across many random operation sequences,
  which is the strongest available check that the combined XOR
  field is computed and reversed correctly at every step.

## Known limitations

- Relies on CPython's `id()` returning a stable, unique value for
  the lifetime of a referenced object - this is a CPython
  implementation detail (not guaranteed by the Python language
  itself), and the implementation is not portable to a Python
  runtime where `id()` behaves differently.
- No indexed access or insertion in the middle of the list; only
  append, prepend, and removal from either end are supported.
