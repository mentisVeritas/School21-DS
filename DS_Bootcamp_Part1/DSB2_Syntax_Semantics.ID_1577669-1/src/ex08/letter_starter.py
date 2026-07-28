import sys


def letter_starter():
    args = sys.argv
    if len(args) != 2:
        return
    email = args[1]
    with open('employees.tsv', 'r') as f:
        lines = f.readlines()
    header = lines[0]
    name_found = None
    for line in lines[1:]:
        parts = line.strip().split('\t')
        if len(parts) >= 3 and parts[2] == email:
            name_found = parts[0]
            break
    if name_found is None:
        return
    text = (f"Dear {name_found}, welcome to our team! We are sure that it will be "
            f"a pleasure to work with you. That's a precondition for the professionals "
            f"that our company hires.")
    print(text)


if __name__ == '__main__':
    letter_starter()
