# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy
import re
from itemloaders.processors import TakeFirst, MapCompose, Join
import webcrawler.Components.item_edit as IE

class WebpageItem(scrapy.Item):
    # 情報元
    source = scrapy.Field(
        output_processor=Join('')
    )
    # タイトル
    title = scrapy.Field(
        input_processor=MapCompose(str.strip),
        output_processor=Join('')
    )
    # 住所
    address = scrapy.Field(
        input_processor=MapCompose(str.strip, IE.edit_address),
        output_processor=Join('')
    )
    # URL
    url = scrapy.Field(
        input_processor=MapCompose(str.strip),
        output_processor=Join('')
    )
    # リンク (Google検索結果用)
    link = scrapy.Field(
        input_processor=MapCompose(str.strip),
        output_processor=Join('')
    )
    # チェック日 (Google検索結果用)
    chake_date = scrapy.Field(
        output_processor=Join('')
    )
    # 検索日 (Google検索結果用)
    search_date = scrapy.Field(
        output_processor=Join('')
    )
    # 作成日
    created_at = scrapy.Field(
        output_processor=Join('')
    )
