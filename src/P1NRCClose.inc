
; ---------------------------------------------------------------- one button: build the way to the station
float[] cs
float[] sn
int[] plan
int planned = 0
; standing rails first, then the planned ones: place, turn, middle and the distance along the track
float[] gx
float[] gy
float[] gz
float[] gs
float[] gc
float[] mx
float[] my
float[] mz
int[] gk
float[] arc
float wx
float wy
float wz
int wh
float lenx
float leny
int[] hill
int hills = 0
float hillrun = 0.0
int F_STRAIGHT = @I:straight@ const
int F_LEFT = @I:left@ const
int F_RIGHT = @I:right@ const

Function Put(int k)
    if planned < 60
        plan[planned] = k
    endif
    planned += 1
EndFunction

Function Bends(int n)
    while n > 0
        Put(F_RIGHT)
        n -= 1
    endwhile
    while n < 0
        Put(F_LEFT)
        n += 1
    endwhile
EndFunction

; where n turns of 45 degrees end, seen from the heading they start on: into lenx, leny
Function Bent(int n)
    float r = 651.8986
    int a = n
    if a < 0
        a = -a
    endif
    lenx = r * (1.0 - cs[a])
    leny = r * sn[a]
    if n < 0
        lenx = -lenx
    endif
EndFunction

int Function M8(int h)
    while h < 0
        h += 8
    endwhile
    while h > 7
        h -= 8
    endwhile
    return h
EndFunction

Function HillAdd(int k, float ground)
    hill[hills] = k
    hills += 1
    hillrun += ground
EndFunction

Function Hills(float dz)
    hill = new int[40]
    hills = 0
    hillrun = 0.0
    bool up = dz > 0.0
    float r = Math.abs(dz)
    if r >= 2.0 * @RISE1@ - 16.0
        int k = ((r - 2.0 * @RISE1@ + 16.0) / 256.0) as int
        r -= 2.0 * @RISE1@ + k * 256.0
        if up
            HillAdd(@I:liftstart@, @RUN1@)
        else
            HillAdd(@I:dropstart@, @RUN1@)
        endif
        while k > 0 && hills < 30
            if up
                HillAdd(@I:lift@, 443.405)
            else
                HillAdd(@I:drop@, 443.405)
            endif
            k -= 1
        endwhile
        if up
            HillAdd(@I:liftend@, @RUN1@)
        else
            HillAdd(@I:dropend@, @RUN1@)
        endif
    endif
    while r >= 112.0
        if up
            HillAdd(@I:up128@, 512.0)
        else
            HillAdd(@I:down128@, 512.0)
        endif
        r -= 128.0
    endwhile
    if r >= 48.0
        if up
            HillAdd(@I:up64@, 512.0)
        else
            HillAdd(@I:down64@, 512.0)
        endif
        r -= 64.0
    endif
    if r >= 16.0
        if up
            HillAdd(@I:up32@, 512.0)
        else
            HillAdd(@I:down32@, 512.0)
        endif
        r -= 32.0
    endif
EndFunction

Function Fill(float n)
    while n >= 512.0
        Put(F_STRAIGHT)
        n -= 512.0
    endwhile
    if n >= 256.0
        Put(@I:half@)
        n -= 256.0
    endif
    if n >= 128.0
        Put(@I:quarter@)
        n -= 128.0
    endif
    while n >= 32.0
        Put(@I:eighth@)
        n -= 64.0
    endwhile
EndFunction

Function Slopes()
    int i = 0
    while i < hills
        Put(hill[i])
        i += 1
    endwhile
EndFunction

Function Pose(int n, int k, float x, float y, float z, float s, float c)
    gk[n] = k
    gx[n] = x
    gy[n] = y
    gz[n] = z
    gs[n] = s
    gc[n] = c
    mx[n] = x + midx[k] * c + midy[k] * s
    my[n] = y - midx[k] * s + midy[k] * c
    mz[n] = z + midz[k]
EndFunction

; do two rails come too close?  only asked when their middles are near
bool Function Hits(int i, int j)
    int ki = gk[i]
    int kj = gk[j]
    int t = sfirst[ki]
    while t <= slast[ki]
        float x = gx[i] + tx[t] * gc[i] + ty[t] * gs[i]
        float y = gy[i] - tx[t] * gs[i] + ty[t] * gc[i]
        float z = gz[i] + tz[t]
        int q = sfirst[kj]
        while q <= slast[kj]
            if Math.abs(gx[j] + tx[q] * gc[j] + ty[q] * gs[j] - x) < 150.0 && Math.abs(gy[j] - tx[q] * gs[j] + ty[q] * gc[j] - y) < 150.0 && Math.abs(gz[j] + tz[q] - z) < 175.0
                return true
            endif
            q += 1
        endwhile
        t += 1
    endwhile
    return false
EndFunction

