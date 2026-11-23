# Homework Assignment 1 : CSCE 811

## Apala Pramanik (45836212) : apramanik2@huskers.unl.edu
## Avhishek Biswas (49259228) : abiswas3@huskers.unl.edu

---

## Question 1: Conceptual, Logical, and Physical Design
#### Conceptual Design

![Conceptual ER Diagram](figures/q1ConceptualER.png)

#### Logical Design

![Logical Diagram](figures/q1Logical.png)

### Physical Design

### C.1 Table structures

**Table: Student**

| Column | Data Type | Size | Constraints |
|---|---|---|---|
| Student_ID | INT | 4 bytes | PK, NOT NULL |

**Table: TA**

| Column | Data Type | Size | Constraints |
|---|---|---|---|
| Student_ID | INT | 4 bytes | PK, FK → Student(Student_ID), NOT NULL |

**Table: Instructor**

| Column | Data Type | Size | Constraints |
|---|---|---|---|
| Instructor_ID | INT | 4 bytes | PK, NOT NULL |

**Table: Course**

| Column | Data Type | Size | Constraints |
|---|---|---|---|
| Course_ID | VARCHAR | 10 | PK, NOT NULL |
| Course_Name | VARCHAR | 100 | NOT NULL |
| Credit_Hours | INT | 4 bytes | NOT NULL, CHECK (Credit_Hours > 0) |
| Description | TEXT | – | NULL allowed |

**Table: Prerequisite**

| Column | Data Type | Size | Constraints |
|---|---|---|---|
| Course_ID | VARCHAR | 10 | PK (composite), FK → Course(Course_ID), NOT NULL |
| Prereq_Course_ID | VARCHAR | 10 | PK (composite), FK → Course(Course_ID), NOT NULL |
| *table-level* | | | CHECK (Course_ID <> Prereq_Course_ID) |

**Table: Section**

| Column | Data Type | Size | Constraints |
|---|---|---|---|
| Section_ID | INT | 4 bytes | PK, NOT NULL |
| Course_ID | VARCHAR | 10 | FK → Course(Course_ID), NOT NULL |
| Semester | VARCHAR | 10 | NOT NULL |
| Year | SMALLINT | 2 bytes | NOT NULL |
| Capacity | INT | 4 bytes | NOT NULL, CHECK (Capacity > 0) |

`closed` if COUNT(Enrollment rows for the section) ≥ Capacity, else `open`.

**Table: Teaching**

| Column | Data Type | Size | Constraints |
|---|---|---|---|
| Section_ID | INT | 4 bytes | PK, FK → Section(Section_ID), NOT NULL |
| Instructor_ID | INT | 4 bytes | FK → Instructor(Instructor_ID), NOT NULL |

*PK on Section_ID makes sure that one instructor is for one section.*

**Table: Enrollment**

| Column | Data Type | Size | Constraints |
|---|---|---|---|
| Student_ID | INT | 4 bytes | PK (composite), FK → Student(Student_ID), NOT NULL |
| Section_ID | INT | 4 bytes | PK (composite), FK → Section(Section_ID), NOT NULL |

**Table: Assist**

| Column | Data Type | Size | Constraints |
|---|---|---|---|
| Student_ID | INT | 4 bytes | PK (composite), FK → TA(Student_ID), NOT NULL |
| Section_ID | INT | 4 bytes | PK (composite), FK → Section(Section_ID), NOT NULL |

---

## Question 2: What an ER Diagram Cannot Represent

An ER diagram is good at showing entities, attributes, keys, and the structural cardinality of relationships, but it cannot capture everything about the system. Examples from this project:

1. **Cross relationship business rules.** The rule that a student cannot enroll in two sections of the same course in the same semester spans the Enrollment relationship and the Course attribute of Section; ordinary cardinality notation (1, N, min or max) cannot express a comparison like this.
2. **Mutual exclusion between two relationships.** The rule that a student cannot be a TA in the same section they are enrolled in compares a row in Enrollment against a row in Assist; ER diagrams describe each relationship independently and have no notation for "these two relationship instances cannot coexist for the same pair."
3. **State transitions and derived values.** A section's Status changes from open to closed automatically once its enrollment count reaches Capacity. This is a dynamic, procedural rule, essentially a trigger, not a static structural fact the diagram can encode.
4. **Non structural rules such as security, history, or process.** Things like who is allowed to modify a grade, how long enrollment history must be kept, or the steps in a section combination process are procedural or organizational rules that live in application logic, stored procedures, or documentation, not in the diagram.

