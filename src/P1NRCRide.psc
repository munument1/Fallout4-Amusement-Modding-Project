Scriptname P1NRCRide extends P1NRCCrowd
; A ride whose whole course is one animation of its model.  The rider stays where they stand, unable to move, while the camera
; plugin shows the view out of a seat.  Without the plugin the ride still runs, seen from outside.
; The free fall tower also counts the sections built on top of it and plays the animation made for that height.
Float[] Property Seconds Auto Const
Int Property SeatCount Auto Const
Form Property Section Auto Const
Form Property Head Auto Const
Message Property DropNoTop Auto Const
Message Property SayBusy Auto Const
Message Property NoView Auto Const
Int Property GuestPose = 0 Auto Const               ; 2: astride
Float Property GuestY = 0.0 Auto Const              ; how far before the player's eyes the others sit
Message Property BoothMenu Auto Const
Message Property CarMenu Auto Const               ; two kinds of cars: the first half of the seats, or the second
String Property Course = "Go" Auto Const          ; the animation to play
String Property SeatNode Auto Const               ; only for models without our own seat nodes: the cars are called this and 01, 02 ...,
Float[] Property SeatAt Auto Const                ; and for every seat of a car the eyes in it: x, y, z, degrees to the right
Form Property Garland Auto Const                  ; lights that belong to a model we may not change: a second model in the same place
Sound Property Begin Auto Const
Sound Property Running Auto Const
Sound Property Wheels Auto Const                  ; a second one that runs along
Sound Property Music Auto Const
Sound Property Ending Auto Const
Sound Property Creak Auto Const
Sound Property Rush Auto Const                    ; at the moment the free fall begins
Float[] Property Falls Auto Const                 ; when that is, for every height
int[] heard
ObjectReference lights
Form Property BoothForm Auto Const                 ; the ticket machine, the only part that answers to the player
Float[] Property BoothAt Auto Const                ; x, y, and degrees to the right
P1NRCHandle booth
InputEnableLayer hold
Bool played
int half
int runID = 0
bool sleeping = false

bool interrupted = false

Bool Function Cancelled()
    return interrupted
EndFunction

Event OnLoad()
    Hang()
EndEvent

Event OnWorkshopObjectMoved(ObjectReference akReference)
    CancelRide()
    Unhang()
    Hang()
EndEvent

Function Hang()
    if Garland && !lights && !IsDisabled()
        lights = PlaceAtMe(Garland, 1, false, false, false)
    endif
    if BoothForm && !booth && !IsDisabled()
        BlockActivation(true, true)
        float h = GetAngleZ()
        booth = PlaceAtMe(BoothForm, 1, false, true, false) as P1NRCHandle
        booth.Owner = self
        booth.SetPosition(GetPositionX() + BoothAt[0] * Math.cos(h) + BoothAt[1] * Math.sin(h), GetPositionY() - BoothAt[0] * Math.sin(h) + BoothAt[1] * Math.cos(h), GetPositionZ())
        booth.SetAngle(0.0, 0.0, h + BoothAt[2])
        booth.Enable(false)
    endif
EndFunction

Function Unhang()
    if lights
        lights.Disable(false)
        lights.Delete()
        lights = None
    endif
    if booth
        booth.Disable(false)
        booth.Delete()
        booth = None
    endif
EndFunction

