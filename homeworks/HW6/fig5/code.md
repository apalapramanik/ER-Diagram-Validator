@startuml
title UC3 - Check-Out Equipment

hide footbox

' ==========================================
' Participants and Lifelines
' ==========================================

actor "Student Researcher" as SR
participant "LabEquipmentSystem" as LES
participant "Booking" as B
participant "Certification" as C
participant "UsageRecord" as UR
participant "Payment" as P
participant "Notification" as N
actor "Principal Investigator" as PI

' ==========================================
' Initial Check-In
' ==========================================

SR -> LES : **1** checkIn(booking)
activate LES

note left of LES
  Kiosk / QR / NFC
  Equipment and time request
end note

' ==========================================
' Booking Validation
' ==========================================

LES -> LES : **2** validateBooking(booking)

LES -> C : **3** isValid()
activate C

C --> LES : **4** valid
deactivate C

' ==========================================
' Finalize Equipment Usage
' ==========================================

LES -> LES : **5** finalizeUsage(booking)

LES -> UR : **6** finalizeUsage()
activate UR

UR --> LES : **7** usage finalized
deactivate UR

' ==========================================
' Compute Fees
' ==========================================

LES -> UR : **8** computeFees()
activate UR

UR --> LES : **9** fees and overrun
deactivate UR

' ==========================================
' Send Session Summary
' ==========================================

LES -> N : **10** sendSessionSummary()
activate N

N -> SR : **11** Session summary
N -> PI : **12** Session summary

deactivate N

' ==========================================
' Create Payment Request
' ==========================================

LES -> LES : **13** sendPaymentRequest(usage)

LES -> P : **14** createPaymentRequest()
activate P

P --> LES : **15** payment request created
deactivate P

' ==========================================
' Send Payment Notification
' ==========================================

LES -> N : **16** sendNotification()
activate N

N -> SR : **17** Payment request
N -> PI : **18** Payment request

deactivate N
deactivate LES

' ==========================================
' Alternative: PI Confirms or Declines
' ==========================================

alt PI confirms

    PI -> LES : **19** confirmUsage(usage)
    activate LES

    LES -> LES : **20** checkOut(equipment)

    LES --> SR : **21** Checkout approved
    deactivate LES

    SR -> LES : **22** Collect equipment
    activate LES

    LES -> SR : **23** Equipment checked out
    deactivate LES

else PI declines

    PI -> LES : **24** declineUsage(usage)
    activate LES

    LES -> B : **25** cancel()
    activate B

    B --> LES : **26** status = Cancelled
    deactivate B

    LES -> B : **27** releaseSlot()
    activate B

    B --> LES : **28** slot released
    deactivate B

    LES -> N : **29** sendNotification()
    activate N

    N -> SR : **30** Checkout cancelled

    deactivate N
    deactivate LES

end

@enduml