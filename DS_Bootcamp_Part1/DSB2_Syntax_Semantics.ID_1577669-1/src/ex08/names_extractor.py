import sys


def names_extractor():
    args = sys.argv
    if len(args) != 2:
        return
    file_path = args[1]
    with open(file_path, 'r') as f:
        content = f.read()
    lines = content.strip().split('\n')
    rows = []
    rows.append('Name\tSurname\tEmail')
    for line in lines:
        if not line.strip():
            continue
        email = line.strip()
        local = email.split('@')[0]
        parts = local.split('.')
        if len(parts) >= 2:
            name = parts[0].capitalize()
            surname = parts[1].capitalize()
        else:
            name = local.capitalize()
            surname = ''
        rows.append(f'{name}\t{surname}\t{email}')
    with open('employees.tsv', 'w') as f:
        f.write('\n'.join(rows) + '\n')


if __name__ == '__main__':
    names_extractor()
