Scriptname P1NRCSwitch extends P1NRCTimed
; A power switch hung on a rail.  The passing cart (P1NRCCart) calls Passed.  By hand it works like the game's own switch box.
; The game tells the two positions apart by the open state: 1 and 2 mean an open circuit (off), 3 and 4 a closed one (on).
Int Property Kind = 0 Auto Const                   ; 0 turns on, 1 turns the others off, 2 on for as long as the player says

Function Set(bool abOn)
    bool on = GetOpenState() > 2
    if on != abOn
        if abOn
            PlayAnimation("TurnOn")
        else
            PlayAnimation("TurnOff")
        endif
    endif
EndFunction

Function Passed(ObjectReference akCart)
    if Kind != 1
        Set(true)
        if Kind == 2
            StartTimer(Seconds, 1)
        endif
        return
    endif
    ; joined by wire or conduit with some of them: only those.  Otherwise every one on this track.
    ObjectReference[] akAll = (akCart as P1NRCCart).Wired()
    bool joined = false
    int i = 0
    while i < akAll.Length
        if akAll[i] && akAll[i] != self && HasSharedPowerGrid(akAll[i])
            joined = true
        endif
        i += 1
    endwhile
    i = 0
    while i < akAll.Length
        P1NRCSwitch s = akAll[i] as P1NRCSwitch
        if s && s.Kind == 0
            if !joined || HasSharedPowerGrid(akAll[i])
                s.Set(false)
            endif
        endif
        i += 1
    endwhile
EndFunction

Event OnTimer(int aiTimerID)
    if aiTimerID == 1
        Set(false)
    else
        Parent.OnTimer(aiTimerID)
    endif
EndEvent

; Using the brief switch asks for its time; the last button throws it by hand, and it goes off again by itself.
Event OnLoad()
    if Kind == 2
        BlockActivation(true, false)
    endif
EndEvent

Event OnActivate(ObjectReference akActor)
    if Kind == 2 && akActor == Game.GetPlayer()
        if Ask()
            Set(true)
            StartTimer(Seconds, 1)
        endif
    endif
EndEvent

; a new switch box is on: only the one that turns the others off stays so and lets the current through
Event OnWorkshopObjectPlaced(ObjectReference akReference)
    if Kind != 1
        Rest()
    endif
EndEvent

Function Rest()
    PlayAnimation("TurnOffNoTransition")
EndFunction
