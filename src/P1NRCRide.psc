Scriptname P1NRCRide extends ObjectReference
; A ride whose whole course is one animation of its model.  The rider stays where they stand, unable to move, while the camera
; plugin shows the view out of a seat.  Without the plugin the ride still runs, seen from outside.
; The free fall tower also counts the sections built on top of it and plays the animation made for that height.
Float[] Property Seconds Auto Const
Int Property SeatCount Auto Const
Form Property Section Auto Const
Form Property Head Auto Const
Message Property DropNoTop Auto Const
Int seat
InputEnableLayer hold
Bool played

Event OnActivate(ObjectReference akActionRef)
    if akActionRef == Game.GetPlayer() && GetState() == ""
        GotoState("Riding")
        CallFunctionNoWait("Run", new Var[0])
    endif
EndEvent

; how many sections stand on one another here, with the head on top; 0 without a head
Int Function Height()
    ObjectReference[] mids = FindAllReferencesOfType(Section, 2600.0)
    ObjectReference[] heads = FindAllReferencesOfType(Head, 2600.0)
    int n = 1
    while n < Seconds.Length
        float z = GetPositionZ() + 62.0 + 256.0 * n
        if Stands(heads, z)
            return n
        elseif !Stands(mids, z)
            return 0
        endif
        n += 1
    endwhile
    return 0
EndFunction

Bool Function Stands(ObjectReference[] list, float z)
    int i = 0
    while i < list.Length
        ObjectReference r = list[i]
        float dx = r.GetPositionX() - GetPositionX()
        float dy = r.GetPositionY() - GetPositionY()
        float dz = r.GetPositionZ() - z
        if dx * dx + dy * dy + dz * dz < 150.0 && !r.IsDisabled()
            return true
        endif
        i += 1
    endwhile
    return false
EndFunction

Function Run()
    string course = "Go"
    int n = 0
    if Section
        n = Height()
        if n == 0
            DropNoTop.Show(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
            GotoState("")
            return
        endif
        course = "Go" + n
    endif
    Actor who = Game.GetPlayer()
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
    Utility.Wait(0.3)
    if P1NRCView.FollowNode(self, "Seat" + seat, who.GetAngleZ())
        Utility.Wait(1.5)
    else
        Leave()
    endif
    seat = (seat + 1) % SeatCount
    played = PlayGamebryoAnimation(course, true, 0.0)
    Utility.Wait(Seconds[n] + 1.0)
    Leave()
    GotoState("")
EndFunction

Function Leave()
    P1NRCView.Release()
    if hold
        hold.Delete()
        hold = None
    endif
EndFunction

Event OnWorkshopObjectDestroyed(ObjectReference akReference)
    Leave()
EndEvent

State Riding
EndState
