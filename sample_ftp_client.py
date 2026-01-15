# Verification test - this comment can be removed
"""
Sample FTP client using Python's built-in ftplib.

Features:
- Connect to an FTP server
- Login with username/password
- List files
- Upload a file
- Download a file
- Close connection

NOTE:
- Replace FTP_HOST, FTP_USER, FTP_PASS with real values before running.
- This example uses plain FTP (not SFTP).
"""

from ftplib import FTP
from pathlib import Path

FTP_HOST = "ftp.example.com"
FTP_USER = "username"
FTP_PASS = "password"

LOCAL_UPLOAD_FILE = "upload_test.txt"
REMOTE_UPLOAD_FILE = "upload_test.txt"

REMOTE_DOWNLOAD_FILE = "download_test.txt"
LOCAL_DOWNLOAD_FILE = "downloaded_file.txt"


def connect_ftp():
    ftp = FTP(FTP_HOST, timeout=30)
    ftp.login(user=FTP_USER, passwd=FTP_PASS)
    print("Connected to FTP server")
    return ftp


def list_files(ftp):
    print("Listing files:")
    ftp.retrlines("LIST")


def upload_file(ftp):
    path = Path(LOCAL_UPLOAD_FILE)
    if not path.exists():
        path.write_text("This is a test file uploaded via FTP.")
    with open(path, "rb") as f:
        ftp.storbinary(f"STOR {REMOTE_UPLOAD_FILE}", f)
    print("File uploaded successfully")


def download_file(ftp):
    with open(LOCAL_DOWNLOAD_FILE, "wb") as f:
        ftp.retrbinary(f"RETR {REMOTE_DOWNLOAD_FILE}", f.write)
    print("File downloaded successfully")


def main():
    ftp = connect_ftp()
    try:
        list_files(ftp)
        upload_file(ftp)
        # download_file(ftp)  # Uncomment if the remote file exists
    finally:
        ftp.quit()
        print("FTP connection closed")


if __name__ == "__main__":
    main()
