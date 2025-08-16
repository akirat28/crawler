import googlemaps
import os
import sqlite3
import unicodedata
import re
import datetime
import urllib.request
import requests
from urllib.parse import unquote

geocode_lat = ""
geocode_lng = ""
dbname = 'webcrawler_location.db'
conn = sqlite3.connect(dbname)

# DBがなければ作成
cur = conn.cursor()
cur.execute('CREATE TABLE IF NOT EXISTS geo (id INTEGER PRIMARY KEY AUTOINCREMENT,comp_name STRING, shop_name STRING, address STRING, lat STRING, lng STRING)')

# URLが短縮URLだった場合は短縮URLを展開する
def decode_url2short_address(url):
    """
    URLを短縮URLに変換する
    """
    try:
        if(url.find("goo.gl") != -1):
            #to many requestsが出やすいため、チェックが必要
            # with open('geocode_error.log', 'a', encoding='utf-8') as f:
            #     f.write(f"{datetime.datetime.now()} - SHORT URL SKIP - url={url}\n")
            # return url
            
            short_url = url
            expand_url = urllib.request.urlopen(short_url).geturl()
            return expand_url
    except Exception as e:
        error_msg = f"Error in decode_url2short_address: {e}"
        print(error_msg)
        # エラーログをファイルに書き出す
        with open('geocode_error.log', 'a', encoding='utf-8') as f:
            f.write(f"{datetime.datetime.now()} - ERROR - url={url}: {error_msg}\n")
    return url

# URLからplace_idを探す
def seek_url2place_id(url):
    """
    URLからplace_idを取得する
    """
    pattern = r"place_id:([^&]+)"
    match = re.search(pattern, url)
    if match:
        return match.group(1)  # place_idを返す
    return ""

# URLのembedからplace_idを探す
def seek_embed2place_id(url):
    """
    URLのembedからplace_idを取得する
    """
    # 正規表現で1s0xで始まり!が見つかるまでの文字列を取得する
    pattern = r"1s0x([^!]+)"

    match = re.search(pattern, url)
    if match:
        data = match.group(1).split("%3A")
        if len(data) < 2:
            return ''
        place_id = data[1]  # place_idを返す
        # 16進数を10進数に変換する
        dec = int(place_id, 16)
        return dec
    return ''

# URLからgeocodeを探す
def seek_url2geocode(url):
    """
    URLからgeocodeを取得する
    """
    pattern = r"q=([^&]+)"
    match = re.search(pattern, url)
    if match:
        return match.group(1)  # place_idを返す
    return ""

# place_idでGoogleGeocoderでgeocodeを求める
def get_place_id2geocode(place_id):
    """
    place_idでGoogleGeocoderでgeocodeを求める
    """
    try:
        gm = googlemaps.Client(key=os.environ['GOOGLE_API_KEY'])
        
        # Place Details APIを使用して場所の詳細情報を取得
        place_details = gm.place(place_id, fields=['geometry'])
        
        if place_details['status'] == 'OK':
            location = place_details['result']['geometry']['location']
            return [str(location['lat']),str(location['lng'])]
        else:
            return ["", ""]
    except Exception as e:
        error_msg = f"Error in get_place_id2geocode: {e}"
        print(error_msg)
        # エラーログをファイルに書き出す
        with open('geocode_error.log', 'a', encoding='utf-8') as f:
            f.write(f"{datetime.datetime.now()} - ERROR - place_id={place_id}: {error_msg}\n")
        return ["", ""]


# embed_idでGoogleGeocoderでgeocodeを求める
def get_embed_id2geocode(embed_id):
    """
    embed_idでGoogleGeocoderでgeocodeを求める
    """
    try:
        url = "https://maps.googleapis.com/maps/api/place/details/json"
        params = {"cid": embed_id, "key": os.environ['GOOGLE_API_KEY']}
        
        response = requests.get(url, params=params)
        response_data = response.json()

        if response_data["status"] == "OK":
            # Extract geometry location
            location = response_data["result"]["geometry"]["location"]
            return [str(location['lat']),str(location['lng'])]
        else:
            return ["", ""]
    except Exception as e:
        error_msg = f"Error in get_embed_id2geocode: {e}"
        print(error_msg)
        # エラーログをファイルに書き出す
        with open('geocode_error.log', 'a', encoding='utf-8') as f:
            f.write(f"{datetime.datetime.now()} - ERROR - embed_id={embed_id}: {error_msg}\n")
        return ["", ""]

def get_address2geocode(address):
    """
    住所からジオコードを取得する
    """

    if not address:
        return ["", ""]
    
    try:
        gm = googlemaps.Client(key=os.environ['GOOGLE_API_KEY'])
        geocode_result = gm.geocode(address)
        
        if geocode_result and len(geocode_result) > 0:
            location = geocode_result[0]['geometry']['location']
            return [str(location['lat']), str(location['lng'])]
        else:
            return ["", ""]
    except Exception as e:
        error_msg = f"Error in get_address2geocode: {e}"
        print(error_msg)
        # エラーログをファイルに書き出す
        with open('geocode_error.log', 'a', encoding='utf-8') as f:
            f.write(f"{datetime.datetime.now()} - ERROR - address={address}: {error_msg}\n")
        return ["", ""]

def Normalization(text):
    """
    文字列の正規化
    """
    # 改行を削除
    text = text.replace("\n", " ").strip()
    # 全角数字を半角数字に変換
    text = re.sub(r'[０-９]', lambda m: str(int(unicodedata.normalize('NFKC', m.group()))), text)
    # 空白文字を半角スペースに変換
    text = re.sub(r'\s', ' ', text)
    # 連続する空白文字を削除
    text = re.sub(r'\s+', ' ', text)
    return text

