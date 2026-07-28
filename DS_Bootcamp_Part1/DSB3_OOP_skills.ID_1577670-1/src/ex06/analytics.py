import os
import json
import logging
from random import randint
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s %(message)s',
    handlers=[logging.FileHandler('analytics.log')]
)
logger = logging.getLogger(__name__)


class Research:
    def __init__(self, path):
        logger.debug("Initializing Research with path %s", path)
        self.path = path

    def file_reader(self, has_header=True):
        logger.debug("Reading file %s (has_header=%s)", self.path, has_header)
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
        logger.debug("Read %d rows from file", len(result))
        return result

    def send_telegram(self, success):
        from config import TELEGRAM_WEBHOOK_URL
        logger.debug("Sending Telegram notification (success=%s)", success)
        if not TELEGRAM_WEBHOOK_URL:
            logger.debug("Telegram webhook URL not configured, skipping")
            return
        msg = "The report has been successfully created" if success else "The report hasn't been created due to an error."
        try:
            data = json.dumps({"text": msg}).encode()
            req = Request(TELEGRAM_WEBHOOK_URL, data=data, method='POST',
                         headers={'Content-Type': 'application/json'})
            urlopen(req)
            logger.debug("Telegram message sent")
        except (URLError, HTTPError, OSError) as e:
            logger.debug("Failed to send Telegram: %s", e)


class Calculations:
    def __init__(self, data):
        logger.debug("Initializing Calculations with %d data rows", len(data))
        self.data = data

    def counts(self):
        logger.debug("Calculating the counts of heads and tails")
        heads = sum(row[0] for row in self.data)
        tails = sum(row[1] for row in self.data)
        return heads, tails

    def fractions(self, heads, tails):
        logger.debug("Calculating fractions for heads=%s tails=%s", heads, tails)
        total = heads + tails
        if total == 0:
            return 0.0, 0.0
        return round(heads / total, 4), round(tails / total, 4)


class Analytics(Calculations):
    def __init__(self, data, research):
        logger.debug("Initializing Analytics")
        super().__init__(data)
        self.research = research

    def predict_random(self, n):
        logger.debug("Generating %d random predictions", n)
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
        logger.debug("Getting last observation from file")
        data = self.research.file_reader()
        return data[-1] if data else []

    def save_file(self, data, filename, extension):
        logger.debug("Saving file %s.%s", filename, extension)
        filepath = f"{filename}.{extension}" if not filename.endswith(f".{extension}") else filename
        with open(filepath, 'w') as f:
            f.write(data)
