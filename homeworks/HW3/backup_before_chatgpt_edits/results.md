# CSCE 811 – Homework 3
**Initial design using ORM (simple cases)**

| Name | NUID | Email |
|------|------|-------|
| Apala Pramanik | 45836212 | apramanik2@huskers.unl.edu |
| Avhishek Biswas | 49259228 | abiswas3@huskers.unl.edu |

---

All diagrams use ORM 2 notation (the same notation NORMA uses). We drew them with a small Python script, code/draw_orm.py, so they are easy to regenerate. A quick key to the symbols:

| Symbol | Meaning |
|---|---|
| Solid rounded box, e.g. `Employee (.name)` | Entity type and its reference mode (how one instance is identified) |
| Row of small boxes | A fact type; each small box is one role |
| Purple bar over role(s) | Uniqueness constraint |
| Purple dot on a connector | Mandatory role constraint |
| Purple `{...}` | Value constraint |
| Thick purple arrow | Subtype → supertype |
| `+` after a fact type name | Semiderived fact type (can be stated or derived) |

We followed the first two steps of the Conceptual Schema Design Procedure (CSDP):
1. **Step 1:** turn the example data into elementary fact sentences (one fact per sentence, which cannot be split without losing information).
2. **Step 2:** draw the fact types and do a population check (put the example facts on the diagram and make sure they fit).

---

## Task 1: From example data to ORM model

### Question 1: ORM model

All ten sentences have exactly the same shape:

> The employee named '*X*' works in the department named '*Y*'.

So there is only one fact type. "The employee named 'John Smith'" tells us there is an entity type **Employee** that is identified by its name, and the same goes for **Department**. In ORM we write that as a reference mode: `Employee (.name)` and `Department (.name)`. The verb phrase "works in" becomes the predicate, and its inverse reading is "employs".

![Q1 ORM model](figures/q1_orm_model.png)

*Figure 1: ORM schema for Task 1.*

**Constraints and why we chose them**

| Constraint | Where | Verbalization | Why |
|---|---|---|---|
| Uniqueness | Employee role | Each Employee works in at most one Department. | In the data no employee shows up twice, and in a normal company an employee belongs to one department. |
| Mandatory | Employee role | Each Employee works in some Department. | Every employee in the data has a department, and "employee" only makes sense in this domain if they work somewhere. |
| No uniqueness | Department role | It is possible that a Department employs more than one Employee. | Sales, IT, Finance, Marketing and Human Resources each appear twice, so a uniqueness bar here would be wrong. |
| Not mandatory | Department role | It is possible that a Department employs no Employee. | A newly created department might not have staff yet, so we left this optional. |

Taken together, this is a **many-to-one** relationship: many employees, one department each.

### Question 2: Populating the model

In ORM you populate a fact type by putting a fact table under the role boxes, with one column per role. Each row is one of the example sentences.

![Q2 ORM populated](figures/q2_orm_populated.png)

*Figure 2: The schema with all 10 example facts.*

**Population check.** We checked that the sample data agrees with the constraints:

- *Employee column:* all 10 names are different, so the uniqueness bar on that role holds.
- *Department column:* 'Sales', 'IT', 'Finance', 'Marketing' and 'Human Resources' each appear twice. This proves there **cannot** be a uniqueness constraint on the Department role. For example, Sales employs both John Smith and Michael Wilson.
- *Mandatory role:* every Employee in the population appears in the Employee column.
- *Counts:* 10 Employee instances and 5 Department instances.

One thing we learned: a sample population can **disprove** a constraint (the repeated departments do), but it can never **prove** one. Ten unique employees don't guarantee that the 11th employee won't be in two departments. The uniqueness on the Employee role therefore comes from our domain assumption, not from the data. In a real project we would confirm it with the domain expert, e.g. "Can an employee ever work in two departments at the same time?"

**Mapping assumptions**

