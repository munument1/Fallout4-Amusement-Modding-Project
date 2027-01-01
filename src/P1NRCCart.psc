Scriptname P1NRCCart extends ObjectReference
; Moves itself along the legs the station worked out. The station moves the rider from the same event, so both start each leg together.
P1NRCStation:Leg[] a
P1NRCStation:Leg[] b
int legs = 0
int now = 0
; ---- what is heard, moving with the car
Sound Property Roll Auto Const
Sound Property Roar Auto Const                    ; the deeper noise of speed
Sound Property Chain Auto Const
Sound Property Motor Auto Const
Sound Property Boost Auto Const
Sound Property Brake Auto Const
Sound Property Creak Auto Const
Float Property Fast = 1300.0 Auto Const            ; the speed at which the wheels are heard at full volume
int rolls = 0
int roars = 0
int chains = 0
int motors = 0
int mode = 0
; ---- switches that hang on the track, with the leg during which each is passed
FormList Property Switches Auto Const
Form Property HandleForm Auto Const                ; what the player uses to board, as large as the car
P1NRCHandle handle
ObjectReference[] wired
int[] place
int wires = 0
float[] along
int timerBase = 0
int RESTID = 900001
bool stopped = true
P1NRCStation home
bool resting = false                               ; the cart stands still until its timer runs out

Function Ready(ObjectReference akStation, P1NRCStation:Leg[] akA, P1NRCStation:Leg[] akB, int aiLegs)
    stopped = true
    CancelPasses()
    a = akA
    b = akB
    legs = aiLegs
    now = 0
    resting = false
    home = akStation as P1NRCStation
    Quiet()
    Wire()
    stopped = false
EndFunction

Function Wire()
    wired = None
    wires = 0
    if !Switches
        return
    endif
    ObjectReference[] near = FindAllReferencesOfType(Switches, 14000.0)
    if near.Length == 0
        return
    endif
    wired = new ObjectReference[32]
    place = new int[32]
    along = new float[32]
    int i = 0
    while i < near.Length && wires < 32
        if !near[i].IsDisabled()
            float sx = near[i].GetPositionX()
            float sy = near[i].GetPositionY()
            float sz = near[i].GetPositionZ()
            float px = GetPositionX()
            float py = GetPositionY()
            float pz = GetPositionZ()
            float best = 16900.0                   ; no further than 130 from the track
            int at = -1
            int j = 0
            while j < legs
                P1NRCStation:Leg g
                if j < 128
                    g = a[j]
                else
                    g = b[j - 128]
                endif
                float dx = g.x - px
                float dy = g.y - py
                float dz = g.z - pz
                float n = dx * dx + dy * dy + dz * dz
                float t = 0.0
                if n > 1.0
                    t = ((sx - px) * dx + (sy - py) * dy + (sz - pz) * dz) / n
                    if t < 0.0
                        t = 0.0
                    elseif t > 1.0
                        t = 1.0
                    endif
                endif
                float span = Math.sqrt(n)
                dx = px + dx * t - sx
                dy = py + dy * t - sy
                dz = pz + dz * t - sz
                n = dx * dx + dy * dy + dz * dz
                if n < best
                    best = n
                    at = j
                    along[wires] = t * span
                endif
                px = g.x
                py = g.y
                pz = g.z
                j += 1
            endwhile
            if at >= 0
                wired[wires] = near[i]
                place[wires] = at
                wires += 1
            endif
        endif
        i += 1
    endwhile
EndFunction

ObjectReference[] Function Wired()
    return wired
EndFunction

Function CancelPasses()
    int i = 0
    while i < wires
        CancelTimer(timerBase + i)
        i += 1
    endwhile
    CancelTimer(RESTID)
    timerBase += 32
EndFunction

; The car waits: it can be boarded, and is solid
Function Open(ObjectReference akOwner)
    Shut()
    if HandleForm && !IsDisabled()
        handle = PlaceAtMe(HandleForm, 1, false, true, false) as P1NRCHandle
        handle.Owner = akOwner
        handle.SetAngle(0.0, 0.0, GetAngleZ())
        handle.Enable(false)
    endif
