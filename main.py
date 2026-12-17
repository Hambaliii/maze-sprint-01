import os

_TRANS = bytes.maketrans(b"#.SE", b"0111")
_MARK_TABLE = bytes(0 if i == 35 else 1 for i in range(256))


def _make_padded(rows, rows_n, cols_n):
    stride = cols_n + 2
    grid = bytearray(b"#" * (stride * (rows_n + 2)))
    for i, row in enumerate(rows):
        start = (i + 1) * stride + 1
        grid[start:start + cols_n] = row
    return grid, stride


def solve_uni(rows, rows_n, cols_n, sr, sc, er, ec):
    grid, stride = _make_padded(rows, rows_n, cols_n)
    marks = grid.translate(_MARK_TABLE)
    s = (sr + 1) * stride + sc + 1
    e = (er + 1) * stride + ec + 1
    marks[s] = 0
    frontier = [s]
    d = 0
    while frontier:
        d += 1
        nxt = []
        append = nxt.append
        for u in frontier:
            v = u + 1
            if marks[v]:
                marks[v] = 0
                append(v)
            v = u - 1
            if marks[v]:
                marks[v] = 0
                append(v)
            v = u + stride
            if marks[v]:
                marks[v] = 0
                append(v)
            v = u - stride
            if marks[v]:
                marks[v] = 0
                append(v)
        if not marks[e]:
            return d
        frontier = nxt
    return -1


def solve_bidir(rows, rows_n, cols_n, sr, sc, er, ec):
    grid, stride = _make_padded(rows, rows_n, cols_n)
    marks = grid.translate(_MARK_TABLE)
    s = (sr + 1) * stride + sc + 1
    e = (er + 1) * stride + ec + 1
    marks[s] = 2
    marks[e] = 3
    fa = [s]
    fb = [e]
    da = 0
    db = 0
    while fa and fb:
        if len(fa) <= len(fb):
            frontier = fa
            own = 2
            other = 3
            da += 1
            side_a = True
        else:
            frontier = fb
            own = 3
            other = 2
            db += 1
            side_a = False
        nxt = []
        append = nxt.append
        for u in frontier:
            v = u + 1
            mv = marks[v]
            if mv == 1:
                marks[v] = own
                append(v)
            elif mv == other:
                return da + db
            v = u - 1
            mv = marks[v]
            if mv == 1:
                marks[v] = own
                append(v)
            elif mv == other:
                return da + db
            v = u + stride
            mv = marks[v]
            if mv == 1:
                marks[v] = own
                append(v)
            elif mv == other:
                return da + db
            v = u - stride
            mv = marks[v]
            if mv == 1:
                marks[v] = own
                append(v)
            elif mv == other:
                return da + db
        if side_a:
            fa = nxt
        else:
            fb = nxt
    return -1


def solve_c(rows, rows_n, cols_n, sr, sc, er, ec, junction_mask, board_stride):
    from heapq import heappop, heappush

    grid, stride = _make_padded(rows, rows_n, cols_n)
    marks = grid.translate(_MARK_TABLE)
    size = stride * (rows_n + 2)
    junction = bytearray(size)
    m = junction_mask
    while m:
        lsb = m & -m
        p = lsb.bit_length() - 1
        m ^= lsb
        r, k = divmod(p, board_stride)
        c = cols_n - 1 - k
        junction[(r + 1) * stride + c + 1] = 1
    s = (sr + 1) * stride + sc + 1
    e = (er + 1) * stride + ec + 1
    dist = [-1] * size
    dist[s] = 0
    heap = [(0, s)]
    offsets = (1, -1, stride, -stride)
    mk = marks
    jn = junction
    while heap:
        d, u = heappop(heap)
        if d != dist[u]:
            continue
        if u == e:
            return d
        for off in offsets:
            n = u + off
            if not mk[n]:
                continue
            if jn[n]:
                dest = n
                w = 1
            else:
                cur = n
                w = 1
                direction = off
                while not jn[cur]:
                    if w > size:
                        break
                    nxt = cur + direction
                    if mk[nxt]:
                        cur = nxt
                        w += 1
                        continue
                    if direction == 1 or direction == -1:
                        if mk[cur + stride]:
                            direction = stride
                        elif mk[cur - stride]:
                            direction = -stride
                        else:
                            break
                    else:
                        if mk[cur + 1]:
                            direction = 1
                        elif mk[cur - 1]:
                            direction = -1
                        else:
                            break
                    cur = cur + direction
                    w += 1
                if not jn[cur]:
                    continue
                dest = cur
            nd = d + w
            if dist[dest] < 0 or nd < dist[dest]:
                dist[dest] = nd
                heappush(heap, (nd, dest))
    return -1


