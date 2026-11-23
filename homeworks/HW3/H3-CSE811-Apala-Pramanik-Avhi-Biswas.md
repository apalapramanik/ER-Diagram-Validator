# CSCE 811 – Homework 3


| Name | NUID | Email |
|------|------|-------|
| Apala Pramanik | 45836212 | apramanik2@huskers.unl.edu |
| Avhishek Biswas | 49259228 | abiswas3@huskers.unl.edu |

---

We follow Step 1 (examples → elementary facts) and Step 2 (draw the fact types and do a population check) of the design procedure from class. Notation: a bar over roles is a uniqueness constraint, a dot is a mandatory role, `{...}` is a value constraint, an arrow is a subtype, and `**` marks a derived and stored fact type.

---

## Task 1: From example data to ORM model

### Question 1: ORM model

All ten sentences have the same form: *The employee named X works in the department named Y.* So there is one binary fact type: **Employee (.name) works in / employs Department (.name)**.

![Q1 ORM model](figures/q1_orm_model.png)

*Figure 1: ORM schema for Task 1.*

Constraints:
- **Uniqueness on the Employee role:** each employee works in at most one department.
- **Mandatory on the Employee role:** every employee works in some department.
- **No uniqueness on the Department role:** every department in the data has two employees.
- **Department role is optional:** a new department may not have any staff yet.

So the relationship is many-to-one.

### Question 2: Populating the model

![Q2 ORM populated](figures/q2_orm_populated.png)

*Figure 2: The schema populated with the 10 example facts.*

Population check:
- All 10 employee names are different, so the uniqueness on Employee holds.
- Each department appears twice (e.g., Sales has John Smith and Michael Wilson), so the Department role can't have a uniqueness constraint.
- Every employee has a department, so the mandatory role holds.
- Total: 10 facts, 10 employees, 5 departments.

The sample can show that a constraint is wrong, but it can't prove that one is right. The uniqueness on Employee is our assumption about how companies work, and we would confirm it with a domain expert.

Mapping assumptions:
1. **Names identify employees.** That works for this data, but two people could share a name. Employee (.nr) plus a separate fact type *Employee has EmployeeName* would be safer.
2. **Department names are unique and spelled the same way.** 'HR' and 'Human Resources' would count as two departments.
3. **Current state only.** The sentences are in the present tense, so we store where each person works now, not their history.
4. **Reference mode.** Employee (.name) is short for a 1:1 reference *Employee has EmployeeName*. The quoted strings are values; the entities are the actual people and departments.

### Question 3: ChatGPT comparison

We gave ChatGPT (GPT-6, Oct 12, 2026) the ten sentences and asked it for the entity types, reference modes, fact types and constraints, plus a populated ORM diagram.

<div class="shots">
<img src="figures/chatgpt/q3_1.png" alt="ChatGPT Q3 part 1">
<img src="figures/chatgpt/q3_2.png" alt="ChatGPT Q3 part 2">
<img src="figures/chatgpt/q3_3.png" alt="ChatGPT Q3 part 3">
</div>

*Figure 5: ChatGPT's response for Task 1.*

**Same as ours:** two entity types identified by name, one binary fact type, uniqueness and mandatory role on Employee (many-to-one), and the same 10-row population.

**Differences:**
- Its constraint table lists a mandatory role on Department, but its diagram leaves the dot off and the caption calls that role optional. We left it optional, because in class we learned to make a role mandatory only when it's really needed.
- Its population check just marks every constraint "Satisfied". It doesn't use the repeated departments to rule out uniqueness on Department, and it doesn't mention that a sample can't prove a constraint.
- It gives only the forward reading ("works in"). We have both readings ("works in / employs").
- It shows the population as a separate table instead of under the fact type.
- It uses ellipses and "(Name)". The class notation uses rounded boxes and "(.name)".

Overall it's a good first draft, but we still had to check each constraint ourselves.

---

## Task 2: From one figure to ORM model

The chart shows three bars (Total, Domestic, Outbound) for the EU, the 27 member states and Switzerland. Each bar is the number of trips in 2020 as a % of 2019, where 100 means the same as 2019. We read the values off the chart (±1); Luxembourg's 394 is the only one printed on it.

### Question 4: Example data sentences

1. Residents of the Region named 'EU' made trips of the DestinationType named 'Total' in Year 2020 at 62 % of their 2019 level.
2. Residents of the Region named 'EU' made trips of the DestinationType named 'Outbound' in Year 2020 at 33 % of their 2019 level.
3. Residents of the Region named 'Sweden' made trips of the DestinationType named 'Domestic' in Year 2020 at 135 % of their 2019 level. *(above 100)*
4. Residents of the Region named 'Luxembourg' made trips of the DestinationType named 'Domestic' in Year 2020 at 394 % of their 2019 level. *(the printed outlier)*
5. Residents of the Region named 'Switzerland' made trips of the DestinationType named 'Domestic' in Year 2020 at 110 % of their 2019 level. *(not an EU member)*
6. Residents of the Region named 'Slovakia' made trips of the DestinationType named 'Total' in Year 2020 at 39 % of their 2019 level. *(lowest Total)*

