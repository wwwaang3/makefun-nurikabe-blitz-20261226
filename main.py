import os

_TRANS = str.maketrans("01", "#.")


def solve_puzzle(H, W, clues):
    # Bitboard with 1-bit right sentinel column (stride S = W + 1)
    S = W + 1
    S1 = S + 1
    Sm1 = S - 1
    total_white = sum(sz for _, _, sz in clues)
    sea_target = H * W - total_white
    if sea_target == 0:
        return ["." * W] * H

    row_full = (1 << W) - 1
    all_mask = 0
    for r in range(H):
        all_mask |= row_full << (r * S)
    tl_mask = 0
    if H > 1 and W > 1:
        tl_row = (1 << (W - 1)) - 1
        for r in range(H - 1):
            tl_mask |= tl_row << (r * S)

    white_init = black_init = done_init = seen1 = seen2 = 0
    act_comp = []
    act_need = []
    for r, c, sz in clues:
        b = 1 << (r * S + c)
        white_init |= b
        nb = ((b >> 1) | (b << 1) | (b >> S) | (b << S)) & all_mask
        if sz == 1:
            black_init |= nb
            done_init |= b
        else:
            act_comp.append(b)
            act_need.append(sz - 1)
        m = b | nb
        seen2 |= seen1 & m
        seen1 |= m
    if white_init & seen2:
        return None
    black_init |= seen2 & ~white_init

    def _scan_sea(dirty, kept, black, unk):
        rem_b = dirty
        is_single = False
        sea_2lib = 0
        while rem_b:
            seed = rem_b & -rem_b
            rem_blk = black ^ seed
            nb = ((seed >> 1) | (seed << 1) | (seed >> S) | (seed << S)) & rem_blk
            if not nb:
                if not rem_blk:
                    is_single = True
                    break
                rem_b ^= seed
                cb = seed
            else:
                cb = seed
                fr = nb
                while fr:
                    cb |= fr
                    rem_blk ^= fr
                    fr = ((fr >> 1) | (fr << 1) | (fr >> S) | (fr << S)) & rem_blk
                if cb == black:
                    is_single = True
                    break
                rem_b &= ~cb
            lb = ((cb >> 1) | (cb << 1) | (cb >> S) | (cb << S)) & unk
            if not lb:
                return None
            if (lb & (lb - 1)) == 0:
                return lb, None, 0
            if not sea_2lib:
                rest = lb & (lb - 1)
                if rest and (rest & (rest - 1)) == 0:
                    sea_2lib = lb & -lb
            kept.append((cb, lb))
        return 0, (black, unk, None if is_single else kept), sea_2lib

    def propagate(white, black, comps, needs, done_white, pbr1, pwr7, prev_sr, sea_cache):
        comps = comps[:]
        needs = needs[:]
        while True:
            while True:
                lchg = False
                if black & white:
                    return None
                unk = all_mask ^ white ^ black
                if tl_mask and black != pbr1:
                    pbr1 = black
                    if black:
                        b00 = black & tl_mask
                        b01 = (black >> 1) & tl_mask
                        b10 = (black >> S) & tl_mask
                        b11 = (black >> S1) & tl_mask
                        if b00 & b01 & b10 & b11:
                            return None
                        fw = (
                            (((b00 & b01 & b10) & (unk >> S1)) << S1)
                            | (((b00 & b01 & b11) & (unk >> S)) << S)
                            | (((b00 & b10 & b11) & (unk >> 1)) << 1)
                            | ((b01 & b10 & b11) & unk)
                        )
                        if fw:
                            white |= fw
                            unk ^= fw
                            lchg = True
                wc = white.bit_count()
                bc = black.bit_count()
                if wc > total_white or bc > sea_target:
                    return None
                if unk:
                    if wc == total_white:
                        black |= unk
                        unk = 0
                        lchg = True
                    elif bc == sea_target:
                        white |= unk
                        unk = 0
                        lchg = True
                n_c = len(comps)
                if n_c:
                    all_own = done_white
                    for cm in comps:
                        all_own |= cm
                    has_free = bool(white ^ all_own)
                    s1 = s2 = w_idx = 0
                    adjs_u = []
                    for ci in range(n_c):
                        cm = comps[ci]
                        nd = needs[ci]
                        if has_free:
                            other_own = all_own ^ cm
                            while True:
                                adj = ((cm >> 1) | (cm << 1) | (cm >> S) | (cm << S)) & all_mask
                                grow = adj & (white ^ cm)
                                if not grow:
                                    break
                                if grow & other_own:
                                    return None
                                nd -= grow.bit_count()
                                if nd < 0:
                                    return None
                                cm |= grow
                                all_own |= grow
                                lchg = True
                        else:
                            adj = ((cm >> 1) | (cm << 1) | (cm >> S) | (cm << S)) & all_mask
                        if nd == 0:
                            if adj & (white ^ cm):
                                return None
                            fb = adj & unk
                            if fb:
                                black |= fb
                                unk ^= fb
                            done_white |= cm
                            lchg = True
                            continue
                        lib = adj & unk
                        if not lib:
                            return None
                        if (lib & (lib - 1)) == 0:
                            white |= lib
                            unk ^= lib
                            cm |= lib
                            all_own |= lib
                            has_free = bool(white ^ all_own)
                            nd -= 1
                            lchg = True
                            adj = ((cm >> 1) | (cm << 1) | (cm >> S) | (cm << S)) & all_mask
                            if nd == 0:
                                if adj & (white ^ cm):
                                    return None
                                fb = adj & unk
                                if fb:
                                    black |= fb
                                    unk ^= fb
                                done_white |= cm
                                continue
                            lib = adj & unk
                            if not lib and not (adj & (white ^ cm)):
                                return None
                        mz = cm | adj
                        s2 |= s1 & mz
                        s1 |= mz
                        comps[w_idx] = cm
                        needs[w_idx] = nd
                        adjs_u.append(lib)
                        w_idx += 1
                    if w_idx < n_c:
                        del comps[w_idx:]
                        del needs[w_idx:]
                    if s2 & white:
                        return None
                    fb2 = s2 & unk
                    if fb2:
                        black |= fb2
                        unk ^= fb2
                        lchg = True
                if not lchg:
                    break

            if black & white:
                return None
            unk = all_mask ^ white ^ black
            if not unk:
                if white.bit_count() != total_white or black.bit_count() != sea_target or comps:
                    return None
                if black:
                    sr = black & -black
                    rem_b = black ^ sr
                    fr = sr
                    while fr:
                        fr = ((fr >> 1) | (fr << 1) | (fr >> S) | (fr << S)) & rem_b
                        rem_b ^= fr
                    if rem_b:
                        return None
                if tl_mask and black and ((black & (black >> 1) & (black >> S) & (black >> S1)) & tl_mask):
                    return None
                return white, black, comps, needs, done_white, pbr1, pwr7, prev_sr, None, 0, 0

            n_c = len(comps)
            if not n_c:
                black |= unk
                continue

            free_space = (all_mask ^ black ^ done_white) & ~s1
            all_reach = 0
            gchg = False
            comp_union = 0
            for ci in range(n_c):
                nd = needs[ci]
                au = adjs_u[ci] & unk
                if not au:
                    return None
                comp_union |= comps[ci]
                if nd == 1:
                    all_reach |= au
                    continue
                if nd == 2:
                    f2 = (((au >> 1) | (au << 1) | (au >> S) | (au << S)) & free_space) & ~au
                    r2 = au | f2
                    cnt = r2.bit_count()
                    if cnt < 2:
                        return None
                    if cnt == 2:
                        fw = r2 & unk
                        if fw:
                            white |= fw
                            unk ^= fw
                            gchg = True
                    all_reach |= r2
                    continue
                rem_o = free_space
                reach = au
                fr = au
                steps = nd - 1
                while steps and fr:
                    fr = ((fr >> 1) | (fr << 1) | (fr >> S) | (fr << S)) & rem_o
                    rem_o ^= fr
                    reach |= fr
                    steps -= 1
                cnt = reach.bit_count()
                if cnt < nd:
                    return None
                if cnt == nd:
                    fw = reach & unk
                    if fw:
                        white |= fw
                        unk ^= fw
                        gchg = True
                all_reach |= reach
            unreach = unk & ~all_reach
            if unreach:
                black |= unreach
                unk ^= unreach
                gchg = True
            if gchg:
                continue

            if black and white != pwr7:
                nw = all_mask ^ white
                need_bfs = True
                if pwr7 != -1 and prev_sr:
                    tmp = (white & ~pwr7) & prev_sr
                    cur_nw = all_mask ^ pwr7
                    safe = True
                    while tmp:
                        wb = tmp & -tmp
                        tmp ^= wb
                        cur_nw ^= wb
                        n4 = ((wb >> 1) | (wb << 1) | (wb >> S) | (wb << S)) & cur_nw
                        if n4 & (n4 - 1):
                            box = n4 | (((wb >> S1) | (wb >> Sm1) | (wb << Sm1) | (wb << S1)) & cur_nw)
                            s0 = n4 & -n4
                            rem_x = box ^ s0
                            fx = s0
                            while fx:
                                fx = ((fx >> 1) | (fx << 1) | (fx >> S) | (fx << S)) & rem_x
                                rem_x ^= fx
                            if n4 & rem_x:
                                safe = False
                                break
                    if safe:
                        prev_sr &= nw
                        pwr7 = white
                        need_bfs = False
                        sc = prev_sr.bit_count()
                        if sc < sea_target:
                            return None
                        if sc == sea_target:
                            black |= unk
                            continue
                if need_bfs:
                    pwr7 = white
                    seed = black & -black
                    rem_nw = nw ^ seed
                    fr = seed
                    while fr:
                        fr = ((fr >> 1) | (fr << 1) | (fr >> S) | (fr << S)) & rem_nw
                        rem_nw ^= fr
                    if black & rem_nw:
                        return None
                    unreach_s = unk & rem_nw
                    if unreach_s:
                        white |= unreach_s
                        continue
                    prev_sr = nw ^ rem_nw
                    sc = prev_sr.bit_count()
                    if sc < sea_target:
                        return None
                    if sc == sea_target:
                        black |= unk
                        continue

            sea_2lib = 0
            if black:
                dirty = 0
                kept = []
                if sea_cache is not None:
                    old_b, old_u, old_list = sea_cache
                    if black == old_b and unk == old_u:
                        dirty = -1
                    elif old_list is None:
                        dirty = 0 if black == old_b else black
                        if dirty == 0:
                            sea_cache = (black, unk, None)
                            dirty = -1
                    else:
                        new_b = black & ~old_b
                        dirty = new_b
                        for cb, lb in old_list:
                            if new_b & lb:
                                dirty |= cb
                            else:
                                lb2 = lb & unk
                                if not lb2:
                                    return None
                                if (lb2 & (lb2 - 1)) == 0:
                                    black |= lb2
                                    sea_cache = None
                                    gchg = True
                                    break
                                if not sea_2lib:
                                    rest = lb2 & (lb2 - 1)
                                    if rest and (rest & (rest - 1)) == 0:
                                        sea_2lib = lb2 & -lb2
                                kept.append((cb, lb2))
                        if gchg:
                            continue
                        if dirty == 0:
                            sea_cache = (black, unk, kept)
                            dirty = -1
                else:
                    dirty = black
                if dirty > 0:
                    res8 = _scan_sea(dirty, kept, black, unk)
                    if res8 is None:
                        return None
                    forced_b, sea_cache, s2l = res8
                    if forced_b:
                        black |= forced_b
                        continue
                    if s2l and not sea_2lib:
                        sea_2lib = s2l

            free_w = white & ~done_white & ~comp_union
            fw_2lib = 0
            if free_w:
                if free_w & ~all_reach:
                    return None
                rem_w = free_w
                while rem_w:
                    seed = rem_w & -rem_w
                    rem_fw = free_w ^ seed
                    cw = seed
                    fr = seed
                    while fr:
                        fr = ((fr >> 1) | (fr << 1) | (fr >> S) | (fr << S)) & rem_fw
                        rem_fw ^= fr
                        cw |= fr
                    rem_w &= ~cw
                    lib_w = ((cw >> 1) | (cw << 1) | (cw >> S) | (cw << S)) & unk
                    if not lib_w:
                        return None
                    if (lib_w & (lib_w - 1)) == 0:
                        white |= lib_w
                        gchg = True
                        break
                    if not fw_2lib:
                        rest = lib_w & (lib_w - 1)
                        if rest and (rest & (rest - 1)) == 0:
                            fw_2lib = lib_w & -lib_w
                if gchg:
                    continue

            return white, black, comps, needs, done_white, pbr1, pwr7, prev_sr, sea_cache, sea_2lib, fw_2lib

    def search(white, black, comps, needs, done_white, pbr1=-1, pwr7=-1, prev_sr=0, r8s=None):
        res = propagate(white, black, comps, needs, done_white, pbr1, pwr7, prev_sr, r8s)
        if res is None:
            return None
        white, black, comps, needs, done_white, pbr1, pwr7, prev_sr, r8s, sea_2lib, fw_2lib = res
        unk = all_mask ^ white ^ black
        if not unk:
            return white
        best_sc = -1
        best_bit = 0
        b_nb = ((black >> 1) | (black << 1) | (black >> S) | (black << S)) & unk
        for ci in range(len(comps)):
            cm = comps[ci]
            adj = ((cm >> 1) | (cm << 1) | (cm >> S) | (cm << S)) & unk
            cnt = adj.bit_count()
            nd = needs[ci]
            t = adj
            while t:
                bit = t & -t
                t ^= bit
                sc = (100 - cnt * 10) + (5 if nd == 1 else 0) + (4 if (bit & b_nb) else 0) + (6 if bit == sea_2lib else 0) + (6 if bit == fw_2lib else 0)
                if sc > best_sc:
                    best_sc = sc
                    best_bit = bit
        if not best_bit:
            best_bit = unk & -unk
        ans = search(white, black | best_bit, comps, needs, done_white, -1, pwr7, prev_sr, r8s)
        if ans is not None:
            return ans
        return search(white | best_bit, black, comps, needs, done_white, pbr1, -1, 0, r8s)

    sol_white = search(white_init, black_init, act_comp, act_need, done_init)
    if sol_white is None:
        return None
    return [f"{(sol_white >> (r * S)) & row_full:0{W}b}"[::-1].translate(_TRANS) for r in range(H)]


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    fn = next(name for name in os.listdir(in_dir) if name.endswith(".in"))
    with open(f"{in_dir}/{fn}", "rb") as f:
        toks = f.read().split()
    pos = 1
    out_lines = []
    for _ in range(int(toks[0])):
        H = int(toks[pos])
        W = int(toks[pos + 1])
        pos += 2
        clues = []
        for r in range(H):
            for c in range(W):
                tk = toks[pos]
                pos += 1
                if tk != b".":
                    clues.append((r, c, int(tk)))
        out_lines.extend(solve_puzzle(H, W, clues))
    with open(f"{out_dir}/{fn[:-3]}.out", "wb") as f:
        f.write(("\n".join(out_lines) + "\n").encode())


if __name__ == "__main__":
    main()