def solve_d(board, stride, s_bit, e_bit):
    fa = 1 << s_bit
    fb = 1 << e_bit
    ava = board ^ fa
    avb = board ^ fb
    da = 0
    db = 0
    st = stride
    fa_prev = 0
    fb_prev = 0
    while True:
        if da + db > 2500:
            return None
        fa_prev = fa
        fa = ((fa << 1) | (fa >> 1) | (fa << st) | (fa >> st)) & ava
        da += 1
        if fa & fb_prev:
            return da + db - 1
        if fa & fb:
            return da + db
        ava ^= fa
        if not fa:
            return -1
        fb_prev = fb
        fb = ((fb << 1) | (fb >> 1) | (fb << st) | (fb >> st)) & avb
        db += 1
        if fb & fa_prev:
            return da + db - 1
        if fb & fa:
            return da + db
        avb ^= fb
        if not fb:
            return -1
        if da + db > 400 and (da + db) & 31 == 0 and fa.bit_count() + fb.bit_count() < 150:
            return None


def _precheck(rows, rows_n, cols_n, sr, sc, er, ec, cap):
    vis = bytearray(rows_n * cols_n)
    vis[sr * cols_n + sc] = 2
    vis[er * cols_n + ec] = 3
    fa = [(sr, sc)]
    fb = [(er, ec)]
    da = 0
    db = 0
    seen = 2
    while fa and fb:
        if len(fa) <= len(fb):
            frontier = fa
            own = 2
            other = 3
            da += 1
            side_a = True
        else:
            frontier = fb
            own = 3
            other = 2
            db += 1
            side_a = False
        nxt = []
        append = nxt.append
        for r, c in frontier:
            if c + 1 < cols_n:
                v = r * cols_n + c + 1
                vv = vis[v]
                if vv == other:
                    return da + db
                if vv == 0 and rows[r][c + 1] != 35:
                    vis[v] = own
                    append((r, c + 1))
            if c > 0:
                v = r * cols_n + c - 1
                vv = vis[v]
                if vv == other:
                    return da + db
                if vv == 0 and rows[r][c - 1] != 35:
                    vis[v] = own
                    append((r, c - 1))
            if r + 1 < rows_n:
                v = (r + 1) * cols_n + c
                vv = vis[v]
                if vv == other:
                    return da + db
                if vv == 0 and rows[r + 1][c] != 35:
                    vis[v] = own
                    append((r + 1, c))
            if r > 0:
                v = (r - 1) * cols_n + c
                vv = vis[v]
                if vv == other:
                    return da + db
                if vv == 0 and rows[r - 1][c] != 35:
                    vis[v] = own
                    append((r - 1, c))
        seen += len(nxt)
        if seen > cap:
            return None
        if side_a:
            fa = nxt
        else:
            fb = nxt
    return -1


def solve_maze(rows):
    rows_n = len(rows)
    cols_n = len(rows[0])
    sr = sc = er = ec = -1
    for r, row in enumerate(rows):
        c = row.find(b"S")
        if c >= 0:
            sr = r
            sc = c
        c = row.find(b"E")
        if c >= 0:
            er = r
            ec = c
        if sr >= 0 and er >= 0:
            break
    cells = rows_n * cols_n
    if cells <= 2000:
        return solve_uni(rows, rows_n, cols_n, sr, sc, er, ec)
    if cells > 20000:
        cap = cells // 50
        if cap > 1200:
            cap = 1200
        ans = _precheck(rows, rows_n, cols_n, sr, sc, er, ec, cap)
        if ans is not None:
            return ans
    stride = cols_n + 1
    board = int(b"0".join(rows[::-1]).translate(_TRANS), 2)
    s_bit = sr * stride + (cols_n - 1 - sc)
    e_bit = er * stride + (cols_n - 1 - ec)
    a = (board << 1) & board
    b = (board >> 1) & board
    c_ = (board << stride) & board
    d_ = (board >> stride) & board
    deg2 = (a | b | c_ | d_) & ~(a ^ b ^ c_ ^ d_) & ~(a & b & c_ & d_)
    open_count = board.bit_count()
    deg2_count = deg2.bit_count()
    if deg2_count * 100 >= 98 * open_count:
        junction_mask = (board & ~deg2) | (1 << s_bit) | (1 << e_bit)
        if junction_mask.bit_count() <= 200:
            return solve_c(rows, rows_n, cols_n, sr, sc, er, ec, junction_mask, stride)
    manh = abs(sr - er) + abs(sc - ec)
    if deg2_count * 2 < open_count:
        visited_est = manh * manh * open_count // cells
        if visited_est > open_count:
            visited_est = open_count
        if manh * (rows_n * stride) * 73 < visited_est * 100000:
            ans = solve_d(board, stride, s_bit, e_bit)
            if ans is not None:
                return ans
            return solve_bidir(rows, rows_n, cols_n, sr, sc, er, ec)
    if manh * manh >= 2 * open_count:
        return solve_uni(rows, rows_n, cols_n, sr, sc, er, ec)
    return solve_bidir(rows, rows_n, cols_n, sr, sc, er, ec)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = sorted(name for name in os.listdir(in_dir) if name.endswith(".in"))
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    answers = []
    for block in data.split(b"\n\n"):
        if not block:
            continue
        rows = [row for row in block.split(b"\n") if row]
        if not rows:
            continue
        answers.append(str(solve_maze(rows)))
    os.makedirs(out_dir, exist_ok=True)
    out_name = os.path.splitext(name)[0] + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as fh:
        if answers:
            fh.write(("\n".join(answers) + "\n").encode("ascii"))


if __name__ == "__main__":
    main()
