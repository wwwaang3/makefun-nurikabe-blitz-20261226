import os

_TR = str.maketrans("01", "#.")
_GC = {}


def _init_sea(b, u, am, s, sr):
    libs, rem, su = [], b, 0
    while rem:
        sd = rem & -rem
        rb = b ^ sd
        cb, fr = sd, ((sd >> 1) | (sd << 1) | (sd >> s) | (sd << s)) & rb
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
    if sr <= 0:
        return (0, libs, 0) if (len(libs) == 1 and sr == 0) else None
    if len(libs) == 1:
        lb = libs[0]
        if not (lb & (lb - 1)):
            return lb, libs, lb
        return 0, libs, lb
    return _upd_sea(libs, 0, u, am, s, sr, su)


def _upd_sea(libs, nb, u, am, s, sr, su):
    copied = bool(nb)
    out = libs[:] if copied else libs
    f, cu, t = 0, u, nb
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
        t, su = nf, nsu


def _prop(w, b, isls, dw, own, pb1, pw7, pb8, pu8, sl, su, cfg):
    s, s1, am, tm, tw, st = cfg
    isls = isls[:]
    while True:
        while True:
            lc = False
            if b & w:
                return None
            u = am ^ w ^ b
            if tm and b != pb1:
                pb1 = b
                if b:
                    b0, b1, b2, b3 = b & tm, (b >> 1) & tm, (b >> s) & tm, (b >> s1) & tm
                    if b0 & b1 & b2 & b3:
                        return None
                    fw = (((b0 & b1 & b2 & (u >> s1)) << s1) | ((b0 & b1 & b3 & (u >> s)) << s)
                          | ((b0 & b2 & b3 & (u >> 1)) << 1) | (b1 & b2 & b3 & u))
                    if fw:
                        w |= fw
                        u ^= fw
                        lc = True
            wc, bc = w.bit_count(), b.bit_count()
            if wc > tw or bc > st:
                return None
            if u:
                if wc == tw:
                    b, u, lc = b | u, 0, True
                elif bc == st:
                    w, u, lc = w | u, 0, True
            nc = len(isls)
            if nc:
                fwa = w ^ own
                a1 = a2 = wi = 0
                for ci in range(nc):
                    cm, nd, aj, mz = isls[ci]
                    chg = False
                    if fwa:
                        gr = aj & fwa
                        while gr:
                            nd -= gr.bit_count()
                            if nd < 0:
                                return None
                            cm |= gr
                            own |= gr
                            fwa ^= gr
                            aj = ((cm >> 1) | (cm << 1) | (cm >> s) | (cm << s)) & am
                            mz = cm | aj
                            lc = chg = True
                            gr = aj & fwa
                    if nd:
                        lb = aj & u
                        if not lb:
                            return None
                        if not (lb & (lb - 1)):
                            w |= lb
                            u ^= lb
                            cm |= lb
                            own |= lb
                            nd -= 1
                            lc = chg = True
                            aj = ((cm >> 1) | (cm << 1) | (cm >> s) | (cm << s)) & am
                            mz = cm | aj
                            if nd and not (aj & u) and not (aj & (w ^ cm)):
                                return None
                    if not nd:
                        if aj & (w ^ cm):
                            return None
                        fb = aj & u
                        if fb:
                            b |= fb
                            u ^= fb
                            lc = True
                        dw |= cm
                        continue
                    a2 |= a1 & mz
                    a1 |= mz
                    if chg or wi != ci:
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
                fwa = w ^ own
                if fwa:
                    rw = fwa
                    while rw:
                        sd = rw & -rw
                        rfw, cw, fr = fwa ^ sd, sd, sd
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
                            lc = True
                            break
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
                if rb or (tm and ((b & (b >> 1) & (b >> s) & (b >> s1)) & tm)):
                    return None
            return w, b, isls, dw, own, pb1, pw7, pb8, pu8, sl, su
        if not isls:
            b |= u
            continue

        fsp, ar, gc = (am ^ b ^ dw) & ~a1, 0, False
        for _, nd, aj, _ in isls:
            au = aj & u
            if not au:
                return None
            if nd == 1:
                ar |= au
                continue
            if nd == 2:
                rc = au | (((au >> 1) | (au << 1) | (au >> s) | (au << s)) & fsp)
            else:
                ro, rc, fr, kp = fsp, au, au, nd - 1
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
        if (w ^ own) & ~ar:
            return None

        if b:
            sr = st - bc
            if sl is None:
                res8 = _init_sea(b, u, am, s, sr)
            elif b != pb8 or ((pu8 ^ u) & su):
                res8 = _upd_sea(sl, b & ~pb8, u, am, s, sr, su)
            else:
                pu8, res8 = u, False
            if res8 is None:
                return None
            if res8 is not False:
                fb, sl, su = res8
                pu8, pb8 = u ^ fb, b | fb
                if fb:
                    b = pb8
                    continue
            if sr == 1 and len(sl) > 1:
                itr = u
                for lb in sl:
                    itr &= lb
                if not itr: return None
                if u ^ itr: w |= u ^ itr; continue
                if not (itr & (itr - 1)): b |= itr; continue
            if w != pw7:
                pw7, nw = w, am ^ w
                sd = b if len(sl) == 1 else (b & -b)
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

        return w, b, isls, dw, own, pb1, pw7, pb8, pu8, sl, su


