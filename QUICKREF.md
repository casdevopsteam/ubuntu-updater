# Ubuntu System Auto-Updater - Quick Reference

## Quick Setup (5 minutes)

```bash
# 1. Install dependencies
pip3 install -r requirements.txt

# 2. Edit .env with your password
nano .env

# 3. Test the script
python3 updater.py

# 4. Add to crontab
crontab -e
# Add: 0 3 * * * /usr/bin/python3 /path/to/updater.py
```

## Common Commands

| Task | Command |
|------|---------|
| **Test script manually** | `python3 updater.py` |
| **View cron execution** | `sudo journalctl -u cron | tail -20` |
| **Edit .env password** | `nano .env` |
| **Make script executable** | `chmod +x updater.py` |
| **Secure .env file** | `chmod 600 .env` |
| **View cron jobs** | `crontab -l` |
| **Edit cron jobs** | `crontab -e` |
| **Check if cron is running** | `sudo systemctl status cron` |

## Cron Schedule Examples

```
# Every day at 3:00 AM (default)
0 3 * * * /usr/bin/python3 /path/to/updater.py

# Every day at 2:00 AM
0 2 * * * /usr/bin/python3 /path/to/updater.py

# Every 6 hours
0 */6 * * * /usr/bin/python3 /path/to/updater.py

# Every Sunday at 3:00 AM
0 3 * * 0 /usr/bin/python3 /path/to/updater.py

# Every Monday-Friday at 3:00 AM
0 3 * * 1-5 /usr/bin/python3 /path/to/updater.py

# Twice a day (3:00 AM and 3:00 PM)
0 3,15 * * * /usr/bin/python3 /path/to/updater.py
```

## Troubleshooting

### Issue: "SUDO_PASSWORD not found"
```bash
# Check if .env exists and has the password
cat .env

# Make sure you replaced the placeholder
nano .env
```

### Issue: "Permission denied"
```bash
# Make script executable
chmod +x updater.py

# Make .env readable only by you
chmod 600 .env
```

### Issue: Cron job doesn't run
```bash
# Verify cron is running
sudo systemctl status cron

# Check if job is in crontab
crontab -l

# Verify Python path (use full path)
which python3  # Use this in crontab

# Check system logs
sudo journalctl -u cron -n 50
```

### View cron execution
```bash
sudo journalctl -u cron | tail -20
```

## File Descriptions

| File | Purpose |
|------|---------|
| `updater.py` | Main Python script that runs updates |
| `.env` | Stores your sudo password (KEEP PRIVATE!) |
| `.env.example` | Example configuration file |
| `requirements.txt` | Python dependencies (python-dotenv) |
| `setup.sh` | Automated setup script |
| `README.md` | Full documentation |
| `QUICKREF.md` | This file |
| `.gitignore` | Files to ignore in Git | |

## Security Reminders

⚠️ **IMPORTANT:**
- Never commit `.env` to Git
- Keep `.env` permissions restricted: `chmod 600 .env`
- Don't share your `.env` file
- Consider running as root cron if possible (no password needed)

## Performance Tips

- Updates run in the background via cron at 3:00 AM
- Logs are written to `update.log` for review
- Check logs regularly to monitor system health
- Rotate logs if they get too large: `mv update.log update.log.old && > update.log`

## Getting Help

1. Read `README.md` for detailed documentation
2. Check `update.log` for error messages
3. Verify `.env` has your correct password
4. Ensure all files have correct permissions
5. Test manually: `python3 updater.py`

## Run this command

echo "0 3 * * * /usr/bin/python3 /home/cubeaisolutions/Downloads/System-updater/updater.py" | crontab - && crontab -l
0 3 * * * /usr/bin/python3 /home/cubeaisolutions/Downloads/System-updater/updater.py


