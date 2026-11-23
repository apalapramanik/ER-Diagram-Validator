import argparse
import time
from itertools import combinations

import pandas as pd


def load_scores(csv_file):
    # Rows are students (first column is the student ID), columns are quizzes
    df = pd.read_csv(csv_file, index_col=0)
    return df


def algorithm1(df, P, R, k=4):
    """Brute force: check every combination of k quizzes.

    For each combination, count the students who scored >= R on all k quizzes,
    and keep the combination if that count is >= P.
    """
    quiz_ids = list(df.columns)
    scores = df.values.tolist()  # M x N matrix as plain Python lists
    M, N = df.shape

    results = []
    # combinations() gives each set of k quizzes once, in increasing order,
    # so there are no redundant results like (Q2,Q1,Q3,Q4)
    for combo in combinations(range(N), k):
        count = 0
        for s in range(M):
            if all(scores[s][q] >= R for q in combo):
                count += 1
        if count >= P:
            results.append(tuple(quiz_ids[q] for q in combo) + (count,))

    return results


def write_results(results, out_file, k=4):
    if k == 4:
        header = ['Qi', 'Qj', 'Qk', 'Ql', 'count']
    else:
        header = ['Q{}'.format(i) for i in range(1, k + 1)] + ['count']

    with open(out_file, 'w') as f:
        f.write(','.join(header) + '\n')
        for row in results:
            f.write(','.join(str(x) for x in row) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Algorithm 1: enumerate all quiz combinations.')
    parser.add_argument('csv_file', help='input score csv (students x quizzes)')
    parser.add_argument('-P', type=int, required=True, help='minimum number of students (count >= P)')
    parser.add_argument('-R', type=int, required=True, help='minimum score (score >= R)')
    parser.add_argument('-k', type=int, default=4, help='number of quizzes to pick (default 4)')
    parser.add_argument('--out', default='alg1_output.csv', help='output csv file')
    args = parser.parse_args()

    df = load_scores(args.csv_file)
    M, N = df.shape
    print('Loaded {} students x {} quizzes from {}'.format(M, N, args.csv_file))
    print('P = {}, R = {}, k = {}'.format(args.P, args.R, args.k))

    start = time.perf_counter()
    results = algorithm1(df, args.P, args.R, args.k)
    write_results(results, args.out, args.k)
    elapsed = time.perf_counter() - start

    print('Found {} combinations, saved to {}'.format(len(results), args.out))
    print('Algorithm 1 running time: {:.4f} seconds'.format(elapsed))
