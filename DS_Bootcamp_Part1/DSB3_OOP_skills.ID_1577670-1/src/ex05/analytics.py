import os
from random import randint


class Research:
    def __init__(self, path):
        self.path = path

    def file_reader(self, has_header=True):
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
    def __init__(self, data):
        self.data = data

    def counts(self):
        heads = sum(row[0] for row in self.data)
        tails = sum(row[1] for row in self.data)
        return heads, tails

    def fractions(self, heads, tails):
        total = heads + tails
        if total == 0:
            return 0.0, 0.0
        return round(heads / total, 4), round(tails / total, 4)


class Analytics(Calculations):
    def __init__(self, data, research):
        super().__init__(data)
        self.research = research

    def predict_random(self, n):
        heads, tails = self.counts()
        total = heads + tails
        if total == 0:
            return [[0, 1] if randint(0, 1) else [1, 0] for _ in range(n)]
        result = []
        for _ in range(n):
            if randint(1, total) <= heads:
                result.append([1, 0])
            else:
                result.append([0, 1])
        return result

    def predict_last(self):
        data = self.research.file_reader()
        return data[-1] if data else []

    def save_file(self, data, filename, extension):
        filepath = f"{filename}.{extension}" if not filename.endswith(f".{extension}") else filename
        with open(filepath, 'w') as f:
            f.write(data)
