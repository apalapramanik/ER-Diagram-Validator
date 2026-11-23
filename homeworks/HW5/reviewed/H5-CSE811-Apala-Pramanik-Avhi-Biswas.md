# CSCE 811 – Homework 5: ORM Design for SoftMart Inc.

| Name | NUID | Email |
|------|------|-------|
| Apala Pramanik | 45836212 | apramanik2@huskers.unl.edu |
| Avhishek Biswas | 49259228 | abiswas3@huskers.unl.edu |

---

**Notation used in the diagrams**

| Symbol | Meaning |
|---|---|
| Solid rounded box, e.g. Item (.code) | Entity type and its reference mode |
| Dashed rounded box | Value type |
| Row of small boxes | Fact type, one box per role |
| Purple bar over role(s) | Uniqueness constraint |
| Circled **u** | External uniqueness constraint |
| Purple dot | Mandatory role |
| `{...}` | Value constraint |
| Circled **=** | Equality constraint |
| `*` (grey) | Derived fact type (shown only in Step 2) |

---

## Step 1: Transform familiar examples into elementary facts

Each sentence below is one elementary fact taken from the tables and invoices.

**Items**
1. Item 'B123' has Title 'Blossom 123'.
2. Item 'B123' is in Category 'SS'.
3. Quantity 8 is in stock for Item 'B123'.
4. MoneyAmount 799.50 AUD is the list price of Item 'B123'.

**Customers**

5. Customer 001 has CustName 'Starcorp'.
6. Customer 001 has Address '5 Sun St, St Lucia 4067'.
7. Customer 001 has PhoneNr '3765000'.

**Invoices**

8. Invoice 0501 was issued to Customer 001.
9. Invoice 0501 was issued on Date 03/07/04.
10. Invoice 0501 was paid on Date 10/07/04.
11. Invoice 0501 includes Item 'WL' in Quantity 5.
12. Invoice 0501 charges Item 'WL' at unit price MoneyAmount 650.00 AUD.
13. The line of Invoice 0501 for Item 'WL' has subtotal MoneyAmount 3250.00 AUD.
14. Invoice 0501 has amount due MoneyAmount 12956.75 AUD.

Notes:
- The title on an invoice line and the customer name and address on an invoice are **not** new facts. They are the same facts as 1, 5 and 6, reached through the item code and customer number.
- The SoftMart header address is not stored, and the full category names are not recorded.

---

## Step 2: Draw the fact types and apply a population check

![Step 2](figures/step2.png)

*Figure 1: Draft fact types. The two grey fact types (subtotal and amount due) are derived; see Step 3.*

**Populations of the two invoice-line fact types**

| Invoice | Item | Quantity | Unit price (AUD) |
|---|---|---|---|
| 0501 | WL | 5 | 650.00 |
| 0501 | Q | 1 | 400.00 |
| 0501 | SQL+ | 5 | 1701.45 |
| 0501 | B123 | 1 | 799.50 |
| 0502 | Q | 4 | 400.00 |
| 0502 | TS | 4 | 500.00 |
| 0503 | Q | 4 | 350.00 |
| 0504 | B123 | 1 | 799.50 |
| 0504 | DL | 1 | 700.00 |

**Other populations:**
- **Item facts:** 7 rows each, from the item table.
- **Customer facts:** 3 rows for name and address, and 2 rows for phone, because 003 has no phone.
- **Invoice facts:**
  - *issued to*: 4 rows (0501→001, 0502→002, 0503→001, 0504→003)
  - *issued on*: 4 rows
  - *paid on*: 2 rows (0501, 0502)

**Population check, i.e. what the data tells us:**
- Item Q has two unit prices: 400.00 on 0501 and 0502, and 350.00 on 0503. So unit price belongs to the invoice line, not to the item. It also can't be worked out from the list price, as the case says.
- Item Q is on three invoices, and invoice 0501 has four lines. Neither Invoice nor Item alone identifies a line; it takes the pair.
- Customer 001 has two invoices (0501 and 0503), so one customer can receive many invoices.
- Invoice 0502 prints the address '5 Beach Rd, Sandgate 4017', but the customer table has '30 Beach Rd, Sandgate 4017' for customer 002. We treat the customer table as correct and the invoice value as a typo, because the address on an invoice is not stored separately; it is read from the Customer (see Step 5).
- Invoices 0503 and 0504 have no payment date, and customer 003 has no phone. So these facts can be missing.
- Item DB3 is not on any invoice, so an item does not have to be sold.
- All fact types are connected through Invoice, Item and Customer. Nothing is left floating.

---

## Step 3: Check for entity types to be combined, and note arithmetic derivations

![Step 3](figures/step3.png)

*Figure 2: The schema after removing the derived fact types.*

**Combining entity types:** none are needed. Item, Customer, Invoice and Category are different kinds of things, so no entity types need to be combined. We use one value type for values of the same kind:
- Date for both the issue date and the payment date
- MoneyAmount for the list price and the unit price
- Quantity for both the stock and the quantity ordered

That way these values can be compared, for example a payment date with an issue date.

**Arithmetic derivations.** These are removed from the diagram and given as rules:

| Derived fact | Rule | Check with the data |
|---|---|---|
| Invoice line has subtotal * | subtotal = Quantity × unit price | 0501 SQL+: 5 × 1701.45 = 8507.25 |
| Invoice has amount due * | amount due = sum of the subtotals on that invoice | 0501: 3250.00 + 400.00 + 8507.25 + 799.50 = 12956.75 <br> 0502: 1600 + 2000 = 3600 <br> 0503: 1400 <br> 0504: 799.50 + 700 = 1499.50 |