EndFunction

Function Shut()
    if handle
        handle.Disable(false)
        handle.Delete()
        handle = None
    endif
EndFunction

Function Halt()
    stopped = true
    Shut()
    StopTranslation()
    CancelPasses()
    Quiet()
EndFunction

Function FireSwitch(int i)
    if !stopped && i >= 0 && i < wires
        P1NRCSwitch s = wired[i] as P1NRCSwitch
        if s && !s.IsDeleted() && !s.IsDisabled()
            Var[] w = new Var[1]
            w[0] = self as ObjectReference
            s.CallFunctionNoWait("Passed", w)
        endif
    endif
EndFunction

Event OnTimer(int aiTimerID)
    if aiTimerID == RESTID
        if resting && !stopped
            resting = false
            if home
                home.CallFunctionNoWait("Release", new Var[0])
            endif
            Go()
        endif
        return
    endif
    FireSwitch(aiTimerID - timerBase)
EndEvent

Function Throw(int aiLeg, float afSpeed)
    int i = 0
    while !stopped && i < wires
        if place[i] == aiLeg && afSpeed > 0.0
            float delay = along[i] / afSpeed
            if delay < 0.15 || afSpeed < 5.0
                FireSwitch(i)
            else
                StartTimer(delay, timerBase + i)
            endif
        endif
        i += 1
    endwhile
EndFunction

Function Go()
    if stopped
        return
    endif
    if now >= legs
        Quiet()
        return
    endif
    P1NRCStation:Leg g
    if now < 128
        g = a[now]
    else
        g = b[now - 128]
    endif
    now += 1
    if g.flip
        SetAngle(g.ox, g.oy, g.oz)
    endif
    if g.wait != 0
        resting = true
        StartTimer(g.rest, RESTID)
    endif
    TranslateTo(g.x, g.y, g.z, g.ax, g.ay, g.az, g.speed, 0.0)
    if wires > 0
        Throw(now - 1, g.speed)
    endif
    if !stopped
        Hear(g)
    endif
EndFunction

Function Hear(P1NRCStation:Leg g)
    if Roll
        if rolls == 0
            rolls = Roll.Play(self)
        endif
        float v = g.speed / Fast
        if g.wait != 0
            v = 0.0
        elseif v > 1.0
            v = 1.0
        elseif v < 0.12
            v = 0.12
        endif
        if g.wait != 0
            Sound.SetInstanceVolume(rolls, 0.0)    ; standing still
        else
            Sound.SetInstanceVolume(rolls, 0.3 + 0.7 * v)
        endif
        if Roar
            if roars == 0
                roars = Roar.Play(self)
            endif
            Sound.SetInstanceVolume(roars, v * v)
        endif
    endif
    if g.noise != mode
        if mode == 1
            Unchain()
        endif
        mode = g.noise
        if mode == 1
            if Chain
                chains = Chain.Play(self)
            endif
            if Motor
                motors = Motor.Play(self)
            endif
        elseif mode == 2 && Boost
            Boost.Play(self)
        elseif mode == 3 && Brake
            Brake.Play(self)
        endif
    endif
    if Creak && g.wait == 0 && Utility.RandomInt(0, 8) == 0
        Creak.Play(self)
    endif
EndFunction

Function Unchain()
    if chains != 0
        Sound.StopInstance(chains)
        chains = 0
    endif
    if motors != 0
        Sound.StopInstance(motors)
        motors = 0
    endif
EndFunction

Function Quiet()
    if rolls != 0
        Sound.StopInstance(rolls)
        rolls = 0
    endif
    if roars != 0
        Sound.StopInstance(roars)
        roars = 0
    endif
    Unchain()
    mode = 0
EndFunction

Event OnTranslationAlmostComplete()
    if !resting
        Go()
    endif
EndEvent
