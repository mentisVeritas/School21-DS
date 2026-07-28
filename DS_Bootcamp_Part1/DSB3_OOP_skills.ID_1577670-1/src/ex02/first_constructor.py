import sys
import os


def main():
    class Research:
        def __init__(self, path):
            self.path = path

        def file_reader(self):
            if not os.path.isfile(self.path):
                raise FileNotFoundError(f"File not found: {self.path}")
            with open(self.path) as f:
                content = f.read()
            lines = content.strip().split('\n')
            if len(lines) < 2:
                raise ValueError("File must have a header and at least one data row")
            header = lines[0]
            header_parts = header.split(',')
            if len(header_parts) != 2 or not header_parts[0].strip() or not header_parts[1].strip():
                raise ValueError("Header must have exactly two comma-separated strings")
            for i, line in enumerate(lines[1:], start=2):
                parts = line.split(',')
                if len(parts) != 2:
                    raise ValueError(f"Row {i}: must have exactly two values")
                try:
                    a, b = int(parts[0].strip()), int(parts[1].strip())
                except ValueError:
                    raise ValueError(f"Row {i}: values must be 0 or 1")
                if (a, b) not in ((0, 1), (1, 0)):
                    raise ValueError(f"Row {i}: each row must contain either 0,1 or 1,0 (never both same)")
            with open(self.path) as f:
                return f.read()

    if len(sys.argv) != 2:
        print("Usage: python3 first_constructor.py <path_to_csv>", file=sys.stderr)
        exit(1)
    path = sys.argv[1]
    r = Research(path)
    print(r.file_reader())


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        exit(1)
