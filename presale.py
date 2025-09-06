#!/usr/bin/env python
"""
The Weeknd Tour Presale Signup Tool
Direct API Version - v1.0.0

Automated signup for The Weeknd tour presale with rich terminal interface.
"""
import sys
import os
import subprocess
try:
    app_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "venv", "lib", "python3")
    if os.path.exists(os.path.dirname(app_path)) and not os.path.exists(os.path.join(app_path, "site-packages", "rich")):
        print("Installing required dependencies...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "rich", "requests", "importlib-metadata"])
        print("Dependencies installed successfully!")
except Exception as e:
    print(f"Note: Could not auto-install dependencies: {e}")
    print("If you're seeing UI issues, try running 'pip install rich requests' manually.")

import requests
import time
import random
import os
import sys
import logging
import argparse
from datetime import datetime
from typing import List, Tuple
import platform

try:
    from rich.console import Console
    from rich.progress import Progress, TextColumn, BarColumn, TimeElapsedColumn, TimeRemainingColumn
    from rich.panel import Panel
    from rich.text import Text
    from rich.table import Table
    from rich.logging import RichHandler
    from rich.live import Live
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False
    print("For the best experience, install rich with: pip install rich")
    print("Continuing with standard output...\n")

API_ENDPOINT = "https://www.theweeknd.com/wp-admin/admin-ajax.php"
BACKUP_API_ENDPOINT = "https://www.theweeknd.com/api/newsletter/subscribe"
DEFAULT_EMAIL_FILE = "emails.txt"
DEFAULT_SUCCESS_FILE = "successful_emails.txt"
DEFAULT_FAILED_FILE = "failed_emails.txt"
DEFAULT_LOG_FILE = "presale_signup.log"
DEFAULT_COUNTRY = "DE"
DEFAULT_FORM_ID = "6"  # EU/UK presale signup
DEFAULT_MIN_DELAY = 30
DEFAULT_MAX_DELAY = 60
DEFAULT_MAX_RETRIES = 3

FORM_REGIONS = {
    "6": "EU/UK",
    "9": "Paris",
    "4": "Mexico",
    "5": "Brazil",
    "1": "US/Canada"
}

if RICH_AVAILABLE:
    console = Console()
    logging.basicConfig(
        level=logging.INFO,
        format="%(message)s",
        handlers=[
            RichHandler(rich_tracebacks=True, show_time=False),
            logging.FileHandler(DEFAULT_LOG_FILE)
        ]
    )
else:
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(DEFAULT_LOG_FILE),
            logging.StreamHandler()
        ]
    )

logger = logging.getLogger("PresaleSignup")

def print_logo() -> None:
    if not RICH_AVAILABLE:
        print("\n=== The Weeknd Tour Presale Signup Tool ===\n")
        return
    
    logo_text = """
  ▄▄▄█████▓ ██░ ██ ▓█████     █     █░▓█████ ▓█████  ██ ▄█▀ ███▄    █ ▓█████▄ 
  ▓  ██▒ ▓▒▓██░ ██▒▓█   ▀    ▓█░ █ ░█░▓█   ▀ ▓█   ▀  ██▄█▒  ██ ▀█   █ ▒██▀ ██▌
  ▒ ▓██░ ▒░▒██▀▀██░▒███      ▒█░ █ ░█ ▒███   ▒███   ▓███▄░ ▓██  ▀█ ██▒░██   █▌
  ░ ▓██▓ ░ ░▓█ ░██ ▒▓█  ▄    ░█░ █ ░█ ▒▓█  ▄ ▒▓█  ▄ ▓██ █▄ ▓██▒  ▐▌██▒░▓█▄   ▌
    ▒██▒ ░ ░▓█▒░██▓░▒████▒   ░░██▒██▓ ░▒████▒░▒████▒▒██▒ █▄▒██░   ▓██░░▒████▓ 
    ▒ ░░    ▒ ░░▒░▒░░ ▒░ ░   ░ ▓░▒ ▒  ░░ ▒░ ░░░ ▒░ ░▒ ▒▒ ▓▒░ ▒░   ▒ ▒  ▒▒▓  ▒ 
      ░     ▒ ░▒░ ░ ░ ░  ░     ▒ ░ ░   ░ ░  ░ ░ ░  ░░ ░▒ ▒░░ ░░   ░ ▒░ ░ ▒  ▒ 
    ░       ░  ░░ ░   ░        ░   ░     ░      ░   ░ ░░ ░    ░   ░ ░  ░ ░  ░ 
            ░  ░  ░   ░  ░       ░       ░  ░   ░  ░░  ░            ░    ░    
                                                                        ░      
                            PRESALE SIGNUP TOOL
    """
    
    try:
        console.clear()
        
        logo_panel = Panel(
            Text(logo_text, style="bold yellow"),
            border_style="bright_blue",
            title="[bold cyan]Tour 2025[/bold cyan]",
            subtitle="[bold cyan]Direct API Version[/bold cyan]"
        )
        console.print(logo_panel)
    except Exception as e:
        print("\n=== The Weeknd Tour Presale Signup Tool ===\n")
        print(f"Note: UI rendering issue: {e}")
        print("To fix UI issues, try running 'pip install rich' manually.")

