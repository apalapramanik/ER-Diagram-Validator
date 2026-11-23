# CSCE 811 – Homework 2
**Construct varied temporary tables for use in real-time combinatorial query**

| Name | NUID | Email |
|------|------|-------|
| Apala Pramanik | 45836212 | apramanik2@huskers.unl.edu |
| Avhishek Biswas | 49259228 | abiswas3@huskers.unl.edu |

---

### Step 1: Data Generation

To get test data, we started from the example code in the assignment and changed it a little. Our script, data_generate.py, makes a table of 50 students and 20 quizzes. Each student has a score between 0 and 10 on every quiz, picked at random.

We didn't want student IDs like S1, S2, S3, so each student gets a random 5-digit number with an "S" in front, like S44540. The script makes sure no two students get the same ID. The quizzes are just named Q1 through Q20.

The table is saved as raw_score_dataframe.csv. Each row is a student and each column is a quiz, and the student ID is in the first column. You can change the number of students and quizzes when you run the script, so it's easy to make bigger or smaller datasets. We also added a seed option so we could get the same data again when testing:

```
python3 code/data_generate.py --students 50 --quizzes 20 --seed 42 --out data/raw_score_dataframe.csv
```

Figure 1 shows a screenshot of the generated data.

![Generated Data](figures/data.png)

*Figure 1: The generated score table (50 students x 20 quizzes).*

---

### Step 2: Algorithm 1 (Brute Force)

Algorithm 1 is the straightforward approach. It looks at every possible group of 4 quizzes and checks each one against all the students. The code is in alg1.py.

Here's how it works:

1. It reads the score CSV. We don't hard-code M or N; the program gets them from the size of the table it reads in.
2. It goes through every group of 4 quizzes using Python's itertools.combinations. This gives each group only once and always in increasing order (Q1,Q2,Q3,Q4 but never Q2,Q1,Q3,Q4), so we don't get repeated results.
3. For each group, it goes through every student and counts how many scored at least R on all four quizzes.
4. If that count is at least P, the group gets saved.
5. At the end it writes all the saved groups to the output file with the header Qi,Qj,Qk,Ql,count, and prints the running time in the terminal.

P and R are passed in when you run the program, so they can be changed without touching the code. The number of quizzes to pick is 4 by default, but it can also be changed with the -k option. The running time covers the search and writing the output file, but not reading the CSV.

To run it:

```
python3 code/alg1.py data/raw_score_dataframe.csv -P 3 -R 8 --out data/alg1_output.csv
```

You can also pick a different output file name with --out (the default is alg1_output.csv).

**Test case: P = 3, R = 8**

We first tried P = 5 and R = 8, but no group of quizzes passed. That makes sense for random data: a student has about a 3 in 11 chance of scoring 8 or more on one quiz, so getting it on all four quizzes is rare. With only 50 students, the best groups only had 3 students who did it. So we lowered P to 3.

The terminal output was:

```
Loaded 50 students x 20 quizzes from raw_score_dataframe.csv
P = 3, R = 8, k = 4
Found 10 combinations, saved to alg1_output.csv
Algorithm 1 running time: 0.0473 seconds
```

Algorithm 1 checked all 4,845 possible groups of 4 quizzes and found 10 that passed, in about 0.047 seconds. Figure 2 shows the output file.

![Algorithm 1 Output](figures/alg1_output.png)

*Figure 2: Output file from Algorithm 1 for P = 3, R = 8.*

### Step 2: Algorithm 2 (Step-wise Filtering)

Algorithm 2 builds the answer up one quiz at a time instead of checking every group of 4 from scratch. The code is in alg2.py.

**The idea is** : if fewer than P students scored at least R on a pair of quizzes, then adding more quizzes to that pair can only make the number smaller, never bigger. So once a combination fails, we can throw it away along with every larger group that would have included it.

Here's how it works:

1. **Level 1, (Qi, count):** For each quiz, we make a list of the students who scored at least R on it. Any quiz with fewer than P students on its list is dropped right away.
2. **Level 2, (Qi, Qj, count):** For each quiz that survived, we pair it with every surviving quiz that comes after it. The students who passed both quizzes are the ones that show up on both lists, so we just take the overlap of the two student lists. Pairs with fewer than P students are dropped.
3. **Level 3, (Qi, Qj, Qk, count):** Each surviving pair is extended by one more quiz in the same way, by taking the overlap of the pair's student list and the new quiz's list.
4. **Level 4, (Qi, Qj, Qk, Ql, count):** Same again. Whatever survives this level is the final answer.

