"""A sorted map backed by a skip list.

Supports insert, lookup, delete, ordered iteration, range queries and
floor/ceiling lookups, all in expected O(log n) time.
"""
from __future__ import annotations

import random
from typing import Any, Iterator, List, Optional, Tuple

_MAX_LEVEL = 32


class _Node:
    __slots__ = ("key", "value", "forward")

    def __init__(self, key: Any, value: Any, level: int) -> None:
        self.key = key
        self.value = value
        self.forward: List[Optional["_Node"]] = [None] * level


class SkipList:
    def __init__(self, p: float = 0.5, seed: Optional[int] = None) -> None:
        if not 0 < p < 1:
            raise ValueError("p must be between 0 and 1")
        self._p = p
        self._rng = random.Random(seed)
        self._head = _Node(None, None, _MAX_LEVEL)
        self._level = 1
        self._size = 0

    def _random_level(self) -> int:
        level = 1
        while level < _MAX_LEVEL and self._rng.random() < self._p:
            level += 1
        return level

    def _find_update(self, key: Any) -> List[_Node]:
        update = [self._head] * _MAX_LEVEL
        node = self._head
        for i in range(self._level - 1, -1, -1):
            while node.forward[i] is not None and node.forward[i].key < key:
                node = node.forward[i]
            update[i] = node
        return update

    def __len__(self) -> int:
        return self._size

    def __contains__(self, key: Any) -> bool:
        node = self._find_update(key)[0].forward[0]
        return node is not None and node.key == key

    def get(self, key: Any, default: Any = None) -> Any:
        node = self._find_update(key)[0].forward[0]
        if node is not None and node.key == key:
            return node.value
        return default

    def __getitem__(self, key: Any) -> Any:
        node = self._find_update(key)[0].forward[0]
        if node is None or node.key != key:
            raise KeyError(key)
        return node.value

    def __setitem__(self, key: Any, value: Any) -> None:
        update = self._find_update(key)
        node = update[0].forward[0]
        if node is not None and node.key == key:
            node.value = value
            return
        level = self._random_level()
        if level > self._level:
            self._level = level
        new = _Node(key, value, level)
        for i in range(level):
            new.forward[i] = update[i].forward[i]
            update[i].forward[i] = new
        self._size += 1

    def __delitem__(self, key: Any) -> None:
        update = self._find_update(key)
        node = update[0].forward[0]
        if node is None or node.key != key:
            raise KeyError(key)
        for i in range(len(node.forward)):
            if update[i].forward[i] is node:
                update[i].forward[i] = node.forward[i]
        while self._level > 1 and self._head.forward[self._level - 1] is None:
            self._level -= 1
        self._size -= 1

    def items(self) -> Iterator[Tuple[Any, Any]]:
        node = self._head.forward[0]
        while node is not None:
            yield node.key, node.value
            node = node.forward[0]

    def __iter__(self) -> Iterator[Any]:
        for k, _ in self.items():
            yield k

    def range(self, lo: Any, hi: Any) -> Iterator[Tuple[Any, Any]]:
        """Yield (key, value) pairs with lo <= key < hi, in order."""
        node = self._find_update(lo)[0].forward[0]
        while node is not None and node.key < hi:
            yield node.key, node.value
            node = node.forward[0]

    def ceiling(self, key: Any) -> Optional[Tuple[Any, Any]]:
        """Smallest entry with entry key >= key, or None."""
        node = self._find_update(key)[0].forward[0]
        return None if node is None else (node.key, node.value)

    def floor(self, key: Any) -> Optional[Tuple[Any, Any]]:
        """Largest entry with entry key <= key, or None."""
        update = self._find_update(key)
        node = update[0].forward[0]
        if node is not None and node.key == key:
            return node.key, node.value
        prev = update[0]
        return None if prev is self._head else (prev.key, prev.value)