def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="The Weeknd Tour Presale Signup Tool",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    
    parser.add_argument(
        "-e", "--emails", 
        default=DEFAULT_EMAIL_FILE,
        help="Path to the email list file (one email per line)"
    )
    
    parser.add_argument(
        "-s", "--success-file", 
        default=DEFAULT_SUCCESS_FILE,
        help="Path to file for successful email signups"
    )
    
    parser.add_argument(
        "-f", "--failed-file", 
        default=DEFAULT_FAILED_FILE,
        help="Path to file for failed email signups"
    )
    
    parser.add_argument(
        "-c", "--country", 
        default=DEFAULT_COUNTRY,
        help="Country code for signup (e.g., DE, FR, UK, US)"
    )
    
    parser.add_argument(
        "-i", "--form-id", 
        default=DEFAULT_FORM_ID,
        choices=list(FORM_REGIONS.keys()),
        help=f"Form ID for the region. Available options: " + 
             ", ".join([f"{k} ({v})" for k, v in FORM_REGIONS.items()])
    )
    
    parser.add_argument(
        "--min-delay", 
        type=int,
        default=DEFAULT_MIN_DELAY,
        help="Minimum delay between signup attempts (seconds)"
    )
    
    parser.add_argument(
        "--max-delay", 
        type=int,
        default=DEFAULT_MAX_DELAY,
        help="Maximum delay between signup attempts (seconds)"
    )
    
    parser.add_argument(
        "--max-retries", 
        type=int,
        default=DEFAULT_MAX_RETRIES,
        help="Maximum retry attempts for failed signups"
    )
    
    parser.add_argument(
        "--verbose", 
        action="store_true",
        help="Enable verbose logging output"
    )
    
    parser.add_argument(
        "--test-mode", 
        action="store_true",
        help="Run in test mode (faster delays, doesn't update email file)"
    )
    
    parser.add_argument(
        "--clear-logs", 
        action="store_true",
        help="Clear log files before starting"
    )
    
    return parser.parse_args()

def validate_email(email: str) -> bool:
    if not email or '@' not in email or '.' not in email:
        return False
    return True

def random_delay(min_sec: int, max_sec: int, test_mode: bool = False) -> None:
    """Wait a random amount of time between requests to avoid detection"""
    if test_mode:
        min_sec = min(min_sec, 3)
        max_sec = min(max_sec, 5)
        
    delay = random.uniform(min_sec, max_sec)
    
    if RICH_AVAILABLE:
        with Progress(
            TextColumn("[bold blue]{task.description}"),
            BarColumn(complete_style="green", finished_style="green"),
            TextColumn("[bold]{task.percentage:.0f}%"),
            TimeRemainingColumn(),
            console=console,
            transient=True
        ) as progress:
            wait_task = progress.add_task(f"[yellow]Waiting {delay:.1f} seconds...", total=delay)
            
            increment = 0.1
            elapsed = 0
            while elapsed < delay:
                time.sleep(increment)
                elapsed += increment
                progress.update(wait_task, completed=elapsed)
    else:
        logger.info(f"Waiting {delay:.1f} seconds...")
        time.sleep(delay)

def create_files_if_not_exist(success_file: str, failed_file: str, clear_logs: bool = False) -> None:
    for file_path in [success_file, failed_file]:
        mode = "w" if clear_logs else "a+"
        with open(file_path, mode) as f:
            if os.path.getsize(file_path) == 0:
                f.write(f"# The Weeknd Tour Presale Signup - {os.path.basename(file_path)}\n")
                f.write(f"# Created: {datetime.now()}\n\n")

def read_emails(email_file: str) -> List[str]:
    if not os.path.exists(email_file):
        if RICH_AVAILABLE:
            console.print(f"[bold red]Email file {email_file} not found![/bold red]")
        logger.error(f"Email file {email_file} not found!")
        sys.exit(1)
    
    with open(email_file, "r") as f:
        emails = [line.strip() for line in f.readlines() if line.strip() and not line.startswith('#')]
    
    return emails

