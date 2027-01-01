Scriptname P1NRCHandle extends ObjectReference
; What the player uses to board: the ticket machine of a ride, the waiting cart of a coaster, the waiting car of the monorail.
ObjectReference Property Owner Auto

Event OnActivate(ObjectReference akActionRef)
    if !Owner || akActionRef != Game.GetPlayer()
        return
    endif
    Var[] v = new Var[1]
    v[0] = akActionRef as Actor
    Owner.CallFunctionNoWait("BoardBy", v)
EndEvent
