import argparse
import time

from alg1 import load_scores, write_results


def algorithm2(df, P, R, k=4, verbose=False):
    """Step-wise filtering: build (Qi,count) -> (Qi,Qj,count) -> ... -> k quizzes.

    Each temporary table maps a combination of quizzes to the set of students
    who scored >= R on all of them. Only combinations with >= P students are
    kept, because adding another quiz can never increase the count.
    """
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
    if verbose:
        print('  level 1: {} combinations kept'.format(len(table)))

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
        if verbose:
            print('  level {}: {} combinations kept'.format(level, len(table)))

    results = [tuple(quiz_ids[q] for q in combo) + (len(students),)
               for combo, students in sorted(table.items())]
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Algorithm 2: step-wise filtering of quiz combinations.')
    parser.add_argument('csv_file', help='input score csv (students x quizzes)')
    parser.add_argument('-P', type=int, required=True, help='minimum number of students (count >= P)')
    parser.add_argument('-R', type=int, required=True, help='minimum score (score >= R)')
    parser.add_argument('-k', type=int, default=4, help='number of quizzes to pick (default 4)')
    parser.add_argument('--out', default='alg2_output.csv', help='output csv file')
    args = parser.parse_args()

    df = load_scores(args.csv_file)
    M, N = df.shape
    print('Loaded {} students x {} quizzes from {}'.format(M, N, args.csv_file))
    print('P = {}, R = {}, k = {}'.format(args.P, args.R, args.k))

    start = time.perf_counter()
    results = algorithm2(df, args.P, args.R, args.k, verbose=True)
    write_results(results, args.out, args.k)
    elapsed = time.perf_counter() - start

    print('Found {} combinations, saved to {}'.format(len(results), args.out))
    print('Algorithm 2 running time: {:.4f} seconds'.format(elapsed))