---



## Question 3 [CSCE811]: Checks Needed for Three Scenarios

### (1) A student wants to enroll in a section

1. **Is there room?** The section can't already be full, and it has to still show as "open." If either of those isn't true, the enrollment gets rejected.
2. **Are they already in this course this term?** Before letting them in, check whether they're already sitting in a different section of the same course for the same semester and year. If so, this new enrollment shouldn't go through.

### (2) Two TAs want to switch positions (swap which section each assists)

1. **Would either TA end up assisting a section they're also enrolled in as a student?** Since nobody can be both a student and a TA in the same section, check each TA against the section they're moving into before making the swap.
2. **Does the swap happen as one clean move?** Both Assist records need to update together, in the same transaction. Otherwise you could end up with a section that lost its TA and never got the new one, or with two TAs on one section and none on the other.

### (3) Two sections are combined so one instructor teaches both

1. **Are they actually the same course and term?** It only makes sense to merge two sections if they're offerings of the same course, and normally the same semester and year. Otherwise combining them doesn't mean anything.
2. **Will everyone still fit?** Add up how many students are in both sections and make sure that total fits under the capacity of the merged section, and double check the instructor isn't already committed to something else at that time, before actually merging them.


---

## Question 4: Conceptual, Logical, and Physical Design- By CLAUDE

### Model: Sonnet 5 
### Effort: Medium

### Prompt:

```
Design of a student course enrollment system
The descriptions below define the scope and specifications of the database. Please do not invent
any constraints or business rules that beyond those explicitly described.
1. There are three types of user role entities: Student, TA, and Instructor. A TA is also a
student, but an instructor is not a student nor a TA.
2. A course has the following attributes: course ID, course name, credit hours, and course
description. Some courses may also have prerequisite courses.
3. Each course can have multiple sections in the same semester, or in different years and
semesters. Instructors and TAs are assigned to specific sections.
4. Students cannot enroll in multiple sections in the same semester for the same course.
5. Each user type has a unique identifier:
o Students and TAs have student IDs.
o Instructors have instructor IDs.
o Courses have course IDs.
o Sections have section IDs.
6. Each section can have multiple students and TAs, but only one instructor. A student
cannot simultaneously serve as a TA in the same class section.
7. Each section has a maximum enrollment capacity. The section can be in an “open” or
“closed” state. If the enrollment reaches the maximum capacity, the section will be
closed.
8. The following relationships should be considered carefully between entities:
o Enrollment: Relates students to sections they are enrolled in.
o Teaching: Associates instructors with sections they are teaching.
o Assist: Links TAs to sections they are assisting in.
o Prerequisite: Establishes prerequisites between different courses.

Please do conceptual, logical and physical designs respectively for
this project. Diagrams and table structures are expected in logical and physical design
respectively. Give me .md file and some images for the ER diagram.

```
### Prompt Results Output Below:

![Prompt Result](figures/prompt_result.png)

![Prompt Result](figures/prompt_result2.png)



### Part A. Conceptual Design (EER Model)

The system is modeled with an enhanced ER approach because the roles overlap: a TA is also a Student, but an Instructor is neither a Student nor a TA.

**Entities and key attributes**

| Entity | Key Attribute | Other Attributes |
|---|---|---|
| Student | StudentID | Name, Email |
| TA (subtype of Student) | StudentID (inherited) | none beyond the inherited ones, per the stated rules |
| Instructor | InstructorID | Name, Email |
| Course | CourseID | CourseName, CreditHours, Description |
| Section | SectionID | Semester, Year, Capacity, Status (open or closed) |

**Specialization**

TA is a partial, single subtype of Student: every TA is a Student, but not every Student is a TA, and the same StudentID is reused, since Students and TAs share the student ID space. Instructor is a completely separate entity, disjoint from Student, since an instructor is neither a student nor a TA.

**Relationships**

* Enrollment: many to many between Student and Section. A student may enroll in many sections, and a section may have many students.
* Teaching: one to many between Instructor and Section. An instructor may teach many sections, but each section has exactly one instructor.
* Assist: many to many between TA and Section. A TA may assist in many sections, and a section may have many TAs.
* Prerequisite: a recursive many to many relationship on Course. A course may require several prerequisite courses, and a course may itself be a prerequisite for several other courses.

