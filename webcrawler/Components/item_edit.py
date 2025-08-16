import googlemaps
import os
import sqlite3
import unicodedata
import re

geocode_lat = ""
geocode_lng = ""


def edit_zankaku2hankaku(elm):
    """
    全角英数字を半角英数字に変換

    Args:
        elm (str): 文字列

    Returns:
        str: 編集済み文字列_
    """
    if(elm):
        return unicodedata.normalize('NFKC', elm).strip()
    return ""

def edit_phone(elm):
    """
    電話番号編集
    1)全角数字を半角数字に
    2)「-」を除去
    3)スペースを除去

    Args:
        elm (str): 電話番号文字列

    Returns:
        str: 編集済み電話番号
    """
    if (elm):
        return unicodedata.normalize('NFKC', elm).replace('-', '').replace('ー', '').replace('‐', '').replace('－', '').replace('−', '').strip()
    return ""


def edit_name(elm):
    """
    店舗名編集
    1)全角スペースを半角スペースに変換

    Args:
        elm (str): 店舗名

    Returns:
        str: 編集済み店舗名
    """
    if (elm):
        return elm.replace('　', ' ').strip()
    return ""


def edit_zipcd(elm):
    """
    郵便号編集
    1)全角数字を半角数字に
    2)「-」を除去
    3)スペースを除去

    Args:
        elm (str): 郵便番号文字列

    Returns:
        str: 編集済み郵便番号
    """
    if (elm):
        return unicodedata.normalize('NFKC', elm).replace('〒', '').replace('-', '').replace('ー', '').replace('－', '').replace('‐', '').replace('−', '').strip()
    return ""

def edit_address(elm):
    if (elm):
        # 改行を削除
        elm = elm.replace("\n", " ").strip()
        # 全角数字を半角数字に変換
        elm = re.sub(r'[０-９]', lambda m: str(int(unicodedata.normalize('NFKC', m.group()))), elm)
        # 空白文字を半角スペースに変換
        elm = re.sub(r'\s', ' ', elm)
        # 連続する空白文字を削除
        elm = re.sub(r'\s+', ' ', elm)
        return elm.strip()
    return ""

def geoSearch(address):
    """
    GoogleGeocorderを使い住所情報から座標を求める
    求めた座標情報はglobal変数geocode_lat,geocode_lngに保存する。

    Args:
        address (str): 住所文字列
    """
    global geocode_lat
    global geocode_lng

    geocode_lat = ""
    geocode_lng = ""

    dbname = 'geoCoder.db'
    conn = sqlite3.connect(dbname)

    # DBがなければ作成
    cur = conn.cursor()
    cur.execute('CREATE TABLE IF NOT EXISTS geo (id INTEGER PRIMARY KEY AUTOINCREMENT,address STRING, lat STRING, lng STRING)')

    if (address):
        # 住所文字列の正規化
        address = unicodedata.normalize('NFKC', address).replace('　', ' ').replace('－', '-').replace('‐', '-').replace('−', '-').replace("\r\n", ' ').strip()
        # 住所部分のみ取り出す
        #tmp = tmp.split()[0]

        # geoDBに同じ住所が存在するか
        cur.execute("SELECT * FROM geo WHERE address = :address;",
                    {'address': address})
        result = cur.fetchone()
        if result == None:
            # 存在しない
            gm = googlemaps.Client(key=os.environ['GOOGLE_API_KEY'])
            res = gm.geocode(address)
            # geocode_lat = str(res[0]['geometry']['location']['lat'])
            # geocode_lng = str(res[0]['geometry']['location']['lng'])
            if(len(res) == 0):
                geocode_lat = ""
                geocode_lng = ""
            else:
                geocode_lat = str(round(res[0]['geometry']['location']['lat'], 7))
                geocode_lng = str(round(res[0]['geometry']['location']['lng'], 7))
            try:
                cur.execute("INSERT INTO geo (address, lat, lng) VALUES (:address, :lat, :lng )", {
                            'address': address, 'lat': geocode_lat, 'lng': geocode_lng})
            except sqlite3.Error as e:
                print('sqlite3.Error occurred:', e.args[0])
                geocode_lat = ""
                geocode_lng = ""
            conn.commit()
        else:
            # 存在するときはDBから取得して返却
            geocode_lat = str(result[2])
            geocode_lng = str(result[3])

        conn.close()

        return address

def getGeoLat(self):
    """
    geoSearchで求めた緯度(lat)を返却

    Returns:
        str: 緯度
    """
    return geocode_lat

def getGeoLng(self):
    """
    geoSearchで求めた経度(lng)を返却

    Returns:
        str: 経度
    """
    return geocode_lng
