Scriptname P1NRCMono extends P1NRCCrowd
; A monorail station with its panel.  Without a car at the platform the panel calls one, which comes in from far down the line.  With a car
; it asks for a direction and takes the player, companions, settlers and the dog along.  The car waits where it arrived and is gone when the
; player walks away.  Now and then an empty car passes by.
FormList Property Rails Auto Const                 ; straight, half, right, left, up, down, station, long: the place in the list is the kind
Float[] Property Long Auto Const
Float[] Property Bend Auto Const
Float[] Property Rise Auto Const
Form Property CarForm Auto Const
Form Property CarrierForm Auto Const
Message Property MonoBoth Auto Const
Message Property MonoLeft Auto Const
Message Property MonoRight Auto Const
Message Property MonoAlone Auto Const
Message Property MonoCalled Auto Const
Message Property MonoHere Auto Const
Message Property MonoPass Auto Const
Message Property SayBusy Auto Const
Message Property MonoView Auto Const
Sound Property Panel Auto Const
Sound Property DoorOpen Auto Const
Sound Property DoorClose Auto Const
P1NRCCart Property Car Auto
Int Property CarState = 0 Auto                     ; 0 none, 1 passing by, 2 on its way with a purpose, 3 waiting
P1NRCMono Property CarAt Auto
; ---- the line
ObjectReference[] piece
int[] kind
float[] ax0
float[] ay0
float[] az0
float[] ah0
float[] bx
float[] by
float[] bz
int found = 0
int seen = 0
float scanned = 0.0
int[] rightO
bool[] rightB
int rightN = 0
int[] leftO
bool[] leftB
int leftN = 0
bool ring = false
int[] walkO
bool[] walkB
; ---- a trip: the pieces in order, and whether each is run from its end to its beginning
int[] way
bool[] rev
int ways = 0
P1NRCStation:Leg[] legsA
P1NRCStation:Leg[] legsB
int legs = 0
float sx
float sy
float sz
float sax
float say_
float saz
float px
float py
float pz
float pax
float pay
float paz
bool backwards = false                             ; the car runs with its own back in front
P1NRCCart movingCar
bool rolling = false
bool working = false
int now = 0
Actor carrier
Actor rider
InputEnableLayer hold
; the view from the seat or from the front window
P1NRCCart viewCar
string viewSeat
float viewHead = 0.0
float viewSide = 0.0
bool ahead = false
int viewKey = 0
int viewPad = 0

bool interrupted = false

Bool Function Cancelled()
    return interrupted
EndFunction

Event OnMenuOpenCloseEvent(string asMenuName, bool abOpening)
    seen = -1
EndEvent

Event OnLoad()
    RegisterForMenuOpenCloseEvent("WorkshopMenu")
    StartTimer(Utility.RandomFloat(25.0, 80.0), 1)
EndEvent

Event OnUnload()
    CancelTimer(1)
EndEvent