We only ever add a quiz that comes after the last one in the group, so the combinations always stay in increasing order and nothing gets repeated. The student lists are stored as Python sets, which makes finding the overlap quick. All the in-between tables stay in memory, and only the final table is written to the output file, in the same Qi,Qj,Qk,Ql,count format as Algorithm 1. Like Algorithm 1, P and R are inputs and the number of quizzes can be changed with -k.

This is the main part of the code from alg2.py:

```python
def algorithm2(df, P, R, k=4, verbose=False):
    quiz_ids = list(df.columns)
    scores = df.values.tolist()  # M x N matrix as plain Python lists
    M, N = df.shape

    # Level 1: (Qi, students) table - keep quizzes with >= P passing students
    single = {}
    for q in range(N):
        students = {s for s in range(M) if scores[s][q] >= R}
        if len(students) >= P:
            single[q] = students
    table = {(q,): students for q, students in single.items()}

    # Levels 2..k: extend every kept combination by one quiz with a higher index
    # (keeps combinations in increasing order, so no redundant results)
    for level in range(2, k + 1):
        next_table = {}
        for combo, students in table.items():
            for q in single:
                if q <= combo[-1]:
                    continue
                common = students & single[q]
                if len(common) >= P:
                    next_table[combo + (q,)] = common
        table = next_table

    results = [tuple(quiz_ids[q] for q in combo) + (len(students),)
               for combo, students in sorted(table.items())]
    return results
```

To run it:

```
python3 code/alg2.py data/raw_score_dataframe.csv -P 3 -R 8 --out data/alg2_output.csv
```

**Test case: P = 3, R = 8**

We used the same test case as Algorithm 1 so the two could be compared directly. The terminal output was:

```
Loaded 50 students x 20 quizzes from raw_score_dataframe.csv
P = 3, R = 8, k = 4
  level 1: 20 combinations kept
  level 2: 145 combinations kept
  level 3: 94 combinations kept
  level 4: 10 combinations kept
Found 10 combinations, saved to alg2_output.csv
Algorithm 2 running time: 0.0008 seconds
```

All 20 quizzes made it through level 1, but only 145 of the 190 possible pairs made it through level 2. By level 3, only 94 groups of three were left to extend, instead of all 1,140. Algorithm 2 found the same 10 combinations as Algorithm 1 (Figure 3), in about 0.0008 seconds compared with 0.047 seconds for Algorithm 1.

![Algorithm 2 Output](figures/alg2_output.png)

*Figure 3: Output file from Algorithm 2 for P = 3, R = 8.*

---

### Step 3: Testing

**How to run the programs**

All the code is in the code folder, and the data and output files are in the data folder. The commands below are run from the main homework folder. Both programs take the score CSV file and the two thresholds, P and R:

```
python3 code/alg1.py data/raw_score_dataframe.csv -P 3 -R 8 --out data/alg1_output.csv
python3 code/alg2.py data/raw_score_dataframe.csv -P 3 -R 8 --out data/alg2_output.csv
```

- -P is the minimum number of students (count >= P)
- -R is the minimum score (score >= R)
- -k is how many quizzes to pick (4 if you leave it out)
- --out changes the output file name (if you leave it out, alg1_output.csv or alg2_output.csv is saved in the folder you run the command from)

Each program prints the running time in the terminal once it finishes. Algorithm 2 also prints how many combinations were kept at each level.

**Test cases**

Our main test case was P = 3, R = 8, shown above for each algorithm. We also ran a couple of looser thresholds that let a lot more combinations through. Every test used the same 50 x 20 dataset. We ran each one 5 times and took the average running time:

| P | R | Combinations found | Algorithm 1 (s) | Algorithm 2 (s) |
|---|---|---|---|---|
| 3 | 8 | 10 | 0.0458 | 0.0007 |
| 5 | 5 | 2,348 | 0.0565 | 0.0054 |
| 10 | 3 | 4,461 | 0.0630 | 0.0088 |

In every case, both algorithms produced exactly the same output file. We compared the files line by line to check this, and we also checked a few other settings (including picking 3 and 5 quizzes instead of 4), and they matched every time.