def update_email_file(email_file: str, emails: List[str], test_mode: bool = False) -> None:
    if test_mode:
        logger.debug("Test mode: skipping email file update")
        return
    
    with open(email_file, "w") as f:
        for email in emails:
            f.write(f"{email}\n")

def append_to_file(filename: str, email: str) -> None:
    with open(filename, "a") as f:
        f.write(f"{email}\n")

def get_random_user_agent() -> str:
    user_agents = [
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5.1 Safari/605.1.15",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36 Edg/115.0.1901.188",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:109.0) Gecko/20100101 Firefox/116.0",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36"
    ]
    return random.choice(user_agents)

def signup_for_presale(email: str, form_id: str, country: str, verbose: bool = False) -> bool:
    headers = {
        "accept": "*/*",
        "accept-language": "en-GB,en;q=0.9",
        "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
        "priority": "u=1, i",
        "sec-ch-ua": "\"Chromium\";v=\"140\", \"Not=A?Brand\";v=\"24\", \"Google Chrome\";v=\"140\"",
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": "\"macOS\"",
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "x-requested-with": "XMLHttpRequest",
        "User-Agent": get_random_user_agent(),
        "Referer": "https://www.theweeknd.com/tour/"
    }
    
    form_data = {
        "action": "ae_social_signin_send_user_optins",
        "cform_id": form_id,
        f"user_data[Email]": email,
        f"user_data[Country]": country,
        f"optins[9][optin_id]": "9",
        f"optins[9][user_choice]": "true",
        f"optins[9][disabled]": "false",
        f"optins[9][type]": "email",
        "confirm_code": ""
    }
    
    try:
        if RICH_AVAILABLE:
            console.print(f"[blue]Signing up [bold]{email}[/bold] for presale...")
        logger.info(f"Signing up {email} for presale...")
        
        response = requests.post(
            API_ENDPOINT,
            data=form_data,
            headers=headers,
            timeout=15
        )
        
        if response.status_code == 200:
            try:
                response_json = response.json()
                if verbose:
                    if RICH_AVAILABLE:
                        console.print(f"[dim]API Response: {response_json}[/dim]")
                    logger.info(f"API Response: {response_json}")
                
                if response_json.get("status") == 1 or "Success" in response_json.get("message", ""):
                    if RICH_AVAILABLE:
                        console.print(f"[bold green]✅ Successfully signed up {email} for presale![/bold green]")
                    logger.info(f"✅ Successfully signed up {email} for presale!")
                    return True
                else:
                    if RICH_AVAILABLE:
                        console.print(f"[yellow]API returned failure: {response_json}[/yellow]")
                    logger.warning(f"API returned failure: {response_json}")
                    
                    return try_backup_api(email, country, headers, verbose)
            except Exception as e:

                if "Success" in response.text or "Thank" in response.text:
                    if RICH_AVAILABLE:
                        console.print(f"[bold green]✅ Successfully signed up {email} based on text response![/bold green]")
                    logger.info(f"✅ Successfully signed up {email} based on text response!")
                    return True
                else:
                    if RICH_AVAILABLE:
                        console.print(f"[yellow]Could not parse response: {str(e)}[/yellow]")
                    logger.warning(f"Could not parse response: {str(e)}")
                    
                    return try_backup_api(email, country, headers, verbose)
        else:
            if RICH_AVAILABLE:
                console.print(f"[bold red]API request failed with status code {response.status_code}[/bold red]")
            logger.error(f"API request failed with status code {response.status_code}")
            
            return try_backup_api(email, country, headers, verbose)
            
    except Exception as e:
        if RICH_AVAILABLE:
            console.print(f"[bold red]Error during signup: {str(e)}[/bold red]")
        logger.error(f"Error during signup: {str(e)}")
        
        return try_backup_api(email, country, headers, verbose)

def try_backup_api(email: str, country: str, headers: dict, verbose: bool = False) -> bool:
    try:
        if RICH_AVAILABLE:
            console.print("[yellow]Trying backup API endpoint...[/yellow]")
        logger.info("Trying backup API endpoint...")
        
        backup_headers = {
            "Content-Type": "application/json",
            "Referer": "https://www.theweeknd.com/tour/",
            "User-Agent": headers["User-Agent"]
        }
        
        backup_data = {
            "email": email,
            "country": country,
            "presale": True,
            "tourSignup": True
        }
        
        response = requests.post(
            BACKUP_API_ENDPOINT,
            json=backup_data,
            headers=backup_headers,
            timeout=10
        )
        
        if response.status_code < 300 or "success" in response.text.lower():
            if RICH_AVAILABLE:
                console.print(f"[bold green]✅ Successfully signed up {email} using backup API![/bold green]")
            logger.info(f"✅ Successfully signed up {email} using backup API!")
            return True
        else:
            if verbose:
                if RICH_AVAILABLE:
                    console.print(f"[dim]Backup API response: {response.status_code} - {response.text[:100]}...[/dim]")
                logger.info(f"Backup API response: {response.status_code} - {response.text[:100]}...")
            return False
    except Exception as e:
        if RICH_AVAILABLE:
            console.print(f"[red]Backup API request failed: {str(e)}[/red]")
        logger.error(f"Backup API request failed: {str(e)}")
        return False

