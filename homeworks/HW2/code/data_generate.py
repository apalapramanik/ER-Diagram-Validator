import argparse

import numpy as np
import pandas as pd


def generate_data(num_rows=50, num_columns=20, seed=None):
    rng = np.random.default_rng(seed)

    # Generate random values between 0 and 10
    random_values = rng.integers(0, 11, size=(num_rows, num_columns))

    # Create a dataframe
    df = pd.DataFrame(random_values)

    # Add column names (quiz IDs)
    df.columns = ['Q{}'.format(i) for i in range(1, num_columns + 1)]

    # Add row names (random, unique 5-digit student IDs)
    student_ids = rng.choice(np.arange(10000, 100000), size=num_rows, replace=False)
    df.index = ['S{}'.format(sid) for sid in student_ids]
    df.index.name = 'StudentID'

    return df


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Generate a random student-quiz score table.')
    parser.add_argument('--students', type=int, default=50, help='number of students (M rows)')
    parser.add_argument('--quizzes', type=int, default=20, help='number of quizzes (N columns)')
    parser.add_argument('--seed', type=int, default=None, help='random seed for reproducibility')
    parser.add_argument('--out', default='raw_score_dataframe.csv', help='output csv file')
    args = parser.parse_args()

    df = generate_data(args.students, args.quizzes, args.seed)
    df.to_csv(args.out, sep=",", index=True, header=True)

    print(df)
    print('\nSaved {} students x {} quizzes to {}'.format(args.students, args.quizzes, args.out))