Algorithm 2 was faster in all three tests. The biggest gap was with P = 3 and R = 8, where it was about 65 times faster, since strict thresholds let it throw out a lot of combinations early. When the thresholds are loose, most combinations pass anyway, so there's less to throw out. Algorithm 2 was still about 7 to 10 times faster there, mainly because it counts students by overlapping sets instead of checking every student for every group.


**Testing every possible (P, R)**

To be thorough, we also tested every possible pair of thresholds on our dataset. With 50 students and scores from 0 to 10, P can be anything from 0 to 50 and R anything from 0 to 10, which gives 51 x 11 = 561 cases. We wrote a script, test.py, that runs both algorithms on every case, times each one (averaged over 3 runs), and checks that the two outputs match:

```
python3 code/test.py data/raw_score_dataframe.csv --out data/test_results.csv
```

It saves everything to test_results.csv, with one row per (P, R) pair showing the number of combinations found, both running times, and whether the outputs matched. **Both algorithms gave the same answer in all 561 cases.**

*Number of combinations found.* The table below shows how many of the 4,845 possible groups of 4 quizzes passed for each P (rows) and R (columns). For P = 43 and higher, every row looks the same, so we merged them into one.

| P \ R | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **0** | 4,845 | 4,845 | 4,845 | 4,845 | 4,845 | 4,845 | 4,845 | 4,845 | 4,845 | 4,845 | 4,845 |
| **1** | 4,845 | 4,845 | 4,845 | 4,845 | 4,843 | 4,799 | 4,249 | 2,850 | 1,037 | 135 | 11 |
| **2** | 4,845 | 4,845 | 4,845 | 4,845 | 4,829 | 4,583 | 2,916 | 991 | 146 | 2 | 0 |
| **3** | 4,845 | 4,845 | 4,845 | 4,845 | 4,808 | 4,054 | 1,473 | 227 | 10 | 0 | 0 |
| **4** | 4,845 | 4,845 | 4,845 | 4,845 | 4,719 | 3,243 | 566 | 28 | 0 | 0 | 0 |
| **5** | 4,845 | 4,845 | 4,845 | 4,842 | 4,530 | 2,348 | 176 | 3 | 0 | 0 | 0 |
| **6** | 4,845 | 4,845 | 4,845 | 4,831 | 4,193 | 1,503 | 39 | 0 | 0 | 0 | 0 |
| **7** | 4,845 | 4,845 | 4,845 | 4,808 | 3,667 | 864 | 6 | 0 | 0 | 0 | 0 |
| **8** | 4,845 | 4,845 | 4,845 | 4,754 | 3,021 | 429 | 0 | 0 | 0 | 0 | 0 |
| **9** | 4,845 | 4,845 | 4,845 | 4,643 | 2,213 | 207 | 0 | 0 | 0 | 0 | 0 |
| **10** | 4,845 | 4,845 | 4,845 | 4,461 | 1,489 | 88 | 0 | 0 | 0 | 0 | 0 |
| **11** | 4,845 | 4,845 | 4,842 | 4,126 | 938 | 36 | 0 | 0 | 0 | 0 | 0 |
| **12** | 4,845 | 4,845 | 4,832 | 3,694 | 558 | 7 | 0 | 0 | 0 | 0 | 0 |
| **13** | 4,845 | 4,845 | 4,813 | 3,139 | 298 | 1 | 0 | 0 | 0 | 0 | 0 |
| **14** | 4,845 | 4,845 | 4,761 | 2,517 | 136 | 1 | 0 | 0 | 0 | 0 | 0 |
| **15** | 4,845 | 4,845 | 4,661 | 1,909 | 56 | 0 | 0 | 0 | 0 | 0 | 0 |
| **16** | 4,845 | 4,845 | 4,445 | 1,349 | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| **17** | 4,845 | 4,845 | 4,140 | 913 | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| **18** | 4,845 | 4,845 | 3,742 | 587 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **19** | 4,845 | 4,845 | 3,277 | 347 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **20** | 4,845 | 4,845 | 2,833 | 199 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **21** | 4,845 | 4,845 | 2,281 | 83 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **22** | 4,845 | 4,845 | 1,812 | 34 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **23** | 4,845 | 4,845 | 1,373 | 17 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **24** | 4,845 | 4,845 | 961 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **25** | 4,845 | 4,845 | 657 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **26** | 4,845 | 4,845 | 422 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **27** | 4,845 | 4,845 | 255 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **28** | 4,845 | 4,843 | 124 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **29** | 4,845 | 4,836 | 54 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **30** | 4,845 | 4,801 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **31** | 4,845 | 4,721 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **32** | 4,845 | 4,543 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **33** | 4,845 | 4,226 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **34** | 4,845 | 3,873 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **35** | 4,845 | 3,224 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **36** | 4,845 | 2,504 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **37** | 4,845 | 1,795 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **38** | 4,845 | 1,193 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **39** | 4,845 | 684 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **40** | 4,845 | 270 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **41** | 4,845 | 60 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **42** | 4,845 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **43–50** | 4,845 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

