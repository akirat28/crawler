import scrapy
from scrapy_selenium import SeleniumRequest
from selenium import webdriver
from selenium.webdriver.chrome import service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.select import Select
from scrapy.selector import Selector
from scrapy.loader import ItemLoader
from webcrawler.items_common import WebpageItem
from time import sleep
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import webcrawler.Components.location as location
import webcrawler.Components.text_normalize as text_normalize
import datetime
import re


class CommonSpider(scrapy.Spider):
    name = "common"

    # ファイル名作成
    filename = "data/"+str(datetime.date.today())+"_"+name+".json"
    
    FEEDS = {
        filename: {
            'format': 'jsonlines',
            'encoding': 'utf8',
            'store_empty': False,
            'fields': None,
            'indent': 4,
        },
    }

    custom_settings = {
        'FEEDS': FEEDS
    }

    def start_requests(self):
        yield SeleniumRequest(
            # 焼肉店＊を対象とする
            url='https://XXXXXXXXXXXXXXXXXXXX.html',
            screenshot=False,
            wait_time=3,
            callback=self.parse,
        )

    def parse(self, response):
        try:
            driver = response.meta['driver']
            #表示されたらページの読み込みが完了したと判断できる要素を指定して待つ
            element = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//div[contains(@class,'zestoresearch_detail_map')]"))
            )
            sleep(1)
            #driver.save_screenshot("screenshots/00.open.png") # オープン時の画面保存

            # 全店舗Linkを取得する
            links = driver.find_elements(By.XPATH, '//div[@class="lists"]/ul/li//a')

            # URLs配列を保存する
            urls = []
            for link in links:
                urls.append(link.get_attribute('href'))

            for url in urls:
                print(url)

                driver.get(url)
                #表示されたらページの読み込みが完了したと判断できる要素を指定して待つ
                element = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, "//div[contains(@class,'zestoresearch_detail_map')]"))
                )
                # サーバに負荷をかけないよう3秒止める
                sleep(3) 
                
                # Scrapyにページを渡す
                html = driver.page_source
                shop = Selector(text=html)
                
                # 項目の編集
                res = self.parse_item(shop,url)
                yield res
        except Exception as e:
            print(e)
            return

    # 編集
    def parse_item(self, response, url):

        # 初期化
        zip_cd = ''
        phone = ''
        business_hour = ''
        holiday = ''
        credit_card = ''
        access = ''
        parking = ''
        private_room = ''
        seat_count = ''
        memo = ''

        # 各項目の編集
        # 店舗名
        name = response.xpath('//div[@class="shop"]//h2/text()').get().replace("\u3000", " ").strip()
        #住所
        address = "".join(response.xpath('//dt[h3[text()="住所"]]/following-sibling::dd/text()').getall())
        address = text_normalize.change_space_text(address)

        # # 住所と郵便番号が一緒に取得される場合に分離する
        # zip_cd = re.search(r'〒(\d{3}-\d{4})', address).group(1)
        # address = text_normalize.change_space_text(address.replace("〒"+zip_cd, ""))
        
        # 地図URL
        google_map_url = response.xpath('//div[@class="btn-map"]/a/@href').get()
        lat, lng = location.search(self.name, name, address, google_map_url)

        #郵便番号
        zip_cd = response.xpath('//dt[h3[text()="住所"]]/following-sibling::dd/span[@class="zip-code"]/text()').get().strip()
        #電話番号
        phone = response.xpath('//dt[h3[text()="電話番号"]]/following-sibling::dd/text()').get().strip()
        #営業時間
        business_hour = "\n".join(response.xpath('//dt[h3[text()="営業時間"]]/following-sibling::dd//text()').getall()).strip()
        business_hour = business_hour.replace("\t", '')
        
        
        loader = ItemLoader(item=WebpageItem(), selector=response)
        # 情報元
        loader.add_value('source', self.name)
        # 店舗名
        loader.add_value('title', name)
        # 住所 
        loader.add_value('address', address)
        # 緯度
        loader.add_value('lat', lat)
        # 軽度
        loader.add_value('lng', lng)
        # 郵便番号
        if(zip_cd):
            loader.add_value('zip_cd', zip_cd)
        # 電話番号
        if(phone):
            loader.add_value('phone', phone)
        # 営業時間
        if(business_hour):
            loader.add_value('business_hour', business_hour)
        # 定休日
        if(holiday):
            loader.add_value('holiday', holiday)
        # クレジットカード
        if(credit_card):
            loader.add_value('credit_card', credit_card)
        # アクセス
        if(access):
            loader.add_value('access', access)
        # 駐車場
        if(parking):
            loader.add_value('parking', parking)
        # 個室
        if(private_room):
            loader.add_value('private_room', private_room)
        # 座席数
        if(seat_count):
            loader.add_value('seat_count', seat_count)
        # 備考
        if(memo):
            loader.add_value('memo', memo)
        # URL
        loader.add_value('url', url)
        # 作成日
        loader.add_value('created_at', str(datetime.date.today()))

        return loader.load_item()