; The ticket machine was used
Function BoardBy(Actor akWho)
    if akWho == Game.GetPlayer()
        int choice = 0
        if GetState() == ""
            if CarMenu
                choice = CarMenu.Show(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
                half = choice
                choice -= 1
            else
                choice = BoothMenu.Show(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
            endif
        endif
        if choice < 2
            Board(choice <= 0)
        endif
    endif
EndFunction

; Without the player only the others ride.
Function Board(bool abPlayer)
    if GetState() != ""
        SayBusy.Show(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
        return
    endif
    interrupted = false
    GotoState("Riding")
    RegisterForRemoteEvent(Game.GetPlayer(), "OnPlayerLoadGame")
    Var[] v = new Var[1]
    v[0] = abPlayer
    CallFunctionNoWait("Run", v)
EndFunction

; how many sections stand on one another here, with the head on top; 0 without a head
Int Function Height()
    ObjectReference[] mids = FindAllReferencesOfType(Section, 11000.0)
    ObjectReference[] heads = FindAllReferencesOfType(Head, 11000.0)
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

Function Run(bool abPlayer)
    int ticket = runID
    string play = Course
    int n = 0
    if Section
        n = Height()
        if n == 0
            DropNoTop.Show(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
            FinishRide(ticket)
            return
        endif
        play = "Go" + n
    endif
    ; seats by lot: 7 has no divisor in common with any number of seats here, so nobody gets the same one
    int first = Utility.RandomInt(0, SeatCount - 1)
    if CarMenu && abPlayer
        first = first % (SeatCount / 2) + half * (SeatCount / 2)
    endif
    if interrupted
        FinishRide(ticket)
        return
    endif
    Actor who = Game.GetPlayer()
    if abPlayer
        hold = InputEnableLayer.Create()
        hold.EnableMovement(false)
        hold.EnableFighting(false)
        hold.EnableCamSwitch(false)
        hold.EnableActivate(false)
        hold.EnableSneaking(false)
        hold.EnableVATS(false)
        hold.EnableFavorites(false)
        hold.EnableFastTravel(false)
    endif
    if abPlayer
        Game.ForceFirstPerson()
        Utility.Wait(0.3)
        if interrupted
            FinishRide(ticket)
            return
        endif
        bool seated
        int m = At(first)
        if m < 0
            seated = P1NRCView.FollowNode(self, Place(first), who.GetAngleZ())
        else
            seated = P1NRCView.FollowPlace(self, Place(first), who.GetAngleZ(), SeatAt[m], SeatAt[m + 1], SeatAt[m + 2], SeatAt[m + 3])
        endif
        if seated
            Utility.Wait(1.0)
            seated = P1NRCView.Seen()
        endif
        if !seated
            ; nobody is left standing at the ticket machine: say why, and let them walk about
            Leave()
            NoView.Show(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
        endif
    endif
    if interrupted
        FinishRide(ticket)
        return
    endif
    int others = Invite(SeatCount - 1)
    int i = 0
    while !interrupted && i < others
        int q = (first + 7 * (i + 1)) % SeatCount
        int w = At(q)
        if w < 0
            Seat(i, self, Place(q), 0.0, GuestY, 0.0, 0.0, GuestPose)
        else
            Seat(i, self, Place(q), SeatAt[w], SeatAt[w + 1], SeatAt[w + 2], SeatAt[w + 3], GuestPose)
        endif
        i += 1
    endwhile
    AllAboard(7.0)
    if interrupted
        FinishRide(ticket)
        return
    endif
    Utility.Wait(0.5)
    if interrupted
        FinishRide(ticket)
        return
    endif
    played = PlayGamebryoAnimation(play, true, 0.0)
    if lights
        lights.PlayGamebryoAnimation(play, true, 0.0)
    endif
    if interrupted
        FinishRide(ticket)
        return
    endif
    if Begin
        Begin.Play(self)
    endif
    heard = new int[3]
    if Running
        heard[0] = Running.Play(self)
    endif
    if Wheels
        heard[1] = Wheels.Play(self)
    endif
    if Music
        heard[2] = Music.Play(self)
    endif
    float t = 0.0
    while !interrupted && t < 20.0 && t < Seconds[n] && !Settle()
        Utility.Wait(0.5)
        t += 0.5
    endwhile
    float last = Seconds[n] + 1.0
    float fall = 100000.0
    if Falls.Length > n
        fall = Falls[n]
    endif
    bool ended = false
    while !interrupted && t < last
        float step = Utility.RandomFloat(2.5, 7.0)
        bool drops = t < fall && t + step >= fall
        if drops
            step = fall - t
        elseif t + step > last
            step = last - t
        endif
        sleeping = true
        Utility.Wait(step)
        if ticket != runID
            return
        endif
        sleeping = false
        if interrupted
            FinishRide(ticket)
            return
        endif
        t += step
        if drops
            Hush(0)
            if Rush
                Rush.Play(self)
            endif
        elseif Creak && t < last
            Creak.Play(self)
        endif
        if Ending && !ended && t > last - 9.0
            ended = true
            Hush(0)
            Ending.Play(self)
        endif
    endwhile
    FinishRide(ticket)
EndFunction

Function CancelRide()
    if GetState() == "Riding"
        interrupted = true
        ; Only the long, idle wait can be cleaned up by a second stack.
        if sleeping
            FinishRide(runID)
        endif
    endif
EndFunction

Function FinishRide(int ticket)
    if ticket != runID || GetState() != "Riding"
        return
    endif
    runID += 1
    sleeping = false
    UnregisterForRemoteEvent(Game.GetPlayer(), "OnPlayerLoadGame")
    Hush(0)
    Hush(1)
    Hush(2)
    if hold
        Leave()
    endif
    if !interrupted
        Applaud()
    endif
    Dismiss(self, None, 0.0, 0.0, 0.0)
    GotoState("")
EndFunction

Function Hush(int aiWhich)
    if heard && heard[aiWhich] != 0
        Sound.StopInstance(heard[aiWhich])
        heard[aiWhich] = 0
    endif
EndFunction

; where the numbers of a seat begin in SeatAt; -1 when the model has a node for the seat itself
Int Function At(int aiSeat)
    if !SeatNode
        return -1
    endif
    return (aiSeat % (SeatAt.Length / 4)) * 4
EndFunction

String Function Place(int aiSeat)
    if !SeatNode
        return "Seat" + aiSeat
    endif
    int c = aiSeat / (SeatAt.Length / 4) + 1
    if c < 10
        return SeatNode + "0" + c
    endif
    return SeatNode + c
EndFunction

Function Leave()
    P1NRCView.Release()
    if hold
        hold.Delete()
        hold = None
    endif
EndFunction

Event OnWorkshopObjectDestroyed(ObjectReference akReference)
    CancelRide()
    Unhang()
EndEvent

Event OnUnload()
    CancelRide()
EndEvent

Event Actor.OnPlayerLoadGame(Actor akSender)
    CancelRide()
EndEvent

State Riding
EndState