; does a rail run through the platform on the station's right side?
bool Function OnDeck(int n)
    int k = gk[n]
    if Math.abs(mx[n] - 208.0) > 170.0 + half[k] || Math.abs(my[n] - 256.0) > 300.0 + half[k]
        return false
    endif
    int t = sfirst[k]
    while t <= slast[k]
        float x = gx[n] + tx[t] * gc[n] + ty[t] * gs[n]
        float y = gy[n] - tx[t] * gs[n] + ty[t] * gc[n]
        float z = gz[n] + tz[t]
        if x > 40.0 && x < 376.0 && y > -40.0 && y < 552.0 && z > -110.0 && z < 230.0
            return true
        endif
        t += 1
    endwhile
    return false
EndFunction

; Lay the plan out from the open end (station frame, headings 0-7). False when it runs into the track or itself.
bool Function Clear()
    float whole = 0.0
    int i = 0
    while i < planned
        whole += span[plan[i]]
        i += 1
    endwhile
    float gone = 0.0
    i = 0
    while i < planned
        int k = plan[i]
        int n = found + i
        Pose(n, k, wx, wy, wz, sn[wh], cs[wh])
        float x = mx[n]
        float y = my[n]
        float z = mz[n]
        if OnDeck(n)
            return false
        endif
        float reach = half[k] + 175.0
        float after = gone + span[k]
        int j = 0
        while j < n
            float d = x - mx[j]
            float far = reach + half[gk[j]]
            if d < far && d > -far
                d = y - my[j]
                if d < far && d > -far
                    d = z - mz[j]
                    if d < far && d > -far
                        bool apart = false
                        if j >= found
                            apart = gone - arc[j] > 420.0
                        else
                            apart = gone + arc[j] > 420.0 && (j > 0 || whole - after > 420.0)
                        endif
                        if apart && Hits(n, j)
                            return false
                        endif
                    endif
                endif
            endif
            j += 1
        endwhile
        arc[n] = after
        gone = after
        Onward(k)
        i += 1
    endwhile
    return true
EndFunction

Function Onward(int k)
    float s = sn[wh]
    float c = cs[wh]
    wx += ex[k] * c + ey[k] * s
    wy += -ex[k] * s + ey[k] * c
    wz += ez[k]
    if eh[k] > 1.0
        wh = M8(wh + 1)
    elseif eh[k] < -1.0
        wh = M8(wh - 1)
    endif
EndFunction

