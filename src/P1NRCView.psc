Scriptname P1NRCView Native Hidden
; Answered by P1NCoasterView.dll (F4SE).  Without that file both calls do nothing and the ride keeps its level view.
Bool Function Follow(ObjectReference akCart, float afUp, float afForward) Global Native
Function Release() Global Native
Bool Function FollowNode(ObjectReference akRide, String asNode, float afHeading) Global Native
Bool Function FollowPlace(ObjectReference akRide, String asNode, float afHeading, float afX, float afY, float afZ, float afTurn) Global Native
; Draws someone in a place of the ride: x, y, z of the hips (or of the feet) measured in the node, degrees to the right of the node's forward.
; Pose: 0 as on a chair, 1 standing (the place is that of the feet), 2 astride.
Bool Function Seat(ObjectReference akWho, ObjectReference akRide, String asNode, float afX, float afY, float afZ, float afTurn, int aiPose) Global Native
Function Unseat(ObjectReference akRide) Global Native
Bool Function Ready() Global Native
; Whether the view has really been put in the seat since the ride began.
Bool Function Seen() Global Native