A few things stand out:

- P = 0 lets every combination through, since any group trivially has at least 0 students.
- R = 0 also lets every combination through, since every score is at least 0 and so every student counts.
- Raising either P or R makes the number drop, and it drops faster as R goes up. For R = 10, only P = 1 gives any results (11 combinations). For R = 1, P can go all the way to 42.
- The highest count any group reached for each R is the largest P that still has results (the "P values with results" column below).

*Running times.* Showing both times for all 561 cases would take up too much space, so the table below gives the average for each R across all values of P. The full list is in test_results.csv.

| R | P values with results | Alg 1 avg (s) | Alg 2 avg (s) | Alg 2 max (s) | Speed-up |
|---|---|---|---|---|---|
| 0 | 0–50 | 0.0815 | 0.0098 | 0.0123 | 8x |
| 1 | 0–42 | 0.0746 | 0.0080 | 0.0126 | 9x |
| 2 | 0–31 | 0.0660 | 0.0053 | 0.0129 | 13x |
| 3 | 0–24 | 0.0621 | 0.0035 | 0.0112 | 18x |
| 4 | 0–19 | 0.0580 | 0.0023 | 0.0098 | 26x |
| 5 | 0–14 | 0.0546 | 0.0013 | 0.0088 | 41x |
| 6 | 0–7 | 0.0513 | 0.0007 | 0.0083 | 69x |
| 7 | 0–5 | 0.0490 | 0.0006 | 0.0078 | 83x |
| 8 | 0–3 | 0.0463 | 0.0003 | 0.0055 | 146x |
| 9 | 0–2 | 0.0442 | 0.0003 | 0.0071 | 151x |
| 10 | 0–1 | 0.0433 | 0.0003 | 0.0073 | 154x |
| **All** | | 0.0573 | 0.0030 | 0.0129 | 19x |

Algorithm 1's time barely changes from case to case, staying between about 0.04 and 0.08 seconds, because it always checks all 4,845 groups against all 50 students no matter what P and R are. Algorithm 2 was faster in all 561 cases, and how much faster depends on how strict the thresholds are. When R is high, few students pass each quiz, so most quizzes and pairs get dropped early and Algorithm 2 hardly has anything left to do (about 150 times faster). When R is low, almost every combination passes, so there's nothing to throw out. Even then it was still about 8 times faster, because overlapping student sets is quicker than checking each student one at a time. Algorithm 2's slowest cases (around 0.012 seconds) were the ones where almost every combination passes, such as low R or P = 0, because then it has to keep and extend nearly everything at every level.

---

### Step 4: Comparing

We already saw in Step 3 that Algorithm 2 was faster in every one of the 561 test cases. In this step we explain why, first by looking at what each algorithm actually does and then with a Big-O analysis.

Throughout this section, M is the number of students, N is the number of quizzes, and k is the number of quizzes we pick (k = 4 here).

**Why Algorithm 2 is faster**

There are three main reasons.

*1. It throws away combinations that can't work.* The key fact behind Algorithm 2 is that adding a quiz to a group can never increase the number of students who passed. A student who passed Q1, Q2 and Q3 might fail Q4, but a student who failed Q1 will still have failed it after we add Q4. So if a pair like (Q1, Q2) already has fewer than P students, every group of 4 that includes both Q1 and Q2 will too, and we don't need to check any of them. Algorithm 1 has no way of knowing this. It checks all 4,845 groups every time, even when most of them have no chance.

You can see this in our main test case (P = 3, R = 8). Algorithm 2 only had to build 10 groups of 4 at the end, but more importantly it only tried 439 candidates at level 4 instead of 4,845, because most of the pairs and triples had already been ruled out.