bool Function Complete()
    cs = new float[8]
    sn = new float[8]
    int i = 0
    while i < 8
        cs[i] = Math.cos(45.0 * i)
        sn[i] = Math.sin(45.0 * i)
        i += 1
    endwhile
    float s0 = Math.sin(ath[0])
    float c0 = Math.cos(ath[0])
    ; the open end seen from the station
    float ux0 = openx - atx[0]
    float uy0 = openy - aty[0]
    float sx = ux0 * c0 - uy0 * s0
    float sy = ux0 * s0 + uy0 * c0
    float sz = openz - atz[0]
    float turned = Turn(openh - ath[0])
    int sh = Math.Floor(turned / 45.0 + 0.5)
    if Math.abs(turned - sh * 45.0) > 4.0
        return false
    endif
    sh = M8(sh)
    ; the standing rails seen from the station, for the crossing test
    gx = new float[128]
    gy = new float[128]
    gz = new float[128]
    gs = new float[128]
    gc = new float[128]
    mx = new float[128]
    my = new float[128]
    mz = new float[128]
    gk = new int[128]
    arc = new float[128]
    i = 0
    while i < found
        float px = atx[i] - atx[0]
        float py = aty[i] - aty[0]
        float h = ath[i] - ath[0]
        Pose(i, kind[i], px * c0 - py * s0, px * s0 + py * c0, atz[i] - atz[0], Math.sin(h), Math.cos(h))
        arc[i] = 99999.0
        i += 1
    endwhile
    i = count - 1
    float gone = 0.0
    while i >= 0
        arc[order[i]] = gone
        gone += span[kind[order[i]]]
        i -= 1
    endwhile
    ; first level the end of the open rail out
    int lead = -1
    wx = sx
    wy = sy
    wz = sz
    wh = sh
    if openpitch > 0
        lead = @I:climbend@
    elseif openpitch == -1
        lead = @I:dropend@
    elseif openpitch == -2
        lead = @I:diveend@
    elseif openpitch < 0
        lead = @I:overend@
    endif
    if lead >= 0
        plan = new int[60]
        Onward(lead)
    endif
    float ox = -wx
    float oy = -wy
    int oh = wh
    Hills(-wz)
    ; every way: a turns, straight, b turns, straight, c turns
    float[] cost = new float[128]
    int[] pick = new int[128]
    float[] one = new float[128]
    float[] two = new float[128]
    int ways = 0
    int a = -4
    while a <= 4
        int ha = M8(oh + a)
        Bent(a)
        float ax1 = lenx * cs[oh] + leny * sn[oh]
        float ay1 = -lenx * sn[oh] + leny * cs[oh]
        int b = -4
        while b <= 4
            int hb = M8(ha + b)
            Bent(b)
            float bx1 = lenx * cs[ha] + leny * sn[ha]
            float by1 = -lenx * sn[ha] + leny * cs[ha]
            int cc = M8(-hb)
            if cc > 4
                cc -= 8
            endif
            int again = 1
            if cc == 4
                again = 2
            endif
            while again > 0
                Bent(cc)
                float u = ox - ax1 - bx1 - (lenx * cs[hb] + leny * sn[hb])
                float v = oy - ay1 - by1 - (-lenx * sn[hb] + leny * cs[hb])
                float det = sn[ha] * cs[hb] - sn[hb] * cs[ha]
                float n1 = -999.0
                float n2 = 0.0
                if Math.abs(det) > 0.1
                    n1 = (u * cs[hb] - v * sn[hb]) / det
                    n2 = (sn[ha] * v - cs[ha] * u) / det
                elseif b == 0 && Math.abs(u * cs[ha] - v * sn[ha]) <= 40.0
                    n1 = u * sn[ha] + v * cs[ha]
                endif
                if n1 >= -32.0 && n2 >= -32.0 && (n1 >= hillrun - 32.0 || n2 >= hillrun - 32.0) && ways < 128
                    cost[ways] = n1 + n2 + 512.0 * (Math.abs(a) + Math.abs(b) + Math.abs(cc))
                    pick[ways] = (a + 4) * 100 + (b + 4) * 10 + cc + 4
                    one[ways] = n1
                    two[ways] = n2
                    ways += 1
                endif
                cc = -4
                again -= 1
            endwhile
            b += 1
        endwhile
        a += 1
    endwhile
    int tries = 0
    bool ok = false
    while tries < 24 && !ok
        int best = -1
        float low = 9999999.0
        i = 0
        while i < ways
            if cost[i] < low
                low = cost[i]
                best = i
            endif
            i += 1
        endwhile
        if best < 0
            tries = 99
        else
            cost[best] = 99999999.0
            a = pick[best] / 100 - 4
            int rest = pick[best] - (a + 4) * 100
            int b2 = rest / 10 - 4
            int c2 = rest - (b2 + 4) * 10 - 4
            int side = 0
            while side < 2 && !ok
                bool fits = false
                if side == 0
                    fits = hills == 0 || one[best] >= hillrun - 32.0
                else
                    fits = hills > 0 && two[best] >= hillrun - 32.0
                endif
                if fits
                    plan = new int[60]
                    planned = 0
                    if lead >= 0
                        Put(lead)
                    endif
                    Bends(a)
                    if side == 0
                        Slopes()
                        Fill(one[best] - hillrun)
                    else
                        Fill(one[best])
                    endif
                    Bends(b2)
                    if side == 1
                        Slopes()
                        Fill(two[best] - hillrun)
                    else
                        Fill(two[best])
                    endif
                    Bends(c2)
                    wx = sx
                    wy = sy
                    wz = sz
                    wh = sh
                    if planned > 0 && planned <= 60 && planned + found < 128
                        ok = Clear() && wh == 0 && Math.abs(wx) < 70.0 && Math.abs(wy) < 70.0 && Math.abs(wz) < 70.0
                    endif
                    tries += 1
                endif
                side += 1
            endwhile
        endif
    endwhile
    if !ok
        return false
    endif
    ; the last two straights slow the cart down
    int slow = 0
    i = planned - 1
    while i >= 0 && slow < 2
        if plan[i] == F_STRAIGHT
            plan[i] = @I:brake@
            slow += 1
        endif
        i -= 1
    endwhile
    ; build it, sharing what the fixed lengths leave over between all new rails
    float fx0 = -wx
    float fy0 = -wy
    float fz0 = -wz
    wx = sx
    wy = sy
    wz = sz
    wh = sh
    ObjectReference shop = GetLinkedRef(WorkshopItem)
    added = new ObjectReference[60]
    addedCount = 0
    i = 0
    while i < planned
        float part = (i + 0.5) / planned
        float x = wx + fx0 * part
        float y = wy + fy0 * part
        ObjectReference r = PlaceAtMe(Rails.GetAt(plan[i]), 1, true, true, false)
        float gox = atx[0] + x * c0 + y * s0
        float goy = aty[0] - x * s0 + y * c0
        float goz = atz[0] + wz + fz0 * part
        float goh = ath[0] + 45.0 * wh
        if goh >= 360.0
            goh -= 360.0
        endif
        r.SetAngle(0.0, 0.0, goh)
        r.SetPosition(gox, goy, goz)
        r.SetLinkedRef(shop, WorkshopItem)
        r.Enable(false)
        added[i] = r
        addedCount += 1
        Note(r, plan[i], gox, goy, goz, goh)
        Onward(plan[i])
        i += 1
    endwhile
    return Follow()
EndFunction

Function TakeBack()
    busy = true
    closed = false
    Clean()
    int j = 0
    while j < addedCount
        P1NRCRail r = added[j] as P1NRCRail
        int k = piece.Find(added[j])
        if !r || r.Track != self || k < 0 || !used[k]
            added[j] = None
        endif
        j += 1
    endwhile
    Offer(true)
    int i = 0
    while i < addedCount
        if added[i]
            added[i].Disable(false)
            added[i].Delete()
        endif
        i += 1
    endwhile
    addedCount = 0
    busy = false
EndFunction
