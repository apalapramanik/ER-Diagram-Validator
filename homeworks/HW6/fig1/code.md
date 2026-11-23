@startuml

left to right direction

skinparam packageStyle rectangle

' Actors
actor "Safety Officer" as SO
actor "Student Researcher" as SR
actor "Lab Manager" as LM
actor "Principal Investigator" as PI

' System Boundary
rectangle "Lab Equipment System" {

    usecase "Obtain Certification" as UC1
    usecase "Book Equipment Session" as UC2
    usecase "Check-Out Equipment" as UC3

}

' Actor-Use Case Associations

SO -- UC1

SR -- UC1
SR -- UC2
SR -- UC3

LM -- UC2

PI -- UC3

@enduml