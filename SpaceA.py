import requests
from bs4 import BeautifulSoup
from urllib.parse import quote
import pdfplumber
from pdf2image import convert_from_path

headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/122.0.0.0 Safari/537.36",
        "Referer":"https://www.google.com",
        "Accept-Language":"en-US,en;q=0.9",
}
# Step 1: Download the PDF
url = 'https://www.amc.af.mil/AMC-Travel-Site/Terminals/PACOM-Terminals/Joint-Base-Pearl-Harbor-Hickam-Passenger-Terminal/'

# Send a GET request to the URL
response = requests.get(url, headers=headers)

if response.status_code == 200:
    # Parse HTML content using BeautifulSoup
    soup = BeautifulSoup(response.text, 'html.parser')
    searched_alt = '72-Hour schedule little Blue.jpg'

    # Find the image tag with the specified src attribute
    image_tag = soup.find('img', alt=searched_alt)

    if image_tag:
        # Extract the link to the PDF from the parent anchor tag
        pdf_link = image_tag.find_parent('a')['href']
        pdf_link = 'https://www.amc.af.mil' + pdf_link

        # Download the PDF using the obtained link
        pdf_response = requests.get(pdf_link)

        if pdf_response.status_code == 200:
            pdf_filename = 'downloaded_file.pdf'
            with open(pdf_filename, 'wb') as pdf_file:
                pdf_file.write(pdf_response.content)

            print(f'PDF downloaded successfully and saved as {pdf_filename}')

            # Step 2: Process the downloaded PDF
            with pdfplumber.open(pdf_filename) as pdf:
                for page in pdf.pages:

                    table_settings = {
                        "vertical_strategy": "lines",
                        "horizontal_strategy": "lines",
                        "intersection_tolerance": 15,
                        "join_tolerance": 200,
                    }
                    im = page.to_image(resolution=250, antialias=True)
                    im.reset().debug_tablefinder(table_settings)
                    words = page.extract_table(table_settings)
                    print(words)
        else:
            print(f'Failed to download PDF with status code {pdf_response.status_code}')
    else:
        print('Image not found on the page')
else:
    print(f'Request failed with status code {response.status_code}')
