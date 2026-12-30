# Ubuntu System Auto-Updater

A simple Python application that automatically runs system updates on Ubuntu using `apt update` and `apt upgrade -y`.

## Features

✓ Automated daily system updates at 3:00 AM
✓ Secure password storage using `.env` file
✓ Console output with status messages
✓ Error handling and reporting
✓ Beginner-friendly code with detailed comments
✓ Compatible with Ubuntu 20.04+

## Prerequisites

- Ubuntu 20.04 or higher
- Python 3.6 or higher
- sudo access (ability to run commands with `sudo`)

## Project Structure

```
System-updater/
├── updater.py           # Main script
├── .env                 # Your sudo password (PRIVATE - never commit!)
├── .env.example         # Example configuration
├── requirements.txt     # Python dependencies
└── setup.sh            # Setup script (optional)

---

## Installation & Setup

### Step 1: Install Dependencies

```bash
# Navigate to the project directory
cd /path/to/System-updater

# Install Python dependencies
pip3 install -r requirements.txt
```

### Step 2: Configure Your Sudo Password

```bash
# Edit the .env file with your text editor
nano .env

# Or use any other editor:
# vi .env
# code .env
```

Replace `your_sudo_password_here` with your actual sudo password:

```
SUDO_PASSWORD=your_actual_password
```

⚠️ **SECURITY IMPORTANT:**
- Keep `.env` private (never commit to version control)
- Add `.env` to `.gitignore` if using git:
  ```bash
  echo ".env" >> .gitignore
  ```
- Ensure file permissions are restrictive:
  ```bash
  chmod 600 .env
  ```

### Step 3: Make the Script Executable

```bash
chmod +x updater.py
```

---

## Testing the Script

### Test 1: Manual Execution (Dry Run)

Before setting up cron, test the script manually:

```bash
python3 updater.py
```

Expected output:
```
============================================================
Starting Ubuntu System Auto-Updater
============================================================
✓ Environment variables validated

Step 1/2: Running 'apt update'...
✓ Command successful: sudo apt update

Step 2/2: Running 'apt upgrade -y'...
✓ Command successful: sudo apt upgrade -y

============================================================
✓ System update completed successfully!
============================================================
```

### Test 2: Check Output

Output is displayed directly in the console when you run the script or when cron executes it.

---

## Setting Up Automatic Cron Execution

### Option 1: Manual Cron Setup

1. Open crontab editor:
   ```bash
   crontab -e
   ```

2. Add a new line at the end of the file:
   ```
   0 3 * * * /usr/bin/python3 /path/to/System-updater/updater.py
   ```

   Replace `/path/to/System-updater` with your actual project path.
   
   Example (using full path):
   ```
   0 3 * * * /usr/bin/python3 /home/username/Downloads/System-updater/updater.py
   ```

3. Save and exit (Ctrl+X, then Y, then Enter in nano)

4. Verify the cron job was added:
   ```bash
   crontab -l
   ```

### Option 2: Using the Setup Script

If you create a `setup.sh` file (see below), run it:

```bash
chmod +x setup.sh
./setup.sh
```

### Understanding the Cron Schedule

The cron schedule `0 3 * * *` means:
```
0      3      *      *      *
│      │      │      │      │
│      │      │      │      └─ Day of Week (0-6, 0 = Sunday)
│      │      │      └────── Month (1-12)
│      │      └───────────── Day of Month (1-31)
│      └──────────────────── Hour (0-23)
└─────────────────────────── Minute (0-59)

0 3 * * * = Every day at 3:00 AM
```

To modify the schedule:
- `0 2 * * *` = 2:00 AM daily
- `0 3 * * 0` = 3:00 AM every Sunday
- `0 */6 * * *` = Every 6 hours

---

## Monitoring and Troubleshooting

### View Cron Execution Output

```bash
# Check when cron jobs were executed
grep CRON /var/log/syslog | tail -20

