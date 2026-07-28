import sys
import os


def main():
    class Research:
        def __init__(self, path):
            self.path = path

        def file_reader(self, has_header=True):
            if not os.path.isfile(self.path):
                raise FileNotFoundError(f"File not found: {self.path}")
            with open(self.path) as f:
                lines = f.read().strip().split('\n')
            if len(lines) < 2:
                raise ValueError("File must have a header and at least one data row")
            if has_header:
                lines = lines[1:]
            result = []
            for i, line in enumerate(lines):
                parts = line.split(',')
                if len(parts) != 2:
                    raise ValueError(f"Row {i + 1}: must have exactly two values")
                try:
                    a, b = int(parts[0].strip()), int(parts[1].strip())
                except ValueError:
                    raise ValueError(f"Row {i + 1}: values must be 0 or 1")
                if (a, b) not in ((0, 1), (1, 0)):
                    raise ValueError(f"Row {i + 1}: each row must contain either 0,1 or 1,0")
                result.append([a, b])
            return result

        class Calculations:
            @staticmethod
            def counts(data):
                heads = sum(row[0] for row in data)
                tails = sum(row[1] for row in data)
                return heads, tails

            @staticmethod
            def fractions(heads, tails):
                total = heads + tails
                if total == 0:
                    return 0.0, 0.0
                return round(heads / total, 4), round(tails / total, 4)

    if len(sys.argv) != 2:
        print("Usage: python3 first_nest.py <path_to_csv>", file=sys.stderr)
        exit(1)
    path = sys.argv[1]
    r = Research(path)
    data = r.file_reader()
    print(data)
    heads, tails = Research.Calculations.counts(data)
    print(heads, tails)
    frac_h, frac_t = Research.Calculations.fractions(heads, tails)
    print(frac_h, frac_t)


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        exit(1)
