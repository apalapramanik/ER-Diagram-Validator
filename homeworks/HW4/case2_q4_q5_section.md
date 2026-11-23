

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