Event OnActivate(ObjectReference akActionRef)
    if akActionRef != Game.GetPlayer()
        return
    endif
    if working || CarState == 2
        SayBusy.Show(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
        return
    endif
    working = true
    if Panel
        Panel.Play(self)
    endif
    Use(akActionRef as Actor)
    working = false
EndEvent

; The waiting car was used
Function BoardBy(Actor akWho)
    if working || CarState == 2
        SayBusy.Show(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
        return
    endif
    working = true
    Scan()
    int r = Stop(rightO, rightN, false)
    int l = Stop(leftO, leftN, false)
    if r < 0 && l < 0
        MonoAlone.Show(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    elseif Car && CarState == 3 && CarAt == self
        int choice = -1
        if r >= 0 && l >= 0
            choice = MonoBoth.Show(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
        elseif l >= 0
            choice = MonoLeft.Show(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
            if choice == 2
                choice = 4
            endif
        else
            choice = MonoRight.Show(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0) + 2
        endif
        if choice >= 0 && choice < 4 && Car
            Travel(akWho, choice < 2, choice % 2 == 1)
        endif
    endif
    working = false
EndFunction

Function Use(Actor akWho)
    Scan()
    int r = Stop(rightO, rightN, false)
    int l = Stop(leftO, leftN, false)
    if r < 0 && l < 0
        MonoAlone.Show(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
        return
    endif
    if Car && CarState == 3 && CarAt == self
        MonoHere.Show(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
        return
    endif
    P1NRCCart previous = Car
    ; one that passes by may finish its run first
    if Car && CarState == 1
        MonoPass.Show(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
        int wait = 0
        while Car && CarState == 1 && wait < 90
            Utility.Wait(1.0)
            wait += 1
        endwhile
    else
        MonoCalled.Show(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    endif
    if CarState == 1 || CarState == 2 || (Car && Car != previous)
        return
    endif
    Discard(previous)
    Call()
EndFunction

; ---------------------------------------------------------------- reading the line
; Reading takes a few seconds, so what was read a moment ago is used again unless the workshop was open since.
Function Scan()
    ObjectReference[] near = FindAllReferencesOfType(Rails, 20000.0)
    float clock = Utility.GetCurrentRealTime()
    if found > 0 && near.Length == seen && clock >= scanned && clock - scanned < 120.0
        return
    endif
    seen = near.Length
    scanned = clock
    piece = new ObjectReference[128]
    kind = new int[128]
    ax0 = new float[128]
    ay0 = new float[128]
    az0 = new float[128]
    ah0 = new float[128]
    bx = new float[128]
    by = new float[128]
    bz = new float[128]
    found = 0
    Take(self as ObjectReference, 6)
    int i = 0
    while i < near.Length && found < 128
        if near[i] != self && !near[i].IsDisabled()
            Take(near[i], Rails.Find(near[i].GetBaseObject()))
        endif
        i += 1
    endwhile
    walkO = new int[128]
    walkB = new bool[128]
    rightN = Walk(false)
    rightO = walkO
    rightB = walkB
    walkO = new int[128]
    walkB = new bool[128]
    leftN = Walk(true)
    leftO = walkO
    leftB = walkB
EndFunction

Function Take(ObjectReference r, int k)
    if k < 0
        return
    endif
    int n = found
    piece[n] = r
    kind[n] = k
    float h = r.GetAngleZ()
    ax0[n] = r.GetPositionX()
    ay0[n] = r.GetPositionY()
    az0[n] = r.GetPositionZ()
    ah0[n] = h
    float s = Math.sin(h)
    float c = Math.cos(h)
    float x = 0.0
    float y = Long[k]
    if Bend[k] != 0.0
        float q = Math.abs(Bend[k])
        float w = Long[k] / (q * 0.01745329)
        x = w * (1.0 - Math.cos(q))
        if Bend[k] < 0.0
            x = -x
        endif
        y = w * Math.sin(q)
    endif
    bx[n] = ax0[n] + x * c + y * s
    by[n] = ay0[n] - x * s + y * c
    bz[n] = az0[n] + Rise[k]
    found = n + 1
EndFunction

float Function Turn(float a)
    while a > 180.0
        a -= 360.0
    endwhile
    while a < -180.0
        a += 360.0
    endwhile
    return a
EndFunction

; Follow the pieces from this station to the end of the line, or round to here again.
int Function Walk(bool abLeft)
    bool[] used = new bool[128]
    int n = 0
    float x = bx[0]
    float y = by[0]
    float z = bz[0]
    float h = ah0[0]
    if abLeft
        x = ax0[0]
        y = ay0[0]
        z = az0[0]
        h += 180.0
    endif
    ring = false
    while n < 127
        int best = -1
        bool r = false
        int i = 0
        while i < found && best < 0
            if !used[i] && (i > 0 || n > 1)
                float dx = ax0[i] - x
                float dy = ay0[i] - y
                float dz = az0[i] - z
                if dx * dx + dy * dy + dz * dz < 144.0 && Math.abs(Turn(ah0[i] - h)) < 4.0
                    best = i
                else
                    dx = bx[i] - x
                    dy = by[i] - y
                    dz = bz[i] - z
                    if dx * dx + dy * dy + dz * dz < 144.0 && Math.abs(Turn(ah0[i] + Bend[kind[i]] + 180.0 - h)) < 4.0
                        best = i
                        r = true
                    endif
                endif
            endif
            i += 1
        endwhile
        if best < 0
            return n
        endif
        walkO[n] = best
        walkB[n] = r
        used[best] = true
        n += 1
        if best == 0
            ring = true
            return n
        endif
        if r
            x = ax0[best]
            y = ay0[best]
            z = az0[best]
            h = ah0[best] + 180.0
        else
            x = bx[best]
            y = by[best]
            z = bz[best]
            h = ah0[best] + Bend[kind[best]]
        endif
    endwhile
    return n
EndFunction

; The place of the next (or the last) station on a side; -1 without one.
int Function Stop(int[] list, int n, bool abLast)
    int last = -1
    int i = 0
    while i < n
        if kind[list[i]] == 6
            last = i
            if !abLast
                return i
            endif
        endif
        i += 1
    endwhile
    return last
EndFunction

; Every station of the line knows the car.
Function Tell(P1NRCCart akCar, int aiState, P1NRCMono akAt, P1NRCCart expected = None)
    int i = 0
    while i < found
        P1NRCMono m = piece[i] as P1NRCMono
        if m && (!expected || m.Car == expected) && (i == 0 || OnLine(i))
            m.Car = akCar
            m.CarState = aiState
            m.CarAt = akAt
        endif
        i += 1
    endwhile
    if akCar
        if aiState == 3 && akAt
            akCar.Open(akAt)
        else
            akCar.Shut()
        endif
    endif
EndFunction

bool Function OnLine(int o)
    int i = 0
    while i < rightN
        if rightO[i] == o
            return true
        endif
        i += 1
    endwhile
    i = 0
    while i < leftN
        if leftO[i] == o
            return true
        endif
        i += 1
    endwhile
    return false
EndFunction

Function Discard(P1NRCCart old)
    if old && Car == old
        Tell(None, 0, None, old)
        if Car == old
            Car = None
            CarState = 0
            CarAt = None
        endif
        old.Halt()
        old.Disable(true)
        old.Delete()
    endif
EndFunction

; ---------------------------------------------------------------- the course of a trip
; Points along the pieces in `way`; it begins and ends in the middle of a station or at the open end of the line.
Function Plan(bool abFromStop, bool abToStop)
    legsA = new P1NRCStation:Leg[128]
    legsB = new P1NRCStation:Leg[128]
    legs = 0
    int o = way[0]
    float u = 0.0
    if abFromStop
        u = 0.5
    elseif rev[0]
        u = 1.0
    endif
    Point(o, u, 0.0, true)
    int n = 0
    while n < ways
        o = way[n]
        int k = kind[o]
        float from = 0.0
        float to = 1.0
        int steps = 1
        if Bend[k] != 0.0 || Rise[k] != 0.0
            steps = 3
        endif
        if n == 0 && abFromStop
            from = 0.5
            steps = 4
        elseif n == ways - 1 && abToStop
            to = 0.5
            steps = 4
        endif
        int j = 1
        while j <= steps
            float v = 260.0
            if n == 0 && abFromStop
                v = 65.0 * j
            elseif n == ways - 1 && abToStop
                v = 65.0 * (steps - j) + 45.0
            endif
            float t = from + (to - from) * j / steps
            if rev[n]
                t = 1.0 - t
            endif
            Point(o, t, v, false)
            if n == ways - 1 && abToStop
                Last(3)
            endif
            j += 1
        endwhile
        n += 1
    endwhile
EndFunction

; The car at a part of a piece: as the start of the trip, or as its next leg.
Function Point(int o, float t, float v, bool abStart)
    int k = kind[o]
    float s = Math.sin(ah0[o])
    float c = Math.cos(ah0[o])
    float lx = 0.0
    float ly = Long[k] * t
    float lz = 0.0
    float h = ah0[o]
    float p = 0.0
    if Bend[k] != 0.0
        float q = Math.abs(Bend[k])
        float w = Long[k] / (q * 0.01745329)
        lx = w * (1.0 - Math.cos(q * t))
        if Bend[k] < 0.0
            lx = -lx
        endif
        ly = w * Math.sin(q * t)
        h += Bend[k] * t
    elseif Rise[k] != 0.0
        lz = Rise[k] * (3.0 * t * t - 2.0 * t * t * t)
        p = Math.atan(Rise[k] * 6.0 * t * (1.0 - t) / Long[k])
    endif
    P1NRCStation:Leg g = new P1NRCStation:Leg
    g.x = ax0[o] + lx * c + ly * s
    g.y = ay0[o] - lx * s + ly * c
    g.z = az0[o] + lz
    ; which way the car itself points: against its travel when it runs backwards
    int at = way.Find(o)
    if rev[at] != backwards
        h += 180.0
        p = -p
    endif
    float sh = Math.sin(h)
    float ch = Math.cos(h)
    float sp = Math.sin(p)
    float cp = Math.cos(p)
    g.ax = Arc(-ch * sp, cp)
    g.ay = Math.asin(sh * sp)
    g.az = Arc(sh * cp, ch)
    if g.az > 179.5
        g.az = 179.5
    elseif g.az < -179.5
        g.az = -179.5
    endif
    if abStart
        sx = g.x
        sy = g.y
        sz = g.z
        sax = g.ax
        say_ = g.ay
        saz = g.az
        px = g.x
        py = g.y
        pz = g.z
        pax = g.ax
        pay = g.ay
        paz = g.az
        return
    endif
    g.speed = v
    float d = g.az - paz
    if d > 180.0 || d < -180.0
        ; crossing south: the game would spin the car the long way round
        float edge = 179.9
        if paz < 0.0
            edge = -179.9
        endif
        if Math.abs(g.az) > 179.4
            g.az = -g.az
        else
            float f = Math.abs(edge - paz) / (360.0 - Math.abs(d))
            if f > 0.05 && f < 0.95
                P1NRCStation:Leg e = new P1NRCStation:Leg
                e.x = px + (g.x - px) * f
                e.y = py + (g.y - py) * f
                e.z = pz + (g.z - pz) * f
                e.ax = g.ax
                e.ay = g.ay
                e.az = edge
                e.speed = v
                Push(e)
            endif
            g.flip = true
            g.ox = pax
            g.oy = pay
            g.oz = -edge
        endif
    endif
    px = g.x
    py = g.y
    pz = g.z
    pax = g.ax
    pay = g.ay
    paz = g.az
    Push(g)
EndFunction

float Function Arc(float y, float x)
    if x > 0.0001
        return Math.atan(y / x)
    elseif x < -0.0001
        if y >= 0.0
            return Math.atan(y / x) + 180.0
        endif
        return Math.atan(y / x) - 180.0
    elseif y > 0.0
        return 90.0
    endif
    return -90.0
EndFunction

Function Last(int aiNoise)
    if legs > 0 && legs <= 128
        legsA[legs - 1].noise = aiNoise
    elseif legs > 128
        legsB[legs - 129].noise = aiNoise
    endif
EndFunction

Function Push(P1NRCStation:Leg g)
    if legs < 128
        legsA[legs] = g
    elseif legs < 256
        legsB[legs - 128] = g
    else
        return
    endif
    legs += 1
EndFunction

; ---------------------------------------------------------------- moving
bool Function Start(P1NRCCart akCar)
    now = 0
    movingCar = akCar
    akCar.Ready(self, legsA, legsB, legs)
    if interrupted || Car != akCar
        akCar.Halt()
        movingCar = None
        return false
    endif
    rolling = true
    RegisterForRemoteEvent(akCar, "OnTranslationFailed")
    RegisterForRemoteEvent(akCar, "OnTranslationAlmostComplete")
    RegisterForRemoteEvent(akCar, "OnTranslationComplete")
    akCar.CallFunctionNoWait("Go", new Var[0])
    Go()
    float t = 0.0
    while rolling && !interrupted && Car == akCar && t < 400.0
        Utility.Wait(0.5)
        t += 0.5
        if !interrupted && t < 30.0
            Settle()
        endif
    endwhile
    UnregisterForRemoteEvent(akCar, "OnTranslationAlmostComplete")
    UnregisterForRemoteEvent(akCar, "OnTranslationComplete")
    UnregisterForRemoteEvent(akCar, "OnTranslationFailed")
    bool arrived = !rolling && !interrupted && Car == akCar
    rolling = false
    movingCar = None
    if arrived
        akCar.Quiet()
    else
        akCar.Halt()
    endif
    return arrived
EndFunction

Function Go()
    if now >= legs
        return
    endif
    P1NRCStation:Leg g
    if now < 128
        g = legsA[now]
    else
        g = legsB[now - 128]
    endif
    now += 1
    if carrier
        carrier.TranslateTo(g.x, g.y, g.z + 124.0, 0.0, 0.0, carrier.GetAngleZ(), g.speed, 0.0)
    endif
EndFunction

Event ObjectReference.OnTranslationAlmostComplete(ObjectReference akSender)
    if rolling && !interrupted && akSender == movingCar
        Go()
    endif
EndEvent

Event ObjectReference.OnTranslationComplete(ObjectReference akSender)
    if rolling && akSender == movingCar && now >= legs
        float dx = akSender.GetPositionX() - px
        float dy = akSender.GetPositionY() - py
        float dz = akSender.GetPositionZ() - pz
        if dx * dx + dy * dy + dz * dz < 400.0
            rolling = false
        endif
    endif
EndEvent

Event ObjectReference.OnTranslationFailed(ObjectReference akSender)
    if rolling && akSender == movingCar
        interrupted = true
    endif
EndEvent

Event Actor.OnPlayerLoadGame(Actor akSender)
    interrupted = true
EndEvent

P1NRCCart Function Make()
    P1NRCCart c = PlaceAtMe(CarForm, 1, true, true, false) as P1NRCCart
    if !c
        return None
    endif
    c.SetPosition(sx, sy, sz)
    c.SetAngle(sax, say_, saz)
    c.Enable(true)
    int wait = 0
    while !c.Is3DLoaded() && wait < 30
        Utility.Wait(0.1)
        wait += 1
    endwhile
    if !c.Is3DLoaded() || Car
        c.Disable(false)
        c.Delete()
        return None
    endif
    return c
EndFunction

; A new car comes in from down the line, from the longer side.
Function Call()
    int[] list = rightO
    bool[] flips = rightB
    int n = rightN
    backwards = true
    if leftN > rightN
        list = leftO
        flips = leftB
        n = leftN
        backwards = false
    endif
    if ring
        n -= 1
    endif
    if n > 15
        n = 15
    endif
    way = new int[128]
    rev = new bool[128]
    int i = 0
    while i < n
        way[i] = list[n - 1 - i]
        rev[i] = !flips[n - 1 - i]
        i += 1
    endwhile
    way[n] = 0
    rev[n] = backwards
    ways = n + 1
    Plan(false, true)
    interrupted = false
    P1NRCCart c = Make()
    if !c
        return
    endif
    Tell(c, 2, None)
    if Start(c)
        if DoorOpen
            DoorOpen.Play(c)
        endif
        Tell(c, 3, self, c)
        Watch()
    else
        Discard(c)
    endif
EndFunction

; The car waits here as long as the player stays about.
Function Watch()
    RegisterForDistanceGreaterThanEvent(Game.GetPlayer(), self, 3600.0)
EndFunction

Event OnDistanceGreaterThan(ObjectReference akObj1, ObjectReference akObj2, float afDistance)
    if !working && Car && CarState == 3 && CarAt == self
        working = true
        Discard(Car)
        working = false
    endif
EndEvent

; Now and then a car runs from one end of the line to the other.
Event OnTimer(int aiTimerID)
    if !working && !Car && GetDistance(Game.GetPlayer()) < 7000.0
        working = true
        Scan()
        if !Car && leftN + rightN > 1 && !ring
            Pass(Utility.RandomInt(0, 1) == 1)
        endif
        working = false
    endif
    StartTimer(Utility.RandomFloat(60.0, 200.0), 1)
EndEvent

Function Pass(bool abLeft)
    way = new int[128]
    rev = new bool[128]
    int[] a = leftO
    bool[] af = leftB
    int an = leftN
    int[] b = rightO
    bool[] bf = rightB
    int bn = rightN
    if abLeft
        a = rightO
        af = rightB
        an = rightN
        b = leftO
        bf = leftB
        bn = leftN
    endif
    if an + bn > 126
        return
    endif
    int i = 0
    while i < an
        way[i] = a[an - 1 - i]
        rev[i] = !af[an - 1 - i]
        i += 1
    endwhile
    way[an] = 0
    rev[an] = abLeft
    i = 0
    while i < bn
        way[an + 1 + i] = b[i]
        rev[an + 1 + i] = bf[i]
        i += 1
    endwhile
    ways = an + bn + 1
    backwards = abLeft
    Plan(false, false)
    interrupted = false
    P1NRCCart c = Make()
    if !c
        return
    endif
    Tell(c, 1, None)
    Start(c)
    Discard(c)
EndFunction

; ---------------------------------------------------------------- with people in it
Function Travel(Actor akWho, bool abLeft, bool abEnd)
    int[] list = rightO
    bool[] flips = rightB
    int goal
    if abLeft
        list = leftO
        flips = leftB
        goal = Stop(leftO, leftN, abEnd)
    else
        goal = Stop(rightO, rightN, abEnd)
    endif
    P1NRCCart c = Car
    way = new int[128]
    rev = new bool[128]
    way[0] = 0
    rev[0] = abLeft
    int i = 0
    while i <= goal && i < 127
        way[i + 1] = list[i]
        rev[i + 1] = flips[i]
        i += 1
    endwhile
    ways = i + 1
    backwards = abLeft
    Plan(true, true)
    if !c || c != Car || CarState != 3 || CarAt != self || goal < 0
        return
    endif
    interrupted = false
    RegisterForRemoteEvent(akWho, "OnPlayerLoadGame")
    UnregisterForDistanceEvents(akWho, self)
    P1NRCMono there = piece[list[goal]] as P1NRCMono
    Tell(c, 2, None)
    c.SetPosition(StartX(), StartY(), GetPositionZ())
    c.SetAngle(0.0, 0.0, ah0[0])
    ; everybody takes a seat: the player looks ahead, the others by lot
    string mine = "SeatF"
    string other = "SeatB"
    if abLeft
        mine = "SeatB"
        other = "SeatF"
    endif
    int side = Utility.RandomInt(0, 1)
    hold = InputEnableLayer.Create()
    hold.EnableMovement(false)
    hold.EnableFighting(false)
    hold.EnableCamSwitch(false)
    hold.EnableActivate(false)
    hold.EnableSneaking(false)
    hold.EnableVATS(false)
    hold.EnableFavorites(false)
    hold.EnableFastTravel(false)
    Game.ForceFirstPerson()
    rider = akWho
    float head = ah0[0]
    if abLeft
        head = Turn(head + 180.0)
    endif
    carrier = PlaceAtMe(CarrierForm, 1, true, false, false) as Actor
    if !carrier
        GetOut(self)
        Discard(c)
        UnregisterForRemoteEvent(akWho, "OnPlayerLoadGame")
        return
    endif
    carrier.EnableAI(false, false)
    carrier.SetPosition(StartX(), StartY(), GetPositionZ() + 124.0)
    carrier.SetAngle(0.0, 0.0, head)
    rider.SnapIntoInteraction(carrier as ObjectReference)
    int wait = 0
    while !interrupted && rider.GetSitState() != 3 && wait < 40
        Utility.Wait(0.2)
        wait += 1
    endwhile
    bool arrived = false
    if !interrupted && rider.GetSitState() == 3
        viewSeat = mine + side
        viewHead = rider.GetAngleZ()
        ; the seats stand 25 to either side of the middle
        viewSide = 25.0 - 50.0 * side
        if abLeft
            viewSide = -viewSide
        endif
        ahead = false
        if P1NRCView.FollowPlace(c, viewSeat, viewHead, 0.0, 0.0, 0.0, 0.0)
            viewCar = c
            viewKey = Key(0, 86)
            viewPad = Key(2, 271)
            RegisterForKey(viewKey)
            RegisterForKey(viewPad)
            MonoView.Show(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
        endif
        Invite(3, false)
        InviteDog()
        Seat(0, c, mine + (1 - side), 0.0, 0.0, 0.0, 0.0)
        Seat(1, c, other + side, 0.0, 0.0, 0.0, 0.0)
        Seat(2, c, other + (1 - side), 0.0, 0.0, 0.0, 0.0)
        SeatDog(c, "Dog")
        AllAboard(7.0)
        if !interrupted && DoorClose
            DoorClose.Play(c)
        endif
        if !interrupted
            if there != self
                there.CallFunctionNoWait("Scan", new Var[0])
            endif
            arrived = Start(c)
        endif
        if arrived && DoorOpen
            DoorOpen.Play(c)
        endif
    endif
    if interrupted || !arrived
        arrived = false
        there = self
    endif
    Dismiss(c, there, 230.0, 200.0, 40.0)
    GetOut(there)
    UnregisterForRemoteEvent(akWho, "OnPlayerLoadGame")
    if interrupted || !arrived || Car != c
        Discard(c)
        return
    endif
    Tell(c, 3, there, c)
    there.Watch()
EndFunction

float Function StartX()
    return ax0[0] + 256.0 * Math.sin(ah0[0])
EndFunction

float Function StartY()
    return ay0[0] + 256.0 * Math.cos(ah0[0])
EndFunction

; What the player has set for changing the view; V and the View button when that cannot be read.
int Function Key(int aiDevice, int aiUsual)
    int k = Input.GetMappedKey("TogglePOV", aiDevice)
    if k <= 0 || k == 255
        k = aiUsual
    endif
    return k
EndFunction

; The game's own view key: from the seat to the front window and back.  The eyes move, the body stays in its seat.
Event OnKeyDown(int keyCode)
    if !viewCar
        return
    endif
    ahead = !ahead
    if ahead
        P1NRCView.FollowPlace(viewCar, viewSeat, viewHead, viewSide, 206.0, 6.0, 0.0)
    else
        P1NRCView.FollowPlace(viewCar, viewSeat, viewHead, 0.0, 0.0, 0.0, 0.0)
    endif
EndEvent

Function GetOut(ObjectReference akThere)
    if viewCar
        viewCar = None
        UnregisterForKey(viewKey)
        UnregisterForKey(viewPad)
    endif
    P1NRCView.Release()
    if hold
        hold.Delete()
        hold = None
    endif
    if carrier
        carrier.StopTranslation()
        Game.FadeOutGame(true, true, 0.0, 0.2, true)
        if rider.GetSitState() != 0
            carrier.EnableAI(true, false)
            int wait = 0
            while rider.GetSitState() != 0 && wait < 100
                if wait % 20 == 3 && rider.GetSitState() == 3
                    carrier.Activate(rider as ObjectReference, false)
                endif
                Utility.Wait(0.1)
                wait += 1
            endwhile
        endif
        Bring(rider, akThere, 170.0, 256.0, 40.0)
        Utility.Wait(0.3)
        Game.FadeOutGame(false, true, 0.0, 0.5, false)
        carrier.Disable(false)
        carrier.Delete()
        carrier = None
    endif
EndFunction

Event OnWorkshopObjectDestroyed(ObjectReference akActionRef)
    CancelTimer(1)
    if Car && CarState == 3 && CarAt == self
        Discard(Car)
    endif
EndEvent

Event OnWorkshopObjectMoved(ObjectReference akReference)
    seen = -1
    if Car && CarState == 3 && CarAt == self
        Discard(Car)
    endif
EndEvent