def process_emails(
    email_file: str,
    success_file: str,
    failed_file: str,
    form_id: str,
    country: str,
    min_delay: int,
    max_delay: int,
    max_retries: int,
    verbose: bool = False,
    test_mode: bool = False
) -> Tuple[int, int]:
    emails = read_emails(email_file)
    
    if RICH_AVAILABLE:
        console.print(f"[bold blue]Found {len(emails)} emails to process[/bold blue]")
    logger.info(f"Found {len(emails)} emails to process")
    
    if len(emails) == 0:
        if RICH_AVAILABLE:
            console.print("[bold yellow]No emails found in file. Exiting.[/bold yellow]")
        logger.warning("No emails found in file. Exiting.")
        return 0, 0
    
    successful = 0
    failed = 0
    total_emails = len(emails)
    current_email = ""
    
    def get_progress_table():
        progress_table = Table(title="Progress Summary", show_header=True, header_style="bold magenta")
        progress_table.add_column("Category", style="cyan")
        progress_table.add_column("Count", style="green", justify="right")
        progress_table.add_row("Total Emails", str(total_emails))
        progress_table.add_row("Successful", str(successful))
        progress_table.add_row("Failed", str(failed))
        progress_table.add_row("Remaining", str(len(emails)))
        return progress_table
    
    def get_status_display():
        if not current_email:
            return Text("")
        progress_pct = ((total_emails - len(emails)) / total_emails) * 100
        return Text(f"[{progress_pct:.1f}%] Processing: {current_email}", style="bold cyan")
    
    if RICH_AVAILABLE:
        print_logo()
        progress_table = get_progress_table()
        console.print(progress_table)
        
        initial_display = Table.grid()
        initial_display.add_row(get_progress_table())
        initial_display.add_row("")
        initial_display.add_row(Text("Starting email processing...", style="bold cyan"))
        
        with Live(initial_display, refresh_per_second=4, console=console) as live:
            for i, email in enumerate(emails[:]):
                current_email = email
                live.update(get_status_display())
                logger.info(f"Processing email {i+1}/{total_emails}: {email}")
                
                if not validate_email(email):
                    logger.warning(f"Invalid email format: {email}")
                    emails.remove(email)
                    append_to_file(failed_file, email)
                    failed += 1
                    live.update(Text(f"❌ Invalid email format: {email}", style="bold red"))
                    time.sleep(1)
                    continue
                
                success = False
                retries = 0
                
                while not success and retries < max_retries:
                    if retries > 0:
                        logger.info(f"Retry #{retries} for {email}")
                        live.update(Text(f"Retry #{retries} for {email}", style="yellow"))
                        time.sleep(1)
                    
                    success = signup_for_presale(email, form_id, country, verbose)
                    
                    if success:
                        emails.remove(email)
                        append_to_file(success_file, email)
                        successful += 1
                        break
                    
                    retries += 1
                    if retries < max_retries:
                        random_delay(min_delay // 2, min_delay, test_mode)
                
                if not success:
                    logger.warning(f"❌ Failed to sign up {email} after {max_retries} attempts")
                    emails.remove(email)
                    append_to_file(failed_file, email)
                    failed += 1
                    live.update(Text(f"❌ Failed to sign up {email} after {max_retries} attempts", style="bold red"))
                    time.sleep(1) 
                
                update_email_file(email_file, emails, test_mode)
                
                status_and_progress = Table.grid()
                status_and_progress.add_row(get_progress_table())
                status_and_progress.add_row("")
                
                if success:
                    status_text = Text(f"✅ Successfully signed up {email} for presale!", style="bold green")
                else:
                    status_text = get_status_display()
                status_and_progress.add_row(status_text)
                
                console.clear()
                print_logo()
                
                live.update(status_and_progress)
                
                if emails and i < len(emails) - 1:
                    random_delay(min_delay, max_delay, test_mode)
    else:
        for i, email in enumerate(emails[:]):
            logger.info(f"Processing email {i+1}/{total_emails}: {email}")
            
            if not validate_email(email):
                logger.warning(f"Invalid email format: {email}")
                emails.remove(email)
                append_to_file(failed_file, email)
                failed += 1
                continue
            
            success = False
            retries = 0
            
            while not success and retries < max_retries:
                if retries > 0:
                    logger.info(f"Retry #{retries} for {email}")
                
                success = signup_for_presale(email, form_id, country, verbose)
                
                if success:
                    emails.remove(email)
                    append_to_file(success_file, email)
                    successful += 1
                    break
                
                retries += 1
                if retries < max_retries:
                    random_delay(min_delay // 2, min_delay, test_mode)
            
            if not success:
                logger.warning(f"❌ Failed to sign up {email} after {max_retries} attempts")
                emails.remove(email)
                append_to_file(failed_file, email)
                failed += 1
            
            update_email_file(email_file, emails, test_mode)
            
            if emails and i < len(emails) - 1:
                random_delay(min_delay, max_delay, test_mode)
    
    return successful, failed

def display_summary(successful: int, failed: int) -> None:
    if RICH_AVAILABLE:
        summary_table = Table(title="Final Results", show_header=True, header_style="bold magenta")
        summary_table.add_column("Category", style="cyan")
        summary_table.add_column("Count", style="green", justify="right")
        summary_table.add_row("Successfully Signed Up", f"[bold green]{successful}[/bold green]")
        summary_table.add_row("Failed to Sign Up", f"[bold red]{failed}[/bold red]")
        summary_table.add_row("Total Processed", f"[bold]{successful + failed}[/bold]")
        
        console.print(Panel(summary_table, border_style="blue", title="[bold cyan]The Weeknd Tour Presale Signup[/bold cyan]"))
    else:
        print("\n=== Final Results ===")
        print(f"Successfully Signed Up: {successful}")
        print(f"Failed to Sign Up: {failed}")
        print(f"Total Processed: {successful + failed}")

def display_system_info() -> None:
    if RICH_AVAILABLE:
        info_table = Table(title="System Information", show_header=True, header_style="bold blue")
        info_table.add_column("Property", style="cyan")
        info_table.add_column("Value", style="green")
        
        info_table.add_row("Operating System", platform.system() + " " + platform.release())
        info_table.add_row("Python Version", platform.python_version())
        info_table.add_row("Requests Version", requests.__version__)
        if RICH_AVAILABLE:
            try:
                import importlib.metadata
                rich_version = importlib.metadata.version("rich")
            except (ImportError, importlib.metadata.PackageNotFoundError):
                rich_version = "Unknown"
            info_table.add_row("Rich Version", rich_version)
        info_table.add_row("Time Started", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        
        console.print(info_table)

def main() -> None:
    args = parse_arguments()
    
    if RICH_AVAILABLE:
        console.clear()
    print_logo()
    
    if RICH_AVAILABLE:
        display_system_info()
    
    if RICH_AVAILABLE:
        console.print("[bold blue]🚀 Starting Direct API Signup for The Weeknd Tour Presale[/bold blue]")
        console.print(f"[dim]Signing up for {FORM_REGIONS.get(args.form_id, 'Unknown')} region (Form ID: {args.form_id})[/dim]")
    logger.info("🚀 Starting Direct API Signup for The Weeknd Tour Presale")
    logger.info(f"Signing up for {FORM_REGIONS.get(args.form_id, 'Unknown')} region (Form ID: {args.form_id})")
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    create_files_if_not_exist(args.success_file, args.failed_file, args.clear_logs)
    
    try:
        successful, failed = process_emails(
            args.emails,
            args.success_file,
            args.failed_file,
            args.form_id,
            args.country,
            args.min_delay,
            args.max_delay,
            args.max_retries,
            args.verbose,
            args.test_mode
        )
        
        display_summary(successful, failed)
        
        if RICH_AVAILABLE:
            console.print("[bold green]Process completed![/bold green]")
        logger.info("Process completed!")
        
    except KeyboardInterrupt:
        if RICH_AVAILABLE:
            console.print("\n[bold yellow]Process interrupted by user[/bold yellow]")
        logger.info("\nProcess interrupted by user")
        
        emails = read_emails(args.emails)
        if not args.test_mode:
            if RICH_AVAILABLE:
                console.print(f"[yellow]Email file updated. {len(emails)} emails remain unprocessed.[/yellow]")
            logger.info(f"Email file updated. {len(emails)} emails remain unprocessed.")
            
        sys.exit(1)
    
if __name__ == "__main__":
    main()
