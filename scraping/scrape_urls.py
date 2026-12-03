import csv
from playwright.sync_api import sync_playwright
import urllib.parse
from collections import Counter

def scrape_all_urls(base_url, num_pages):
    all_urls = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        for page_num in range(1, num_pages + 1):  # Start from page 1 and go up to num_pages
            target_url = f"{base_url}archive?page={page_num}"
            print(f"Scraping page {page_num}: {target_url}")

            try:
                page.goto(target_url, wait_until='networkidle')
                page.wait_for_selector('a[data-discover="true"]')
                
                link_elements = page.locator('a[data-discover="true"]').all()

                for link_element in link_elements:
                    href = link_element.get_attribute('href')
                    if href:
                        absolute_url = urllib.parse.urljoin(base_url, href)
                        all_urls.append(absolute_url)
            
            except Exception as e:
                print(f"Could not load page {page_num}: {e}")
                break

        browser.close()
    return all_urls

def filter_and_save_urls(url_list, filename):
    p_urls = [url for url in url_list if '/p/' in url]
    url_counts = Counter(p_urls)
    filtered_urls = [url for url, count in url_counts.items() if count >= 2]
    
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['url'])
        for url in filtered_urls:
            writer.writerow([url])
    print(f"Successfully saved {len(filtered_urls)} filtered URLs to {filename}")

if __name__ == "__main__":
    base_url = "https://startupspells.com/"
    # Scrape 40 pages and collect all URLs
    scraped_urls = scrape_all_urls(base_url, 42)
    
    # Filter and save the complete list of URLs
    filter_and_save_urls(scraped_urls, 'blog_urls.csv')