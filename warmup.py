import typer

app = typer.Typer(
    help="""
Email Warmup CLI — prime a new email address for bulk sending.

New email addresses get flagged as spam if you immediately send high volumes.
Warming up means sending a small, gradually increasing number of emails per day
over 30 days to build sender reputation with email providers.

Schedule overview:
  Days  1-7:   5 emails/day
  Days  8-14: 15 emails/day
  Days 15-21: 30 emails/day
  Days 22-30: 50 emails/day

After 30 days, your address is ready for full-volume campaigns.

See README.md for cron setup and MXroute SMTP details.
"""
)


@app.callback(invoke_without_command=True)
def main():
    """Callback."""
    pass


if __name__ == "__main__":
    app()