The chart also gives us these supporting facts:

7. The Region named 'EU' is of the RegionKind 'Aggregate'.
8. The Region named 'Sweden' is of the RegionKind 'Country'.
9. The Country named 'Sweden' is an EU member state. (Switzerland is not.)

Every bar fits one template: *Residents of Region r made trips of DestinationType d in Year y at p % of their 2019 level.* That gives 29 regions × 3 types = 87 facts.

### Question 5: ORM model

![Q5 ORM model](figures/q5_orm_model.png)

*Figure 3: ORM schema for Task 2.*

| Fact type | Constraints |
|---|---|
| Residents of Region made trips of DestinationType in Year at Percentage of their 2019 level | Uniqueness over Region + DestinationType + Year; Region mandatory |
| Region is of RegionKind | Each Region has exactly one RegionKind |
| Country is an EU member state (unary) | – |

- **Why 4 roles:** a percentage only makes sense for a region, a destination type and a year together; drop any one of them and the fact is incomplete. The key covers 3 of the 4 roles, which meets the n − 1 rule.
- **Value constraints:** DestinationType {'Total', 'Domestic', 'Outbound'}, RegionKind {'Aggregate', 'Country'}, Year {2020}, Percentage ≥ 0. We set no 100 limit, because the index can go above 100 (Sweden 135, Luxembourg 394).
- **Subtype:** each Country is a Region that is of RegionKind 'Country'. That way only countries can be EU member states, not the EU itself.
- **Percentage (%)** is the reference mode, like Portion (%) in the pie-chart example from class.

Design choices:
1. We put the base year (2019) in the predicate text. If other base years come up, we can add a BaseYear role.
2. Total is stored, not derived. It is a weighted mix of Domestic and Outbound, and the weights (the 2019 shares) are not in this chart. Task 3 does give them: 0.73 × 73 + 0.27 × 33 ≈ 62, which matches the EU Total bar.
3. We model percentages because that is what the figure shows. Trip counts would be more flexible, but the figure doesn't give any.
4. The EU is a Region of RegionKind 'Aggregate', so every bar fits the same fact type.

### Question 6: ChatGPT comparison

We uploaded the chart and asked ChatGPT for four example sentences and an ORM model with constraints.

<div class="shots">
<img src="figures/chatgpt/q6_1.png" alt="ChatGPT Q6 part 1">
<img src="figures/chatgpt/q6_2.png" alt="ChatGPT Q6 part 2">
<img src="figures/chatgpt/q6_3.png" alt="ChatGPT Q6 part 3">
<img src="figures/chatgpt/q6_4.png" alt="ChatGPT Q6 part 4">
<img src="figures/chatgpt/q6_5.png" alt="ChatGPT Q6 part 5">
</div>

*Figure 6: ChatGPT's response for Task 2.*

