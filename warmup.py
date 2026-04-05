import typer
import datetime
from pathlib import Path
import state
import schedule as sched
import content
import sender
from rich.console import Console
from rich.table import Table
from typing import Optional

console = Console()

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


@app.command()
def run(
    email: Optional[str] = typer.Argument(None, help="Email account to run. Omit to run all."),
    force: bool = typer.Option(False, "--force", help="Re-send even if already sent today."),
):
    """
    Send today's warmup batch for one or all accounts.

    Run this once per day, ideally at the same time. If you miss a day,
    your account status will show as 'behind' — just keep running daily
    to get back on track. Missing a day occasionally is fine.

    To automate with cron (run at 9am daily):
      0 9 * * * cd /path/to/email-warmup && python warmup.py run

    Example:
      warmup run
      warmup run hello@example.com
      warmup run --force
    """
    today = datetime.date.today()
    if email:
        config = state.load_config(email)
        if config is None:
            typer.echo(f"No account found for {email}. Run `warmup init` to set it up.")
            raise typer.Exit(1)
        configs = [config]
    else:
        configs = state.list_accounts()

    if not configs:
        typer.echo("No accounts configured. Run `warmup init` first.")
        raise typer.Exit(1)

    for config in configs:
        acct = config["email"]
        init = datetime.date.fromisoformat(config["init_date"])
        day = sched.day_number(init, today)
        target = sched.emails_for_day(day)

        if target == 0:
            typer.echo(f"[{acct}] Already warmed (past day 30). Use --force to override.")
            continue

        if sched.already_sent_today(config["log"], today) and not force:
            typer.echo(f"[{acct}] Already sent today's batch. Run with --force to override.")
            continue

        seeds = config["seed_list"]
        if not seeds:
            typer.echo(f"[{acct}] No seed addresses. Run `warmup init` to add some.", err=True)
            continue

        if len(seeds) < target:
            typer.echo(
                f"[{acct}] Warning: only {len(seeds)} seed addresses, target is {target}. "
                "Add more seeds with `warmup init` before the next phase."
            )

        batch = content.get_batch(min(target, len(seeds)))
        sent = 0
        for i, (subject, body) in enumerate(batch):
            to_addr = seeds[i % len(seeds)]
            try:
                sender.send_one(config, to_addr, subject, body)
                typer.echo(f"  ✓ Sent to {to_addr}")
                sent += 1
            except sender.SendError as e:
                typer.echo(f"  ✗ Failed: {e}", err=True)

        state.log_send(acct, today.isoformat(), sent)
        typer.echo(f"\n[{acct}] {sent}/{target} sent — Day {day} of 30")
        typer.echo(f"  → {sched.tip_for_day(day)}\n")


@app.command()
def status():
    """
    Show warmup status for all configured accounts.

    Status meanings:
      warming     — on track, sending daily
      behind      — missed one or more days (keep going, it's recoverable)
      warmed      — 30-day warmup complete, ready for full volume
      not started — configured but never run

    Example:
      warmup status
    """
    today = datetime.date.today()
    configs = state.list_accounts()
    if not configs:
        typer.echo("No accounts configured. Run `warmup init` first.")
        return

    table = Table(title="Warmup Status")
    table.add_column("Email", style="cyan")
    table.add_column("Day", justify="right")
    table.add_column("Sent Today", justify="right")
    table.add_column("Total Sent", justify="right")
    table.add_column("Status", style="bold")

    for config in configs:
        init = datetime.date.fromisoformat(config["init_date"])
        day = sched.day_number(init, today)
        sent_today = config["log"].get(today.isoformat(), 0)
        total = sum(config["log"].values())
        acct_status = sched.account_status(init, config["log"], today)

        status_color = {
            "warming": "green",
            "warmed": "blue",
            "behind": "yellow",
            "not started": "dim",
        }.get(acct_status, "white")

        table.add_row(
            config["email"],
            str(min(day, 30)),
            str(sent_today),
            str(total),
            f"[{status_color}]{acct_status}[/{status_color}]",
        )

    console.print(table)


@app.command()
def accounts():
    """
    List all configured email accounts.

    Shows each account's email address and the date it was initialized.

    Example:
      warmup accounts
    """
    configs = state.list_accounts()
    if not configs:
        typer.echo("No accounts configured. Run `warmup init` to add one.")
        return
    for config in configs:
        typer.echo(f"  {config['email']}  (since {config['init_date']})")


@app.command()
def remove(email: str = typer.Argument(..., help="Email address to remove")):
    """
    Remove a configured account and delete its warmup data.

    This cannot be undone — the config and send history are deleted.

    Example:
      warmup remove hello@example.com
    """
    config = state.load_config(email)
    if not config:
        typer.echo(f"No account found for {email}.")
        raise typer.Exit(1)

    confirm = typer.confirm(f"Remove {email} and all its warmup data?")
    if confirm:
        state.delete_config(email)
        typer.echo(f"✓ Removed {email}.")
    else:
        typer.echo("Cancelled.")


if __name__ == "__main__":
    app()