Unit price is **not** derived. The case says there is no rule that gives it from the list price, and the data agrees (Q was sold at 350.00 when its list price is 400.00).

---

## Step 4: Add uniqueness constraints, and check the arity of fact types

![Step 4](figures/step4.png)

*Figure 3: Uniqueness constraints added.*

**Four important uniqueness constraints:**

1. **Item has Title is 1:1.** There are two bars, one on each role. Each item has one title, and each title belongs to only one item ("items also have unique titles").
2. **External uniqueness on CustName + Address** (circled u). Two customers may share a name or an address, but not both ("the combination of their name and address is also unique").
3. **Invoice was issued to Customer is many-to-one.** There is a bar on the Invoice role only. Each invoice goes to one customer, but customer 001 has two invoices.
4. **Invoice includes Item in Quantity has one bar spanning Invoice + Item.** The same item can appear on only one line of an invoice. The unit-price fact type has the same constraint.

**Other uniqueness constraints:**
- **Identifiers:** each Item code, Customer number and Invoice number refers to exactly one item, customer or invoice. The reference modes (.code) and (.nr) mean this 1:1 mapping, so it is not drawn as a separate fact type.
- **Item:** at most one category, one stock quantity and one list price.
- **Customer:** at most one name, one address and one phone.
- **Invoice:** at most one issue date and at most one payment date ("paid in full or not at all").

**Arity check (the n − 1 rule).** Suppose we joined facts 11 and 12 into one fact type, "Invoice includes Item in Quantity at unit price MoneyAmount". It has 4 roles, but its key (Invoice + Item) covers only 2. The rule needs a key of at least n − 1 = 3 roles, so this fact type is not elementary and must be split. After the split, each ternary has a key of 2 = n − 1 roles, so both are elementary. Every binary has a key on one role, which is also fine.

---

## Step 5: Add mandatory role constraints, and check for logical derivations

![Step 5](figures/step5.png)

*Figure 4: Mandatory role constraints added.*

**Four important mandatory roles:**

1. **Every Item has a Title, a Category, a stock Quantity and a list price.** The item table has no empty cells in these columns.
2. **Every Customer has a CustName and an Address.** Phone is **optional**, because Dr I.N. Stein has "?".
3. **Every Invoice was issued to a Customer and was issued on a Date.** The payment date is **optional**, because 0503 and 0504 are unpaid.
4. **Every Invoice includes at least one Item** ("an invoice includes … one or more rows").

**Roles left optional on purpose:**
- **Customer → Invoice:** "Customer details may be recorded before the customer places an order."
- **Item → invoice line:** DB3 has never been sold.

We do not draw a mandatory dot on the Invoice role of the unit-price fact type. It is implied by constraint 4 plus the equality constraint added in Step 6, so we leave it off to keep the diagram simple.

**Logical derivations.** These are not stored:
- The title shown on an invoice line = the Title of that Item.
- The customer name and address shown on an invoice = the CustName and Address of the Customer the invoice was issued to.
- "Customer has placed an order" = the Customer received at least one Invoice.

---

## Step 6: Add value, set-comparison, and subtyping constraints

![Step 6](figures/step6.png)

*Figure 5: Value and equality constraints added.*

**Four important constraints:**

1. **Value constraint on Category: {'SS', 'DB', 'WP'}.** There are exactly three category codes.
2. **Value constraint on Quantity: {0 ..}.** A quantity can't be negative. Stock can be 0.
3. **Value constraint on MoneyAmount: {0 ..}.** A price can't be negative.
4. **Pair equality between the two invoice-line fact types** (circled =). Every (Invoice, Item) pair that has a quantity also has a unit price, and the other way round. A line with a quantity but no price, or a price but no quantity, is not allowed.

**Subtyping:** none needed. We could make "PaidInvoice" a subtype of Invoice, but the only fact that is special to paid invoices is the payment date itself. An optional role is enough. No other entity type has facts that apply only to part of its population.

---

## Step 7: Add other constraints and perform final checks

![Step 7](figures/step7.png)

*Figure 6: Final ORM schema for SoftMart.*

**Four other constraints:**

1. **C1 – Cardinality: #Category = 3.** Exactly three categories exist. The value constraint only says which codes are allowed; this says all three are recorded.
2. **C2 – Value comparison:** an invoice's payment Date is the same as or after its issue Date. (0501: issued 03/07, paid 10/07; 0502: issued 03/07, paid 20/07.)
3. **C3 – Dynamic:** an invoice can change from unpaid to paid, but not back, and its payment date is not changed once recorded. This follows from "paid in full or not at all".
4. **C4 – Quantity ordered is at least 1:** each invoice line orders "one or more units (copies)" of an item, so the Quantity on a line is at least 1. Stock can still be 0, so this applies only to the invoice-line role.

**Final checks:**
- **Consistency:** every constraint holds for the full sample data in the tables and the four invoices (apart from the 0502 address typo noted in Step 2).
- **Redundancy:** subtotal, amount due, the title on invoice lines and the customer name and address on invoices are all derived, so none of them is stored twice.
- **Completeness:** every column in the item, customer and payment tables and every field on the invoices is covered by a stored fact type or a derivation rule.
- **Ring constraints:** none apply, because no fact type relates an object type to itself.
