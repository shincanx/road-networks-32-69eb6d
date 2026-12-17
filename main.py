import os
import sys

try:
    from _heapq import heapify, heappop, heappush
except ImportError:  # pragma: no cover
    from heapq import heapify, heappop, heappush

# Whitespace becomes commas so the C JSON scanner can parse every
# integer in the input in one pass; anything it rejects (repeated
# whitespace, leading zeros) falls back to the plain split parser.
# The private _json scanner avoids importing the whole json package.
_WS_TO_COMMA = bytes.maketrans(b" \t\r\n", b",,,,")

try:
    from _json import make_scanner

    class _ScannerContext:
        object_hook = None
        object_pairs_hook = None
        parse_int = int
        parse_float = float
        parse_constant = None
        strict = True
        memo = {}

    _scan = make_scanner(_ScannerContext())

    def parse_ints(data):
        try:
            text = data.translate(_WS_TO_COMMA).strip(b",").decode()
            return _scan("[" + text + "]", 0)[0]
        except (ValueError, StopIteration):
            return list(map(int, data.split()))

except ImportError:  # pragma: no cover
    from json import loads

    def parse_ints(data):
        try:
            return loads(b"[" + data.translate(_WS_TO_COMMA).strip(b",") + b"]")
        except ValueError:
            return list(map(int, data.split()))


def solve(data):
    nums = parse_ints(data)
    if not nums:
        return ""
    idx = 1
    out = []
    append_out = out.append
    for _ in range(nums[0]):
        n = nums[idx]
        m = nums[idx + 1]
        s = nums[idx + 2]
        idx += 3
        hubs = nums[idx:idx + s]
        idx += s
        seg = nums[idx:idx + 3 * m]
        idx += 3 * m
        # Adjacency with each road packed as (v << 20) | w;
        # v < 8192 and w <= 10^6 < 2^20, so packing is lossless.
        adj = [[] for _ in range(n)]
        cmax = 0
        for u, v, w in zip(seg[0::3], seg[1::3], seg[2::3]):
            adj[u].append((v << 20) | w)
            if w > cmax:
                cmax = w
        dist = [1 << 62] * n
        count = 0
        total = 0
        if cmax <= 16 and n * cmax < 4 * m:
            # Dial's algorithm: circular buckets, no heap overhead.
            # The guard keeps the bucket scan (bounded by the largest
            # distance) cheaper than heap work on sparse graphs.
            size = cmax + 1
            buckets = [[] for _ in range(size)]
            pending = 0
            for h in hubs:
                if dist[h]:
                    dist[h] = 0
                    buckets[0].append(h)
                    pending += 1
            d = 0
            bi = 0
            while pending and count < n:
                bucket = buckets[bi]
                while bucket:
                    u = bucket.pop()
                    pending -= 1
                    if dist[u] != d:
                        continue
                    count += 1
                    total += d
                    if count == n:
                        break
                    for e in adj[u]:
                        v = e >> 20
                        w = e & 1048575
                        nd = d + w
                        if nd < dist[v]:
                            dist[v] = nd
                            j = bi + w
                            if j >= size:
                                j -= size
                            buckets[j].append(v)
                            pending += 1
                d += 1
                bi += 1
                if bi == size:
                    bi = 0
        else:
            # Packed-heap Dijkstra: heap items are (distance << 13) | node.
            heap = []
            for h in hubs:
                if dist[h]:
                    dist[h] = 0
                    heap.append(h)
            heapify(heap)
            seen = bytearray(n)
            pop = heappop
            push = heappush
            while heap:
                packed = pop(heap)
                u = packed & 8191
                if seen[u]:
                    continue
                seen[u] = 1
                d = packed >> 13
                count += 1
                total += d
                if count == n:
                    break
                for e in adj[u]:
                    v = e >> 20
                    nd = d + (e & 1048575)
                    if nd < dist[v]:
                        dist[v] = nd
                        push(heap, (nd << 13) | v)
        append_out(f"{count} {total}")
    return "\n".join(out)


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    try:
        names = sorted(name for name in os.listdir(input_dir)
                       if name.endswith(".in"))
    except OSError:
        names = []
    if names:
        results = []
        for name in names:
            with open(os.path.join(input_dir, name), "rb") as fh:
                results.append(solve(fh.read()))
        result = "\n".join(r for r in results if r)
    else:
        result = solve(sys.stdin.buffer.read())
    if result:
        sys.stdout.write(result + "\n")


if __name__ == "__main__":
    main()
