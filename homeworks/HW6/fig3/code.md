@startuml
title UC1 - Obtain Certification

' ==========================================
' Diagram Configuration
' ==========================================

autonumber 1

skinparam sequence {
    ArrowColor Black
    LifeLineBorderColor Gray
    LifeLineBackgroundColor White
    ParticipantBorderColor Gray
    ParticipantBackgroundColor Lavender
    ActorBorderColor Gray
    ActorBackgroundColor Lavender
    ActivationBorderColor Black
    ActivationBackgroundColor White
    GroupBorderColor Black
    GroupHeaderBackgroundColor White
}

skinparam NoteBackgroundColor LightYellow
skinparam NoteBorderColor Gray

' ==========================================
' Lifelines
' ==========================================

actor "Student Researcher" as SR
participant "LabEquipmentSystem" as LES
actor "Safety Officer" as SO
participant "Training" as T
participant "TrainingAttempt" as TA
participant "Certification" as C

' ==========================================
' Request Training
' ==========================================

SR -> LES : requestTraining(sr, equipment)
activate LES

LES -> LES : validateResearcher(sr)

note right of LES
    Validate active account
    and PI affiliation
end note

LES -> SO : scheduleTraining(training)
activate SO

SO -> T : schedule()
activate T

T --> SO : training scheduled
deactivate T

SO --> LES : schedule confirmed
deactivate SO

LES --> SR : training schedule
deactivate LES

' ==========================================
' Complete Training / Exam
' ==========================================

SR -> SO : Complete training / exam

SO -> TA : recordAttempt()
activate TA

TA --> SO : result
deactivate TA

SO -> SO : recordCompletion(attempt)

' ==========================================
' Alternative Outcomes
' ==========================================

alt Exam passed

    SO -> LES : issueCertification(sr, training)
    activate LES

    LES -> C : issue()
    activate C

    note right of C
        issueDate assigned
        expirationDate assigned
        status = Active
    end note

    C --> LES : certification issued
    deactivate C

    LES --> SR : certification active
    deactivate LES

else Exam failed

    SO -> LES : recordFailedAttempt(attempt)
    activate LES

    LES -> SO : attempt recorded
    deactivate LES

    SO -> T : reschedule()
    activate T

    T --> SO : new training date
    deactivate T

    SO -> SR : rescheduling available

end

@enduml