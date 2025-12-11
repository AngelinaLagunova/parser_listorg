import requests
from bs4 import BeautifulSoup
import random
import time
import csv
import re


def parse_links(session):
    with open('output.csv', 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=['url', 'inn', 'name', 'source'])
        writer.writeheader()

        for i in range(4):
            try:
                delay = random.uniform(10, 30)
                time.sleep(delay)

                url = f"https://www.list-org.com/search?type=all&work=on&staff_min=100&okved=62&sort=&page={i+1}"
                response = session.get(url)

                if response.status_code != 200:
                    print(f"Ошибка получения страницы {i+1}: {response.status_code}")
                    continue

                soup = BeautifulSoup(response.text, 'html.parser')
                org_list_div = soup.find('div', class_='org_list')
                if not org_list_div:
                    print(f"'org_list' не найден на странице {i+1}. Продолжаем следующую страницу.")
                    continue

                org_items = org_list_div.find_all('p')
                if not org_items:
                    print(f"Нет элементов 'p' внутри 'org_list' на странице {i+1}.")
                    continue

                for item in org_items:
                    label = item.find('label')
                    if not label:
                        continue

                    i_tags = label.find_all('i')
                    target_number = None
                    for i_tag in i_tags:
                        try:
                            if 'инн/кпп' in i_tag.get_text().lower():
                                full_text = label.get_text(separator=' ').strip()
                                match = re.search(r'инн/кпп\s*:\s*([\d]+)/([\d]+)', full_text, re.IGNORECASE)
                                if match:
                                    inn_number = match.group(1)
                                    target_number = inn_number
                                    break
                        except Exception as e:
                            print(f"Ошибка при обработке <i>: {e}")

                    a_tag = label.find('a')
                    if a_tag:
                        try:
                            row_data = {
                                'url': f'https://www.list-org.com{a_tag["href"]}',
                                'inn': target_number,
                                'name': a_tag.get_text(strip=True),
                                'source': 'list-org.com'
                            }
                            writer.writerow(row_data)
                        except Exception as e:
                            print(f"Ошибка при записи данных: {e}")
                    else:
                        print("Данные <a> не найдены для элемента, пропускаю.")

            except Exception as e:
                print(f"Общая ошибка в цикле страницы {i+1}: {e}")
            finally:
                print(f"Завершена обработка страницы {i+1}")


def clean_csv(input_file, output_file):
    with open(input_file, 'r', encoding='utf-8') as infile, \
         open(output_file, 'w', newline='', encoding='utf-8') as outfile:
        reader = csv.DictReader(infile)
        writer = csv.DictWriter(outfile, fieldnames=reader.fieldnames)
        writer.writeheader()

        for row in reader:
            if any(value.strip() == '' for value in row.values()):
                continue
            writer.writerow(row)


if __name__ == '__main__':

    user_agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Firefox/115.0",
        "Mozilla/5.0 (Windows NT 10.0; WOW64; rv:115.0) Gecko/20100101 Firefox/115.0",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.4 Safari/605.1.15",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Ubuntu; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Linux; Android 13; SM-G998U) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Mobile Safari/537.36",
        "Mozilla/5.0 (iPhone; CPU iPhone OS 16_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.4 Mobile/15E148 Safari/604.1",
        "Mozilla/5.0 (iPad; CPU OS 16_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.4 Mobile/15E148 Safari/604.1",
    ]

    headers = {
        "User-Agent": random.choice(user_agents),
        "Connection": "keep-alive",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Encoding": "gzip, deflate, br",
        "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
        "Cache-Control": "no-cache",
        "Referer": "https://www.list-org.com/",
    }

    session = requests.Session()
    session.headers.update(headers)
    parse_links(session)

    clean_csv('companies.csv', 'companies.csv')

