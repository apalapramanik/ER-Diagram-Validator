@startuml
title UC2 - Book Equipment Session

' ==========================================
' Participants and Lifelines
' ==========================================

actor "Student Researcher" as SR
participant "LabEquipmentSystem" as LES
participant "Equipment" as EQ
participant "Certification" as CERT
participant "FundingSource" as FS
participant "Booking" as BK
actor "Lab Manager" as LM
participant "Notification" as NOTIF

' ==========================================
' 1-4: Search Equipment Availability
' ==========================================

SR -> LES : 1 searchAvailability(equipment)
activate LES

LES -> EQ : 2 checkAvailability(start, end)
activate EQ

EQ --> LES : 3 availableSlots: List<TimeSlot>
deactivate EQ

LES --> SR : 4 availableSlots
deactivate LES

' ==========================================
' 5-10: Check Eligibility
' ==========================================

SR -> LES : 5 checkEligibility(sr, equipment)
activate LES

LES -> CERT : 6 isValid()
activate CERT

CERT --> LES : 7 valid
deactivate CERT

LES -> FS : 8 validateFunding()
activate FS

FS --> LES : 9 active
deactivate FS

LES --> SR : 10 eligible
deactivate LES

' ==========================================
' 11-15: Submit Booking
' ==========================================

SR -> LES : 11 submitBooking(booking)
activate LES

LES -> BK : 12 create()
activate BK

BK --> LES : 13 status = Pending
deactivate BK

LES -> EQ : 14 isRestrictedDevice()
activate EQ

EQ --> LES : 15 restricted: Boolean
deactivate EQ

' ==========================================
' Alternative: Restricted Device
' ==========================================

alt Restricted device

    LES -> LM : 16 requestApproval(booking)
    activate LM

    ' ======================================
    ' Alternative: Lab Manager Decision
    ' ======================================

    alt Lab Manager approves

        LM -> LES : 17 approveBooking(booking)

        LES -> BK : 18 approve()
        activate BK

        BK --> LES : 19 approved
        deactivate BK

        LES -> BK : 20 confirmBooking()
        activate BK

        BK --> LES : 21 status = Confirmed
        deactivate BK

        LES -> NOTIF : 22 sendNotification()
        activate NOTIF

        NOTIF --> SR : 23 Booking confirmed
        deactivate NOTIF

    else Lab Manager rejects

        LM -> LES : 24 rejectBooking(booking, reason)

        LES -> BK : 25 reject(reason)
        activate BK

        BK --> LES : 26 status = Declined
        deactivate BK

        LES -> NOTIF : 27 sendNotification()
        activate NOTIF

        NOTIF --> SR : 28 Booking declined with reason
        deactivate NOTIF

    end

    deactivate LM

' ==========================================
' Alternative: Unrestricted Device
' ==========================================

else Unrestricted device

    LES -> BK : 29 autoApprove()
    activate BK

    BK --> LES : 30 approved
    deactivate BK

    LES -> BK : 31 confirmBooking()
    activate BK

    BK --> LES : 32 status = Confirmed
    deactivate BK

    LES -> NOTIF : 33 sendNotification()
    activate NOTIF

    NOTIF --> SR : 34 Booking confirmed
    deactivate NOTIF

end

deactivate LES

@enduml