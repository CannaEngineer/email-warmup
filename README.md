# Email Warmup CLI

Prime a new email address for bulk sending by gradually ramping up volume over 30 days.

## Why warmup?

Email providers flag new senders who immediately send high volumes. Warming up means
sending a small, increasing number of emails per day to build sender reputation.

## Install

```bash
git clone <repo>
cd email-warmup
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

### Set up an account

```bash
python warmup.py init
```

You'll be prompted for your SMTP details and a seed list (real addresses you control).

**For MXroute:** Find your SMTP host in the MXroute dashboard under "Email Accounts".
Typical settings: host `mail.mxroute.com`, port `587`, mode `starttls`.

### Send today's batch

```bash
python warmup.py run
```

Run this once per day. Missing a day occasionally is fine — just keep going.

### Check progress

```bash
python warmup.py status
```

### Automate with cron (run at 9am daily)

```bash
crontab -e
# Add:
0 9 * * * cd /path/to/email-warmup && .venv/bin/python warmup.py run >> ~/.warmup/warmup.log 2>&1
```

## Warmup Schedule

| Phase | Days  | Emails/day |
|-------|-------|------------|
| 1     | 1–7   | 5          |
| 2     | 8–14  | 15         |
| 3     | 15–21 | 30         |
| 4     | 22–30 | 50         |

## Security note

Passwords are stored as base64 in `~/.warmup/`. This is obfuscation, not encryption.
The warmup dir should have restricted permissions (`chmod 700 ~/.warmup`).

## Commands

| Command | Description |
|---------|-------------|
| `warmup init` | Set up or update an account |
| `warmup run [email]` | Send today's batch |
| `warmup status` | View all accounts and progress |
| `warmup accounts` | List configured accounts |
| `warmup remove <email>` | Remove an account |

All commands support `--help` for detailed usage.
