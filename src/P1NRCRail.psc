Scriptname P1NRCRail extends P1NRCTimed
; Every rail. Looking at a rail of an unfinished track offers "Connect to the station"; the station does the work.
Form Property StationForm Auto Const
Message Property SayLoose Auto Const
int Property Shape Auto Const
P1NRCStation Property Track Auto Hidden

Event OnActivate(ObjectReference akActor)
    if akActor != Game.GetPlayer()
        return
    endif
    if AskTime && !Ask()
        return                                     ; the holding brake: how long the cart waits on it
    endif
    if Track
        return
    endif
    ObjectReference[] near = FindAllReferencesOfType(StationForm, 14000.0)
    int i = 0
    while i < near.Length
        P1NRCStation st = near[i] as P1NRCStation
        if st && st.Connect(self as ObjectReference)
            return
        endif
        i += 1
    endwhile
    SayLoose.Show(0, 0, 0, 0, 0, 0, 0, 0, 0)
EndEvent

Function Changed()
    if Track
        Track.Opened(self as ObjectReference)
        return
    endif
    ObjectReference[] near = FindAllReferencesOfType(StationForm, 14000.0)
    int i = 0
    while i < near.Length
        P1NRCStation st = near[i] as P1NRCStation
        if st
            st.Opened(self as ObjectReference)
        endif
        i += 1
    endwhile
EndFunction

Event OnWorkshopObjectDestroyed(ObjectReference akReference)
    Changed()
EndEvent

Event OnWorkshopObjectMoved(ObjectReference akReference)
    Changed()
EndEvent
