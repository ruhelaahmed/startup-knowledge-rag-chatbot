import requests
from bs4 import BeautifulSoup
import csv

def scrape_single_blog(url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36'
    }

    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'html.parser')

        # Selector for the blog title
        title_element = soup.find('h1')
        title = title_element.get_text(strip=True) if title_element else 'No Title Found'

        # Target the main content div by its ID
        content_main_div = soup.find('div', id='content-blocks')
        
        content = 'No Content Found'
        if content_main_div:
            # Find all <p> and <h3> elements within the main div
            content_paragraphs = content_main_div.find_all(['p', 'h2' ,'h3'])
            # Join the text of all the found paragraphs and headings with newlines
            content = '\n'.join([element.get_text(strip=True) for element in content_paragraphs])
            if not content.strip(): 
                content = 'No Content Found'

        blog_data = {
            'title': title,
            'url': url,
            'content': content
        }
        
        return blog_data

    except requests.exceptions.RequestException as e:
        print(f"Error fetching the page: {e}")
        return None

def save_to_csv(data, filename):
    if not data:
        print("No data to save.")
        return

    csv_columns = ['title', 'url', 'content']
    try:
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=csv_columns)
            writer.writeheader()
            writer.writerow(data)
        print(f"Successfully saved data to {filename}")
    except IOError as e:
        print(f"I/O error: {e}")

if __name__ == "__main__":
    target_url = "https://startupspells.com/p/alex-hormozi-100m-money-models-book-launch-marketing-playbook-webinar-upsells-sms"
    blog_data = scrape_single_blog(target_url)

    if blog_data:
        save_to_csv(blog_data, 'single_blog_data.csv')










# import requests
# from bs4 import BeautifulSoup
# import csv

# def scrape_single_blog(url):
#     headers = {
#         'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36'
#     }

#     try:
#         response = requests.get(url, headers=headers)
#         response.raise_for_status()

#         soup = BeautifulSoup(response.content, 'html.parser')

#         # Selector for the blog title
#         title_element = soup.find('h1')
#         title = title_element.get_text(strip=True) if title_element else 'No Title Found'

#         # Updated selector for the blog content
#         content_element = soup.find('div')
#         content = content_element.get_text(strip=True, separator='\n') if content_element else 'No Content Found'

#         blog_data = {
#             'title': title,
#             'url': url,
#             'content': content
#         }
        
#         return blog_data

#     except requests.exceptions.RequestException as e:
#         print(f"Error fetching the page: {e}")
#         return None

# def save_to_csv(data, filename):
#     if not data:
#         print("No data to save.")
#         return

#     csv_columns = ['title', 'url', 'content']
#     try:
#         with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
#             writer = csv.DictWriter(csvfile, fieldnames=csv_columns)
#             writer.writeheader()
#             writer.writerow(data)
#         print(f"Successfully saved data to {filename}")
#     except IOError as e:
#         print(f"I/O error: {e}")

# if __name__ == "__main__":
#     target_url = "https://startupspells.com/p/alex-hormozi-100m-money-models-book-launch-marketing-playbook-webinar-upsells-sms"
#     blog_data = scrape_single_blog(target_url)

#     if blog_data:
#         save_to_csv(blog_data, 'single_blog_data.csv')