**Business rules noted but not shown structurally in the diagram** (cardinalities alone cannot express them; see Question 2):

* A student cannot enroll in two sections of the same course in the same semester.
* A student cannot be a TA in the same section in which they are enrolled.
* A section becomes closed automatically once enrollment reaches capacity.

**Conceptual EER diagram**

![Conceptual EER diagram](figures/conceptual_er_diagram.svg)

### Part B. Logical Design (Relational Schema)

The EER model above is mapped to relational tables as follows:

* The Student to TA specialization becomes two tables sharing the same key (StudentID), since it is a partial specialization.
* The many to many relationships (Enrollment, Assist, Prerequisite) each become their own table, keyed by the combination of the two related entities.
* The one to many Teaching relationship is folded into the Section table as a foreign key, since a section has only one instructor.

**Tables**

1. `Student (StudentID PK, Name, Email)`
2. `TA (StudentID PK, FK to Student)`
3. `Instructor (InstructorID PK, Name, Email)`
4. `Course (CourseID PK, CourseName, CreditHours, Description)`
5. `Prerequisite (CourseID PK/FK to Course, PrereqCourseID PK/FK to Course)`
6. `Section (SectionID PK, CourseID FK to Course, Semester, Year, Capacity, Status, InstructorID FK to Instructor)`
7. `Enrollment (StudentID PK/FK to Student, SectionID PK/FK to Section, EnrollmentDate)`
8. `Assist (StudentID PK/FK to TA, SectionID PK/FK to Section)`

**Logical schema diagram**

![Logical schema diagram](figures/logical_schema_diagram.svg)

### Part C. Physical Design

The logical schema is refined into a concrete relational schema for implementation, with data types, constraints, and supporting indexes.

**Physical schema diagram**

![Physical schema diagram](figures/physical_schema_diagram.svg)

**DDL**

```sql
CREATE TABLE Student (
    StudentID    INT PRIMARY KEY,
    Name         VARCHAR(100) NOT NULL,
    Email        VARCHAR(100) UNIQUE
);

CREATE TABLE TA (
    StudentID    INT PRIMARY KEY,
    FOREIGN KEY (StudentID) REFERENCES Student(StudentID)
);

CREATE TABLE Instructor (
    InstructorID INT PRIMARY KEY,
    Name         VARCHAR(100) NOT NULL,
    Email        VARCHAR(100) UNIQUE
);

CREATE TABLE Course (
    CourseID     VARCHAR(10) PRIMARY KEY,
    CourseName   VARCHAR(100) NOT NULL,
    CreditHours  INT NOT NULL CHECK (CreditHours > 0),
    Description  TEXT
);

CREATE TABLE Prerequisite (
    CourseID       VARCHAR(10),
    PrereqCourseID VARCHAR(10),
    PRIMARY KEY (CourseID, PrereqCourseID),
    FOREIGN KEY (CourseID) REFERENCES Course(CourseID),
    FOREIGN KEY (PrereqCourseID) REFERENCES Course(CourseID),
    CHECK (CourseID <> PrereqCourseID)
);

CREATE TABLE Section (
    SectionID    INT PRIMARY KEY,
    CourseID     VARCHAR(10) NOT NULL,
    Semester     VARCHAR(10) NOT NULL,
    Year         INT NOT NULL,
    Capacity     INT NOT NULL CHECK (Capacity > 0),
    Status       VARCHAR(6) NOT NULL DEFAULT 'open' CHECK (Status IN ('open', 'closed')),
    InstructorID INT NOT NULL,
    FOREIGN KEY (CourseID) REFERENCES Course(CourseID),
    FOREIGN KEY (InstructorID) REFERENCES Instructor(InstructorID)
);
CREATE INDEX idx_section_course_term ON Section (CourseID, Semester, Year);

CREATE TABLE Enrollment (
    StudentID       INT,
    SectionID       INT,
    EnrollmentDate  DATE DEFAULT CURRENT_DATE,
    PRIMARY KEY (StudentID, SectionID),
    FOREIGN KEY (StudentID) REFERENCES Student(StudentID),
    FOREIGN KEY (SectionID) REFERENCES Section(SectionID)
);
CREATE INDEX idx_enrollment_student ON Enrollment (StudentID);

CREATE TABLE Assist (
    StudentID  INT,
    SectionID  INT,
    PRIMARY KEY (StudentID, SectionID),
    FOREIGN KEY (StudentID) REFERENCES TA(StudentID),
    FOREIGN KEY (SectionID) REFERENCES Section(SectionID)
);
```

