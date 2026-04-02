import typer
import datetime
from pathlib import Path
import state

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

# Allows tests to override the warmup dir
WARMUP_DIR_OVERRIDE = None


@app.callback()
def main():
    """Email Warmup CLI."""
    pass


@app.command()
def init():
    """
    Set up a new email account for warmup.

    You'll be prompted for your SMTP settings and a seed list.
    The seed list is a set of real email addresses that will receive
    warmup messages — use addresses you control (e.g. Gmail, personal).

    For MXroute: find your SMTP host in the MXroute dashboard under
    'Email Accounts'. Port is usually 587 (STARTTLS) or 465 (SSL).

    Example:
      warmup init
    """
    typer.echo("\n== Email Warmup Setup ==\n")
    typer.echo("You'll need your SMTP details (from your email provider dashboard).\n")

    smtp_host = typer.prompt("SMTP host (e.g. mail.mxroute.com)")
    smtp_port = typer.prompt("SMTP port (587 for STARTTLS, 465 for SSL)", default="587")
    smtp_port = int(smtp_port)

    default_mode = "ssl" if smtp_port == 465 else "starttls"
    typer.echo(f"\nConnection mode: STARTTLS uses port 587 (most common), SSL uses port 465.")
    smtp_mode = typer.prompt(f"Connection mode [starttls/ssl]", default=default_mode)

    email = typer.prompt("\nEmail address to warm up")
    password = typer.prompt("Password", hide_input=True)

    typer.echo(
        "\nSeed list: real email addresses warmup messages will be sent to."
        "\nUse addresses you control. Minimum 5 recommended, 10+ for phase 2."
    )
    seed_input = typer.prompt("Seed addresses (comma-separated, or path to .txt file)")

    if Path(seed_input.strip()).exists():
        seed_list = [line.strip() for line in Path(seed_input.strip()).read_text().splitlines() if line.strip()]
    else:
        seed_list = [s.strip() for s in seed_input.split(",") if s.strip()]

    if not seed_list:
        typer.echo("Error: no seed addresses provided. Please try again.", err=True)
        raise typer.Exit(1)

    existing = state.load_config(email)
    init_date = existing["init_date"] if existing else datetime.date.today().isoformat()

    config = {
        "email": email,
        "smtp_host": smtp_host,
        "smtp_port": smtp_port,
        "smtp_mode": smtp_mode,
        "password_b64": state.encode_password(password),
        "seed_list": seed_list,
        "init_date": init_date,
        "log": existing["log"] if existing else {},
    }
    state.save_config(config)
    typer.echo(f"\n✓ Saved config for {email}. Run `warmup run` to send today's batch.")


if __name__ == "__main__":
    app()
