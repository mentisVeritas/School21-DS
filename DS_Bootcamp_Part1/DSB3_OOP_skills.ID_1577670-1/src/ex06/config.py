num_of_steps = 3

REPORT_TEMPLATE = (
    "We made {num_observations} observations by tossing a coin: "
    "{tails_word} were tails and {heads_word} were heads. "
    "The probabilities are {tail_pct:.2f}% and {head_pct:.2f}%, respectively. "
    "Our forecast is that the next {num_steps} observations will be: "
    "{forecast_tails_str} and {forecast_heads_str}."
)

TELEGRAM_WEBHOOK_URL = ""
