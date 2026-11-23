# CSCE 811 – Homework 6: UML Diagrams

| Name | NUID | Email |
|------|------|-------|
| Apala Pramanik | 45836212 | apramanik2@huskers.unl.edu |
| Avhishek Biswas | 49259228 | abiswas3@huskers.unl.edu |

---

## Problem 1: Manual UML diagrams

We drew one use-case diagram, one class diagram and three sequence diagrams (one per use case) for the lab equipment system. The notation follows the UML slides (S15).

### 1.1 Use-case diagram

![Use-case diagram](s1.png)

*Figure 1: Use-case diagram.*

The Student Researcher takes part in all three use cases. Each supporting actor is linked only to the use case it helps with: the Safety Officer to Obtain Certification, the Lab Manager to Book Equipment Session, and the Principal Investigator to Check-Out Equipment.

### 1.2 Class diagram

![Class diagram](s2.png)

*Figure 2: Class diagram.*

- **User** is an abstract class (italic name). The four roles inherit from it.
- **LabEquipmentSystem** holds the operations the case gives to "the system", such as checking eligibility, issuing certifications and finalizing usage. The sequence diagrams call these operations.
- **«enumeration»** classes list the allowed status values for Booking, Certification and UsageRecord.
- **Compositions** (filled diamond): a Training owns its TrainingAttempts, and a Booking owns its UsageRecord.

### 1.3 Sequence diagrams

In all three diagrams, solid arrows are calls, dashed arrows are returns, and the numbers show the order of the messages. An **alt** frame shows alternative flows: only the part whose condition is true runs.

![UC1 sequence diagram](s3.png)

*Figure 3: UC1 – Obtain Certification. The alt frame covers exam passed vs. exam failed.*

![UC2 sequence diagram](s4.png)

*Figure 4: UC2 – Book Equipment Session. The outer alt covers restricted vs. unrestricted devices; the inner alt covers the Lab Manager approving or rejecting.*

![UC3 sequence diagram](s5.png)

*Figure 5: UC3 – Check-Out Equipment. The alt frame covers the PI confirming vs. declining.*

---

## Problem 2: Image to UML with AI

**Model:** ChatGPT, powered by GPT-6.

