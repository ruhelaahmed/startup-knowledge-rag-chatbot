import requests
from bs4 import BeautifulSoup
import csv

def scrape_single_blog(url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36'
    }

    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'html.parser')

        # Blog title
        title_element = soup.find('h1')
        title = title_element.get_text(strip=True) if title_element else 'No Title Found'

        # Blog content
        content_main_div = soup.find('div', id='content-blocks')
        content = 'No Content Found'
        if content_main_div:
            content_elements = content_main_div.find_all(['p', 'h2', 'h3'])
            content_texts = [el.get_text(strip=True) for el in content_elements if el.get_text(strip=True)]
            if content_texts:
                content = '\n'.join(content_texts)

        return {
            'title': title,
            'url': url,
            'content': content
        }

    except requests.exceptions.RequestException as e:
        print(f"Error fetching {url}: {e}")
        return {
            'title': 'Error',
            'url': url,
            'content': ''
        }

def scrape_from_csv(input_csv, output_csv):
    blogs_data = []

    # Read URLs from CSV
    with open(input_csv, 'r', newline='', encoding='utf-8') as file:
        reader = csv.reader(file)
        # If the CSV has headers, skip the header row
        urls = [row[0] for row in reader if row]

    print(f"Found {len(urls)} URLs to scrape.")

    # Scrape each blog
    for idx, url in enumerate(urls, 1):
        print(f"Scraping {idx}/{len(urls)}: {url}")
        blog_data = scrape_single_blog(url)
        blogs_data.append(blog_data)

    # Save to CSV
    with open(output_csv, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['title', 'url', 'content']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(blogs_data)

    print(f"Saved all blog data to {output_csv}")

if __name__ == "__main__":
    input_csv = "blog_urls.csv"     # Urls file generated from scrap_urls.py
    output_csv = "scraped_blogs.csv"
    scrape_from_csv(input_csv, output_csv)
