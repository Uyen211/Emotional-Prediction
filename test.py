import certifi
import os

os.environ['SSL_CERT_FILE'] = certifi.where()


import snscrape.modules.twitter as sntwitter

import requests

# Tạo session mới có user-agent
session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Safari/537.36"
})
session.verify = False  # nếu SSL lỗi

# Patch vào snscrape
sntwitter.TwitterSearchScraper._session = session

query = "openAI lang:en"
for tweet in sntwitter.TwitterSearchScraper(query).get_items():
    print(tweet.content)
    break

 