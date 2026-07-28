def parse_csv_line(line):
    """Parse a CSV line handling quoted fields with commas inside."""
    fields = []
    current = []
    i = 0
    in_quotes = False
    while i < len(line):
        c = line[i]
        if in_quotes:
            if c == '"':
                if i + 1 < len(line) and line[i + 1] == '"':
                    current.append('"')
                    i += 1
                else:
                    in_quotes = False
            else:
                current.append(c)
        else:
            if c == '"':
                in_quotes = True
            elif c == ',':
                fields.append(''.join(current))
                current = []
            else:
                current.append(c)
        i += 1
    fields.append(''.join(current))
    return fields


def read_and_write():
    csv_path = 'ds.csv'
    tsv_path = 'ds.tsv'
    with open(csv_path, 'r') as f_in:
        with open(tsv_path, 'w') as f_out:
            for line in f_in:
                line = line.rstrip('\n\r')
                fields = parse_csv_line(line)
                f_out.write('\t'.join(fields) + '\n')


if __name__ == '__main__':
    read_and_write()