*2. It reuses work instead of starting over.* Algorithm 1 treats every group of 4 separately. To check (Q1, Q2, Q3, Q4), then (Q1, Q2, Q3, Q5), then (Q1, Q2, Q3, Q6), it goes through all 50 students and looks at Q1, Q2 and Q3 again every single time. Algorithm 2 figures out who passed Q1, Q2 and Q3 once, saves that list, and then just compares it with the list for Q4, Q5, Q6 and so on. The work for the first three quizzes is done once and shared by all the groups that start with them.

*3. Each check is cheaper.* Algorithm 1 counts students one by one: for each student it looks at up to 4 scores. Algorithm 2 compares whole student lists at once, and it only looks at students who are still in the running. For P = 3, R = 8, each quiz only had about 14 students scoring 8 or more (out of 50), and the lists get even shorter at each level. Python's set intersection is also written in C, so it's much faster than a loop written in Python. This is why Algorithm 2 was still about 8 times faster in the case P = 0, R = 0, where nothing gets thrown out: there it actually did 6,175 set overlaps (more than the 4,845 groups Algorithm 1 checked), but each one was much cheaper.

The table below shows how much work Algorithm 2 did for three of our test cases, compared with the 4,845 groups × 50 students that Algorithm 1 always goes through:

| P | R | Level 2 checks | Level 3 checks | Level 4 checks | Total | Algorithm 1 |
|---|---|---|---|---|---|---|
| 3 | 8 | 190 | 926 | 439 | 1,555 | 4,845 |
| 5 | 5 | 190 | 1,140 | 4,637 | 5,967 | 4,845 |
| 0 | 0 | 190 | 1,140 | 4,845 | 6,175 | 4,845 |

With strict thresholds, Algorithm 2 does far fewer checks. With loose thresholds, it does a few more, but each one is much cheaper.

**Big-O analysis**

*Algorithm 1.* There are C(N, k) groups of k quizzes. For each one, it goes through all M students and looks at up to k scores per student. So the running time is

O(C(N, k) · M · k)

For k = 4, C(N, 4) = N(N-1)(N-2)(N-3)/24, which grows like N⁴, so this is **O(N⁴ · M)**. This doesn't depend on P or R at all, which matches what we saw in Step 3: Algorithm 1's time stayed about the same no matter which thresholds we used. Besides the output, it only needs a constant amount of extra memory.

*Algorithm 2.* Level 1 goes through every score once, which takes O(N · M). After that, at each level l, every combination that survived level l − 1 is extended by up to N quizzes, and each extension is one set overlap. An overlap takes time proportional to the size of the smaller set, which is at most M. If T(l) is the number of combinations that survive level l, the total time is

O(N · M + (T(1) + T(2) + ... + T(k−1)) · N · M)

The running time depends on how many combinations survive, which depends on P and R.

- **Worst case:** if nothing is thrown out (for example P = 0), T(l) = C(N, l) and the total works out to O(C(N, k) · M), which is **O(N⁴ · M)** for k = 4. This is the same order as Algorithm 1, so in the worst case Algorithm 2 is no better in Big-O terms. It is only faster by a constant factor, from the reused work and cheaper overlaps.
- **Typical case:** with random scores, a student passes one quiz with probability p = (11 − R)/11, so a student list for l quizzes has about M · pˡ students in it. Both the number of surviving combinations and the size of their lists shrink quickly as l grows. For strict thresholds, most combinations are gone after level 1 or 2, and the time gets close to the O(N · M) needed just to read the data.

*Memory.* Algorithm 2 pays for its speed with memory. It has to keep a student list for every surviving combination at the current level. In the worst case, when nothing is thrown out, the last level holds C(N, 4) lists of up to M students each, which is O(N⁴ · M). Algorithm 1 doesn't store anything except the results. For our data size this doesn't matter, but for very large N and M it could.

**Summary**

| | Algorithm 1 | Algorithm 2 |
|---|---|---|
| Worst-case time | O(N⁴ · M) | O(N⁴ · M) |
| Best-case time | O(N⁴ · M) | O(N · M) |
| Depends on P and R? | No | Yes, faster when thresholds are strict |
| Extra memory | O(1) | O(N⁴ · M) in the worst case |

