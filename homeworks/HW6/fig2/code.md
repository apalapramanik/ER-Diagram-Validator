@startuml
title Lab Equipment System - Class Diagram

' =====================================================
' Layout and Styling
' =====================================================

skinparam classAttributeIconSize 0
skinparam linetype ortho
skinparam shadowing false
skinparam packageStyle rectangle

top to bottom direction

' =====================================================
' Enumerations
' =====================================================

enum CertificationStatus <<enumeration>> {
    Active
    Expired
    Revoked
}

enum BookingStatus <<enumeration>> {
    Pending
    Confirmed
    Declined
    Cancelled
}

enum UsageStatus <<enumeration>> {
    Pending
    Finalized
    Confirmed
    Declined
}

' =====================================================
' Main System Class
' =====================================================

class LabEquipmentSystem {
    +validateResearcher(sr: StudentResearcher): Boolean
    +requestTraining(sr: StudentResearcher, equipment: Equipment): void
    +issueCertification(sr: StudentResearcher, training: Training): Certification
    +recordFailedAttempt(attempt: TrainingAttempt): void
    +searchAvailability(equipment: Equipment): List<TimeSlot>
    +checkEligibility(sr: StudentResearcher, equipment: Equipment): Boolean
    +submitBooking(booking: Booking): void
    +approveBooking(booking: Booking): void
    +rejectBooking(booking: Booking, reason: String): void
    +validateBooking(booking: Booking): Boolean
    +checkIn(booking: Booking): void
    +finalizeUsage(booking: Booking): UsageRecord
    +sendPaymentRequest(usage: UsageRecord): Payment
    +confirmUsage(usage: UsageRecord): void
    +declineUsage(usage: UsageRecord): void
    +checkOut(equipment: Equipment): void
}

' =====================================================
' User Hierarchy
' =====================================================

class User {
    -userId: String
    -name: String
    -email: String
    -accountStatus: String
}

class StudentResearcher {
    -studentId: String
    +requestTraining(equipment: Equipment): void
    +searchAvailability(equipment: Equipment): List<TimeSlot>
    +submitBooking(booking: Booking): void
    +checkIn(booking: Booking): void
    +checkOut(equipment: Equipment): void
}

class PrincipalInvestigator {
    -piId: String
    +confirm(usage: UsageRecord): void
    +decline(usage: UsageRecord): void
}

class LabManager {
    -managerId: String
    +requestApproval(booking: Booking): void
    +approve(booking: Booking): void
    +reject(booking: Booking, reason: String): void
}

class SafetyOfficer {
    -officerId: String
    +scheduleTraining(training: Training): void
    +recordCompletion(attempt: TrainingAttempt): void
}

' =====================================================
' Notification
' =====================================================

class Notification {
    -notificationId: String
    -message: String
    -sentAt: DateTime
    +sendNotification(): void
    +sendSessionSummary(): void
}

' =====================================================
' Funding and Booking
' =====================================================

class FundingSource {
    -fundingId: String
    -fundingName: String
    -balance: Decimal
    -isActive: Boolean
    +validateFunding(): Boolean
}

class Booking {
    -bookingId: String
    -start: DateTime
    -end: DateTime
    -purpose: String
    -status: BookingStatus
    -declineReason: String
    +create(): void
    +approve(): void
    +reject(reason: String): void
    +autoApprove(): void
    +confirmBooking(): void
    +cancel(): void
    +releaseSlot(): void
}

' =====================================================
' Equipment and Availability
' =====================================================

class Equipment {
    -equipmentId: String
    -equipmentName: String
    -isRestricted: Boolean
    -availabilityStatus: String
    +checkAvailability(start: DateTime, end: DateTime): List<TimeSlot>
    +isRestrictedDevice(): Boolean
}

class TimeSlot {
    -start: DateTime
    -end: DateTime
}

' =====================================================
' Certification and Training
' =====================================================

class Certification {
    -certificationId: String
    -issueDate: Date
    -expirationDate: Date
    -status: CertificationStatus
    +isValid(): Boolean
    +issue(): void
}

class Training {
    -trainingId: String
    -trainingType: String
    -scheduledDate: DateTime
    -completionStatus: String
    +schedule(): void
    +reschedule(): void
}

class TrainingAttempt {
    -attemptId: String
    -attemptDate: DateTime
    -result: String
    +recordAttempt(): void
}

' =====================================================
' Usage and Payment
' =====================================================

class UsageRecord {
    -usageId: String
    -checkInTime: DateTime
    -checkOutTime: DateTime
    -fees: Decimal
    -overrun: Decimal
    -status: UsageStatus
    +finalizeUsage(): void
    +computeFees(): Decimal
}

class Payment {
    -paymentId: String
    -amount: Decimal
    -status: String
    +createPaymentRequest(): void
}

' =====================================================
' Generalization / Inheritance
' =====================================================

User <|-- StudentResearcher
User <|-- PrincipalInvestigator
User <|-- LabManager
User <|-- SafetyOfficer

' =====================================================
' Associations
' =====================================================

' Notification recipient
Notification "0..*" -- "1" User : recipient

' Student researcher and principal investigator
PrincipalInvestigator "1" -- "0..*" StudentResearcher : affiliated with

' Principal investigator manages funding sources
PrincipalInvestigator "1" -- "0..*" FundingSource : manages

' Principal investigator authorizes bookings
PrincipalInvestigator "1" -- "0..*" Booking : authorizes

' Principal investigator confirms usage records
PrincipalInvestigator "1" -- "0..*" UsageRecord : confirms

' Lab manager reviews bookings
LabManager "1" -- "0..*" Booking : reviews

' Student researcher creates bookings
StudentResearcher "1" -- "0..*" Booking : creates

' Student researcher holds certifications
StudentResearcher "1" -- "0..*" Certification : holds

' Student researcher requests training
StudentResearcher "1" -- "0..*" Training : requests

' Funding source funds bookings
FundingSource "1" -- "0..*" Booking : funds

' Equipment is reserved by bookings
Equipment "1" -- "0..*" Booking : reserved by

' Equipment availability
Equipment "1" -- "0..*" TimeSlot : availability

' Equipment requires training
Equipment "1" -- "0..*" Training : requires training

' Certification is valid for equipment
Certification "0..*" -- "1" Equipment : valid for

' Certification earned through training
Certification "0..*" -- "1" Training : earned through

' Safety officer manages training
SafetyOfficer "1" -- "0..*" Training : manages

' Training contains attempts
Training "1" *-- "0..*" TrainingAttempt : contains

' Booking generates usage records
Booking "1" -- "0..*" UsageRecord : generates

' Usage record billed through payment
UsageRecord "1" -- "0..1" Payment : billed through

@enduml