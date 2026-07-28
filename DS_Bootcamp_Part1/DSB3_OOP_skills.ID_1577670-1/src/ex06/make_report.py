import sys
from config import num_of_steps, REPORT_TEMPLATE
from analytics import Research, Analytics


def num_to_word(n):
    words = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven',
             'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen']
    return words[n] if n < len(words) else str(n)


def forecast_part(n, singular, plural):
    w = num_to_word(n)
    return f"{w} {singular}" if n == 1 else f"{w} {plural}"


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 make_report.py <path_to_csv>", file=sys.stderr)
        exit(1)
    path = sys.argv[1]
    research = Research(path)
    try:
        data = research.file_reader()
        analytics = Analytics(data, research)
        heads, tails = analytics.counts()
        frac_h, frac_t = analytics.fractions(heads, tails)
        tail_pct = frac_t * 100
        head_pct = frac_h * 100
        predictions = analytics.predict_random(num_of_steps)
        forecast_heads = sum(1 for p in predictions if p == [1, 0])
        forecast_tails = num_of_steps - forecast_heads
        report = REPORT_TEMPLATE.format(
            num_observations=len(data),
            tails_word=num_to_word(tails),
            heads_word=num_to_word(heads),
            tail_pct=tail_pct,
            head_pct=head_pct,
            num_steps=num_of_steps,
            forecast_tails_str=forecast_part(forecast_tails, 'tail', 'tails'),
            forecast_heads_str=forecast_part(forecast_heads, 'head', 'heads'),
        )
        report_text = f"Report:\n\n{report}"
        analytics.save_file(report_text, 'report', 'txt')
        print(report_text)
        research.send_telegram(True)
    except Exception as e:
        research.send_telegram(False)
        raise


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        exit(1)