Algorithm 1 always does the same amount of work. Algorithm 2 does the same order of work in the worst case, but in practice it avoids most of it by dropping combinations as soon as they fail and by reusing the student lists it has already built. The stricter the thresholds, the bigger its advantage. In our tests it ranged from about 8 times faster up to about 150 times faster.

---

### Step 5: Exploring with AI Models

For this step we asked two AI models the same question about how to design an efficient algorithm for this task: **ChatGPT** and **Claude Sonnet**, the second AI model required for CSCE 811. We sent the exact same prompt to both, each in a new chat, on September 29, 2026.

**Models and versions**

| | ChatGPT | Claude |
|---|---|---|
| Model | GPT-5.6 Luna | Claude Sonnet 5.5 |
| Where | chatgpt.com (default model, "Think" mode off) | claude.ai (effort set to Medium) |

The versions are shown in Figures 4 and 5.

![ChatGPT version](figures/chatgpt_version.png)

*Figure 4: ChatGPT showing that the answer came from GPT-5.6 Luna.*

![Claude version](figures/claude_version.png)

*Figure 5: Claude showing the Sonnet 5.5 model selected.*

**Prompt (same for both models)**

> I have a CSV score table with M students (rows) and N quizzes (columns); each score is an integer from 0 to 10. A teacher wants to pick 4 quizzes such that at least P students scored R or higher on all four of them. The program must print every such combination of 4 quizzes exactly once (no permutations of the same set), along with the number of students who meet the criterion, and report its running time. P and R are user-supplied thresholds, and no database system may be used. What strategies would you use to design an efficient algorithm for this task? Please compare a brute-force approach that checks every combination with a step-wise filtering approach that builds temporary tables (Qi, count) -> (Qi, Qj, count) -> ... -> (Qi, Qj, Qk, Ql, count), and give the time complexity of each.

#### 5.1 ChatGPT (GPT-5.6 Luna)

ChatGPT's full answer is shown in Figures 6 to 11. It was long, split into 11 numbered sections, and written with a lot of math notation. It turned each score into a 0/1 value (1 if the student scored at least R), analyzed brute force at O(M·N⁴), then went through the step-wise approach one level at a time. It gave a data-dependent running time for it, explained the worst case, and ended with pseudocode for what it would actually implement.

![ChatGPT response part 1](figures/chatgpt_response_1.png)
![ChatGPT response part 2](figures/chatgpt_response_2.png)
![ChatGPT response part 3](figures/chatgpt_response_3.png)
![ChatGPT response part 4](figures/chatgpt_response_4.png)
![ChatGPT response part 5](figures/chatgpt_response_5.png)
![ChatGPT response part 6](figures/chatgpt_response_6.png)

*Figures 6–11: ChatGPT's full response, from top to bottom.*

**Which ChatGPT suggestions make sense to us**

- *Only generate quizzes in increasing order (i < j < k < l).* This is exactly how both of our algorithms avoid repeated combinations like (Q2, Q1, Q3, Q4).
- *Drop a combination as soon as its count falls below P.* ChatGPT explained that adding a quiz can only shrink the set of passing students, so once a group fails, every bigger group containing it fails too. This is the same idea Algorithm 2 is built on (Step 4, reason 1).
- *Keep the set of passing students, not a big table of every student.* ChatGPT warned against building a full "Qi | Qj | Qk | Ql | student" table and suggested storing the set of students for each combination and intersecting it with the next quiz's set. This is what our Algorithm 2 does with Python sets.
- *Same worst case for both algorithms.* ChatGPT said both algorithms are O(M·N⁴) in the worst case, and that step-wise filtering only helps because of pruning. This matches our own Big-O analysis in Step 4 and the test results in Step 3, where Algorithm 2's advantage was smallest when almost nothing was pruned.
- *Its step-wise running time, O(MN + M·C(N₁,2) + M·N₂·N₁ + M·N₃·N₁),* where N₁, N₂ and N₃ are the numbers of surviving quizzes, pairs and triples. This is basically the same as our formula in Step 4, just written level by level.
- *Use bitsets.* ChatGPT suggested storing each quiz's passing students as a string of bits (one bit per student), so an intersection becomes a bitwise AND and the count becomes a popcount. This makes sense, and it would speed up both algorithms by working on many students at once. We did not use it, because Python sets were already fast enough for our data sizes, but it would be the first thing to try for much larger M.
- *It is the same problem as frequent itemset mining.* ChatGPT pointed out that if students are "transactions" and quizzes are "items", then P is the minimum support and our Algorithm 2 is essentially the Apriori algorithm from data mining. We found this a helpful way to see that our approach is a well-known technique.