1. **Names identify people.** We used `.name` as the reference mode because the sentences identify employees only by name. That is fine for this sample, but in a real company two people could both be named "John Smith". A safer design would use `Employee (.nr)` and make name a separate, non-identifying fact type: *Employee has EmployeeName*.
2. **Department names are unique.** 'IT' always means the same department. We also assumed spelling is consistent; for example, 'Human Resources' and 'HR' would be treated as two different departments.
3. **Snapshot, not history.** The sentences use the present tense ("works in"), so the model records where someone works *now*. If we had to track transfers between departments, we would need a Date or Period role, and the uniqueness constraint would then span Employee + Period.
4. **Reference mode is a shorthand.** `Employee (.name)` is short for a hidden 1:1 fact type *Employee has EmployeeName*, where EmployeeName is a value type. The quoted strings in the population ('John Smith', 'Sales') are values of EmployeeName and DepartmentName. The entities are the real people and departments.

### Question 3: ChatGPT comparison

*(To be added: ChatGPT screenshots and comparison.)*

---

## Task 2: From one figure to ORM model

**Reading the figure.** The bar chart shows, for each region (the EU as a whole, 27 member states and Switzerland), three bars: **Total**, **Domestic** and **Outbound** trips. Each bar is an index: the number of trips in 2020 as a percentage of 2019 (the orange line at 100 means "same as 2019"). For example, a value of 62 means there were 38% fewer trips than in 2019.

### Question 4: Example data sentences

Values were read off the chart, so most are approximate (±1). The only value printed on the chart is Luxembourg's 394. We chose examples that cover each kind of region (the EU aggregate, an EU member state and a non-EU country), all three destination types, and the unusual cases (the largest value, a value above 100, and the lowest Total).

1. Residents of the Region named 'EU' made trips of the DestinationType named 'Total' in Year 2020 at 62 % of their 2019 level.
2. Residents of the Region named 'EU' made trips of the DestinationType named 'Outbound' in Year 2020 at 33 % of their 2019 level.
3. Residents of the Region named 'Sweden' made trips of the DestinationType named 'Domestic' in Year 2020 at 135 % of their 2019 level. *(above 100: domestic travel actually grew)*
4. Residents of the Region named 'Luxembourg' made trips of the DestinationType named 'Domestic' in Year 2020 at 394 % of their 2019 level. *(the outlier, printed above the cut-off bar)*
5. Residents of the Region named 'Switzerland' made trips of the DestinationType named 'Domestic' in Year 2020 at 110 % of their 2019 level. *(a non-EU country shown in the same chart)*
6. Residents of the Region named 'Slovakia' made trips of the DestinationType named 'Total' in Year 2020 at 39 % of their 2019 level. *(the lowest Total bar)*

The chart also implies some **supporting facts** that the model needs:

7. The Region named 'EU' is of the RegionKind with code 'Aggregate'.
8. The Region named 'Sweden' is of the RegionKind with code 'Country'.
9. The Country named 'Sweden' is an EU member state. *('Switzerland' is a Country but is **not** an EU member state.)*

**Generalization.** Every bar in the chart matches one sentence template:

> Residents of Region *r* made trips of DestinationType *d* in Year *y* at *p* % of their 2019 level.

The chart has 29 regions × 3 destination types = **87 facts** of this type, all for Year 2020.

### Question 5: ORM model

![Q5 ORM model](figures/q5_orm_model.png)

*Figure 3: ORM schema for Task 2.*

**Fact types**

| Fact type | Roles | Constraints |
|---|---|---|
| Residents of Region made trips of DestinationType in Year at Percentage of their 2019 level | Region, DestinationType, Year, Percentage (quaternary) | Uniqueness over the first three roles; Region role mandatory |
| Region is of RegionKind | Region, RegionKind | Uniqueness + mandatory on Region (each region has exactly one kind) |
| Country is an EU member state | Country (unary) | none |

**Why a quaternary fact type?** We tested whether it can be split into smaller facts. "Sweden – Domestic – 135" without the year is not a complete fact, and neither is "Sweden – 2020 – 135" without the destination type. The percentage depends on the **combination** of Region, DestinationType and Year, so the fact is elementary with 4 roles. The uniqueness constraint spans those three roles: for one (Region, DestinationType, Year) there is at most one Percentage.

