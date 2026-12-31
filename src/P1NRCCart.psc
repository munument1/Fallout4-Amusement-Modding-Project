Scriptname P1NRCCart extends ObjectReference
; Moves itself along the legs the station worked out. The station moves the rider from the same event, so both start each leg together.
P1NRCStation:Leg[] a
P1NRCStation:Leg[] b
int legs = 0
int now = 0

Function Ready(ObjectReference akStation, P1NRCStation:Leg[] akA, P1NRCStation:Leg[] akB, int aiLegs)
    a = akA
    b = akB
    legs = aiLegs
    now = 0
EndFunction

Function Go()
    if now >= legs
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
    TranslateTo(g.x, g.y, g.z, g.ax, g.ay, g.az, g.speed, 0.0)
EndFunction

Event OnTranslationAlmostComplete()
    Go()
EndEvent
