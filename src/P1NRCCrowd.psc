Scriptname P1NRCCrowd extends ObjectReference
; Companions and settlers who ride along.  They sit down on an unseen chair where they are, and the camera plugin draws them in the seats
; of the ride.  Without the plugin nobody is asked.
Form Property Chair Auto Const
Keyword Property Person Auto Const
Keyword Property Hound Auto Const
Keyword Property Settler Auto Const
Idle Property SitDown Auto Const
Actor[] guest
ObjectReference[] onto
String[] spot
Float[] off
Bool[] shown
ObjectReference[] stool
Int guests = 0
Int pose = 0
Actor dog

Bool Function Cancelled()
    return false
EndFunction

; Ask up to so many people nearby, companions first, then settlers unless only companions are wanted; returns how many come.
Int Function Invite(int aiMost, bool abSettlers = true)
    guest = new Actor[16]
    stool = new ObjectReference[16]
    onto = new ObjectReference[16]
    spot = new String[16]
    off = new Float[64]
    shown = new Bool[16]
    guests = 0
    dog = None
    if aiMost > 16
        aiMost = 16
    endif
    if aiMost < 1 || !P1NRCView.Ready()
        return 0
    endif
    ObjectReference[] near = FindAllReferencesWithKeyword(Person, 4000.0)
    int n = near.Length
    int pass = 0
    while !Cancelled() && n > 0 && (pass == 0 || (pass == 1 && abSettlers))
        int first = Utility.RandomInt(0, n - 1)
        int i = 0
        while !Cancelled() && i < n && guests < aiMost
            Actor a = near[(first + i) % n] as Actor
            if a && Fits(a, pass == 0) && guest.Find(a) < 0
                guest[guests] = a
                stool[guests] = a.PlaceAtMe(Chair, 1, false, false, false)
                if pass == 0
                    ; otherwise the wish to follow makes a companion stand up again
                    a.SetRestrained(true)
                endif
                a.SnapIntoInteraction(stool[guests])
                guests += 1
            endif
            i += 1
        endwhile
        pass += 1
    endwhile
    return guests
EndFunction

Function InviteDog()
    ObjectReference[] near = FindAllReferencesWithKeyword(Hound, 4000.0)
    int i = 0
    while !Cancelled() && i < near.Length && !dog
        Actor a = near[i] as Actor
        if a && a.IsPlayerTeammate() && !a.IsDead() && !a.IsInCombat()
            dog = a
            a.SetRestrained(true)
        endif
        i += 1
    endwhile
EndFunction

Bool Function Fits(Actor a, bool abCompanion)
    if a == Game.GetPlayer() || a.IsDead() || a.IsDisabled() || a.IsInCombat() || a.GetSitState() != 0
        return false
    endif
    if abCompanion
        return a.IsPlayerTeammate()
    endif
    return !a.IsPlayerTeammate() && a.GetLinkedRef(Settler) != None
EndFunction

; Guest number i belongs in this place of the ride; the place is where the eyes would be.
Function Seat(int i, ObjectReference akRide, string asNode, float x, float y, float z, float afTurn, int aiPose = 0)
    pose = aiPose
    if i < guests
        onto[i] = akRide
        spot[i] = asNode
        off[i * 4] = x - 6.0 * Math.sin(afTurn)
        off[i * 4 + 1] = y - 6.0 * Math.cos(afTurn)
        off[i * 4 + 2] = z - 52.0
        off[i * 4 + 3] = afTurn
    endif
EndFunction

; Whoever has sat down by now is shown on the ride.  True when nobody is missing.
Bool Function Settle()
    bool all = true
    int i = 0
    while !Cancelled() && i < guests
        if !shown[i]
            if onto[i] && guest[i].GetSitState() == 3
                shown[i] = true
                guest[i].SetRestrained(true)
                if guest[i].IsPlayerTeammate()
                    ; once the player is some way off, a companion would get up to follow
                    guest[i].EnableAI(false, false)
                endif
                P1NRCView.Seat(guest[i], onto[i], spot[i], off[i * 4], off[i * 4 + 1], off[i * 4 + 2], off[i * 4 + 3], pose)
            else
                all = false
            endif
        endif
        i += 1
    endwhile
    return all
EndFunction

Function AllAboard(float afMost)
    float t = 0.0
    float next = 1.5
    while !Cancelled() && !Settle() && t < afMost
        Utility.Wait(0.25)
        t += 0.25
        if !Cancelled() && t > next
            next += 1.5
            int i = 0
            while i < guests
                if guest[i].GetSitState() == 0
                    guest[i].SnapIntoInteraction(stool[i])
                endif
                i += 1
            endwhile
        endif
    endwhile
EndFunction

Function SeatDog(ObjectReference akRide, string asNode)
    if dog
        P1NRCView.Seat(dog, akRide, asNode, 0.0, 0.0, 0.0, 90.0, 1)
        CallFunctionNoWait("Sit", new Var[0])
    endif
EndFunction

; He has to stand still for a moment before he can be told to sit.
Function Sit()
    int i = 0
    bool sits = false
    while !sits && dog && !Cancelled() && i < 8
        Utility.Wait(1.2)
        if dog
            sits = dog.PlayIdle(SitDown)
        endif
        i += 1
    endwhile
    Utility.Wait(3.0)
    if sits && dog && !Cancelled()
        dog.EnableAI(false, false)
    endif
EndFunction

; Everybody gets up; with a goal they stand there.
Function Dismiss(ObjectReference akRide, ObjectReference akGoal, float afX, float afY, float afZ)
    if guests > 0 || dog
        P1NRCView.Unseat(akRide)
    endif
    int i = 0
    while i < guests
        Actor a = guest[i]
        a.EnableAI(true, false)
        a.SetRestrained(false)
        stool[i].Disable(false)
        stool[i].Delete()
        if akGoal
            Bring(a, akGoal, afX, afY + 70.0 * (i + 1), afZ)
        endif
        a.EvaluatePackage(false)
        i += 1
    endwhile
    if dog
        dog.EnableAI(true, false)
        dog.SetRestrained(false)
        if akGoal
            Bring(dog, akGoal, afX, afY - 70.0, afZ)
        endif
        dog.EvaluatePackage(false)
    endif
    guests = 0
    dog = None
    stool = None
    guest = None
EndFunction

Function Bring(Actor a, ObjectReference akGoal, float x, float y, float z)
    float s = Math.sin(akGoal.GetAngleZ())
    float c = Math.cos(akGoal.GetAngleZ())
    a.MoveTo(akGoal, x * c + y * s, y * c - x * s, z, false)
EndFunction