**Constraints and other ORM features used**

- **Value constraints:** DestinationType ∈ {'Total', 'Domestic', 'Outbound'}; RegionKind ∈ {'Aggregate', 'Country'}; Year ∈ {2020} (the only reporting year in this figure; the constraint can be widened when more years are added); Percentage ≥ 0. We **did not** give Percentage an upper bound of 100, because an index can go above 100 (Sweden 135, Malta ~151, Luxembourg 394).
- **Subtyping:** `Country` is a subtype of `Region`, defined as *each Country is a Region that is of RegionKind 'Country'*. This lets us attach the unary fact "is an EU member state" only to countries. Saying "the EU is an EU member state" would make no sense.
- **Unit-based reference mode:** `Percentage (%:)` tells the reader that the number is a percentage, not a trip count.

**Modeling decisions and other interpretations we considered**

1. **Base year is fixed at 2019.** The chart only compares 2020 with 2019, so we put "2019 level" into the predicate text. If later charts compare other pairs of years (e.g. 2021 vs 2019), the clean fix is to add a fifth role, *BaseYear*, so the fact becomes *Region, DestinationType, Year, BaseYear → Percentage*.
2. **Total is stored, not derived.** It is tempting to derive Total from Domestic and Outbound, but you **cannot** do that from the index values alone. Total is a weighted average, and the weights are the 2019 shares of domestic and outbound trips, which are not in this chart. They do appear in Task 3: in 2019, 73% of EU trips were domestic and 27% were outbound. As a check: 0.73 × 73 + 0.27 × 33 ≈ 62.2, which matches the EU Total bar (62). So with both charts, Total becomes derivable, but with this chart alone it has to be stored.
3. **Store raw counts instead?** The underlying Eurostat dataset (tour_dem_tttot) contains trip **counts**, and the index is computed from them. A fact type *Region in Year had NumberOfTrips trips of DestinationType*, plus a derived index, would be more flexible. We did not choose it because the figure gives us only percentages, so we could not populate a counts-based model from this data.
4. **EU as a Region.** The EU bar is an aggregate of the member states, not a country. Rather than create a separate entity type for it, we used one Region type and a RegionKind fact to tell aggregates and countries apart. This keeps all bars in one fact type.

### Question 6: ChatGPT comparison

*(To be added: ChatGPT screenshots and comparison.)*

---

## Task 3: From two figures to ORM model

