#!/usr/bin/env python3
"""
Ubuntu System Auto-Updater
Automatically runs apt-get update and non-interactive apt-get upgrade with logging.

Requirements:
- Python 3.8+
- python-dotenv (unless running as root or SUDO_PASSWORD is in environment)
- sudo access or root execution
"""

import argparse
import logging
import os
import subprocess
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

SCRIPT_DIR = Path(__file__).parent.absolute()
ENV_FILE = SCRIPT_DIR / ".env"
LOG_FILE = SCRIPT_DIR / "update.log"
REBOOT_REQUIRED_FILE = Path("/var/run/reboot-required")
COMMAND_TIMEOUT_SECONDS = 600


def parse_args():
    """Parse command-line options."""
    parser = argparse.ArgumentParser(
        description="Automated Ubuntu apt-get update and upgrade runner."
    )
    parser.add_argument(
        "--test",
        "--dry-run",
        action="store_true",
        dest="dry_run",
        help="Validate configuration and simulate upgrade without modifying packages.",
    )
    parser.add_argument(
        "--autoremove",
        action="store_true",
        help="Run 'apt-get autoremove -y' after upgrading.",
    )
    return parser.parse_args()


def load_config():
    """Load environment variables from .env if present."""
    if ENV_FILE.exists():
        if load_dotenv is None:
            print(
                "Error: python-dotenv is not installed. Run: pip3 install -r requirements.txt",
                file=sys.stderr,
            )
            sys.exit(1)
        load_dotenv(ENV_FILE)


def setup_logging():
    """Configure rotating file logging and console logging."""
    logger = logging.getLogger("system_updater")
    logger.setLevel(logging.DEBUG)
    logger.handlers.clear()

    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=1_000_000,
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    return logger


def is_root():
    """Return True if running with effective root privileges."""
    return os.geteuid() == 0


def can_sudo_nopasswd():
    """Return True if passwordless sudo is available."""
    try:
        result = subprocess.run(
            ["sudo", "-n", "true"],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
        )
        return result.returncode == 0
    except OSError:
        return False


def validate_environment(dry_run=False):
    """Validate privileges / SUDO_PASSWORD configuration."""
    if dry_run or is_root() or can_sudo_nopasswd():
        return os.getenv("SUDO_PASSWORD")

    sudo_password = os.getenv("SUDO_PASSWORD")
    if not sudo_password or sudo_password == "your_sudo_password_here":
        raise ValueError(
            f"SUDO_PASSWORD is not configured in {ENV_FILE} "
            "and passwordless sudo/root is not available."
        )
    return sudo_password


def log_output(logger, level, label, text):
    """Log multi-line command output cleanly without truncation."""
    cleaned = text.strip()
    if not cleaned:
        return
    logger.log(level, f"{label}:")
    for line in cleaned.splitlines():
        logger.log(level, f"  {line}")


def run_apt_command(args, logger, sudo_password=None, use_sudo=True):
    """
    Execute an apt-get command safely without shell=True.

    Args:
        args (list[str]): Command and arguments (e.g. ["apt-get", "update"]).
        logger (logging.Logger): Logger instance.
        sudo_password (str | None): Sudo password when needed.
        use_sudo (bool): Whether elevated privileges are required.

    Returns:
        bool: True if command succeeded, False otherwise.
    """
    env_cmd = [
        "env",
        "DEBIAN_FRONTEND=noninteractive",
        "APT_LISTCHANGES_FRONTEND=none",
        *args,
    ]
    display_cmd = " ".join(args)

    if not use_sudo or is_root():
        cmd = env_cmd
        run_kwargs = {"stdin": subprocess.DEVNULL}
    elif can_sudo_nopasswd():
        cmd = ["sudo", "-n", *env_cmd]
        run_kwargs = {"stdin": subprocess.DEVNULL}
        display_cmd = f"sudo {display_cmd}"
    else:
        cmd = ["sudo", "-S", "-p", "", *env_cmd]
        run_kwargs = {"input": f"{sudo_password}\n"}
        display_cmd = f"sudo {display_cmd}"

    logger.info(f"Executing: {display_cmd}")

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=COMMAND_TIMEOUT_SECONDS,
            **run_kwargs,
        )
    except subprocess.TimeoutExpired:
        logger.error(f"✗ Command timed out after {COMMAND_TIMEOUT_SECONDS}s: {display_cmd}")
        return False
    except OSError as exc:
        logger.error(f"✗ Failed to start command '{display_cmd}': {exc}")
        return False

    if result.returncode == 0:
        logger.info(f"✓ Command successful: {display_cmd}")
        log_output(logger, logging.DEBUG, "Output", result.stdout)
        return True

    logger.error(f"✗ Command failed (exit {result.returncode}): {display_cmd}")
    log_output(logger, logging.ERROR, "Stdout", result.stdout)
    log_output(logger, logging.ERROR, "Stderr", result.stderr)
    return False