# Or on newer Ubuntu systems
journalctl -u cron | tail -20
```

### Common Issues & Solutions

**Issue: "SUDO_PASSWORD environment variable not found"**
- Solution: Make sure `.env` file exists and contains `SUDO_PASSWORD=your_password`

**Issue: "Permission denied"**
- Solution: Run `chmod +x updater.py` and ensure your user has sudo access

**Issue: Cron job doesn't run**
- Solution: 
  1. Verify cron is running: `sudo systemctl status cron`
  2. Check the cron schedule: `crontab -l`
  3. Use full paths in cron: `/usr/bin/python3` instead of `python3`
  4. Check system logs: `sudo journalctl -u cron -n 50`

---

## Advanced Configuration

### Running as Root (Optional)

To run with root cron (automatic without password):

```bash
sudo crontab -e
```

Add the same line:
```
0 3 * * * /usr/bin/python3 /path/to/System-updater/updater.py
```

This approach doesn't require storing passwords in `.env`.

### Email Notifications

To receive email on cron execution:

```bash
crontab -e
```

Add before your cron job:
```
MAILTO=your_email@example.com
0 3 * * * /usr/bin/python3 /path/to/System-updater/updater.py
```

### Environment Setup Script

Create `setup.sh`:

```bash
#!/bin/bash

echo "Ubuntu System Auto-Updater Setup"
echo "=================================="

# Get the script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Install dependencies
echo "Installing Python dependencies..."
pip3 install -r "$SCRIPT_DIR/requirements.txt"

# Set permissions
echo "Setting file permissions..."
chmod +x "$SCRIPT_DIR/updater.py"
chmod 600 "$SCRIPT_DIR/.env"

# Get the full path for cron
PYTHON_PATH=$(which python3)
echo "Python path: $PYTHON_PATH"

# Display cron setup instructions
echo ""
echo "To add this to your crontab, run:"
echo "  crontab -e"
echo ""
echo "Then add this line:"
echo "  0 3 * * * $PYTHON_PATH $SCRIPT_DIR/updater.py"
echo ""
echo "Setup complete!"
```

---

## Security Notes

1. **Never commit `.env` to version control**
   ```bash
   echo ".env" >> .gitignore
   ```

2. **Restrict file permissions**
   ```bash
   chmod 600 .env      # Only you can read/write
   chmod 640 update.log # Only you and group can read
   ```

3. **Consider alternatives to password in `.env`**
   - Use `sudo` without password for specific commands (sudoers file)
   - Run as root cron without password requirement
   - Use SSH keys or other authentication methods

---

## Examples

### Full Setup from Scratch

```bash
# 1. Clone/download the project
mkdir -p ~/tools/System-updater
cd ~/tools/System-updater

# 2. (Copy the project files here)

# 3. Install dependencies
pip3 install -r requirements.txt

# 4. Configure .env
nano .env
# Edit and insert your sudo password

# 5. Make it executable
chmod +x updater.py
chmod 600 .env

# 6. Test manually
python3 updater.py

# 7. Check logs
tail -f update.log

# 8. Add to cron
crontab -e
# Add: 0 3 * * * /usr/bin/python3 ~/tools/System-updater/updater.py
```

### Verify Installation

```bash
# 1. Check file existence
ls -la

# 2. Test script
python3 updater.py

# 3. View logs
cat update.log

# 4. Verify cron job
crontab -l | grep updater.py
```

---

## How It Works

1. **Environment Setup**: Loads the sudo password from `.env` using `python-dotenv`
2. **Logging Configuration**: Sets up file and console logging
3. **Validation**: Checks that the sudopassword is configured
4. **Apt Update**: Runs `sudo apt update` to refresh package lists
5. **Apt Upgrade**: Runs `sudo apt upgrade -y` to install updates
6. **Error Handling**: Catches and logs any errors
7. **Logging**: Writes both success and failure messages to `update.log`

---

## Support & Documentation

- **Python Documentation**: https://docs.python.org/3/
- **Ubuntu Documentation**: https://help.ubuntu.com/
- **Cron Documentation**: `man crontab` or `man 5 crontab`
- **python-dotenv**: https://github.com/theskumar/python-dotenv

---

## License

This project is provided as-is for personal and educational use.

---

## Changelog

### Version 1.0 (Initial Release)
- Initial stable release
- Full apt update and upgrade functionality
- Comprehensive logging
- Cron scheduling support
- Error handling and validation

---

**Last Updated**: 2024
**Tested on**: Ubuntu 20.04, 22.04, 24.04
# ubuntu-updater
