import os

_TR = str.maketrans("01", "#.")
_GC = {}


def _init_sea(b, u, s):
    libs = []
    rem = b
    su = 0
    while rem:
        sd = rem & -rem
        rb = b ^ sd
        nb = ((sd >> 1) | (sd << 1) | (sd >> s) | (sd << s)) & rb
        if not nb:
            rem ^= sd
            lb = ((sd >> 1) | (sd << 1) | (sd >> s) | (sd << s)) & u
        else:
            cb, fr = sd, nb
            while fr:
                cb |= fr
                rb ^= fr
                fr = ((fr >> 1) | (fr << 1) | (fr >> s) | (fr << s)) & rb
            rem &= ~cb
            lb = ((cb >> 1) | (cb << 1) | (cb >> s) | (cb << s)) & u
        if not lb:
            return None
        libs.append(lb)
        su |= lb
    return libs, su


def _upd_sea(libs, nb, u, am, s, sr, su):
    copied = bool(nb)
    out = libs[:] if copied else libs
    f = 0
    cu = u
    t = nb
    while True:
        while t:
            x = t & -t
            t ^= x
            m = ((x >> 1) | (x << 1) | (x >> s) | (x << s)) & am
            if x & su:
                k = 0
                for lb in out:
                    if lb & x:
                        m |= lb
                    else:
                        out[k] = lb
                        k += 1
                del out[k:]
            out.append(m)
            su |= m
        if sr <= 0:
            return (f, out, 0) if len(out) == 1 and sr == 0 else None
        if not cu:
            return (f, out, 0) if len(out) == 1 else None
        nf = nsu = 0
        for i in range(len(out)):
            old = out[i]
            lb = old & cu
            if not lb:
                return None
            if lb != old:
                if not copied:
                    out = out[:]
                    copied = True
                out[i] = lb
            nsu |= lb
            if not (lb & (lb - 1)):
                nf |= lb
        if not nf:
            return f, out, nsu
        fc = nf.bit_count()
        if fc > sr:
            return None
        if not copied:
            out = out[:]
            copied = True
        sr -= fc
        f |= nf
        cu ^= nf
        t = nf
        su = nsu