---

## Question 5: Comparative Analysis: Manual Design (Questions 1) versus Claude Generated Design (Question 4)


Both designs are correct, solid relational schemas covering the same entities and relationships, but they lean in different directions:
 
* **Attributes.** Our design only gives Student, TA, and Instructor an ID column, no Name or Email, and leaves Enrollment with just the two foreign keys, no date, since the assignment never asked for those. Claude's version adds Name, Email, and an EnrollmentDate, which feels more like a real system but goes a bit past what the assignment specifies.
* **Teaching relationship.** We gave Teaching its own table, keyed on Section_ID, matching how the assignment explicitly names it as one of the four relationships. Claude folded it into Section as a plain foreign key instead. Both are valid for a one to many relationship and neither is more normalized, it is really just a style choice.
* **Status on Section.** We chose not to store it at all, it gets computed from the enrollment count whenever it is needed, so there is no redundant data to keep in sync. Claude stored it as an actual column and used a trigger to keep it updated, faster to read, but it does introduce redundancy that has to be maintained.
* **Physical detail.** Our design documents storage size in bytes for every column, down to picking SMALLINT for Year to save space. Claude's design does not do that, but it makes up for it with full, ready to run SQL and indexes already in place.
Overall, neither approach is more correct than the other, they just optimize for different things. Our sticks tightly to the spec and documents storage more carefully. Claude's leans toward what a working system would actually need and ships more implementation ready SQL.


### Altered Prompt: 

![New Prompt](figures/revised/image.png)



# New Output

## Revised Conceptual, Logical, and Physical Design, By Claude

### Part A. Conceptual Design (EER Model)

The system is modeled with an enhanced ER approach because the roles overlap: a TA is also a Student, but an Instructor is neither a Student nor a TA. Only the attributes the problem statement actually gives are included; no extra attributes are added.

**Entities and key attributes**

| Entity | Key Attribute | Other Attributes |
|---|---|---|
| Student | StudentID | none stated |
| TA (subtype of Student) | StudentID (inherited) | none stated |
| Instructor | InstructorID | none stated |
| Course | CourseID | CourseName, CreditHours, Description |
| Section | SectionID | Semester, Year, Capacity, Status (open or closed) |

Semester and Year are included on Section because the problem describes sections as occurring "in the same semester, or in different years and semesters," which is needed to tell sections of the same course apart and to check rule 4 (no duplicate enrollment in the same course and term).

**Specialization**

TA is a partial, single subtype of Student: every TA is a Student, but not every Student is a TA, and the same StudentID is reused, since Students and TAs share the student ID space. Instructor is a completely separate entity, disjoint from Student, since an instructor is neither a student nor a TA.

**Relationships**

* Enrollment: many to many between Student and Section. A student may enroll in many sections, and a section may have many students.
* Teaching: one to many between Instructor and Section. An instructor may teach many sections, but each section has exactly one instructor.
* Assist: many to many between TA and Section. A TA may assist in many sections, and a section may have many TAs.
* Prerequisite: a recursive many to many relationship on Course. A course may require several prerequisite courses, and a course may itself be a prerequisite for several other courses.

**Business rules noted but not shown structurally in the diagram** (cardinalities alone cannot express them; see Question 2):

* A student cannot enroll in two sections of the same course in the same semester.
* A student cannot be a TA in the same section in which they are enrolled.
* A section becomes closed automatically once enrollment reaches capacity.

**Conceptual EER diagram**

![Conceptual EER diagram](figures/revised/conceptual_er_diagram.svg)

### Part B. Logical Design (Relational Schema)

The EER model above is mapped to relational tables as follows:

* The Student to TA specialization becomes two tables sharing the same key (StudentID), since it is a partial specialization.
* The many to many relationships (Enrollment, Assist, Prerequisite) each become their own table, keyed by the combination of the two related entities.
* The one to many Teaching relationship is folded into the Section table as a foreign key, since a section has only one instructor. No extra attribute is added to Enrollment or Assist, since none is stated in the problem.

**Tables**

