import csv
import sys


def main():

    # Check for correct command-line usage
    if len(sys.argv) != 3:
        print("Usage: python dna.py database.csv sequence.txt")
        sys.exit(1)

    # Read database file into a list of dictionaries
    with open(sys.argv[1]) as database_file:
        reader = csv.DictReader(database_file)
        people = list(reader)
        strs = reader.fieldnames[1:]

    # Read DNA sequence file
    with open(sys.argv[2]) as sequence_file:
        sequence = sequence_file.read().strip()

    # Find the longest consecutive run of each STR
    str_counts = {}

    for subsequence in strs:
        str_counts[subsequence] = longest_match(sequence, subsequence)

    # Check each person's STR profile
    for person in people:
        matches = True

        for subsequence in strs:
            if int(person[subsequence]) != str_counts[subsequence]:
                matches = False
                break

        if matches:
            print(person["name"])
            return

    print("No match")


def longest_match(sequence, subsequence):
    """Returns length of longest run of subsequence in sequence."""

    # Initialize variables
    longest_run = 0
    subsequence_length = len(subsequence)
    sequence_length = len(sequence)

    # Check each character in sequence for consecutive runs
    for i in range(sequence_length):

        count = 0

        while True:
            start = i + count * subsequence_length
            end = start + subsequence_length

            if sequence[start:end] == subsequence:
                count += 1
            else:
                break

        longest_run = max(longest_run, count)

    return longest_run


main()
