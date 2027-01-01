Scriptname P1NRCPrefab extends ObjectReference
; A whole coaster built as one item: lays the ordinary rails and supports, then hands over to its station.
FormList Property Rails Auto Const
Form Property StationForm Auto Const
Form Property PostA Auto Const
Form Property PostB Auto Const
Form Property PostC Auto Const
Form Property Steps Auto Const
Form Property Leg Auto Const
Keyword Property WorkshopItem Auto Const
int[] Property K Auto Const
float[] Property X Auto Const
float[] Property Y Auto Const
float[] Property Z Auto Const
float[] Property H Auto Const
bool busy = false

Event OnWorkshopObjectPlaced(ObjectReference akReference)
    Build()
EndEvent

Function Build()
    if busy
        return
    endif
    busy = true
    float px = GetPositionX()
    float py = GetPositionY()
    float pz = GetPositionZ()
    float a = GetAngleZ()
    float s = Math.sin(a)
    float c = Math.cos(a)
    ObjectReference shop = GetLinkedRef(WorkshopItem)
    P1NRCStation st = None
    int i = 0
    while i < K.Length
        Form f = None
        if K[i] == -1
            f = PostA
        elseif K[i] == -2
            f = PostB
        elseif K[i] == -3
            f = PostC
        elseif K[i] == -4
            f = Steps
        elseif K[i] == -5
            f = Leg
        else
            f = Rails.GetAt(K[i])
        endif
        ObjectReference r = PlaceAtMe(f, 1, true, true, false)
        float q = a + H[i]
        if q >= 360.0
            q -= 360.0
        endif
        r.SetAngle(0.0, 0.0, q)
        r.SetPosition(px + X[i] * c + Y[i] * s, py - X[i] * s + Y[i] * c, pz + Z[i])
        if shop
            r.SetLinkedRef(shop, WorkshopItem)
        endif
        r.Enable(false)
        if i == 0
            st = r as P1NRCStation
        else
            P1NRCRail t = r as P1NRCRail
            if t
                t.Track = st
            endif
        endif
        if i == 0
            Disable(false)
        endif
        i += 1
    endwhile
    if shop
        shop.RecalculateResources()          ; the station brings happiness: count it now, not on the next day
    endif
    st.Connect(st as ObjectReference)
    Delete()
EndFunction
