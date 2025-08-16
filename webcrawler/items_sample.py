# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy
import re
from itemloaders.processors import TakeFirst, MapCompose, Join


# 不要な文字を取り除く
def delete_char(element):
    if (element):
        return element.replace('(', '').replace(')', '')
    return element

# 全角スペースを半角スペースに変換
def space_zenkaku2hankaku(element):
    if (element):
        return element.replace('　', ' ')
    return element

# 緯度lat
def latitude(element):
    if (element):
        result = re.search(r"ll=\d{2}.\d*,", element)  # \dは数字を表す特殊文字
        if result is None:
            return ""
        res = result.group()
        return res[3:-1]
    return element

# 軽度lon
def longitude(element):
    if (element):
        result = re.search(r",\d{3}.\d*&z=", element)  # \dは数字を表す特殊文字
        if result is None:
            return ""
        res = result.group()
        return res[1:-3]
    return element

# 電話番号編集「-」を取る
def phone_edit(elm):
    if(elm):
        return elm.replace('-', '')
    return elm


class ItemsSample(scrapy.Item):
    # 情報元
    source = scrapy.Field(
        output_processor=Join('')
    )
    # 店の名前
    name = scrapy.Field(
        input_processor=MapCompose(str.strip),
        output_processor=Join('')
    )
    # 郵便番号
    zip_cd = scrapy.Field()
    # 住所
    address = scrapy.Field(
        input_processor=MapCompose(str.strip),
        output_processor=Join('')
    )
    # 緯度
    lat = scrapy.Field(
        input_processor=MapCompose(latitude),
        output_processor=Join('')
    )
    # 軽度
    lon = scrapy.Field(
        input_processor=MapCompose(longitude),
        output_processor=Join('')
    )
    # 画像
    image_url = scrapy.Field()
    # 電話番号
    phone = scrapy.Field(
        input_processor=MapCompose(str.strip, phone_edit),
        output_processor=Join('')
    )
    # URL
    url = scrapy.Field(
        input_processor=MapCompose(str.strip),
        output_processor=Join('')
    )
    # 営業時間
    open = scrapy.Field(
        input_processor=MapCompose(str.strip),
        output_processor=Join('')
    )
    # 定休日
    business_hour = scrapy.Field(
        input_processor=MapCompose(str.strip),
        output_processor=Join('')
    )
    # アクセス
    access = scrapy.Field(
        input_processor=MapCompose(str.strip),
        output_processor=Join('')
    )
    # 駐車場
    parking = scrapy.Field()
    # 個室
    private_room = scrapy.Field(
        input_processor=MapCompose(str.strip),
        output_processor=Join('')
    )
    # 座席数
    seat_count = scrapy.Field(
        input_processor=MapCompose(str.strip),
        output_processor=Join('')
    )
    # クレジットカード
    credit_card = scrapy.Field(
        input_processor=MapCompose(str.strip),
        output_processor=Join('')
    )
    # 備考
    note = scrapy.Field(
        input_processor=MapCompose(str.strip),
        output_processor=Join('')
    )
    # 作成日
    created_at = scrapy.Field(
        output_processor=Join('')
    )
