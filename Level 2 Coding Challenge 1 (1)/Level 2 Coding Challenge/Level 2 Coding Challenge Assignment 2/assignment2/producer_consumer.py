#!/usr/bin/env python3
"""
Producer–Consumer implementation for Level-2 Coding Challenge (Assignment 2)

Tasks:
1. Build a source container populated with ints + floats
2. Build a destination container with the same capacity
3. Use a queue (bounded buffer) sized at half of the source capacity
4. Implement a Producer that fills the queue and waits when full
5. Implement a Consumer that empties the queue into the destination and waits when empty
6. Provide a test verifying the destination matches the source

Run:
    python producer_consumer.py
"""

from __future__ import annotations

import threading
import unittest
from collections import deque
from typing import Deque, List


# Bounded buffer with explicit condition based signalling
class BoundedBuffer:
    # Thread safe queue with fixed capacity using a condition variable
    def __init__(self, capacity: int):
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self.capacity: int = capacity
        self.buffer: Deque[float | int] = deque()
        self.cond = threading.Condition()

    def put(self, item: float | int) -> None:
        with self.cond:
            while len(self.buffer) == self.capacity:  # queue full
                self.cond.wait()
            self.buffer.append(item)
            self.cond.notify()  # wake up a waiting consumer

    def get(self) -> float | int:
        with self.cond:
            while not self.buffer:  # queue empty
                self.cond.wait()
            item = self.buffer.popleft()
            self.cond.notify()  # wake up a waiting producer
            return item


# Producer & Consumer threads
class Producer(threading.Thread):
    def __init__(self, source: List[int | float], queue: BoundedBuffer):
        super().__init__(name="Producer")
        self.source = source
        self.queue = queue

    def run(self) -> None:
        for item in self.source:
            self.queue.put(item)


class Consumer(threading.Thread):
    def __init__(self, dest: List[int | float | None], queue: BoundedBuffer):
        super().__init__(name="Consumer")
        self.dest = dest
        self.queue = queue

    def run(self) -> None:
        for i in range(len(self.dest)):
            self.dest[i] = self.queue.get()


# Unit test for Task 6
class ProducerConsumerTest(unittest.TestCase):
    def test_copy_from_source_to_dest(self) -> None:
        # Task 1 & 2
        source: List[int | float] = [
            1,
            2.5,
            3,
            4.7,
            5,
            6.3,
            7,
            8.0,
        ]
        dest: List[int | float | None] = [None] * len(source)

        # Task 3
        buffer = BoundedBuffer(capacity=len(source) // 2)

        # Task 4 & 5
        producer = Producer(source, buffer)
        consumer = Consumer(dest, buffer)

        producer.start()
        consumer.start()
        producer.join()
        consumer.join()

        # Task 6 assertion
        self.assertEqual(dest, source)

# Allow script style execution
if __name__ == "__main__":
    unittest.main(verbosity=2)
