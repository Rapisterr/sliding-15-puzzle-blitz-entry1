"""Regenerate the additive pattern-database tables shipped in main.py.

For each group of five tiles, 0-1 BFS over the abstract state space
(positions of the five group tiles plus the blank, one nibble each):
sliding a group tile into the blank costs 1, sliding any other tile
costs 0.  The search starts from every state with the group home.
The table entry for a group-tile placement is the abstract distance
minimised over the blank position, minus the group's Manhattan
distance -- a small even residual, one byte per entry, indexed by
the five positions packed into 20 bits.

This pure-Python version is for transparency and takes minutes; the
tables embedded in main.py were produced by the same algorithm.
Running this file writes the six raw tables (a1..b3 .b16r) to the
current directory, in the order main.py embeds them.
"""

import collections

NEIGHBORS = []
for _i in range(16):
    _r, _c = divmod(_i, 4)
    _lst = []
    if _r:
        _lst.append(_i - 4)
    if _r < 3:
        _lst.append(_i + 4)
    if _c:
        _lst.append(_i - 1)
    if _c < 3:
        _lst.append(_i + 1)
    NEIGHBORS.append(tuple(_lst))

GROUPS = {
    "a1": (1, 2, 3, 4, 8),
    "a2": (5, 6, 7, 9, 10),
    "a3": (11, 12, 13, 14, 15),
    "b1": (1, 2, 5, 6, 9),
    "b2": (3, 4, 7, 8, 12),
    "b3": (10, 11, 13, 14, 15),
}


def build_table(tiles):
    goal = [t - 1 for t in tiles]
    dist = bytearray(b"\xff" * (1 << 24))
    base = 0
    occupied = 0
    for slot, p in enumerate(goal):
        base |= p << (4 * slot)
        occupied |= 1 << p
    queue = collections.deque()
    for blank in range(16):
        if not occupied & (1 << blank):
            state = base | (blank << 20)
            dist[state] = 0
            queue.append(state)
    while queue:
        state = queue.popleft()
        d = dist[state]
        blank = (state >> 20) & 15
        pos = [(state >> (4 * slot)) & 15 for slot in range(5)]
        occ = 0
        for p in pos:
            occ |= 1 << p
        for nb in NEIGHBORS[blank]:
            if occ & (1 << nb):
                slot = pos.index(nb)
                nxt = state & ~(15 << (4 * slot)) & ~(15 << 20)
                nxt |= blank << (4 * slot)
                nxt |= nb << 20
                nd = d + 1
            else:
                nxt = (state & ~(15 << 20)) | (nb << 20)
                nd = d
            if nd < dist[nxt]:
                dist[nxt] = nd
                if nd == d:
                    queue.appendleft(nxt)
                else:
                    queue.append(nxt)
    table = bytearray(1 << 20)
    for code in range(1 << 20):
        pos = [(code >> (4 * slot)) & 15 for slot in range(5)]
        if len(set(pos)) < 5:
            continue
        occ = 0
        for p in pos:
            occ |= 1 << p
        best = min(
            dist[code | (blank << 20)]
            for blank in range(16)
            if not occ & (1 << blank)
        )
        md = sum(
            abs(p // 4 - g // 4) + abs(p % 4 - g % 4)
            for p, g in zip(pos, goal)
        )
        table[code] = best - md
    return bytes(table)


if __name__ == "__main__":
    for name, tiles in GROUPS.items():
        table = build_table(tiles)
        with open(f"{name}.b16r", "wb") as fh:
            fh.write(table)
        print(name, tiles, "max residual", max(table))
