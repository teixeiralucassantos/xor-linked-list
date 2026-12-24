import random
from collections import deque

import pytest

from xor_linked_list import XorLinkedList


class TestXorLinkedList:
    def test_append_builds_the_list_in_order(self):
        xor_list = XorLinkedList()
        for value in [1, 2, 3]:
            xor_list.append(value)
        assert xor_list.to_list_forward() == [1, 2, 3]
        assert xor_list.to_list_backward() == [3, 2, 1]

    def test_prepend_adds_to_the_front(self):
        xor_list = XorLinkedList()
        xor_list.append(1)
        xor_list.append(2)
        xor_list.prepend(0)
        assert xor_list.to_list_forward() == [0, 1, 2]

    def test_remove_first_returns_and_removes_the_head(self):
        xor_list = XorLinkedList()
        for value in [1, 2, 3]:
            xor_list.append(value)
        assert xor_list.remove_first() == 1
        assert xor_list.to_list_forward() == [2, 3]

    def test_remove_last_returns_and_removes_the_tail(self):
        xor_list = XorLinkedList()
        for value in [1, 2, 3]:
            xor_list.append(value)
        assert xor_list.remove_last() == 3
        assert xor_list.to_list_forward() == [1, 2]

    def test_removing_down_to_empty_leaves_a_consistent_empty_list(self):
        xor_list = XorLinkedList()
        xor_list.append(1)
        xor_list.remove_first()
        assert xor_list.to_list_forward() == []
        assert xor_list.to_list_backward() == []
        assert len(xor_list) == 0

    def test_remove_first_on_an_empty_list_raises(self):
        xor_list = XorLinkedList()
        with pytest.raises(IndexError):
            xor_list.remove_first()

    def test_remove_last_on_an_empty_list_raises(self):
        xor_list = XorLinkedList()
        with pytest.raises(IndexError):
            xor_list.remove_last()

    def test_len_tracks_the_number_of_values(self):
        xor_list = XorLinkedList()
        xor_list.append(1)
        xor_list.append(2)
        xor_list.remove_first()
        assert len(xor_list) == 1

    def test_backward_traversal_is_the_reverse_of_forward(self):
        xor_list = XorLinkedList()
        for value in [10, 20, 30, 40]:
            xor_list.append(value)
        assert xor_list.to_list_backward() == list(reversed(xor_list.to_list_forward()))


class TestRandomStressAgainstDeque:
    def test_many_random_operations_match_a_deque(self):
        """The core correctness property: forward and backward
        traversal, and every removed value, must match an
        independent collections.deque, across many random
        sequences of append/prepend/remove operations - this is
        the strongest available check that the single combined
        XOR field is being computed and reversed correctly at
        every step."""
        rng = random.Random(1)
        for _ in range(30):
            xor_list = XorLinkedList()
            reference = deque()

            for _ in range(100):
                choice = rng.random()
                if choice < 0.3:
                    value = rng.randint(0, 1000)
                    xor_list.append(value)
                    reference.append(value)
                elif choice < 0.6:
                    value = rng.randint(0, 1000)
                    xor_list.prepend(value)
                    reference.appendleft(value)
                elif choice < 0.8 and reference:
                    assert xor_list.remove_first() == reference.popleft()
                elif reference:
                    assert xor_list.remove_last() == reference.pop()

            assert xor_list.to_list_forward() == list(reference)
            assert xor_list.to_list_backward() == list(reversed(reference))
            assert len(xor_list) == len(reference)
