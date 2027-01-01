Scriptname P1NRCTimed extends ObjectReference
; Something with a number of seconds that the player sets: the brief switch and the holding brake.
; The number is typed with the number keys (the script extender tells which key was pressed), or changed a second at a time.
Message Property AskTime Auto Const
Message Property TypeTime Auto Const
Message Property ShowTime Auto Const
Float Property Seconds = 3.0 Auto
InputEnableLayer quiet
int typed = 0
bool typing = false

; True when the player chose the last button, which is not about the time.
bool Function Ask()
    if typing
        return false
    endif
    while true
        int c = AskTime.Show(Seconds, 0, 0, 0, 0, 0, 0, 0, 0)
        if c == 0
            Begin()
            return false
        elseif c == 1
            Put(Seconds + 1.0)
        elseif c == 2
            Put(Seconds - 1.0)
        else
            return c == 4
        endif
    endwhile
    return false
EndFunction

Function Put(float afSeconds)
    if afSeconds < 1.0
        afSeconds = 1.0
    elseif afSeconds > 120.0
        afSeconds = 120.0
    endif
    Seconds = afSeconds
EndFunction

Function Begin()
    typing = true
    typed = 0
    quiet = InputEnableLayer.Create()      ; the number keys would draw weapons and use food
    quiet.EnableFavorites(false)
    quiet.EnableFighting(false)
    quiet.EnableActivate(false)
    Keys(true)
    TypeTime.Show(0, 0, 0, 0, 0, 0, 0, 0, 0)
    StartTimer(15.0, 901)
EndFunction

Function Keys(bool abOn)
    int i = 0
    while i < 10
        if abOn
            RegisterForKey(48 + i)
            RegisterForKey(96 + i)
        else
            UnregisterForKey(48 + i)
            UnregisterForKey(96 + i)
        endif
        i += 1
    endwhile
    if abOn
        RegisterForKey(8)
        RegisterForKey(13)
    else
        UnregisterForKey(8)
        UnregisterForKey(13)
    endif
EndFunction

Event OnKeyDown(int keyCode)
    if !typing
        return
    endif
    if keyCode == 13
        Finish()
        return
    elseif keyCode == 8
        typed = typed / 10
    elseif keyCode >= 96
        typed = typed * 10 + keyCode - 96
    else
        typed = typed * 10 + keyCode - 48
    endif
    if typed > 120
        typed = 120
    endif
    ShowTime.Show(typed, 0, 0, 0, 0, 0, 0, 0, 0)
    StartTimer(6.0, 901)                   ; without Enter it is taken after a while
EndEvent

Function Finish()
    if !typing
        return
    endif
    typing = false
    CancelTimer(901)
    Keys(false)
    if quiet
        quiet.Delete()
        quiet = None
    endif
    if typed > 0
        Put(typed as float)
    endif
    ShowTime.Show(Seconds, 0, 0, 0, 0, 0, 0, 0, 0)
EndFunction

Event OnTimer(int aiTimerID)
    if aiTimerID == 901
        Finish()
    endif
EndEvent
