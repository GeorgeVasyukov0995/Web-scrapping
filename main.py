import requests
from bs4 import BeautifulSoup

KEYWORDS = ['дизайн', 'фото', 'web', 'python']


def parse_habr_articles():
    url = 'https://habr.com/ru/all/'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                      'AppleWebKit/537.36 (KHTML, like Gecko) '
                      'Chrome/120.0.0.0 Safari/537.36'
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
            date_formatted = date_str.replace('T', ' ')[:16] if 'T' in date_str else date_str
        else:
            date_formatted = 'Дата не найдена'

        title_element = article.find('h2', class_='tm-title')
        if not title_element:
            continue
        title_link = title_element.find('a', class_='tm-title__link')
        if not title_link:
            continue
        title = title_link.get_text(strip=True)
        href = title_link.get('href', '')
        link = 'https://habr.com' + href if href.startswith('/') else href

        preview_text = ''
        lead_div = article.find('div', class_='lead')
        if lead_div:
            preview_text = lead_div.get_text(strip=True)
        else:
            formatted_body = article.find('div', class_='article-formatted-body')
            if formatted_body:
                preview_text = formatted_body.get_text(strip=True)

        hubs_text = ''
        hubs_container = article.find('div', class_='tm-article-snippet__hubs')
        if hubs_container:
            hubs_text = ' '.join(
                a.get_text(strip=True)
                for a in hubs_container.find_all('a')
            )

        tags_text = ''
        tags_container = article.find('div', class_='tm-article-snippet__tags')
        if tags_container:
            tags_text = ' '.join(
                a.get_text(strip=True)
                for a in tags_container.find_all('a')
            )

        full_text = f"{title} {preview_text} {hubs_text} {tags_text}".lower()

        if any(keyword.lower() in full_text for keyword in KEYWORDS):
            matching_articles.append({
                'date': date_formatted,
                'title': title,
                'link': link,
            })

    if matching_articles:
        print(f"Найдено статей, содержащих ключевые слова: {len(matching_articles)}\n")
        for article in matching_articles:
            print(f"{article['date']} – {article['title']} – {article['link']}")
    else:
        print("Статьи, содержащие ключевые слова, не найдены.")


if __name__ == '__main__':
    parse_habr_articles()
