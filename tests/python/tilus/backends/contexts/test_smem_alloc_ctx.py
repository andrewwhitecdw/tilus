# SPDX-License-Identifier: Apache-2.0

import pytest

from tilus.backends.contexts.smem_alloc_ctx import SharedMemoryAllocator


def _assert_no_overlapping_slots(allocator: SharedMemoryAllocator) -> None:
    slots = allocator.free_slots
    for i in range(len(slots) - 1):
        assert slots[i][1] <= slots[i + 1][0], (
            f"Overlapping free slots: {slots[i]} and {slots[i + 1]}"
        )


def test_free_coalesces_three_adjacent_slots():
    allocator = SharedMemoryAllocator()

    a = allocator.allocate(256)
    b = allocator.allocate(256)
    c = allocator.allocate(256)

    # Allocations should be contiguous because 256 is a multiple of the default alignment.
    assert a + 256 == b
    assert b + 256 == c

    # Free the middle block first; it is surrounded by allocated memory.
    allocator.free(b)
    assert len(allocator.free_slots) == 2

    # Free the first block; it merges with the slot that starts at b.
    allocator.free(a)
    assert len(allocator.free_slots) == 2

    # Free the last block; it should merge all three regions into one slot.
    allocator.free(c)
    _assert_no_overlapping_slots(allocator)
    assert len(allocator.free_slots) == 1
    assert allocator.free_slots[0] == (0, (1 << 32) - 1)
    assert allocator.allocated == 0