def search(comp_name, shop_name, address = "", map_url = ""):
    """
    店舗の位置情報を検索する
    
    Parameters:
    comp_name (str): 会社名
    shop_name (str): 店舗名
    address (str): 住所
    map_url (str): GoogleマップのURL
    
    Returns:
    tuple: (緯度, 経度)のタプル。取得できない場合は("", "")を返す
    """
    # 文字列の正規化 -----------------------------------------
    shop_name = Normalization(shop_name)
    address = Normalization(address)

    # DBをcomp_nameとshop_nameで検索する
    cur.execute("SELECT * FROM geo WHERE comp_name = :comp_name AND shop_name = :shop_name;",
                {'comp_name': comp_name, 'shop_name': shop_name})
    result = cur.fetchone()
    if result:
        # 小数点第７位以下を四捨五入する
        lat = round(result[4], 7)
        lng = round(result[5], 7)
        return [str(lat), str(lng)]

    
    # 見つからなかったら以下の処理を行う
    # addressとmap_urlが両方が空の場合はエラーとする
    if (address == "" and map_url == ""):
        return ["", ""]

    # addressとmap_urlが両方が入力されている場合はmap_url優先で検索する。エラーが出た場合はaddressで検索する
    place_id = ""
    geocode = ""
    embed_id = ""
    word = ""
    location = ["", ""]

    # map_urlが短縮URLだったらデコードする
    if (map_url != ""):
        map_url = decode_url2short_address(map_url)

    # 取得するタイプの判別（place_idかgeocodeか）
    if (map_url != ""):
        #map_urlの文字列内で!3dから次に!が出現するまでの文字列と!4dから次に!が出現するまでの文字列を正規表現で取得
        pattern = r'!3d(-?\d+\.\d+).*?!4d(-?\d+\.\d+)'
        match = re.search(pattern, map_url)
        if match:
            #緯度と経度を取得して配列に保存する
            lat = match.group(1)
            lng = match.group(2)
            geocode = str(lat) + "," + str(lng)
        else:
            place_id = seek_url2place_id(map_url)
            if(place_id == ""):
                embed_id = seek_embed2place_id(map_url)
                if(embed_id == ""):
                    pattern = r'q=([^&]*)'
                    match = re.search(pattern, map_url)
                    if match:
                        # 緯度と経度を取得して配列に保存する
                        # 空白文字を半角スペースに変換
                        # 正規表現で999.9999999,999.9999999の形式か検索する
                        pattern = r'^-?\d+(\.\d+)?,-?\d+(\.\d+)?$'
                        if re.match(pattern, match.group(1)):
                            geocode = match.group(1)
                        else:
                            word = unquote(match.group(1))
                    else:
                        # place_id,embed_idが見つからなかったらgeocodeを取得する
                        geocode = seek_url2geocode(map_url)
    
    # place_idが見つかった場合はplace_idからgeocodeを取得する
    if place_id != "":
        location = get_place_id2geocode(place_id)
    elif embed_id != "":
        location = get_embed_id2geocode(embed_id)
        if(location[0] == "" or location[1] == ""):
            location = get_address2geocode(address)
    # geocodeが見つかった場合はそれを使う
    elif geocode != "":
        # geocodeが数字とカンマで区切られた文字列になっているか
        pattern = r'^-?\d+(\.\d+)?,-?\d+(\.\d+)?$'
        if bool(re.match(pattern, geocode)):
            geocode_type = "geocode"
            location = geocode.split(",")
        else:
            # geocodeが数字以外の文字列になっている場合は
            geocode_type = "text"
            #geodode文字列をurlEncodeでデコードする
            if(word != ""):
                location = get_address2geocode(word)
            else:
                location = get_address2geocode(address)
        
            
    # どちらも見つからなかった場合はaddressからgeocodeする
    elif address != "":
        if(word != ""):
            location = get_address2geocode(word)
        else:
            location = get_address2geocode(address)
    
    # geocode情報をDBに保存する
    try:
        # location[0]とlocation[1]の値が小数点第７位までとして四捨五入する
        location[0] = round(float(location[0]), 7)
        location[1] = round(float(location[1]), 7)
        
        if(location and len(location) >= 2 and location[0] != "" and location[1] != ""):
            cur.execute("INSERT INTO geo (comp_name, shop_name, address, lat, lng) VALUES (:comp_name, :shop_name, :address, :lat, :lng )", {
                        'comp_name': comp_name, 'shop_name': shop_name, 'address': address, 'lat': location[0], 'lng': location[1]})
        else:
            error_msg = f"Geocode not found for shop: {shop_name}"
            print(error_msg)
            # エラーログをファイルに書き出す
            with open('geocode_error.log', 'a', encoding='utf-8') as f:
                f.write(f"{datetime.datetime.now()} - ERROR - comp_name={comp_name}, shop_name={shop_name}, address={address}, map_url={map_url}: {error_msg}\n")
    except sqlite3.Error as e:
        error_msg = f"sqlite3.Error occurred: {e.args[0]}"
        print(error_msg)
        # エラーログをファイルに書き出す
        with open('geocode_error.log', 'a', encoding='utf-8') as f:
            f.write(f"{datetime.datetime.now()} - ERROR - DB Insert Error - comp_name={comp_name}, shop_name={shop_name}: {error_msg}\n")
    conn.commit()
    
    # 結果を返却する
    if location and len(location) >= 2:
        return (str(location[0]), str(location[1]))
    else:
        return ("", "")