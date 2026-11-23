import argparse
import os
import tempfile
import time

from alg1 import algorithm1, load_scores, write_results
from alg2 import algorithm2


def timed_run(algorithm, df, P, R, k, out_file, repeats):
    # Time the search plus writing the output file, same as alg1.py / alg2.py.
    # Returns the results and the average running time over all repeats.
    total = 0.0
    for _ in range(repeats):
        start = time.perf_counter()
        results = algorithm(df, P, R, k)
        write_results(results, out_file, k)
        total += time.perf_counter() - start
    return results, total / repeats


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Run both algorithms for every (P, R) pair.')
    parser.add_argument('csv_file', help='input score csv (students x quizzes)')
    parser.add_argument('-k', type=int, default=4, help='number of quizzes to pick (default 4)')
    parser.add_argument('--repeats', type=int, default=3, help='runs per case to average (default 3)')
    parser.add_argument('--out', default='test_results.csv', help='summary csv file')
    args = parser.parse_args()

    df = load_scores(args.csv_file)
    M, N = df.shape
    max_score = int(df.values.max())
    print('Loaded {} students x {} quizzes from {}'.format(M, N, args.csv_file))
    print('Testing P = 0..{}, R = 0..{}, k = {}'.format(M, max_score, args.k))

    rows = []
    mismatches = 0
    tmp_dir = tempfile.mkdtemp()
    out1 = os.path.join(tmp_dir, 'alg1.csv')
    out2 = os.path.join(tmp_dir, 'alg2.csv')

    for R in range(0, max_score + 1):
        for P in range(0, M + 1):
            res1, t1 = timed_run(algorithm1, df, P, R, args.k, out1, args.repeats)
            res2, t2 = timed_run(algorithm2, df, P, R, args.k, out2, args.repeats)
            same = res1 == res2
            if not same:
                mismatches += 1
                print('  MISMATCH at P = {}, R = {}'.format(P, R))
            rows.append((P, R, len(res1), t1, t2, same))
        print('  R = {} done'.format(R))

    with open(args.out, 'w') as f:
        f.write('P,R,combinations,alg1_time,alg2_time,same_output\n')
        for P, R, count, t1, t2, same in rows:
            f.write('{},{},{},{:.6f},{:.6f},{}\n'.format(P, R, count, t1, t2, same))

    print('Tested {} (P, R) cases, {} mismatches'.format(len(rows), mismatches))
    print('Summary saved to {}'.format(args.out))