**Reading the figures.** There are two pie charts for EU residents, one for 2019 and one for 2020. Each splits **all trips** into four slices by destination (Domestic / Outbound) and duration (Short / Long). Each chart also prints the destination subtotals (Total domestic, Total outbound). Short means 1–3 nights and long means 4+ nights (Eurostat's definition).

| Year | Short domestic | Long domestic | Short outbound | Long outbound | Total domestic | Total outbound |
|---|---|---|---|---|---|---|
| 2019 | 49 % | 24 % | 8 % | 19 % | 73 % | 27 % |
| 2020 | 54 % | 31 % | 5 % | 10 % | 85 % | 15 % |

### Question 7: Example data sentences

We picked sentences from **both** charts, both kinds of facts (slices and subtotals), and every combination of destination and duration.

1. In the Region named 'EU' during Year 2019, trips of DestinationType 'Domestic' and Duration 'Short' made up 49 % of all trips.
2. In the Region named 'EU' during Year 2019, trips of DestinationType 'Outbound' and Duration 'Long' made up 19 % of all trips.
3. In the Region named 'EU' during Year 2020, trips of DestinationType 'Domestic' and Duration 'Long' made up 31 % of all trips.
4. In the Region named 'EU' during Year 2020, trips of DestinationType 'Outbound' and Duration 'Short' made up 5 % of all trips.
5. In the Region named 'EU' during Year 2019, trips of DestinationType 'Domestic' made up 73 % of all trips. *(subtotal box, 2019 chart)*
6. In the Region named 'EU' during Year 2020, trips of DestinationType 'Outbound' made up 15 % of all trips. *(subtotal box, 2020 chart)*

**Comparing the two charts.** Sentences 1–4 use the same template; only the Year and the categories change. So the two charts are **two populations of the same fact type**, not two different fact types. Comparing them shows the COVID effect: domestic trips grew from 73% to 85% of all trips, and long outbound trips were cut roughly in half (19% → 10%).

### Question 8: ORM model

![Q8 ORM model](figures/q8_orm_model.png)

*Figure 4: ORM schema for Task 3, populated with the data from both charts (F1: 8 facts, F2: 4 facts).*

**Fact types**

| Name | Reading | Uniqueness | Notes |
|---|---|---|---|
| F1 | In Region during Year, trips of DestinationType and Duration made up Percentage of all trips. | Region + Year + DestinationType + Duration | One slice of a pie chart |
| F2 (+) | In Region during Year, trips of DestinationType made up Percentage of all trips. | Region + Year + DestinationType | A subtotal box; semiderived |

**How the model links the two charts**

- **Year joins the charts.** We did not make a "2019 chart" and a "2020 chart" schema. Year is a role in both fact types, so one schema holds both charts and the 2019 vs 2020 comparison becomes a simple query.
- **F2 is semiderived (+).** The subtotal *Total domestic* is the sum of short domestic and long domestic: F2(r, y, d) = Σ over Durations of F1(r, y, d, u). We marked F2 with `+` instead of `*` (fully derived). It **can** be derived, but the charts also print it, and Eurostat warns that *"due to rounding, deviations can occur between total and subtotals"*. Storing the printed value lets us keep exactly what was published. In this data the sums happen to match exactly (49 + 24 = 73, 8 + 19 = 27, 54 + 31 = 85, 5 + 10 = 15).
- **Textual constraint C1.** For each (Region, Year), the four F1 percentages must add up to 100 (± rounding). Both charts satisfy it: 49 + 24 + 8 + 19 = 100 and 54 + 31 + 5 + 10 = 100. Standard ORM graphical constraints can't express a sum rule like this, so it is written as a textual constraint.
- **Value constraints.** DestinationType ∈ {'Domestic', 'Outbound'} (here, unlike Task 2, 'Total' is not a category, because it is the whole pie). Duration ∈ {'Short', 'Long'}, Year ∈ {2019, 2020}, Percentage ∈ [0, 100]. Here 100 **is** a correct upper bound, because a share of all trips cannot be more than 100%, unlike Task 2's index.
- **Mandatory role.** Region is mandatory in F1: any region we record has its trip breakdown.

**Design choices and alternatives we considered**

1. **Separate DestinationType and Duration vs. one "TripCategory".** We could have used a single entity type with four values ('Short domestic', 'Long domestic', ...). We kept two separate dimensions because then F2 (sum over Duration) is a simple derivation rule, and we could also derive a "share of short trips" fact if needed. With one combined category, that rule would need string parsing or a lookup table.
2. **Including Region even though both charts are only about the EU.** With a single value, the Region role adds nothing *inside* this task. We kept it on purpose so that this schema uses the same `Region`, `Year`, `DestinationType` and `Percentage` object types as the Task 2 model, and the two schemas can be merged. After merging, the models check each other. Using the Task 3 shares and the Task 2 EU Total index (62), the derived EU Domestic index is 85/73 × 62 ≈ 72 (the chart shows ~73), and the derived Outbound index is 15/27 × 62 ≈ 34 (the chart shows ~33). That is a useful cross-figure consistency check.
3. **Percentages instead of counts.** As in Task 2, we stored what the figures actually show. Shares are relative, so you can't tell from these charts alone that the total number of trips fell by 38% in 2020. That information only appears when this model is combined with Task 2.

### Question 9: ChatGPT comparison

*(To be added: ChatGPT screenshots and comparison.)*