1. `Student (StudentID PK)`
2. `TA (StudentID PK, FK to Student)`
3. `Instructor (InstructorID PK)`
4. `Course (CourseID PK, CourseName, CreditHours, Description)`
5. `Prerequisite (CourseID PK/FK to Course, PrereqCourseID PK/FK to Course)`
6. `Section (SectionID PK, CourseID FK to Course, Semester, Year, Capacity, Status, InstructorID FK to Instructor)`
7. `Enrollment (StudentID PK/FK to Student, SectionID PK/FK to Section)`
8. `Assist (StudentID PK/FK to TA, SectionID PK/FK to Section)`

**Logical schema diagram**

![Logical schema diagram](figures/revised/logical_schema_diagram.svg)

### Part C. Physical Design

The logical schema is refined into a concrete relational schema for implementation, with data types, constraints, and supporting indexes. No column beyond what Part A and Part B already list is introduced here.

**Physical schema diagram**

![Physical schema diagram](figures/revised/physical_schema_diagram.svg)

**DDL**

```sql
CREATE TABLE Student (
    StudentID    INT PRIMARY KEY
);

CREATE TABLE TA (
    StudentID    INT PRIMARY KEY,
    FOREIGN KEY (StudentID) REFERENCES Student(StudentID)
);

CREATE TABLE Instructor (
    InstructorID INT PRIMARY KEY
);

CREATE TABLE Course (
    CourseID     VARCHAR(10) PRIMARY KEY,
    CourseName   VARCHAR(100) NOT NULL,
    CreditHours  INT NOT NULL CHECK (CreditHours > 0),
    Description  TEXT
);

CREATE TABLE Prerequisite (
    CourseID       VARCHAR(10),
    PrereqCourseID VARCHAR(10),
    PRIMARY KEY (CourseID, PrereqCourseID),
    FOREIGN KEY (CourseID) REFERENCES Course(CourseID),
    FOREIGN KEY (PrereqCourseID) REFERENCES Course(CourseID),
    CHECK (CourseID <> PrereqCourseID)
);

CREATE TABLE Section (
    SectionID    INT PRIMARY KEY,
    CourseID     VARCHAR(10) NOT NULL,
    Semester     VARCHAR(10) NOT NULL,
    Year         INT NOT NULL,
    Capacity     INT NOT NULL CHECK (Capacity > 0),
    Status       VARCHAR(6) NOT NULL DEFAULT 'open' CHECK (Status IN ('open', 'closed')),
    InstructorID INT NOT NULL,
    FOREIGN KEY (CourseID) REFERENCES Course(CourseID),
    FOREIGN KEY (InstructorID) REFERENCES Instructor(InstructorID)
);
CREATE INDEX idx_section_course_term ON Section (CourseID, Semester, Year);

CREATE TABLE Enrollment (
    StudentID  INT,
    SectionID  INT,
    PRIMARY KEY (StudentID, SectionID),
    FOREIGN KEY (StudentID) REFERENCES Student(StudentID),
    FOREIGN KEY (SectionID) REFERENCES Section(SectionID)
);
CREATE INDEX idx_enrollment_student ON Enrollment (StudentID);

CREATE TABLE Assist (
    StudentID  INT,
    SectionID  INT,
    PRIMARY KEY (StudentID, SectionID),
    FOREIGN KEY (StudentID) REFERENCES TA(StudentID),
    FOREIGN KEY (SectionID) REFERENCES Section(SectionID)
);
```

---
 
## Expected Improvements in Design
 
* **Removed every attribute the problem never states (Name, Email, EnrollmentDate).** The assignment says not to invent constraints or business rules beyond what is described, and unstated attributes are exactly that kind of addition, so every column now traces back to a specific line in the requirements.
* **Kept Semester and Year on Section.** Rule 4 (no duplicate enrollment in the same course and term) cannot be checked without a section carrying enough information to identify its term, so these two stay even though they are not listed the way Course's attributes are.
* **Enforced one instructor per section structurally.** Making InstructorID a required foreign key directly on Section guarantees the rule by construction, rather than relying on application code to catch a violation after the fact.
* **Added an index supporting the duplicate enrollment check (idx_section_course_term).** Since this check runs on every enrollment attempt, indexing CourseID, Semester, and Year turns a rule the assignment requires into a cheap lookup instead of a table scan.
 
 