def _prop(w, b, isls, dw, own, pb1, pw7, pb8, pu8, sl, su, cfg):
    s, s1, am, tm, tw, st = cfg
    isls_copied = False
    pwc = pbc = -1
    wc = bc = 0
    while True:
        while True:
            lc = False
            if b & w:
                return None
            u = am ^ w ^ b
            if tm and b != pb1:
                pb1 = b
                if b:
                    b0 = b & tm
                    b1 = (b >> 1) & tm
                    b2 = (b >> s) & tm
                    b3 = (b >> s1) & tm
                    if b0 & b1 & b2 & b3:
                        return None
                    fw = (
                        ((b0 & b1 & b2 & (u >> s1)) << s1)
                        | ((b0 & b1 & b3 & (u >> s)) << s)
                        | ((b0 & b2 & b3 & (u >> 1)) << 1)
                        | (b1 & b2 & b3 & u)
                    )
                    if fw:
                        w |= fw
                        u ^= fw
                        lc = True
            if w != pwc:
                wc = w.bit_count()
                pwc = w
                if wc > tw:
                    return None
            if b != pbc:
                bc = b.bit_count()
                pbc = b
                if bc > st:
                    return None
            if u:
                if wc == tw:
                    b |= u
                    u = 0
                    lc = True
                elif bc == st:
                    w |= u
                    u = 0
                    lc = True
            nc = len(isls)
            if nc:
                hf = w != own
                a1 = a2 = wi = 0
                for ci in range(nc):
                    cm, nd, aj, mz = isls[ci]
                    chg = False
                    if hf:
                        oo = own ^ cm
                        while True:
                            gr = aj & (w ^ cm)
                            if not gr:
                                break
                            if gr & oo:
                                return None
                            nd -= gr.bit_count()
                            if nd < 0:
                                return None
                            cm |= gr
                            own |= gr
                            aj = ((cm >> 1) | (cm << 1) | (cm >> s) | (cm << s)) & am
                            mz = cm | aj
                            lc = chg = True
                        hf = w != own
                    if nd == 0:
                        if aj & (w ^ cm):
                            return None
                        fb = aj & u
                        if fb:
                            b |= fb
                            u ^= fb
                            lc = True
                        dw |= cm
                        if not isls_copied:
                            isls = isls[:]
                            isls_copied = True
                        continue
                    lb = aj & u
                    if not lb:
                        return None
                    if not (lb & (lb - 1)):
                        w |= lb
                        u ^= lb
                        cm |= lb
                        own |= lb
                        hf = w != own
                        nd -= 1
                        lc = chg = True
                        aj = ((cm >> 1) | (cm << 1) | (cm >> s) | (cm << s)) & am
                        mz = cm | aj
                        if nd == 0:
                            if aj & (w ^ cm):
                                return None
                            fb = aj & u
                            if fb:
                                b |= fb
                                u ^= fb
                            dw |= cm
                            if not isls_copied:
                                isls = isls[:]
                                isls_copied = True
                            continue
                        lb = aj & u
                        if not lb and not (aj & (w ^ cm)):
                            return None
                    a2 |= a1 & mz
                    a1 |= mz
                    if chg or wi != ci:
                        if not isls_copied:
                            isls = isls[:]
                            isls_copied = True
                        isls[wi] = (cm, nd, aj, mz)
                    wi += 1
                if wi < nc:
                    del isls[wi:]
                if a2 & w:
                    return None
                fb2 = a2 & u
                if fb2:
                    b |= fb2
                    u ^= fb2
                    lc = True
            if not lc:
                break

        u = am ^ w ^ b
        if not u:
            if wc != tw or bc != st or isls:
                return None
            if b:
                sd = b & -b
                rb, fr = b ^ sd, sd
                while fr:
                    fr = ((fr >> 1) | (fr << 1) | (fr >> s) | (fr << s)) & rb
                    rb ^= fr
                if rb:
                    return None
            if tm and b and ((b & (b >> 1) & (b >> s) & (b >> s1)) & tm):
                return None
            return w, b, isls, dw, own, pb1, pw7, pb8, pu8, sl, su
        if not isls:
            b |= u
            continue

        fsp = (am ^ b ^ dw) & ~a1
        ar = 0
        gc = False
        for _, nd, aj, _ in isls:
            au = aj & u
            if not au:
                return None
            if nd == 1:
                ar |= au
                continue
            if nd == 2:
                rc = au | ((((au >> 1) | (au << 1) | (au >> s) | (au << s)) & fsp) & ~au)
            else:
                ro = fsp
                rc = fr = au
                kp = nd - 1
                while kp and fr:
                    fr = ((fr >> 1) | (fr << 1) | (fr >> s) | (fr << s)) & ro
                    ro ^= fr
                    rc |= fr
                    kp -= 1
            c = rc.bit_count()
            if c < nd:
                return None
            if c == nd:
                fw = rc & u
                if fw:
                    w |= fw
                    u ^= fw
                    gc = True
            ar |= rc
        ur = u & ~ar
        if ur:
            b |= ur
            u ^= ur
            gc = True
        if gc:
            continue

        if b:
            if sl is None:
                ri = _init_sea(b, u, s)
                if ri is None:
                    return None
                sl, su = ri
                res8 = _upd_sea(sl, 0, u, am, s, st - bc, su)
            elif b != pb8 or ((pu8 ^ u) & su):
                nb = b & ~pb8
                if len(sl) == 1 and (not nb or (not (nb & (nb - 1)) and (nb & sl[0]))):
                    lb = (sl[0] | (((nb >> 1) | (nb << 1) | (nb >> s) | (nb << s)) if nb else 0)) & u
                    if not lb:
                        return None
                    if not (lb & (lb - 1)):
                        if st - bc <= 0:
                            return None
                        sl, su, pu8, pb8 = [lb], lb, u ^ lb, b | lb
                        b = pb8
                        continue
                    sl, su, pu8, pb8 = [lb], lb, u, b
                    res8 = False
                else:
                    res8 = _upd_sea(sl, nb, u, am, s, st - bc, su)
            else:
                pu8 = u
                res8 = False
            if res8 is None:
                return None
            if res8 is not False:
                fb, sl, su = res8
                pu8 = u ^ fb
                pb8 = b | fb
                if fb:
                    b = pb8
                    continue

        if b and w != pw7:
            pw7 = w
            nw = am ^ w
            sd = b if (sl is not None and len(sl) == 1) else (b & -b)
            rnw, fr = nw ^ sd, sd
            while fr:
                fr = ((fr >> 1) | (fr << 1) | (fr >> s) | (fr << s)) & rnw
                rnw ^= fr
            if b & rnw:
                return None
            us = u & rnw
            if us:
                w |= us
                continue
            sc = (nw ^ rnw).bit_count()
            if sc < st:
                return None
            if sc == st:
                b |= u
                continue

        fwa = w ^ own
        if fwa:
            if fwa & ~ar:
                return None
            rw = fwa
            while rw:
                sd = rw & -rw
                rfw = fwa ^ sd
                cw = fr = sd
                while fr:
                    fr = ((fr >> 1) | (fr << 1) | (fr >> s) | (fr << s)) & rfw
                    rfw ^= fr
                    cw |= fr
                rw &= ~cw
                lw = ((cw >> 1) | (cw << 1) | (cw >> s) | (cw << s)) & u
                if not lw:
                    return None
                if not (lw & (lw - 1)):
                    w |= lw
                    gc = True
                    break
            if gc:
                continue

        return w, b, isls, dw, own, pb1, pw7, pb8, pu8, sl, su