**Same as ours:** a quaternary fact type with uniqueness over the first three roles, no 100 limit on Percentage (it also pointed to Luxembourg's 394), and a value constraint on the trip types. Its chart readings are correct (EU Total ≈ 62, Sweden Total ≈ 98).

**Differences:**
- **Countries read as destinations.** It calls the countries "Destination" ("For destination Sweden, the Outbound trip index…"). The chart shows trips of EU *residents* by destination, so the countries are where people live, and Domestic/Outbound is the destination. We used Region for the country and DestinationType for the bar.
- **No difference between the EU, member states and Switzerland.** We added RegionKind, the Country subtype and *is an EU member state*. ChatGPT's model is simpler, but it loses this information.
- **Reference year.** It added *Year is compared with ReferenceYear* to store the base year, which is a good idea; we kept 2019 in the predicate text. But its uniqueness constraint (one reference year per year) would block comparing 2021 with both 2019 and 2020.
- **Year value constraint.** It uses {2019, 2020}, but no fact has the year 2019. Ours is {2020}.
- **Mandatory role.** It says a mandatory role means every fact has all four roles filled. In class, the mandatory dot means every instance of the object type must play that role. Its diagram has no dots at all.
- **Diagram vs. text.** In its diagram the uniqueness bar covers only two roles (the text says three), and Percentage is connected to the "Compared to" fact type.

It got the main structure right but misread what the countries mean.

---

## Task 3: From two figures to ORM model

The two pie charts (2019 and 2020) split all trips of EU residents into four slices by destination and duration, and they also print the destination subtotals.

| Year | Short domestic | Long domestic | Short outbound | Long outbound | Total domestic | Total outbound |
|---|---|---|---|---|---|---|
| 2019 | 49 % | 24 % | 8 % | 19 % | 73 % | 27 % |
| 2020 | 54 % | 31 % | 5 % | 10 % | 85 % | 15 % |

### Question 7: Example data sentences

1. In the Region named 'EU' during Year 2019, trips of DestinationType 'Domestic' and Duration 'Short' made up 49 % of all trips.
2. In the Region named 'EU' during Year 2019, trips of DestinationType 'Outbound' and Duration 'Long' made up 19 % of all trips.
3. In the Region named 'EU' during Year 2020, trips of DestinationType 'Domestic' and Duration 'Long' made up 31 % of all trips.
4. In the Region named 'EU' during Year 2020, trips of DestinationType 'Outbound' and Duration 'Short' made up 5 % of all trips.
5. In the Region named 'EU' during Year 2019, trips of DestinationType 'Domestic' made up 73 % of all trips. *(subtotal, 2019 chart)*
6. In the Region named 'EU' during Year 2020, trips of DestinationType 'Outbound' made up 15 % of all trips. *(subtotal, 2020 chart)*

Sentences 1–4 use the same template; only the Year and the categories change. So the two charts are two populations of the **same** fact type, not two different fact types. From 2019 to 2020, domestic trips rose from 73 % to 85 % of all trips, and long outbound trips fell from 19 % to 10 %.

### Question 8: ORM model

![Q8 ORM model](figures/q8_orm_model.png)

*Figure 4: ORM schema for Task 3, populated with both charts (F1: 8 facts, F2: 4 facts).*

| | Reading | Uniqueness |
|---|---|---|
| F1 | In Region during Year, trips of DestinationType and Duration made up Percentage of all trips. | Region + Year + DestinationType + Duration |
| F2 ** | In Region during Year, trips of DestinationType made up Percentage of all trips. | Region + Year + DestinationType |

- **Year links the two charts.** Year is a role, so a single schema holds both charts, and comparing 2019 with 2020 is easy.
- **F2 is derived and stored (`**`).** Rule: *for each Region, Year and DestinationType, F2 = the sum of F1 over both Durations.* We store F2 as well because Eurostat notes that rounding can make totals and subtotals differ, and storing keeps the printed values. In this data they match exactly (49 + 24 = 73, 8 + 19 = 27, 54 + 31 = 85, 5 + 10 = 15).
- **Rule C1 (Step 7):** for each Region and Year, the four F1 percentages add up to 100 (49 + 24 + 8 + 19 = 100 and 54 + 31 + 5 + 10 = 100).
- **Value constraints:** DestinationType {'Domestic', 'Outbound'}, Duration {'Short', 'Long'}, Year {2019, 2020}, Percentage 0–100. Unlike Task 2, here 100 is a real upper limit, because a share of all trips can't be more than 100 %.
- **Mandatory:** Region is mandatory in F1.

Design choices:
1. DestinationType and Duration are separate object types instead of one "TripCategory" with four values. That keeps F2 a simple sum over Duration.
2. We kept Region even though both charts are about the EU, so this schema can be merged with Task 2. Merging also gives a cross-check: 85/73 × 62 ≈ 72, close to the ~73 Domestic bar for the EU in Task 2.
3. Shares alone can't show that the total number of trips fell in 2020; Task 2 shows that.

### Question 9: ChatGPT comparison

We uploaded both pie charts and asked ChatGPT for four example sentences and one ORM model covering both, including any derived facts.

<div class="shots">
<img src="figures/chatgpt/q9_1.png" alt="ChatGPT Q9 part 1">
<img src="figures/chatgpt/q9_2.png" alt="ChatGPT Q9 part 2">
<img src="figures/chatgpt/q9_3.png" alt="ChatGPT Q9 part 3">
<img src="figures/chatgpt/q9_4.png" alt="ChatGPT Q9 part 4">
<img src="figures/chatgpt/q9_5.png" alt="ChatGPT Q9 part 5">
</div>

*Figure 7: ChatGPT's response for Task 3.*

**Same as ours:** Year is a role, so one schema covers both charts. It uses a fact type Year, Destination, Duration → Percentage with uniqueness over the first three roles, the same value constraints and the same 8-row population. It also saw that each subtotal is short + long.

**Differences:**
- **Subtotals.** It treats them as derived only and says storing them would be redundant. We store them (`**`) because of Eurostat's rounding note. ChatGPT mentions rounding too, but still doesn't store them. With these numbers, both approaches give the same result.
- **Constraints.** It adds a rule that every year has all four destination/duration combinations, a good point we didn't state. But it doesn't say that the four shares add up to 100 (our C1).
- **No Region.** That's fine for these two charts, but it means its model can't be combined with Task 2.
- **Mandatory role.** The same mix-up as in Q6, and again no mandatory dots on the diagram.
- **Diagram.** It draws four separate role boxes instead of one fact type, with no reading, value constraints or population on the diagram.
- **Example sentences.** Its four sentences cover only two of the four slices and no subtotal. Ours cover all four slices plus one subtotal from each chart.

This was ChatGPT's best answer of the three. The differences are mostly design choices, not mistakes.
