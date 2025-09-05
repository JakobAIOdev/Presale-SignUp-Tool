#!/usr/bin/env python
"""
The Weeknd Tour Presale Direct API Signup
This script uses direct HTTP requests to sign up for The Weeknd tour presale
using the exact API endpoint and parameters from network inspection.
"""

import requests
import time
import random
import os
import logging
import sys
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("direct_api_signup.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("DirectAPI")

# Constants
API_ENDPOINT = "https://www.theweeknd.com/wp-admin/admin-ajax.php"
EMAIL_FILE = "emails.txt"
PROCESSED_FILE = "successful_emails.txt"
FAILED_FILE = "failed_emails.txt"
FORM_ID = "6"  # Form ID (6 = FFM / 9 = Paris)
MIN_DELAY = 10  # Seconds between signup attempts
MAX_DELAY = 40  # Maximum seconds between signups
MAX_RETRIES = 3  # Maximum number of retries per email

def validate_email(email):
    """Basic email format validation"""
    if not email or '@' not in email or '.' not in email:
        return False
    return True

def random_delay(min_sec=MIN_DELAY, max_sec=MAX_DELAY):
    """Wait a random amount of time between requests to avoid detection"""
    delay = random.uniform(min_sec, max_sec)
    logger.info(f"Waiting {delay:.1f} seconds...")
    time.sleep(delay)

def create_files_if_not_exist():
    """Create output files if they don't exist"""
    for file_path in [PROCESSED_FILE, FAILED_FILE]:
        if not os.path.exists(file_path):
            with open(file_path, "w") as f:
                f.write(f"# The Weeknd Tour Presale Signup - {file_path}\n")
                f.write(f"# Created: {datetime.now()}\n\n")

def read_emails():
    """Read email addresses from the input file"""
    if not os.path.exists(EMAIL_FILE):
        logger.error(f"Email file {EMAIL_FILE} not found!")
        sys.exit(1)
    
    with open(EMAIL_FILE, "r") as f:
        emails = [line.strip() for line in f.readlines() if line.strip()]
    
    return emails

def update_email_file(emails):
    """Update the email file with remaining emails"""
    with open(EMAIL_FILE, "w") as f:
        for email in emails:
            f.write(f"{email}\n")

def append_to_file(filename, email):
    """Append an email to a file"""
    with open(filename, "a") as f:
        f.write(f"{email}\n")

def signup_for_presale(email, country="DE"):
    """
    Sign up for The Weeknd presale using direct API call
    Uses the exact parameters from network inspection
    """
    # Request headers from browser inspection
    headers = {
        "accept": "*/*",
        "accept-language": "en-DE,en;q=0.9",
        "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
        "priority": "u=1, i",
        "sec-ch-ua": "\"Chromium\";v=\"140\", \"Not=A?Brand\";v=\"24\", \"Google Chrome\";v=\"140\"",
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": "\"macOS\"",
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "x-requested-with": "XMLHttpRequest",
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
        "Referer": "https://www.theweeknd.com/tour/"
    }
    
    # Form data from browser inspection
    form_data = {
        "action": "ae_social_signin_send_user_optins",
        "cform_id": FORM_ID,
        f"user_data[Email]": email,
        f"user_data[Country]": country,
        f"optins[9][optin_id]": "9",
        f"optins[9][user_choice]": "true",
        f"optins[9][disabled]": "false",
        f"optins[9][type]": "email",
        "confirm_code": ""
    }
    
    try:
        logger.info(f"Signing up {email} for presale...")
        response = requests.post(
            API_ENDPOINT,
            data=form_data,
            headers=headers,
            timeout=15
        )
        
        # Check response
        if response.status_code == 200:
            try:
                response_json = response.json()
                logger.info(f"API Response: {response_json}")
                
                if response_json.get("status") == 1 or "Success" in response_json.get("message", ""):
                    logger.info(f"✅ Successfully signed up {email} for presale!")
                    return True
                else:
                    logger.warning(f"API returned failure: {response_json}")
            except Exception as e:
                # If not JSON, check text response
                if "Success" in response.text or "Thank" in response.text:
                    logger.info(f"✅ Successfully signed up {email} based on text response!")
                    return True
                else:
                    logger.warning(f"Could not parse response: {str(e)}")
        else:
            logger.error(f"API request failed with status code {response.status_code}")
        
        return False
        
    except Exception as e:
        logger.error(f"Error during signup: {str(e)}")
        return False

def process_emails():
    """Process emails from the input file"""
    emails = read_emails()
    logger.info(f"Found {len(emails)} emails to process")
    
    successful = 0
    failed = 0
    
    for email in emails[:]:
        if not validate_email(email):
            logger.warning(f"Invalid email format: {email}")
            emails.remove(email)
            append_to_file(FAILED_FILE, email)
            failed += 1
            continue
        
        success = False
        retries = 0
        
        while not success and retries < MAX_RETRIES:
            if retries > 0:
                logger.info(f"Retry #{retries} for {email}")
            
            success = signup_for_presale(email)
            
            if success:
                emails.remove(email)
                append_to_file(PROCESSED_FILE, email)
                successful += 1
                break
            
            retries += 1
            if retries < MAX_RETRIES:
                random_delay(MIN_DELAY // 2, MIN_DELAY)
        
        if not success:
            logger.warning(f"❌ Failed to sign up {email} after {MAX_RETRIES} attempts")
            emails.remove(email)
            append_to_file(FAILED_FILE, email)
            failed += 1
        
        # Update email file after each email
        update_email_file(emails)
        
        # Wait between signups
        if emails:
            random_delay()
    
    return successful, failed

def main():
    """Main execution function"""
    logger.info("🚀 Starting Direct API Signup for The Weeknd Tour Presale")
    
    create_files_if_not_exist()
    
    try:
        successful, failed = process_emails()
        logger.info(f"✅ Successfully signed up {successful} emails")
        logger.info(f"❌ Failed to sign up {failed} emails")
        logger.info("Process completed!")
    except KeyboardInterrupt:
        logger.info("\nProcess interrupted by user")
        logger.info("Email file has been updated with remaining emails")
    
if __name__ == "__main__":
    main()