For each of our five diagrams, we started a new chat, uploaded the PNG from Problem 1 and asked for PlantUML code. The prompts follow the one used by Conrardy & Cabot (2024). The class-diagram prompt is close to theirs; for the other diagrams we kept the same opening and closing and changed the middle to fit that diagram type. We then pasted the code into the PlantUML website (https://www.plantuml.com/plantuml/uml/). All five compiled without errors on the first try.

The full PlantUML code for each run is in Appendix A.

### 2.1 Use-case diagram

**Source image:** [s1.png](s1.png) (Figure 1).

**Prompt:**

> Given the UML use case diagram provided, can you faithfully translate it into PlantUML notation, preserving all actors, use cases, the system boundary, and every association between actors and use cases? Ensure that all actor names, use case names, and the system name are written exactly as they appear in the image. Additionally, please accurately replicate which actor is connected to which use case without adding or removing any connections. Please provide a clear and coherent conversion, maintaining the integrity of the original diagram.

![Use-case diagram: Prompt and start of the response](screenshots/fig1_1.png)

*Prompt and start of the response.*

![Use-case diagram: Response (continued)](screenshots/fig1_2.png)

*Response (continued).*

![Use-case diagram: Response (continued)](screenshots/fig1_3.png)

*Response (continued).*

![Use-case diagram: Response (continued)](screenshots/fig1_4.png)

*Response (continued).*

**Regenerated diagram (PlantUML website):**

![Use-case diagram: regenerated](gpt1.png)

*Figure 6: Use-case diagram, regenerated from the AI's code.*

### 2.2 Class diagram

**Source image:** [s2.png](s2.png) (Figure 2).

**Prompt:**

> Given the UML class diagram provided, can you faithfully translate it into PlantUML notation, preserving all class relationships, including associations, aggregations, and generalizations? Ensure that attributes, methods, and their respective access modifiers are accurately represented. Additionally, please accurately replicate the existing cardinalities and multiplicities without altering them. Please provide a clear and coherent conversion, maintaining the integrity of the original diagram.

![Class diagram: Prompt and start of the response](screenshots/fig2_1.png)

*Prompt and start of the response.*

![Class diagram: Response (continued)](screenshots/fig2_2.png)

*Response (continued).*

![Class diagram: Response (continued)](screenshots/fig2_3.png)

*Response (continued).*

**Regenerated diagram (PlantUML website):**

![Class diagram: regenerated](gpt2.png)

*Figure 7: Class diagram, regenerated from the AI's code.*

### 2.3 Sequence diagram, UC1 Obtain Certification

**Source image:** [s3.png](s3.png) (Figure 3).

**Prompt:**

> Given the UML sequence diagram provided, can you faithfully translate it into PlantUML notation, preserving all lifelines (actors and objects), every message in the same order with the same names and parameters, return messages, self-messages, activation bars, notes, and alt fragments with their conditions? Ensure that message arrows keep their original type (solid for calls, dashed for returns) and that the message numbering is preserved. Additionally, please accurately replicate which lifeline sends and receives each message without altering them. Please provide a clear and coherent conversion, maintaining the integrity of the original diagram.

![Sequence diagram, UC1 Obtain Certification: Prompt and start of the response](screenshots/fig3_1.png)

*Prompt and start of the response.*

![Sequence diagram, UC1 Obtain Certification: Response (continued)](screenshots/fig3_2.png)

*Response (continued).*

![Sequence diagram, UC1 Obtain Certification: Response (continued)](screenshots/fig3_3.png)

*Response (continued).*

![Sequence diagram, UC1 Obtain Certification: Response (continued)](screenshots/fig3_4.png)

*Response (continued).*

![Sequence diagram, UC1 Obtain Certification: Response (continued)](screenshots/fig3_5.png)

*Response (continued).*

**Regenerated diagram (PlantUML website):**

![Sequence diagram, UC1 Obtain Certification: regenerated](gpt3.png)

*Figure 8: Sequence diagram, UC1 Obtain Certification, regenerated from the AI's code.*

### 2.4 Sequence diagram, UC2 Book Equipment Session

**Source image:** [s4.png](s4.png) (Figure 4).

**Prompt:**

> Given the UML sequence diagram provided, can you faithfully translate it into PlantUML notation, preserving all lifelines (actors and objects), every message in the same order with the same names and parameters, return messages, self-messages, activation bars, notes, and alt fragments with their conditions? Ensure that message arrows keep their original type (solid for calls, dashed for returns) and that the message numbering is preserved. Additionally, please accurately replicate which lifeline sends and receives each message without altering them. Please provide a clear and coherent conversion, maintaining the integrity of the original diagram.

![Sequence diagram, UC2 Book Equipment Session: Prompt and start of the response](screenshots/fig4_1.png)

*Prompt and start of the response.*

![Sequence diagram, UC2 Book Equipment Session: Response (continued)](screenshots/fig4_2.png)

*Response (continued).*

![Sequence diagram, UC2 Book Equipment Session: Response (continued)](screenshots/fig4_3.png)

*Response (continued).*

![Sequence diagram, UC2 Book Equipment Session: Response (continued)](screenshots/fig4_4.png)

*Response (continued).*

**Regenerated diagram (PlantUML website):**

![Sequence diagram, UC2 Book Equipment Session: regenerated](gpt4.png)

*Figure 9: Sequence diagram, UC2 Book Equipment Session, regenerated from the AI's code.*

### 2.5 Sequence diagram, UC3 Check-Out Equipment

**Source image:** [s5.png](s5.png) (Figure 5).

**Prompt:**

> Given the UML sequence diagram provided, can you faithfully translate it into PlantUML notation, preserving all lifelines (actors and objects), every message in the same order with the same names and parameters, return messages, self-messages, activation bars, notes, and alt fragments with their conditions? Ensure that message arrows keep their original type (solid for calls, dashed for returns) and that the message numbering is preserved. Additionally, please accurately replicate which lifeline sends and receives each message without altering them. Please provide a clear and coherent conversion, maintaining the integrity of the original diagram.

![Sequence diagram, UC3 Check-Out Equipment: Prompt and start of the response](screenshots/fig5_1.png)

*Prompt and start of the response.*

![Sequence diagram, UC3 Check-Out Equipment: Response (continued)](screenshots/fig5_2.png)

*Response (continued).*

![Sequence diagram, UC3 Check-Out Equipment: Response (continued)](screenshots/fig5_3.png)

*Response (continued).*

![Sequence diagram, UC3 Check-Out Equipment: Response (continued)](screenshots/fig5_4.png)

*Response (continued).*

**Regenerated diagram (PlantUML website):**

![Sequence diagram, UC3 Check-Out Equipment: regenerated](gpt5.png)

*Figure 10: Sequence diagram, UC3 Check-Out Equipment, regenerated from the AI's code.*

---

## Problem 3: Comparison and prompt changes

### 3.1 Error types reported by Conrardy & Cabot (2024)

The paper fed hand-drawn class diagrams to four vision LLMs (GPT-4V, Gemini Pro, Gemini Ultra and CogVLM), asked for PlantUML, and counted mistakes per run. It reports these error types:

1. **Syntax errors (PlantUML compilation errors).** The returned code does not compile, so no diagram can be rendered. The authors marked such runs as "Error" rather than counting mistakes. Gemini often wrote relationships in the wrong place, for example putting the inheritance arrow inside the class header (`class Fish <|-- Animal {...}`) instead of using correct syntax. CogVLM sometimes dropped the `class` keyword and wrote just `Duck{}`. GPT-4V produced no syntax errors in 36 runs.
2. **Missing elements.** Something in the image (a class, an attribute, a relationship, a multiplicity) does not appear in the output. Every missing element counts as one mistake.
3. **Hallucinated elements.** The output contains something that is not in the image, such as an extra attribute or an extra relationship. Each one also counts as one mistake.
4. **Wrongly interpreted or "corrected" elements.** The model reads an element and turns it into something else. The paper's example is the deliberately nonsensical diagram, where GPT-4V replaced the inheritance between Human and Spaceship with a "uses" association, because that made more sense to it in the real world. In the same experiment, Gemini sometimes refused to produce any code because it did not consider the input to be real UML, which left the output missing entirely.

The paper also found that mistakes increase as the diagram gets more complex, and that its shortest prompt gave the best results while its most detailed prompt gave the worst. That detailed prompt is the one we adapted in Problem 2.

None of our runs (the five in Problem 2 and the nine trials below) had a syntax error. All our mistakes were of types 2, 3 and 4.

### 3.2 Key differences between our manual diagrams and the regenerated ones

Each table compares our Problem 1 diagram with the version ChatGPT rebuilt in Problem 2. The last column gives the error type from 3.1.

#### Use-case diagram (Figure 1 vs Figure 6)

| Element | Manual (Problem 1) | Regenerated (Problem 2) | Error type |
|---|---|---|---|
| Actors | Safety Officer, Student Researcher, Lab Manager, Principal Investigator | Same four, same names | none |
| Use cases | Obtain Certification, Book Equipment Session, Check-Out Equipment | Same three, same names | none |
| System boundary | "Lab Equipment System" | Same | none |
| Associations | SO–UC1, SR–UC1, SR–UC2, SR–UC3, LM–UC2, PI–UC3 | Same six | none |

The regenerated use-case diagram matches ours in every element. The only change is that PlantUML drew it at a smaller size. Section 3.3 explains why this diagram came out exact and shows how we broke it.

#### Class diagram (Figure 2 vs Figure 7)

All 16 classes and 3 enumerations, every attribute and operation, the four generalizations, the Training–TrainingAttempt composition and 16 of the 19 associations were copied correctly. The differences are:

| # | Manual (Problem 1) | Regenerated (Problem 2) | Error type |
|---|---|---|---|
| C1 | `User` is abstract (name in italics) | `User` is an ordinary class | wrongly interpreted |
| C2 | Booking ◆— UsageRecord is a **composition**, multiplicity `1` to `0..1` | Plain association, multiplicity `1` to `0..*` | missing (diamond) + wrong multiplicity |
| C3 | LabManager `0..1` — `0..*` Booking, "reviews" | LabManager end changed to `1` | wrong multiplicity |
| C4 | StudentResearcher `0..*` — `0..*` FundingSource, "authorized use" | This association is gone | missing |
| C5 | No association between PrincipalInvestigator and Booking | New association PrincipalInvestigator `1` — `0..*` Booking, "authorizes" | hallucinated |
| C6 | Enumerations shown with the «enumeration» stereotype, no circle icons | "C"/"E" circle icons added to every class and enumeration | styling only |

C4 and C5 belong together. The model dropped our "authorized use" line and drew an "authorizes" line from the PI to Booking instead. That is the paper's type 4: the model replaced a relationship it read in the image with one that seemed more natural to it in the domain (a PI authorizing bookings).

#### Sequence diagram UC1 (Figure 3 vs Figure 8)

All 6 lifelines, all 20 messages with their names and parameters, the activation bars and the `alt [Exam passed] / [Exam failed]` frame match. The differences are:

| # | Manual | Regenerated | Error type |
|---|---|---|---|
| S1 | Message 17 `attempt recorded` (LabEquipmentSystem → Safety Officer) is a **dashed** return | Drawn as a **solid** call | wrongly interpreted |
| S2 | The note "Validate active account and PI affiliation" sits beside message 2 | The note sits below message 2 on the LabEquipmentSystem lifeline | layout (minor) |

#### Sequence diagram UC2 (Figure 4 vs Figure 9)

All 8 lifelines, all 34 messages, both nested `alt` frames and their conditions match. The differences are:

| # | Manual | Regenerated | Error type |
|---|---|---|---|
| S3 | Message 23 `Booking confirmed` (Notification → Student Researcher) is **solid** | **Dashed** | wrongly interpreted |
| S4 | Message 28 `Booking declined with reason` is **solid** | **Dashed** | wrongly interpreted |
| S5 | Message 34 `Booking confirmed` is **solid** | **Dashed** | wrongly interpreted |
| S6 | Messages numbered automatically (bold numbers) | Numbers typed into each label ("1 searchAvailability…"), not bold; inserting a message would break the numbering | wrongly interpreted |

#### Sequence diagram UC3 (Figure 5 vs Figure 10)

All 8 lifelines, all 30 messages, the note and the `alt [PI confirms] / [PI declines]` frame match. The differences are:

| # | Manual | Regenerated | Error type |
|---|---|---|---|
| S7 | Message 23 `Equipment checked out` is a **dashed** return | **Solid** | wrongly interpreted |
| S8 | Participant boxes repeated at the bottom of the diagram | Removed (`hide footbox` was added) | hallucinated (styling) |

**What the sequence errors have in common.** Each wrong arrow is one where our diagram does not follow the usual convention that replies are dashed and calls are solid. UC2 sends the notification messages to the Student Researcher as solid arrows, which the model "corrected" to dashed. Message 17 in UC1 and message 23 in UC3 are short replies that sit directly under a call. Rather than reading these lines, the model seems to apply the convention, which is the same type 4 behaviour the paper describes.

### 3.3 Prompt changes and trials

#### Revised prompts mapped to the observed errors

| Error(s) | Change to the prompt |
|---|---|
| C1 | "If a class name is written in italics, declare it as an abstract class." |
| C2 | Spell out each line end: filled diamond = composition (`*--`), hollow diamond = aggregation (`o--`), hollow triangle = generalization (`<|--`), plain end = association (`--`). |
| C2, C3 | "Copy the multiplicity printed at each end of each line exactly as it appears; never infer or change a multiplicity." |
| C4, C5 | "Only connect two classes if a line in the image connects those two classes. Do not add, remove, merge or reroute any line, even if a different connection would make more sense for the domain." |
| C1–C5 | Before writing code, list every line as `ClassA [mult] --label-- [mult] ClassB (line type)`, so the reading step is visible and can be checked. |
| S1, S3–S5, S7 | "Decide each arrow type only by looking at that line in the image … Do not choose the arrow type from the meaning of the message (do not assume that every reply is dashed, or that every message sent to an actor is solid)." Also list each message as solid or dashed before the code. |
| S6 | "Number the messages with `autonumber`; do not type the numbers into the message text." |
| S2 | "Keep each note on the same side of the same lifeline and next to the same message." |
| S8 | "Keep the participant boxes repeated at the bottom of the diagram; do not use `hide footbox`." |

Full revised class prompt:

> Given the UML class diagram provided, translate it into PlantUML notation. Follow these rules strictly: (1) Copy every class name, attribute, operation, parameter and type exactly as written in the image. (2) If a class name is written in italics, declare it as an abstract class. (3) Read the end symbol of every line: a filled diamond is a composition (`*--`, diamond on the owner side), a hollow diamond is an aggregation (`o--`), a hollow triangle is a generalization (`<|--`), and a plain end is a simple association (`--`). (4) Copy the multiplicity printed at each end of each line exactly as it appears (for example `0..1`, `0..*`, `1`); never infer or change a multiplicity. (5) Only connect two classes if a line in the image connects those two classes. Do not add, remove, merge or reroute any line, even if a different connection would make more sense for the domain. Keep each line's label exactly. (6) Before the code, list every line in the image in the form "ClassA [mult] --label-- [mult] ClassB (line type)", then give the PlantUML code. Output only code that compiles in PlantUML.

Full revised sequence prompt (used for all three sequence diagrams):

> Given the UML sequence diagram provided, translate it into PlantUML notation. Follow these rules strictly: (1) Keep every lifeline in the same order, and every message in the same order with exactly the same name and parameters. (2) Number the messages with `autonumber`; do not type the numbers into the message text. (3) Decide each arrow type only by looking at that line in the image: if the line is dashed write `-->`, if it is solid write `->`. Do not choose the arrow type from the meaning of the message (do not assume that every reply is dashed, or that every message sent to an actor is solid). (4) Keep activation bars, keep each note on the same side of the same lifeline and next to the same message, and keep alt fragments with their exact conditions. (5) Keep the participant boxes repeated at the bottom of the diagram; do not use `hide footbox`. (6) Before the code, list every message in the form "number. Sender to Receiver: message (solid or dashed)", then give PlantUML code that compiles.

As in Problem 2, every trial used ChatGPT with the GPT-6 model (shown as "6 Instant" in the model picker), started in a new chat with the same PNG from Problem 1, and was rendered on the PlantUML server. All trials compiled on the first try. The code for every trial is in Appendix B.

#### Summary of results

| Diagram | Problem 2 errors | After the revised prompt | Fixed | Still wrong |
|---|---|---|---|---|
| Class | C1–C6 | Trial 1 | C3, C5 | C1, C2, C4 (now a label swap, see below), C6 |
| UC1 | S1, S2 | Trial 2 | — | S1, S2 |
| UC1, 2× image | — | Trial 5 (image fix) | S1 | S2 (minor) |
| UC2 | S3–S6 | Trial 3 | S4, S5, S6 | S3 |
| UC3 | S7, S8 | Trial 4 | S7, S8 | none, matches our diagram |
| Use case | none | Trials 6–8 (break it) | — | see "Breaking the use-case diagram" |

#### Trial 1: class diagram, revised prompt

![Trial 1: prompt](p3/t_class_1.jpg)

*Figure 11: Trial 1, revised class prompt.*

![Trial 1: response, list of lines](p3/t_class_2.jpg)

*Figure 12: Trial 1, start of the response with the list of lines.*

![Trial 1: regenerated](p3/t_class_render.png)

*Figure 13: Trial 1, regenerated class diagram.*

**Result.**
- LabManager–Booking is now `0..1` (C3 fixed).
- The made-up PrincipalInvestigator–Booking "authorizes" line is gone (C5 fixed).
- The model now finds a line between StudentResearcher and FundingSource, but it **swaps the two labels**: PI–SR is labelled "authorizes use" and SR–FundingSource "affiliated with", and the SR–FundingSource multiplicity is `1`/`0..*` instead of `0..*`/`0..*`.
- `User` is still not abstract (C1).
- Booking–UsageRecord is still a plain `1`/`0..*` association (C2), even though the model correctly kept the Training ◆ TrainingAttempt composition in the same run.
- The circle icons are still added (C6).

**Why more prompt tuning is unlikely to fix the rest.** The remaining errors come from how our class diagram is drawn, not from what the prompt asks:
- The Booking diamond is small and sits right on top of the `1` multiplicity label at the bottom edge of Booking.
- The italics in "*User*" are a slight slant in small text, and the 1973 × 2034 image is shrunk before the model sees it.
- The "affiliated with" and "authorized use" labels sit between two lines that leave StudentResearcher close together, so either label could belong to either line.

The prompt already says exactly what to do with each of these, and the model applied the same rules correctly wherever the symbol was easy to see (for example the Training ◆ TrainingAttempt diamond). It just cannot see these three details reliably. To fix them, we would change the image:
- Export it at a higher resolution (`skinparam dpi 200`) or send it in two halves.
- Use a layout where each label sits in the middle of its own line, without crossing lines.
- Make the diamonds larger.

#### Trial 2: UC1, revised prompt

![Trial 2: prompt](p3/t_uc1_1.jpg)

*Figure 14: Trial 2, revised sequence prompt with the UC1 image.*

![Trial 2: message list](p3/t_uc1_2.jpg)

*Figure 15: Trial 2, the model's message list. Message 17 is listed as solid.*

![Trial 2: code](p3/t_uc1_3.jpg)

*Figure 16: Trial 2, PlantUML code.*

![Trial 2: model's comment](p3/t_uc1_4.jpg)

*Figure 17: Trial 2, the model's closing comment says message 17 is solid "despite being a response".*

![Trial 2: regenerated](p3/t_uc1_render.png)

*Figure 18: Trial 2, regenerated UC1.*

**Result.** No change. Message 17 is still solid, and in its closing comment the model says explicitly that this arrow is solid. It is in fact dashed, but message 17 is a very short arrow between two neighbouring lifelines, and at the original 1259 × 974 size its dashes are 1 pixel thick. The rule in the prompt was already the right one, so this looked like an image-resolution problem, which Trial 5 tests.

#### Trial 3: UC2, revised prompt

![Trial 3: prompt](p3/t_uc2_1.jpg)

*Figure 19: Trial 3, revised sequence prompt with the UC2 image.*

![Trial 3: messages 1–13](p3/t_uc2_2.jpg)

*Figure 20: Trial 3, message table (1–13).*

![Trial 3: messages 15–30](p3/t_uc2_3.jpg)

*Figure 21: Trial 3, message table (15–30). Message 28 is now solid; message 23 is still dashed.*

![Trial 3: messages 32–34 and code](p3/t_uc2_4.jpg)

*Figure 22: Trial 3, message 34 now solid; code uses `autonumber`.*

![Trial 3: model's verification](p3/t_uc2_5.jpg)

*Figure 23: Trial 3, the model's verification list.*

![Trial 3: regenerated](p3/t_uc2_render.png)

*Figure 24: Trial 3, regenerated UC2.*

**Result.** Messages 28 and 34 are solid again (S4 and S5 fixed), and numbering uses `autonumber` with bold numbers (S6 fixed). Message 23 is still dashed (S3). It has the same structure as message 34, which the model got right, so the model misread this one line rather than applying a rule. We expect the higher-resolution image from Trial 5 to fix it too, but we did not test this.

#### Trial 4: UC3, revised prompt

![Trial 4: prompt](p3/t_uc3_1.jpg)

*Figure 25: Trial 4, revised sequence prompt with the UC3 image.*

![Trial 4: message list](p3/t_uc3_2.jpg)

*Figure 26: Trial 4, message list. Message 23 is now dashed.*

![Trial 4: message list end and code](p3/t_uc3_3.jpg)

*Figure 27: Trial 4, end of the message list and start of the code.*

![Trial 4: model's comment](p3/t_uc3_4.jpg)

*Figure 28: Trial 4, end of the response; no `hide footbox`.*

![Trial 4: regenerated](p3/t_uc3_render.png)

*Figure 29: Trial 4, regenerated UC3. It now matches our Figure 5.*

**Result.** Both UC3 errors are fixed. Message 23 is dashed, and the participant boxes are back at the bottom. The regenerated diagram matches our manual one.

#### Trial 5: UC1, same revised prompt, image at 2× size

To test whether message 17 was an image problem, we kept the Trial 2 prompt and changed only the image. We enlarged `s3.png` to 2518 × 1948 (`p3/s3_2x.png`) so that each dash is several pixels long.

![Trial 5: prompt](p3/t_uc1b_1.jpg)

*Figure 30: Trial 5, same prompt as Trial 2 with the 2× image.*

![Trial 5: message table](p3/t_uc1b_2.jpg)

*Figure 31: Trial 5, message 17 is now read as dashed.*

![Trial 5: code and notes](p3/t_uc1b_3.jpg)

*Figure 32: Trial 5, code and the model's notes.*

![Trial 5: regenerated](p3/t_uc1b_render.png)

*Figure 33: Trial 5, regenerated UC1.*

**Result.** Message 17 is now dashed, so all 20 messages match our diagram. The only difference left is where the first note is drawn (S2), which is a layout detail. The same prompt failed in Trial 2 and succeeded here, so the cause was the image resolution, not the prompt. LLM output also varies between runs, and this is a single run.

#### Breaking the use-case diagram (Trials 6–8)

**Why the use-case diagram came out exact.** We think three things made it exact:
- **The diagram is small and simple.** It has four actors, three use cases and six plain lines, and no «include», «extend» or generalization. The paper found that mistakes grow with diagram complexity, and this is the simplest of our five diagrams.
- **The image is clean.** It was drawn with software at a good size, with large text and no handwriting.
- **The image is in PlantUML's own default style**, so the model only had to recognise standard PlantUML output.

Our prompt also told the model to keep names "exactly as they appear" and to connect actors "without adding or removing any connections". To check whether those clauses mattered, we removed them in two trials.

**Trial 6: minimal prompt** (the paper's shortest prompt, adapted): *"Can you turn this UML use case diagram into the corresponding use case diagram in PlantUML notation?"*

![Trial 6](p3/t_uca_1.jpg)

*Figure 34: Trial 6, minimal prompt. The output is still exact.*

**Trial 7: open-ended prompt that invites changes**: *"Using this UML use case diagram of a lab equipment system as a starting point, can you write the PlantUML code for a complete and correct use case diagram that follows UML best practices?"*

![Trial 7: prompt and code](p3/t_ucb_1.jpg)

*Figure 35: Trial 7, open-ended prompt.*

![Trial 7: model's explanation](p3/t_ucb_2.jpg)

*Figure 36: Trial 7, the model keeps the diagram unchanged and declines to add «include»/«extend» or new use cases without a specification.*

Both prompts still gave exactly our diagram. Removing the faithfulness clauses did not break it, so those clauses were not what made the result exact. This agrees with the paper's finding that the shortest prompt did as well as or better than the detailed one.

**Trial 8: original Problem 2 prompt, degraded image.** We kept the exact prompt from Problem 2.1 and changed only the image to look like a poor phone photo of a printout. We shrank it to 11 % of its size and enlarged it back (losing detail), blurred it, lowered the contrast, rotated it 5° and saved it as a low-quality JPEG (`p3/s1_degraded.jpg`).

![Degraded image](p3/s1_degraded.jpg)

*Figure 37: The degraded use-case image used in Trial 8.*

![Trial 8: prompt and start of response](p3/t_ucc_1.jpg)

*Figure 38: Trial 8, the original Problem 2 prompt with the degraded image.*

![Trial 8: code](p3/t_ucc_2.jpg)

*Figure 39: Trial 8, code and warning.*

![Trial 8: regenerated](p3/t_ucc_render.png)

*Figure 40: Trial 8, regenerated use-case diagram.*

**Result.** The diagram breaks:
- Only "Lab Manager" and the system name are still correct.
- The other three actors are invented ("Lab User", "Lab Personnel", "Technical Developer").
- The model sees **four** use cases instead of three, all with invented names ("Add Equipment Details", "Update Equipment", …).
- Seven associations are drawn, wired between the wrong actors and use cases.

So the prompt part that matters here is not the wording. What made the Problem 2 result exact was that the prompt came with a clean, readable image. The model did say that the image was blurred and that its answer was provisional, but it still produced a complete-looking diagram that is almost entirely wrong.

**How to avoid capture problems** when the source is a photo or a hand drawing:
- Photograph the page straight on, so the diagram is not tilted or skewed.
- Use even light without glare or shadows.
- Crop to the diagram, with nothing else in the frame.
- Use at least about 1500 px across the diagram.
- Draw with a dark, thick pen and print the labels clearly.
- Keep line labels in the middle of their lines.
- Avoid crossing lines.
- Split a large diagram into parts.

For a software-drawn diagram, export it at a higher DPI rather than taking a screenshot.

#### Conclusions

- The prompt changes fixed the errors that came from the model *choosing* an interpretation: the reply/call arrow convention, the made-up PI–Booking line, hard-coded numbering and `hide footbox`.
- They did not fix errors that came from the model *not seeing* a detail: thin dashes, a small diamond, slanted text and labels between close lines.
- For the second kind of error, a better image works where a better prompt does not. Trial 5 (same prompt, larger image) and Trial 8 (same prompt, worse image) both show this.
- Neither the paper's result nor ours means the model can be trusted without checking. Every regenerated diagram needed a line-by-line comparison against the original to find the mistakes.

---

## Appendix A: PlantUML code generated by the AI (Problem 2)

### A.1 Use-case diagram

```plantuml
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
```

### A.2 Class diagram

```plantuml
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
```

### A.3 Sequence diagram, UC1 Obtain Certification

```plantuml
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
```

### A.4 Sequence diagram, UC2 Book Equipment Session

```plantuml
@startuml
title UC2 - Book Equipment Session

' ==========================================
' Participants and Lifelines
' ==========================================

actor "Student Researcher" as SR
participant "LabEquipmentSystem" as LES
participant "Equipment" as EQ
participant "Certification" as CERT
participant "FundingSource" as FS
participant "Booking" as BK
actor "Lab Manager" as LM
participant "Notification" as NOTIF

' ==========================================
' 1-4: Search Equipment Availability
' ==========================================

SR -> LES : 1 searchAvailability(equipment)
activate LES

LES -> EQ : 2 checkAvailability(start, end)
activate EQ

EQ --> LES : 3 availableSlots: List<TimeSlot>
deactivate EQ

LES --> SR : 4 availableSlots
deactivate LES

' ==========================================
' 5-10: Check Eligibility
' ==========================================

SR -> LES : 5 checkEligibility(sr, equipment)
activate LES

LES -> CERT : 6 isValid()
activate CERT

CERT --> LES : 7 valid
deactivate CERT

LES -> FS : 8 validateFunding()
activate FS

FS --> LES : 9 active
deactivate FS

LES --> SR : 10 eligible
deactivate LES

' ==========================================
' 11-15: Submit Booking
' ==========================================

SR -> LES : 11 submitBooking(booking)
activate LES

LES -> BK : 12 create()
activate BK

BK --> LES : 13 status = Pending
deactivate BK

LES -> EQ : 14 isRestrictedDevice()
activate EQ

EQ --> LES : 15 restricted: Boolean
deactivate EQ

' ==========================================
' Alternative: Restricted Device
' ==========================================

alt Restricted device

    LES -> LM : 16 requestApproval(booking)
    activate LM

    ' ======================================
    ' Alternative: Lab Manager Decision
    ' ======================================

    alt Lab Manager approves

        LM -> LES : 17 approveBooking(booking)

        LES -> BK : 18 approve()
        activate BK

        BK --> LES : 19 approved
        deactivate BK

        LES -> BK : 20 confirmBooking()
        activate BK

        BK --> LES : 21 status = Confirmed
        deactivate BK

        LES -> NOTIF : 22 sendNotification()
        activate NOTIF

        NOTIF --> SR : 23 Booking confirmed
        deactivate NOTIF

    else Lab Manager rejects

        LM -> LES : 24 rejectBooking(booking, reason)

        LES -> BK : 25 reject(reason)
        activate BK

        BK --> LES : 26 status = Declined
        deactivate BK

        LES -> NOTIF : 27 sendNotification()
        activate NOTIF

        NOTIF --> SR : 28 Booking declined with reason
        deactivate NOTIF

    end

    deactivate LM

' ==========================================
' Alternative: Unrestricted Device
' ==========================================

else Unrestricted device

    LES -> BK : 29 autoApprove()
    activate BK

    BK --> LES : 30 approved
    deactivate BK

    LES -> BK : 31 confirmBooking()
    activate BK

    BK --> LES : 32 status = Confirmed
    deactivate BK

    LES -> NOTIF : 33 sendNotification()
    activate NOTIF

    NOTIF --> SR : 34 Booking confirmed
    deactivate NOTIF

end

deactivate LES

@enduml
```

### A.5 Sequence diagram, UC3 Check-Out Equipment

```plantuml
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
```


## Appendix B: PlantUML code from the Problem 3 trials

### B.1 Trial 1: class diagram, revised prompt

```plantuml
@startuml
' Lab Equipment System - Class Diagram
' Association list (multiplicities shown at each end):
'
' Notification [0..*] --recipient-- [1] User (association)
' LabManager -- User (generalization)
' PrincipalInvestigator -- User (generalization)
' StudentResearcher -- User (generalization)
' SafetyOfficer -- User (generalization)
' PrincipalInvestigator [1] --authorizes use-- [0..*] StudentResearcher (association)
' PrincipalInvestigator [1] --manages-- [0..*] FundingSource (association)
' PrincipalInvestigator [1] --confirms-- [0..*] UsageRecord (association)
' LabManager [0..1] --reviews-- [0..*] Booking (association)
' StudentResearcher [1] --affiliated with-- [0..*] FundingSource (association)
' StudentResearcher [1] --creates-- [0..*] Booking (association)
' StudentResearcher [1] --holds-- [0..*] Certification (association)
' StudentResearcher [1] --requests-- [0..*] Training (association)
' SafetyOfficer [1] --manages-- [0..*] Training (association)
' Certification [0..*] --valid for-- [1] Equipment (association)
' Certification [0..*] --earned through-- [1] Training (association)
' Equipment [1] --availability-- [0..*] TimeSlot (association)
' Equipment [1] --requires training-- [0..*] Training (association)
' Equipment [1] --reserved by-- [0..*] Booking (association)
' FundingSource [1] --funds-- [0..*] Booking (association)
' Booking [1] --generates-- [0..*] UsageRecord (association)
' UsageRecord [1] --billed through-- [0..1] Payment (association)
' Training [1] *--contains-- [0..*] TrainingAttempt (composition)

title Lab Equipment System - Class Diagram

enum CertificationStatus {
Active
Expired
Revoked
}

enum BookingStatus {
Pending
Confirmed
Declined
Cancelled
}

enum UsageStatus {
Pending
Finalized
Confirmed
Declined
}

class Notification {
-notificationId: String
-message: String
-sentAt: DateTime
+sendNotification(): void
+sendSessionSummary(): void
}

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

class User {
-userId: String
-name: String
-email: String
-accountStatus: String
}

class LabManager {
-managerId: String
+requestApproval(booking: Booking): void
+approve(booking: Booking): void
+reject(booking: Booking, reason: String): void
}

class PrincipalInvestigator {
-piId: String
+confirm(usage: UsageRecord): void
+decline(usage: UsageRecord): void
}

class StudentResearcher {
-studentId: String
+requestTraining(equipment: Equipment): void
+searchAvailability(equipment: Equipment): List<TimeSlot>
+submitBooking(booking: Booking): void
+checkIn(booking: Booking): void
+checkOut(equipment: Equipment): void
}

class SafetyOfficer {
-officerId: String
+scheduleTraining(training: Training): void
+recordCompletion(attempt: TrainingAttempt): void
}

class Certification {
-certificationId: String
-issueDate: Date
-expirationDate: Date
-status: CertificationStatus
+isValid(): Boolean
+issue(): void
}

class FundingSource {
-fundingId: String
-fundingName: String
-balance: Decimal
-isActive: Boolean
+validateFunding(): Boolean
}

class Equipment {
-equipmentId: String
-equipmentName: String
-isRestricted: Boolean
-availabilityStatus: String
+checkAvailability(start: DateTime, end: DateTime): List<TimeSlot>
+isRestrictedDevice(): Boolean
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

class TimeSlot {
-start: DateTime
-end: DateTime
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

Notification "0..*" -- "1" User : recipient

User <|-- LabManager
User <|-- PrincipalInvestigator
User <|-- StudentResearcher
User <|-- SafetyOfficer

PrincipalInvestigator "1" -- "0..*" StudentResearcher : authorizes use
PrincipalInvestigator "1" -- "0..*" FundingSource : manages
PrincipalInvestigator "1" -- "0..*" UsageRecord : confirms

LabManager "0..1" -- "0..*" Booking : reviews

StudentResearcher "1" -- "0..*" FundingSource : affiliated with
StudentResearcher "1" -- "0..*" Booking : creates
StudentResearcher "1" -- "0..*" Certification : holds
StudentResearcher "1" -- "0..*" Training : requests

SafetyOfficer "1" -- "0..*" Training : manages

Certification "0..*" -- "1" Equipment : valid for
Certification "0..*" -- "1" Training : earned through

Equipment "1" -- "0..*" TimeSlot : availability
Equipment "1" -- "0..*" Training : requires training
Equipment "1" -- "0..*" Booking : reserved by

FundingSource "1" -- "0..*" Booking : funds

Booking "1" -- "0..*" UsageRecord : generates

UsageRecord "1" -- "0..1" Payment : billed through

Training "1" *-- "0..*" TrainingAttempt : contains

@enduml
```

### B.2 Trial 2: UC1, revised prompt

```plantuml
@startuml
title UC1 - Obtain Certification

actor "Student Researcher" as SR
participant "LabEquipmentSystem" as LES
actor "Safety Officer" as SO
participant "Training" as T
participant "TrainingAttempt" as TA
participant "Certification" as C

autonumber

SR -> LES: requestTraining(sr, equipment)
activate LES

LES -> LES: validateResearcher(sr)
note right of LES
  Validate active account
  and PI affiliation
end note

LES -> SO: scheduleTraining(training)
activate SO

SO -> T: schedule()
activate T
T --> SO: training scheduled
deactivate T

SO --> LES: schedule confirmed
deactivate SO

LES --> SR: training schedule
deactivate LES

SR -> SO: Complete training / exam

SO -> TA: recordAttempt()
activate TA
TA --> SO: result
deactivate TA

SO -> SO: recordCompletion(attempt)

alt Exam passed
SO -> LES: issueCertification(sr, training)
activate LES

LES -> C: issue()
activate C
note right of C
  issueDate assigned
  expirationDate assigned
  status = Active
end note

C --> LES: certification issued
deactivate C

LES --> SR: certification active
deactivate LES

else Exam failed
SO -> LES: recordFailedAttempt(attempt)
activate LES

LES -> SO: attempt recorded
deactivate LES

SO -> T: reschedule()
activate T

T --> SO: new training date
deactivate T

SO -> SR: rescheduling available
end

@enduml
```

### B.3 Trial 3: UC2, revised prompt

```plantuml
@startuml
title UC2 - Book Equipment Session

autonumber

actor "Student Researcher" as SR
participant "LabEquipmentSystem" as LES
participant "Equipment" as EQ
participant "Certification" as CERT
participant "FundingSource" as FS
participant "Booking" as BK
actor "Lab Manager" as LM
participant "Notification" as NOTIF

SR -> LES: searchAvailability(equipment)
activate LES
LES -> EQ: checkAvailability(start, end)
activate EQ
EQ --> LES: availableSlots: List<TimeSlot>
deactivate EQ
LES --> SR: availableSlots
deactivate LES

SR -> LES: checkEligibility(sr, equipment)
activate LES
LES -> CERT: isValid()
activate CERT
CERT --> LES: valid
deactivate CERT
LES -> FS: validateFunding()
activate FS
FS --> LES: active
deactivate FS
LES --> SR: eligible
deactivate LES

SR -> LES: submitBooking(booking)
activate LES
LES -> BK: create()
activate BK
BK --> LES: status = Pending
deactivate BK
LES -> EQ: isRestrictedDevice()
activate EQ
EQ --> LES: restricted: Boolean
deactivate EQ

alt Restricted device
LES -> LM: requestApproval(booking)
activate LM

alt Lab Manager approves
LM -> LES: approveBooking(booking)
LES -> BK: approve()
activate BK
BK --> LES: approved
deactivate BK
LES -> BK: confirmBooking()
activate BK
BK --> LES: status = Confirmed
deactivate BK
LES -> NOTIF: sendNotification()
activate NOTIF
NOTIF --> SR: Booking confirmed
deactivate NOTIF

else Lab Manager rejects
LM -> LES: rejectBooking(booking, reason)
LES -> BK: reject(reason)
activate BK
BK --> LES: status = Declined
deactivate BK
LES -> NOTIF: sendNotification()
activate NOTIF
NOTIF -> SR: Booking declined with reason
deactivate NOTIF
end

deactivate LM

else Unrestricted device
LES -> BK: autoApprove()
activate BK
BK --> LES: approved
deactivate BK
LES -> BK: confirmBooking()
activate BK
BK --> LES: status = Confirmed
deactivate BK
LES -> NOTIF: sendNotification()
activate NOTIF
NOTIF -> SR: Booking confirmed
deactivate NOTIF
end

deactivate LES

@enduml
```

### B.4 Trial 4: UC3, revised prompt

```plantuml
@startuml
title UC3 - Check-Out Equipment

actor "Student Researcher" as Student
participant "LabEquipmentSystem" as System
participant "Booking" as Booking
participant "Certification" as Certification
participant "UsageRecord" as UsageRecord
participant "Payment" as Payment
participant "Notification" as Notification
actor "Principal Investigator" as PI

autonumber

Student -> System: checkIn(booking)
activate System

note left of System
  Kiosk / QR / NFC
  Equipment and time request
end note

System -> System: validateBooking(booking)

System -> Certification: isValid()
activate Certification
Certification --> System: valid
deactivate Certification

System -> System: finalizeUsage(booking)

System -> UsageRecord: finalizeUsage()
activate UsageRecord
UsageRecord --> System: usage finalized
deactivate UsageRecord

System -> UsageRecord: computeFees()
activate UsageRecord
UsageRecord --> System: fees and overrun
deactivate UsageRecord

System -> Notification: sendSessionSummary()
activate Notification
Notification -> Student: Session summary
Notification -> PI: Session summary
deactivate Notification

System -> System: sendPaymentRequest(usage)

System -> Payment: createPaymentRequest()
activate Payment
Payment --> System: payment request created
deactivate Payment

System -> Notification: sendNotification()
activate Notification
Notification -> Student: Payment request
Notification -> PI: Payment request
deactivate Notification

deactivate System

alt PI confirms
PI -> System: confirmUsage(usage)
activate System

System -> System: checkOut(equipment)
System --> Student: Checkout approved
deactivate System

Student -> System: Collect equipment
activate System
System --> Student: Equipment checked out
deactivate System

else PI declines
PI -> System: declineUsage(usage)
activate System

System -> Booking: cancel()
activate Booking
Booking --> System: status = Cancelled
deactivate Booking

System -> Booking: releaseSlot()
activate Booking
Booking --> System: slot released
deactivate Booking

System -> Notification: sendNotification()
activate Notification
Notification -> Student: Checkout cancelled
deactivate Notification

deactivate System
end

@enduml
```

### B.5 Trial 5: UC1, revised prompt, 2× image

```plantuml
@startuml
title UC1 - Obtain Certification

autonumber

actor "Student Researcher" as SR
participant "LabEquipmentSystem" as LES
actor "Safety Officer" as SO
participant "Training" as T
participant "TrainingAttempt" as TA
participant "Certification" as C


SR -> LES: requestTraining(sr, equipment)
activate LES

LES -> LES: validateResearcher(sr)
note right of LES
  Validate active account
  and PI affiliation
end note

LES -> SO: scheduleTraining(training)
activate SO

SO -> T: schedule()
activate T
T --> SO: training scheduled
deactivate T

SO --> LES: schedule confirmed
deactivate SO

LES --> SR: training schedule
deactivate LES

SR -> SO: Complete training / exam

SO -> TA: recordAttempt()
activate TA
TA --> SO: result
deactivate TA

SO -> SO: recordCompletion(attempt)

alt Exam passed
SO -> LES: issueCertification(sr, training)
activate LES

LES -> C: issue()
activate C
note right of C
  issueDate assigned
  expirationDate assigned
  status = Active
end note

C --> LES: certification issued
deactivate C

LES --> SR: certification active
deactivate LES

else Exam failed
SO -> LES: recordFailedAttempt(attempt)
activate LES

LES --> SO: attempt recorded
deactivate LES

SO -> T: reschedule()
activate T

T --> SO: new training date
deactivate T

SO -> SR: rescheduling available
end

@enduml
```

### B.6 Trial 6: use case, minimal prompt (identical to A.1 except the skinparam and comment lines)

```plantuml
@startuml
left to right direction

actor "Safety Officer" as SO
actor "Student Researcher" as SR
actor "Lab Manager" as LM
actor "Principal Investigator" as PI

rectangle "Lab Equipment System" {
    usecase "Obtain Certification" as UC1
    usecase "Book Equipment Session" as UC2
    usecase "Check-Out Equipment" as UC3
}

SO -- UC1

SR -- UC1
SR -- UC2
SR -- UC3

LM -- UC2

PI -- UC3

@enduml
```

### B.7 Trial 8: use case, original prompt, degraded image

```plantuml
@startuml
left to right direction

actor "Lab User" as A1
actor "Lab Personnel" as A2
actor "Lab Manager" as A3
actor "Technical Developer" as A4

rectangle "Lab Equipment System" {
    usecase "Add Equipment Details" as UC1
    usecase "Update Equipment" as UC2
    usecase "View Equipment Status" as UC3
    usecase "View Lab Equipment" as UC4
}

A1 -- UC1
A1 -- UC2

A2 -- UC2
A2 -- UC3
A2 -- UC4

A3 -- UC3

A4 -- UC4

@enduml
```

Trial 7 returned the same code as Trial 6, with a title and two `skinparam` lines added (see Figure 35).