#### 5.2 Claude (Claude Sonnet 5.5)

Claude's full answer is shown in Figures 12 and 13. It was much shorter. It started with a one-line answer (use step-wise filtering), then covered brute force, the step-wise approach, a list of practical tips, and a comparison table.

![Claude response part 1](figures/claude_response_1.png)
![Claude response part 2](figures/claude_response_2.png)

*Figures 12–13: Claude Sonnet's full response, from top to bottom.*

**Which Claude suggestions make sense to us**

- *Increasing index order, and pruning on P at every level.* Same as ChatGPT, and the same as what our Algorithm 2 already does.
- *Store the student list with each combination, so the next level only intersects one previous list with one quiz's list.* This is exactly the "reuse work instead of starting over" point in our Step 4 (reason 2).
- *Worst case O(N⁴·M) for both; the step-wise version needs more memory.* Claude also said the extra memory is "the price paid". This matches our summary table in Step 4, where Algorithm 1 uses O(1) extra memory and Algorithm 2 can use much more.
- *Check that (i,k) and (j,k) are also in the level-2 table before extending (i,j) with k.* This is a suggestion we had not thought of. If the pair (Q1, Q5) was already dropped, then the triple (Q1, Q2, Q5) can't pass either, so there's no need to intersect sets for it. Our Algorithm 2 only checks that each single quiz survived level 1, so adding this check would skip even more work.
- *Drop students who scored at least R on fewer than 4 quizzes.* Such a student can never be counted in any group of 4, so removing them at the start makes every student list shorter. This also makes sense and would be easy to add.
- *Time only the search with a monotonic clock, and report load time separately.* We already do this. Both programs use time.perf_counter() and do not count the time spent reading the CSV.
- *Use bitsets and popcount.* This is the same suggestion as ChatGPT's.

#### 5.3 Comparing the two AI models

Both models reached the same main conclusions, and those conclusions match our own design and results:

- Both said to enumerate quizzes in increasing order so each combination appears only once.
- Both explained that the step-wise approach works because a group's count can only go down as quizzes are added.
- Both said the two algorithms have the same O(M·N⁴) worst case, and that step-wise filtering is faster in practice because of pruning.
- Both suggested bitsets and popcount as a further speed-up.

The main differences were in length, style, and what extra ideas each one added:

| | ChatGPT (GPT-5.6 Luna) | Claude (Sonnet 5.5) |
|---|---|---|
| Length and style | Very long (11 sections), heavy math notation, derivations step by step | Short, gives the answer first, then brief explanations |
| Pseudocode | Yes, for both brute force and the final bitset version | No code, but offered to write it |
| Complexity analysis | Detailed, including the data-dependent formula with binomial terms | Same results, stated more briefly |
| Unique ideas | Link to frequent itemset mining and the Apriori algorithm | Extra check that sub-pairs survived; dropping students who pass fewer than 4 quizzes; advice on timing |
| Comparison table | Includes bitset versions of both approaches | Includes extra memory and how hard each is to code |
| Mistakes we noticed | None found | None found |

ChatGPT's answer was more like a lecture. It is better for understanding *why* the step-wise approach works, and its analysis would fit well in a report. Claude's answer was more like advice from someone who has written this kind of code before. It was quicker to read, and it gave two concrete optimizations (the sub-pair check and removing students) that ChatGPT did not mention and that we could add directly to Algorithm 2.

#### 5.4 Conclusion

Both AI models agree with our choice: **step-wise filtering (Algorithm 2) is the method we prefer**. It gives exactly the same results as brute force, it is never worse in Big-O terms, and in our tests it was 8 to 150 times faster, because it throws away combinations that can't work and reuses the student lists it has already built. The one cost is extra memory, which did not matter for our data sizes.

Between the two AI models, we found Claude Sonnet's answer more useful for improving our code, since it was short and gave practical suggestions we could apply right away. ChatGPT's answer was more useful for the analysis, since it explained the theory more fully and connected our method to the Apriori algorithm. If we want to extend this submission, we would add Claude's sub-pair check and student filtering, and ChatGPT's and Claude's shared bitset idea, to Algorithm 2.