def _search(w, b, isls, dw, own, pb1, pw7, pb8, pu8, sl, su, cfg):
    res = _prop(w, b, isls, dw, own, pb1, pw7, pb8, pu8, sl, su, cfg)
    if res is None:
        return None
    w, b, isls, dw, own, pb1, pw7, pb8, pu8, sl, su = res
    u = cfg[2] ^ w ^ b
    if not u:
        return w
    bb = s2 = 0
    if sl and len(sl) > 1:
        su1 = su2 = su3 = s21 = s22 = 0
        for lb in sl:
            su3 |= su2 & lb
            su2 |= su1 & lb
            su1 |= lb
            if lb.bit_count() == 2:
                s22 |= s21 & lb
                s21 |= lb
        s2 = s21
        m = (su3 & s22) or (su3 & s2) or su3 or s22 or (s2 & su2) or su2
        if m:
            if m & (m - 1):
                aa = c2a = 0
                for _, _, aj, _ in isls:
                    au = aj & u
                    aa |= au
                    if au.bit_count() == 2:
                        c2a |= au
                m = (m & c2a) or (m & aa) or m
            bb = m & -m
    if not bb:
        bc = bn = 10**9
        for _, nd, aj, _ in isls:
            au = aj & u
            cnt = au.bit_count()
            if cnt < bc or (cnt == bc and nd < bn):
                bc, bn, bb = cnt, nd, au & -au
                if cnt == 2:
                    break
        if not bb and s2:
            bb = s2 & -s2
        elif not bb:
            bb = u & -u
    ans = _search(w, b | bb, isls, dw, own, -1, pw7, pb8, pu8, sl, su, cfg)
    if ans is not None:
        return ans
    return _search(w | bb, b, isls, dw, own, pb1, -1, pb8, pu8, sl, su, cfg)


def solve_puzzle(H, W, clues):
    g = _GC.get((H, W))
    if g is None:
        s = W + 1
        rf = (1 << W) - 1
        am = tm = 0
        for r in range(H):
            am |= rf << (r * s)
        if H > 1 and W > 1:
            tr = (1 << (W - 1)) - 1
            for r in range(H - 1):
                tm |= tr << (r * s)
        g = _GC[(H, W)] = (s, s + 1, rf, am, tm)
    s, s1, rf, am, tm = g
    tw = w = b = dw = sn1 = sn2 = 0
    isls = []
    for r, c, sz in clues:
        tw += sz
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
    st = H * W - tw
    if st == 0:
        return ["." * W] * H
    if st < 0 or (w & sn2):
        return None
    sol = _search(w, b | (sn2 & ~w), isls, dw, w, -1, -1, -1, 0, None, 0, (s, s1, am, tm, tw, st))
    return None if sol is None else [f"{(sol >> (r * s)) & rf:0{W}b}"[::-1].translate(_TR) for r in range(H)]


def main():
    id_ = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    od_ = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    fn = next(n for n in os.listdir(id_) if n.endswith(".in"))
    fd = os.open(f"{id_}/{fn}", os.O_RDONLY)
    raw = os.read(fd, 1 << 20)
    os.close(fd)
    lines = raw.splitlines()
    p, out = 1, []
    for _ in range(int(lines[0])):
        hw = lines[p].split()
        H, W = int(hw[0]), int(hw[1])
        p += 1
        w2, clues = W + W - 1, []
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
    fd = os.open(f"{od_}/{fn[:-3]}.out", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    os.write(fd, ("\n".join(out) + "\n").encode())
    os.close(fd)


if __name__ == "__main__":
    main()
