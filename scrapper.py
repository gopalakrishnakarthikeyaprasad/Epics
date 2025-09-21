import requests
from bs4 import BeautifulSoup
from datetime import datetime
import os

def download_todays_weather_bulletin():
    """
    Download today's weather bulletin PDF directly without scraping
    """
    today_date_str = datetime.now().strftime("%Y-%m-%d")

    # Primary direct URL - this always contains the latest bulletin
    direct_url = "https://internal.imd.gov.in/section/nhac/dynamic/allindianew.pdf"

    print(f"Downloading today's weather bulletin...")
    try:
        response = requests.get(direct_url, timeout=10)
        response.raise_for_status()

        # Check if it's actually a PDF
        content_type = response.headers.get('content-type', '').lower()
        if 'pdf' in content_type or direct_url.endswith('.pdf'):
            # Save with today's date as filename
            filename = f"{today_date_str}.pdf"
            with open(filename, 'wb') as f:
                f.write(response.content)
            print(f"✓ Successfully downloaded: {filename}")
            return filename
        else:
            print("✗ URL didn't return a PDF file")
            return None

    except requests.exceptions.RequestException as e:
        print(f"✗ Direct download failed: {e}")
        # Fallback to scraping method if needed
        return download_via_scraping()

def download_via_scraping():
    """
    Fallback scraping method (your original code)
    """
    archive_url = "https://mausam.imd.gov.in/responsive/all_india_forcast_bulletin_archive.php"
    today_date_str = datetime.now().strftime("%Y-%m-%d")

    try:
        response = requests.get(archive_url)
        response.raise_for_status()
        html_content = response.text
    except requests.exceptions.RequestException as e:
        print(f"Error fetching archive page: {e}")
        return None

    if html_content:
        soup = BeautifulSoup(html_content, 'html.parser')
        rows = soup.find_all('tr')

        for row in rows:
            date_td = row.find('td', string=today_date_str)
            if date_td:
                link = row.find('a', string='Download')
                if link:
                    latest_pdf_url = link.get('href')
                    if latest_pdf_url and not latest_pdf_url.startswith('http'):
                        base_url = "https://mausam.imd.gov.in/"
                        latest_pdf_url = base_url + latest_pdf_url.lstrip('../')

                    try:
                        pdf_response = requests.get(latest_pdf_url)
                        pdf_response.raise_for_status()

                        filename = f"{today_date_str}.pdf"
                        with open(filename, 'wb') as f:
                            f.write(pdf_response.content)

                        print(f"✓ Downloaded via scraping: {filename}")
                        return filename
                    except requests.exceptions.RequestException as e:
                        print(f"Error downloading PDF: {e}")
                        return None

        print(f"Could not find PDF link for today's date: {today_date_str}")
        return None

# Execute the download
pdf_filename = download_todays_weather_bulletin()