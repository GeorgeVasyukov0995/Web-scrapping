import requests
from bs4 import BeautifulSoup

# Определяем список ключевых слов:
KEYWORDS = ['дизайн', 'фото', 'web', 'python']


def parse_habr_articles():
    url = 'https://habr.com/ru/all/'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }

    response = requests.get(url, headers=headers)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, 'html.parser')

    articles = soup.find_all('article', class_='tm-articles-list__item')

    matching_articles = []

    for article in articles:
        time_element = article.find('time')
        if time_element:
            date_str = time_element.get('datetime', '')
            if 'T' in date_str:
                date_formatted = date_str.replace('T', ' ')[:16]
            else:
                date_formatted = date_str
        else:
            date_formatted = 'Дата не найдена'

        title_element = article.find('h2', class_='tm-title')
        if title_element:
            title_link = title_element.find('a', class_='tm-title__link')
            if title_link:
                title = title_link.get_text(strip=True)
                href = title_link.get('href', '')
                if href.startswith('/'):
                    link = 'https://habr.com' + href
                else:
                    link = href
            else:
                continue
        else:
            continue
        preview_text = ''
        lead_div = article.find('div', class_='lead')
        if lead_div:
            preview_text = lead_div.get_text(strip=True)
        else:
            formatted_body = article.find('div', class_='article-formatted-body')
            if formatted_body:
                preview_text = formatted_body.get_text(strip=True)
        full_text = (title + ' ' + preview_text).lower()

        if any(keyword.lower() in full_text for keyword in KEYWORDS):
            matching_articles.append({
                'date': date_formatted,
                'title': title,
                'link': link
            })
    if matching_articles:
        print(f"Найдено статей, содержащих ключевые слова: {len(matching_articles)}\n")
        for article in matching_articles:
            print(f"{article['date']} – {article['title']} – {article['link']}")
    else:
        print("Статьи, содержащие ключевые слова, не найдены.")


if __name__ == '__main__':
    parse_habr_articles()