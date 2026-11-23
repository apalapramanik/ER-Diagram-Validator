# CSCE 811 — Homework 4: Design Entity Relationship Diagram Automatically

| Name | NUID | Email |
|------|------|-------|
| Apala Pramanik | 45836212 | apramanik2@huskers.unl.edu |
| Avhishek Biswas | 49259228 | abiswas3@huskers.unl.edu |

---

## Case Study I: Teaching Database


### Q1. Manual Logical Design — ER Diagram (Chen's Notation)

![Figure 1: Manually drawn Chen-style ER diagram for the teaching database](Picture1.png)

*Figure 1: Manually drawn Chen-style ER diagram for the teaching database.*

**Legend**

| Symbol | Meaning |
|---|---|
| Rectangle (e.g. `COLLEGE`) | Entity |
| Diamond (e.g. `OFFERS`) | Relationship between entities |
| Line ending in a filled dot | Attribute with a mandatory value (must not be null) |
| Line ending in a hollow circle | Attribute with an optional value (may be null): `Location`, `Size`, `Experience` |
| <u>Underlined</u> attribute name | Unique identifier: `College_Name`, `Emp_ID`, and both `Course#` and course `Name` (no two courses share a number or a name) |
| Text under an attribute name | Data type (e.g. `VARCHAR(50)`, `INT`) |
| `(min,max)` next to an entity | Minimum and maximum number of times one occurrence of that entity takes part in the relationship |

**Reading the cardinalities**

| Relationship | Constraint |
|---|---|
| COLLEGE — OFFERS — COURSE | A college offers at least one and possibly many courses (1,n); a course is offered by at most one college (0,1). |
| COLLEGE — EMPLOYS — INSTRUCTOR | A college employs at least one and possibly many instructors (1,n); each instructor works for exactly one college (1,1). |
| INSTRUCTOR — CAN TEACH — COURSE | Every instructor teaches at least one and possibly many courses (1,n), since "instructors teach; that is why they are called instructors"; a course is taught by at most one instructor (0,1), since "the same course is never taught by more than one instructor". This one relationship also covers "instructors are capable of teaching a variety of courses". |

---

### Q2. AI-Generated PlantUML Code (Chen's Notation)

**Model used:** Claude Opus 5.5 (`claude-opus-5-5`), via Claude Code

**Prompt:**


![Screenshot 1: Prompt submitted to the model](screenshots/s1.png)

*Screenshot 1: Prompt submitted to the model.*

**Generated PlantUML code:**

```plantuml
@startchen

' ---------- Entities ----------
entity COLLEGE {
  College_Name <<key>>
  Location
  Size
}

entity COURSE {
  Course_No <<key>>
  Course_Name
  Credit_Hours
}

entity INSTRUCTOR {
  Employee_ID <<key>>
  Instructor_Name
  Qualification <<multi>>
  Experience
}

' ---------- Relationships ----------
relationship OFFERS {
}

relationship EMPLOYS {
}

relationship TEACHES {
}

relationship CAN_TEACH {
}

' ---------- Cardinality / Participation ----------
' "-" = partial participation, "=" = total participation

' A college offers many courses; every course belongs to one college
COLLEGE -1- OFFERS
OFFERS =N= COURSE

' A college has several instructors; every instructor belongs to one college
COLLEGE -1- EMPLOYS
EMPLOYS =N= INSTRUCTOR

' Every instructor teaches; a course is taught by at most one instructor
INSTRUCTOR =1= TEACHES
TEACHES -N- COURSE

' Instructors are capable of teaching a variety of courses
INSTRUCTOR -M- CAN_TEACH
CAN_TEACH -N- COURSE

@endchen
```