def _search(w, b, isls, dw, own, pb1, pw7, pb8, pu8, sl, su, cfg):
    res = _prop(w, b, isls, dw, own, pb1, pw7, pb8, pu8, sl, su, cfg)
    if res is None:
        return None
    w, b, isls, dw, own, pb1, pw7, pb8, pu8, sl, su = res
    u = cfg[2] ^ w ^ b
    if not u:
        return w
    bb = 0
    bc = bn = 10**9
    for _, nd, aj, _ in isls:
        au = aj & u
        cnt = au.bit_count()
        if cnt < bc or (cnt == bc and nd < bn):
            bc, bn, bb = cnt, nd, au & -au
            if cnt == 2:
                break
    if not bb:
        bb = u & -u
    ans = _search(w, b | bb, isls, dw, own, -1, pw7, pb8, pu8, sl, su, cfg)
    if ans is not None:
        return ans
    return _search(w | bb, b, isls, dw, own, pb1, -1, pb8, pu8, sl, su, cfg)


def solve_puzzle(H, W, clues):
    tw = 0
    for _, _, sz in clues:
        tw += sz
    st = H * W - tw
    if st == 0:
        return ["." * W] * H
    g = _GC.get((H, W))
    if g is None:
        s = W + 1
        rf = (1 << W) - 1
        am = 0
        for r in range(H):
            am |= rf << (r * s)
        tm = 0
        if H > 1 and W > 1:
            tr = (1 << (W - 1)) - 1
            for r in range(H - 1):
                tm |= tr << (r * s)
        g = (s, s + 1, rf, am, tm)
        _GC[(H, W)] = g
    s, s1, rf, am, tm = g
    w = b = dw = sn1 = sn2 = 0
    isls = []
    for r, c, sz in clues:
        bt = 1 << (r * s + c)
        w |= bt
        nb = ((bt >> 1) | (bt << 1) | (bt >> s) | (bt << s)) & am
        if sz == 1:
            b |= nb
            dw |= bt
        else:
            isls.append((bt, sz - 1, nb, bt | nb))
        m = bt | nb
        sn2 |= sn1 & m
        sn1 |= m
    if w & sn2:
        return None
    b |= sn2 & ~w
    sol = _search(w, b, isls, dw, w, -1, -1, -1, 0, None, 0, (s, s1, am, tm, tw, st))
    if sol is None:
        return None
    return [f"{(sol >> (r * s)) & rf:0{W}b}"[::-1].translate(_TR) for r in range(H)]


def main():
    id_ = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    od_ = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    fn = next(n for n in os.listdir(id_) if n.endswith(".in"))
    fd = os.open(f"{id_}/{fn}", os.O_RDONLY)
    raw = os.read(fd, 1 << 20)
    os.close(fd)
    lines = raw.splitlines()
    p = 1
    out = []
    for _ in range(int(lines[0])):
        hw = lines[p].split()
        H, W = int(hw[0]), int(hw[1])
        p += 1
        w2 = W + W - 1
        clues = []
        for r in range(H):
            row = lines[p]
            p += 1
            if len(row) == w2:
                c = 0
                for ch in row[::2]:
                    if ch != 46:
                        clues.append((r, c, ch - 48))
                    c += 1
            else:
                c = 0
                for tk in row.split():
                    if tk[0] != 46:
                        clues.append((r, c, int(tk)))
                    c += 1
        out.extend(solve_puzzle(H, W, clues))
    data = ("\n".join(out) + "\n").encode()
    fd = os.open(f"{od_}/{fn[:-3]}.out", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    os.write(fd, data)
    os.close(fd)


if __name__ == "__main__":
    main()
