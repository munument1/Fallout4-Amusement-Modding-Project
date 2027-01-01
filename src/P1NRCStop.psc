Scriptname P1NRCStop extends P1NRCTimed
; A box hung on any rail.  The cart halts there, waits for the seconds set here and is pushed off again.  The station does the work (P1NRCStation).
Event OnActivate(ObjectReference akActor)
    if akActor == Game.GetPlayer()
        Ask()
    endif
EndEvent

Form Property StationForm Auto Const

Function Tell()
    ObjectReference[] near = FindAllReferencesOfType(StationForm, 14000.0)
    int i = 0
    while i < near.Length
        P1NRCStation st = near[i] as P1NRCStation
        if st
            st.CallFunctionNoWait("Rehang", new Var[0])
        endif
        i += 1
    endwhile
EndFunction

Event OnWorkshopObjectPlaced(ObjectReference akReference)
    Tell()
EndEvent

Event OnWorkshopObjectMoved(ObjectReference akReference)
    Tell()
EndEvent

Event OnWorkshopObjectDestroyed(ObjectReference akReference)
    Disable(false)
    Tell()
EndEvent