![Screenshot 2: Model's explanation of how each requirement maps to the diagram](screenshots/s2.png)

*Screenshot 2: Model's explanation of how each requirement maps to the diagram.*

![Screenshot 3: Model's notes on the candidate key and attribute renaming](screenshots/s3.png)

*Screenshot 3: Model's notes on the candidate key and attribute renaming.*

---

### Q3. PlantUML-Rendered ER Diagram (Chen's Notation)

The first renderer I pasted the generated code into could not compile it. It reported that the `@startchen` directive is not recognized, because that renderer runs an older PlantUML release that does not support Chen diagrams.

![Screenshot 4: Error from an older PlantUML release](screenshots/s4.png)

*Screenshot 4: Error from an older PlantUML release.*

I reported the error back to the model:

![Screenshot 5: Error reported back to the model](screenshots/s5.png)

*Screenshot 5: Error reported back to the model.*

The model confirmed that the code was valid and that the problem was the renderer's version:

![Screenshot 6: Model's diagnosis of the error](screenshots/s6.png)

*Screenshot 6: Model's diagnosis of the error.*

The model suggested the official PlantUML online editor, which runs the latest release: **https://www.plantuml.com/plantuml/uml/**. This link worked for me. The same code, unchanged, compiled without errors and produced the diagram below.

![Screenshot 11: Generated code compiled on the PlantUML website](screenshots/s11.png)

*Screenshot 11: Generated code compiled on the PlantUML website.*

![Figure 2: Chen-style ER diagram rendered by the PlantUML website from the generated code](claude_q1.png)

*Figure 2: Chen-style ER diagram rendered by the PlantUML website from the generated code.*

#### Prompt Optimization (Round 1)

Figure 2 did not fully match my manual design (Figure 1). To bring it closer, I sent the model a follow-up prompt listing what needed to change:

![Screenshot 7: Follow-up prompt for improving the first version](screenshots/s7.png)

*Screenshot 7: Follow-up prompt for improving the first version.*

**Revised PlantUML code generated by the model:**

```plantuml
@startchen

' ---------- Entities ----------
' <<key>> = unique identifier (underlined)
' attributes that may be null are labelled "optional"; all others are mandatory
' (data types are written without parentheses, e.g. VARCHAR 50 = VARCHAR(50),
'  because PlantUML's Chen syntax does not accept "(" in attribute types)
entity COLLEGE {
  College_Name : VARCHAR 50 <<key>>
  Location : VARCHAR 100 optional
  Size : INT optional
}

entity COURSE {
  Course_No : VARCHAR 10 <<key>>
  Course_Name : VARCHAR 100 <<key>>
  Credit_Hours : INT
}

entity INSTRUCTOR {
  Employee_ID : INT <<key>>
  Instructor_Name : VARCHAR 50
  Qualification : VARCHAR 100
  Experience : INT optional
}

' ---------- Relationships ----------
relationship OFFERS {
}

relationship EMPLOYS {
}

relationship TEACHES {
}

relationship CAN_TEACH {
}

' ---------- Cardinality / Participation ----------
' (min,max) is written on the line between an entity and the relationship
' "-" = partial participation, "=" = total participation

' A college offers at least one course; a course is offered by at most one college
COLLEGE =(1,N)= OFFERS
OFFERS -(0,1)- COURSE

' A college employs at least one instructor; every instructor works for exactly one college
COLLEGE =(1,N)= EMPLOYS
EMPLOYS =(1,1)= INSTRUCTOR

' Every instructor teaches at least one course; a course is taught by at most one instructor
INSTRUCTOR =(1,N)= TEACHES
TEACHES -(0,1)- COURSE

' Instructors are capable of teaching a variety of courses
INSTRUCTOR -(0,N)- CAN_TEACH
CAN_TEACH -(0,N)- COURSE

@endchen
```

![Screenshot 8: Model's summary of the changes in the revised code](screenshots/s8.png)

*Screenshot 8: Model's summary of the changes in the revised code.*

I pasted the revised code into the same PlantUML website (https://www.plantuml.com/plantuml/uml/), and it produced the diagram below.

![Screenshot 12: Revised code compiled on the PlantUML website](screenshots/s12.png)

*Screenshot 12: Revised code compiled on the PlantUML website.*

![Figure 3: Revised Chen-style ER diagram rendered by the PlantUML website](claude_q1_v2.png)

*Figure 3: Revised Chen-style ER diagram rendered by the PlantUML website.*

#### Prompt Optimization (Round 2)

Figure 3 was closer to my manual design, but it still had an extra many-to-many `CAN_TEACH` relationship that Figure 1 does not have. In Figure 1, a single relationship covers both "instructors teach" and "instructors are capable of teaching a variety of courses". I pointed this out to the model, and it removed the extra relationship:

![Screenshot 15: Second follow-up prompt and the model's response](screenshots/s15.png)

*Screenshot 15: Second follow-up prompt and the model's response.*

**Final PlantUML code generated by the model:**

```plantuml
@startchen

' ---------- Entities ----------
' <<key>> = unique identifier (underlined)
' attributes that may be null are labelled "optional"; all others are mandatory
' (data types are written without parentheses, e.g. VARCHAR 50 = VARCHAR(50),
'  because PlantUML's Chen syntax does not accept "(" in attribute types)
entity COLLEGE {
  College_Name : VARCHAR 50 <<key>>
  Location : VARCHAR 100 optional
  Size : INT optional
}

entity COURSE {
  Course_No : VARCHAR 10 <<key>>
  Course_Name : VARCHAR 100 <<key>>
  Credit_Hours : INT
}

entity INSTRUCTOR {
  Employee_ID : INT <<key>>
  Instructor_Name : VARCHAR 50
  Qualification : VARCHAR 100
  Experience : INT optional
}

' ---------- Relationships ----------
relationship OFFERS {
}

relationship EMPLOYS {
}

relationship CAN_TEACH {
}

' ---------- Cardinality / Participation ----------
' (min,max) is written on the line between an entity and the relationship
' "-" = partial participation, "=" = total participation

' A college offers at least one course; a course is offered by at most one college
COLLEGE =(1,N)= OFFERS
OFFERS -(0,1)- COURSE

' A college employs at least one instructor; every instructor works for exactly one college
COLLEGE =(1,N)= EMPLOYS
EMPLOYS =(1,1)= INSTRUCTOR

' Every instructor teaches at least one course; a course is taught by at most one instructor.
' This one relationship covers both "instructors teach" and
' "instructors are capable of teaching a variety of courses".
INSTRUCTOR =(1,N)= CAN_TEACH
CAN_TEACH -(0,1)- COURSE

@endchen
```

I pasted the final code into the PlantUML website (https://www.plantuml.com/plantuml/uml/):

![Screenshot 14: Final code compiled on the PlantUML website](screenshots/s14.png)

*Screenshot 14: Final code compiled on the PlantUML website.*

![Figure 4: Final Chen-style ER diagram rendered by the PlantUML website](claude_q1_v4.png)

*Figure 4: Final Chen-style ER diagram rendered by the PlantUML website.*

Figure 4 now matches my manual design (Figure 1). Both diagrams have:

- the same three entities and three relationships (`OFFERS`, `EMPLOYS`, `CAN_TEACH`)
- the same keys, with both course identifiers underlined
- the same data types
- the same optional attributes
- the same (min,max) cardinalities

The only differences are in how PlantUML draws them. Attributes are ovals instead of dots, optional attributes are labelled "optional" instead of drawn as hollow circles, and data types are written without parentheses.


---

## Case Study I (CSCE 811 Additional Task): IDEF1X Style

### Q1. Manual Logical Design — ER Diagram (IDEF1X Style)

![Figure 5: Manually drawn IDEF1X-style ER diagram for the teaching database](Picture2.png)

*Figure 5: Manually drawn IDEF1X-style ER diagram for the teaching database.*

**Legend**

| Symbol | Meaning |
|---|---|
| Box with square corners | Identifier-independent entity: its primary key is its own (`COLLEGE`, `COURSE`, `INSTRUCTOR`) |
| Box with rounded corners | Identifier-dependent entity: its primary key is made of foreign keys from its parents (`CAN TEACH`) |
| Attributes above the inner line | Primary key area |
| Attributes below the inner line | Non-key attributes |
| `(PK)` | Primary key |
| `(FK)` | Foreign key (copied from the parent entity) |
| `(AK1)` | Alternate key: unique, but not the primary key (e.g. `Course Name`) |
| `(O)` | Optional attribute (may be null) |
| Text after an attribute name | Data type (e.g. `VARCHAR(50)`, `INT`) |
| Solid line | Identifying relationship: the parent's key is part of the child's primary key (`CAN TEACH`) |
| Dashed line | Non-identifying relationship: the parent's key is a non-key foreign key in the child (`Offers`, `Employs`, `Teaches`) |
| Filled dot at the child end | Zero, one or many child occurrences per parent (`CAN TEACH` links) |
| Filled dot with **P** at the child end | One or more child occurrences per parent (`Offers`, `Employs`, `Teaches`) |
| Plain line end at the parent | Each child has exactly one parent |
| Diamond ◇ at the parent end | Each child has at most one parent (e.g. a course is taught by at most one instructor) |

---

### Q2. AI-Generated PlantUML Code (IDEF1X Style)

**Model used:** Claude Opus 5.5 (`claude-opus-5-5`), via Claude Code

**Prompt:**


![Screenshot 9: IDEF1X prompt submitted to the model](screenshots/s9.png)

*Screenshot 9: IDEF1X prompt submitted to the model.*

**Generated PlantUML code:**

```plantuml
@startuml
' Information Engineering (IDEF1X-style) ER diagram: teaching database
hide circle
skinparam linetype ortho

' ---------- Legend for attribute tags ----------
' *      = mandatory (NOT NULL)
' (PK)   = primary key, shown above the line
' (FK)   = foreign key
' (AK1)  = alternate key (unique)
' (O)    = optional (NULL allowed)
' solid line  (--) = identifying relationship
' dashed line (..) = non-identifying relationship

entity "COLLEGE" as college {
  * college_name : VARCHAR(50) (PK)
  --
  location : VARCHAR(100) (O)
  size : INT (O)
}

entity "COURSE" as course {
  * course_no : VARCHAR(10) (PK)
  --
  * course_name : VARCHAR(100) (AK1)
  * credit_hours : INT
  * college_name : VARCHAR(50) (FK)
  emp_id : INT (FK) (O)
}

entity "INSTRUCTOR" as instructor {
  * emp_id : INT (PK)
  --
  * instructor_name : VARCHAR(50)
  * qualification : VARCHAR(100)
  experience : INT (O)
  * college_name : VARCHAR(50) (FK)
}

entity "CAN_TEACH" as can_teach {
  * emp_id : INT (PK)(FK)
  * course_no : VARCHAR(10) (PK)(FK)
  --
}

' ---------- Relationships ----------
' A college offers one or more courses; each course belongs to exactly one college
college ||..|{ course : offers

' A college employs one or more instructors; each instructor works for exactly one college
college ||..|{ instructor : employs

' Each instructor teaches one or more courses; a course is taught by at most one instructor
instructor |o..|{ course : teaches

' Instructors are capable of teaching a variety of courses (M:N resolved by CAN_TEACH)
instructor ||--o{ can_teach : is capable of
course ||--o{ can_teach : can be taught by

@enduml
```

![Screenshot 10: Model's explanation of how each requirement maps to the IDEF1X diagram](screenshots/s10.png)

*Screenshot 10: Model's explanation of how each requirement maps to the IDEF1X diagram.*

---

### Q3. PlantUML-Rendered ER Diagram (IDEF1X Style)

I pasted the generated code into the PlantUML website (https://www.plantuml.com/plantuml/uml/), and it compiled without errors and produced the diagram below.

![Screenshot 13: Generated IDEF1X code compiled on the PlantUML website](screenshots/s13.png)

*Screenshot 13: Generated IDEF1X code compiled on the PlantUML website.*

![Figure 6: IDEF1X-style ER diagram rendered by the PlantUML website from the generated code](idefix_claude.png)

*Figure 6: IDEF1X-style ER diagram rendered by the PlantUML website from the generated code.*

Figure 6 matches my manual design (Figure 5): the same entities, keys, alternate key, optional attributes, data types, identifying and non-identifying relationships, and cardinalities. The only differences come from PlantUML's Information Engineering notation. It draws crow's-foot symbols (`|{` for one or more, `|o` for at most one) instead of IDEF1X's **P** and diamond markers, and it cannot draw rounded corners for the identifier-dependent entity `CAN_TEACH`.


---

## Case Study II: Job Application Database (Reverse Engineering)

![Figure 7: Source schema for the job application database (from the assignment)](case2_source_schema.png)

*Figure 7: Source schema for the job application database (from the assignment).*

How we read the source schema, using the notation from the lecture slides (S9, ER and EER models):

| Source detail | Reading |
|---|---|
| Line ends `+` and `o<` | Crow's foot: exactly one, and zero or more (S9, crow's foot notation) |
| `application_document` | Bridge entity: it splits the m:n link between `application` and `document` into two 1:n relationships (S9, bridge entity) |
| Dashed border on `application` | Ignored, as directed |
| "N" in `document` | The "allow null" mark (S9); ignored, as directed |
| `nvarchar(max)` | Kept as `NVARCHAR(MAX)` in IDEF1X. Written `NVARCHAR MAX` in Chen, because PlantUML's Chen syntax rejects "(" (see Case Study I, Q3) |
| `job_id` | Foreign key to a job table that is not in the source, so it is kept as a plain attribute |

---

### Q4. Prompts and AI-Generated PlantUML Code (Chen and IDEF1X)

**Model used:** Claude Opus 5.5 (`claude-opus-5-5`), on claude.ai (same model as Case Study I)

Like the prompts in lecture S11, each prompt spells out the entities, attributes, relationships and notation rules. The last rule asks for the code only, with no explanation or comments, so the answer stays to the point.

#### Chen's notation

**Prompt:**

```text
Generate PlantUML code (@startchen ... @endchen) for an ER diagram in Chen's notation that reverse-engineers this job application database.

Tables:
- applicant: id int PK, first_name varchar(100), last_name varchar(100), email nvarchar(100), phone nvarchar(100), summary nvarchar(max)
- application: id int PK, date_of_application datetime, education nvarchar(max), experience nvarchar(max), other_info nvarchar(max), applicant_id int FK -> applicant, job_id int FK (job table not shown)
- document: id int PK, name nvarchar(100), document binary(1000), url nvarchar(200), last_update datetime
- application_document: id int PK, document_id int FK -> document, application_id int FK -> application

Relationships:
- one applicant has 0 or more applications; each application has exactly 1 applicant
- one application has 0 or more application_document rows; each row has exactly 1 application
- one document has 0 or more application_document rows; each row has exactly 1 document

Rules:
1. Ignore the dashed border on application and the "N" marks in document.
2. application_document is a bridge entity between application and document.
3. Show each FK as a relationship, not as an attribute. Keep job_id as an attribute, because the job table is not shown.
4. Mark primary keys with <<key>>. Show data types without parentheses (VARCHAR 100, NVARCHAR MAX), because PlantUML's Chen syntax rejects "(".
5. Use (min,max) on every line, and "=" for total participation.
6. Reply with only the code in one code block. No explanation and no comments.
```

![Screenshot 16: Chen prompt submitted to the model](screenshots/s16.png)

*Screenshot 16: Chen prompt submitted to the model.*

![Screenshot 17: First code generated for the Chen prompt](screenshots/s17.png)

*Screenshot 17: First code generated for the Chen prompt.*

The first code compiled, but it wrote each line relationship-first, so PlantUML drew everything in one row that was too wide and got cut off. I sent one follow-up prompt:

```text
The rendered diagram is too wide and gets cut off on the right. Add "left to right direction", and write each line with the entity first (for example: applicant -(0,N)- SUBMITS). Reply with only the code.
```

![Screenshot 18: Follow-up prompt and the final Chen code](screenshots/s18.png)

*Screenshot 18: Follow-up prompt and the final Chen code.*

**Final generated PlantUML code (Chen):**

```plantuml
@startchen

left to right direction

entity applicant {
  id : INT <<key>>
  first_name : VARCHAR 100
  last_name : VARCHAR 100
  email : NVARCHAR 100
  phone : NVARCHAR 100
  summary : NVARCHAR MAX
}

entity application {
  id : INT <<key>>
  date_of_application : DATETIME
  education : NVARCHAR MAX
  experience : NVARCHAR MAX
  other_info : NVARCHAR MAX
  job_id : INT
}

entity document {
  id : INT <<key>>
  name : NVARCHAR 100
  document : BINARY 1000
  url : NVARCHAR 200
  last_update : DATETIME
}

entity application_document {
  id : INT <<key>>
}

relationship SUBMITS {
}

relationship INCLUDES {
}

relationship REFERS_TO {
}

applicant -(0,N)- SUBMITS
application =(1,1)= SUBMITS

application -(0,N)- INCLUDES
application_document =(1,1)= INCLUDES

document -(0,N)- REFERS_TO
application_document =(1,1)= REFERS_TO

@endchen
```

#### IDEF1X style (Information Engineering)

**Prompt:**

```text
Generate PlantUML code (@startuml ... @enduml) for an Information Engineering (IDEF1X-style) ER diagram that reverse-engineers this job application database.

Tables:
- applicant: id int PK, first_name varchar(100), last_name varchar(100), email nvarchar(100), phone nvarchar(100), summary nvarchar(max)
- application: id int PK, date_of_application datetime, education nvarchar(max), experience nvarchar(max), other_info nvarchar(max), applicant_id int FK -> applicant, job_id int FK (job table not shown)
- document: id int PK, name nvarchar(100), document binary(1000), url nvarchar(200), last_update datetime
- application_document: id int PK, document_id int FK -> document, application_id int FK -> application

Relationships:
- one applicant has 0 or more applications; each application has exactly 1 applicant
- one application has 0 or more application_document rows; each row has exactly 1 application
- one document has 0 or more application_document rows; each row has exactly 1 document

Rules:
1. Ignore the dashed border on application and the "N" marks in document.
2. Keep the table and column names as given. Keep nvarchar(max) as NVARCHAR(MAX).
3. Put the primary key above the line, tagged (PK). Tag foreign keys (FK).
4. Use crow's foot ends: || for exactly one, o{ for zero or more.
5. Use a dashed line for non-identifying relationships and a solid line for identifying ones.
6. Layout: applicant top-left, application top-right, document bottom-left, application_document bottom-right. Use "hide circle" and "skinparam linetype ortho".
7. Reply with only the code in one code block. No explanation and no comments.
```

![Screenshot 19: IDEF1X prompt submitted to the model](screenshots/s19.png)

*Screenshot 19: IDEF1X prompt submitted to the model.*

![Screenshot 20: Code generated for the IDEF1X prompt](screenshots/s20.png)

*Screenshot 20: Code generated for the IDEF1X prompt.*

**Generated PlantUML code (IDEF1X):**

```plantuml
@startuml
hide circle
skinparam linetype ortho

entity applicant {
  id : INT (PK)
  --
  first_name : VARCHAR(100)
  last_name : VARCHAR(100)
  email : NVARCHAR(100)
  phone : NVARCHAR(100)
  summary : NVARCHAR(MAX)
}

entity application {
  id : INT (PK)
  --
  date_of_application : DATETIME
  education : NVARCHAR(MAX)
  experience : NVARCHAR(MAX)
  other_info : NVARCHAR(MAX)
  applicant_id : INT (FK)
  job_id : INT (FK)
}

entity document {
  id : INT (PK)
  --
  name : NVARCHAR(100)
  document : BINARY(1000)
  url : NVARCHAR(200)
  last_update : DATETIME
}

entity application_document {
  id : INT (PK)
  --
  document_id : INT (FK)
  application_id : INT (FK)
}

applicant ||.right.o{ application
application ||.down.o{ application_document
document ||.right.o{ application_document
applicant -[hidden]down- document

@enduml
```

---

### Q5. PlantUML-Rendered ER Diagrams (Chen and IDEF1X)

Both codes compiled without errors on the PlantUML website (https://www.plantuml.com/plantuml/uml/).

#### Chen's notation

![Screenshot 21: Chen code compiled on the PlantUML website](screenshots/s21.png)

*Screenshot 21: Chen code compiled on the PlantUML website.*

![Figure 8: Chen-style ER diagram of the job application database](job_application_chen.png)

*Figure 8: Chen-style ER diagram of the job application database.*

How Figure 8 matches the source:

- Same four entities, with every non-foreign-key column and its data type. Primary keys are underlined (unique identifier, S9).
- Each foreign key is a relationship: `SUBMITS` (applicant_id), `INCLUDES` (application_id) and `REFERS_TO` (document_id).
- The (min,max) pairs match the crow's foot ends: (0,N) for the parent, which can have zero or more rows, and (1,1) for the child, which has exactly one parent. The thick line marks total participation of the child (S9, Chen's ERD).
- `application_document` connects `application` and `document` as the bridge entity. It is drawn as a regular entity, not a weak one, because it has its own `id` key in the source.

#### IDEF1X style (Information Engineering)

![Screenshot 22: IDEF1X code compiled on the PlantUML website](screenshots/s22.png)

*Screenshot 22: IDEF1X code compiled on the PlantUML website.*

![Figure 9: IDEF1X-style ER diagram of the job application database](job_application_ie.png)

*Figure 9: IDEF1X-style ER diagram of the job application database.*

How Figure 9 matches the source:

- Same layout, table names, columns, data types and keys. The primary key sits above the line and foreign keys are tagged (FK) (S9, IDEF1X notation).
- The crow's foot ends match the source: `||` (exactly one) at the parent and `o{` (zero or more) at the child.
- All three lines are dashed because the relationships are non-identifying (S9, IDEF1X notation): each child has its own `id` key, and its foreign keys are not part of that key.