def check_reboot_required(logger):
    """Log whether the system indicates a reboot is required."""
    if REBOOT_REQUIRED_FILE.exists():
        logger.warning("! System reboot is required (/var/run/reboot-required exists).")


def main():
    args = parse_args()
    load_config()
    logger = setup_logging()

    try:
        logger.info("=" * 60)
        mode_label = "DRY RUN" if args.dry_run else "LIVE RUN"
        logger.info(f"Starting Ubuntu System Auto-Updater ({mode_label})")
        logger.info("=" * 60)

        sudo_password = validate_environment(dry_run=args.dry_run)
        logger.info("✓ Environment validated")

        if args.dry_run:
            logger.info("\nDry run: simulating 'apt-get -s upgrade'...")
            ok = run_apt_command(
                ["apt-get", "-s", "upgrade"],
                logger,
                sudo_password=sudo_password,
                use_sudo=False,
            )
            check_reboot_required(logger)
            logger.info("=" * 60)
            logger.info("✓ Dry run completed successfully!" if ok else "Dry run FAILED")
            logger.info("=" * 60)
            sys.exit(0 if ok else 1)

        total_steps = 3 if args.autoremove else 2

        logger.info(f"\nStep 1/{total_steps}: Running 'apt-get update'...")
        if not run_apt_command(["apt-get", "update"], logger, sudo_password=sudo_password):
            logger.error("Failed to run 'apt-get update'. Aborting upgrade.")
            logger.info("=" * 60)
            logger.info("System update FAILED")
            logger.info("=" * 60)
            sys.exit(1)

        logger.info(f"\nStep 2/{total_steps}: Running 'apt-get upgrade -y'...")
        upgrade_cmd = [
            "apt-get",
            "upgrade",
            "-y",
            "-o",
            "Dpkg::Options::=--force-confdef",
            "-o",
            "Dpkg::Options::=--force-confold",
        ]
        if not run_apt_command(upgrade_cmd, logger, sudo_password=sudo_password):
            logger.error("Failed to run 'apt-get upgrade -y'.")
            logger.info("=" * 60)
            logger.info("System update FAILED")
            logger.info("=" * 60)
            sys.exit(1)

        if args.autoremove:
            logger.info(f"\nStep 3/{total_steps}: Running 'apt-get autoremove -y'...")
            if not run_apt_command(
                ["apt-get", "autoremove", "-y"],
                logger,
                sudo_password=sudo_password,
            ):
                logger.error("Failed to run 'apt-get autoremove -y'.")
                logger.info("=" * 60)
                logger.info("System update FAILED")
                logger.info("=" * 60)
                sys.exit(1)

        check_reboot_required(logger)
        logger.info("\n" + "=" * 60)
        logger.info("✓ System update completed successfully!")
        logger.info("=" * 60)
        sys.exit(0)

    except ValueError as exc:
        logger.error(f"Configuration Error: {exc}")
        sys.exit(1)
    except Exception as exc:
        logger.error(f"Unexpected error: {exc}")
        logger.info("=" * 60)
        logger.info("System update FAILED")
        logger.info("=" * 60)
        sys.exit(1)


if __name__ == "__main__":
    main()
