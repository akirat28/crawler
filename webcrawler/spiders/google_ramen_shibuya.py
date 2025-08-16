# -*- coding: utf-8 -*-
import scrapy
from scrapy_selenium import SeleniumRequest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from scrapy.loader import ItemLoader
from webcrawler.items_common import WebpageItem
import datetime
import logging
import time
import urllib.parse
from urllib.parse import urlparse

class GoogleRamenShibuyaSpider(scrapy.Spider):
    # Spiderの名前と設定
    name = 'google_ramen_shibuya'
    allowed_domains = ['www.google.com', 'google.com']
    
    # Google検索のキーワード\
    google_search_word = "渋谷区 ラーメン"
    
    # 取得する最大ページ数
    max_pages = 10
    
    # 除外するドメインリスト
    excluded_domains = [
        'google.com',
        'tabelog.com',
        'retty.me', 
        'hotpepper.jp',
        'favy.jp',
        'mapfan.com',
        'mapple.net',
        'cookdoor.jp',
        'magazine.vacan.com',
        'jalan.net',
        'ramendb.supleks.jp',
        'navitime.co.jp',
        'susurulab.co.jp',
        'itmedia.co.jp',
        'gnavi.co.jp',
        'ekitan.com',
        'intero.ae',
        'tripadvisor.jp',
        'hitosara.com',
        'haraheri.net',
        'prtimes.jp',
        'ietty.me'
    ]
    
    # 除外するタイトルキーワード
    excluded_title_keywords = [
        '一覧',
        'リスト',
        'ランキング',
        'ブログ',
        '検索',
        '結果',
        'まとめ',
        '求人',
        '地図'
    ]
    
    # ファイル名作成
    filename = f"data/{datetime.date.today()}_google_ramen_shibuya.json"
    
    FEEDS = {
        filename: {
            'format': 'jsonlines',
            'encoding': 'utf8',
            'store_empty': False,
            'fields': ['url', 'title', 'search_date'],
            'indent': 4,
        },
    }

    custom_settings = {
        'FEEDS': FEEDS,
        'DOWNLOAD_DELAY': 5,  # Google検索のため間隔を長めに設定
        'ROBOTSTXT_OBEY': False,  # Google検索のためrobots.txtを無視
        'USER_AGENT': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    }

    def start_requests(self):
        # 指定されたGoogle検索URL
        search_word = urllib.parse.quote(self.google_search_word)
        
        start_url = "https://www.google.com/search?q=" + search_word
        
        yield SeleniumRequest(
            url=start_url,
            callback=self.parse,
            meta={'page': 1},
            wait_time=5,
            screenshot=False
        )

    def parse(self, response):
        driver = response.meta['driver']
        current_page = response.meta.get('page', 1)
        
        logging.info(f"Google検索結果ページ {current_page} を処理中...")
        
        # ページの読み込み完了を待つ
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div#search"))
            )
        except Exception as e:
            logging.warning(f"ページ読み込み待機中にエラー: {e}")
        
        time.sleep(3)  # 追加の待機時間
        
        # 検索結果のリンクを取得（複数のセレクターを試行）
        search_results = []
        selectors = [
            "div.g h3 a",  # 一般的な検索結果
            "div[data-ved] h3 a",  # データ属性付き
            "h3 a",  # シンプルなh3内のリンク
            "a h3",  # aタグ内のh3要素
        ]
        
        for selector in selectors:
            search_results = driver.find_elements(By.CSS_SELECTOR, selector)
            if search_results:
                logging.info(f"セレクター '{selector}' で {len(search_results)} 件の結果を発見")
                break
        
        if not search_results:
            logging.warning("検索結果が見つかりませんでした。ページソースを確認中...")
            # デバッグ用: ページタイトルを確認
            page_title = driver.title
            logging.info(f"ページタイトル: {page_title}")
            
            # すべてのリンクを取得して確認
            all_links = driver.find_elements(By.TAG_NAME, "a")
            logging.info(f"ページ内の全リンク数: {len(all_links)}")
            
            # 最初の10個のリンクのhrefとテキストを表示
            for i, link in enumerate(all_links[:10]):
                href = link.get_attribute('href')
                text = link.text.strip()
                if href and 'http' in href:
                    logging.info(f"リンク {i+1}: {text[:50]} - {href[:100]}")
        
        search_results = search_results or []
        
        logging.info(f"ページ {current_page} で {len(search_results)} 件の検索結果を発見")
        
        for i, result in enumerate(search_results):
            try:
                # 複数の方法でhrefを取得を試行
                link = None
                title = None
                
                # リンク取得の試行
                try:
                    link = result.get_attribute('href')
                    if not link:
                        # 親要素のaタグを探す
                        parent_a = result.find_element(By.XPATH, "./ancestor-or-self::a")
                        if parent_a:
                            link = parent_a.get_attribute('href')
                except:
                    try:
                        # h3要素からaタグを探す
                        a_element = result.find_element(By.XPATH, ".//a")
                        link = a_element.get_attribute('href')
                    except:
                        pass
                
                # タイトル取得の試行
                try:
                    title = result.text.strip()
                    if not title:
                        # h3内のテキストを取得
                        h3_element = result.find_element(By.XPATH, ".//h3")
                        title = h3_element.text.strip()
                except:
                    pass
                
                logging.debug(f"要素 {i+1}: link='{link}', title='{title}'")
                
                if link and title:
                    if self.is_valid_link(link) and self.is_valid_title(title):
                        # WebpageItemに追加
                        loader = ItemLoader(item=WebpageItem())
                        loader.add_value('url', link)
                        loader.add_value('title', title)
                        loader.add_value('search_date', datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
                        
                        logging.info(f"有効なリンクを発見: {title} - {link}")
                        yield loader.load_item()
                    else:
                        logging.info(f"除外されたリンク: {title} - {link}")
                else:
                    logging.warning(f"要素 {i+1}: リンクまたはタイトルが取得できませんでした (link={bool(link)}, title={bool(title)})")
                    
            except Exception as e:
                logging.warning(f"検索結果 {i+1} の処理中にエラー: {e}")
                continue
        
        # 次のページがあれば処理（最大max_pagesページまで）
        if current_page < self.max_pages:
            next_page_link = self.get_next_page_link(driver)
            if next_page_link:
                logging.info(f"ページ {current_page + 1} に移動中...")
                yield SeleniumRequest(
                    url=next_page_link,
                    callback=self.parse,
                    meta={'page': current_page + 1},
                    wait_time=5,
                    screenshot=False
                )
            else:
                logging.info("次のページが見つかりませんでした")
        else:
            logging.info(f"{self.max_pages}ページまで処理完了しました")

    def is_valid_link(self, link):
        """
        リンクが有効かどうかをチェック（除外ドメインと地図情報を除外）
        """
        if not link or not link.startswith('http'):
            return False
            
        try:
            parsed_url = urlparse(link)
            domain = parsed_url.netloc.lower()
            full_url = link.lower()
            
            # Google内部リンク（地図、検索関連）を除外
            google_internal_patterns = [
                'google.com/search',
                'google.com/maps',
                'tbm=lcl',  # ローカル検索（地図）
                'rflfq=1',  # 地図関連パラメータ
            ]
            
            for pattern in google_internal_patterns:
                if pattern in full_url:
                    logging.debug(f"Google内部リンクのため除外: {link}")
                    return False
            
            # 除外ドメインをチェック
            for excluded_domain in self.excluded_domains:
                if excluded_domain in domain:
                    logging.debug(f"除外ドメインのため無視: {domain}")
                    return False
                    
            return True
            
        except Exception as e:
            logging.warning(f"URL解析エラー: {e}")
            return False

    def is_valid_title(self, title):
        """
        タイトルが有効かどうかをチェック（除外キーワードを確認）
        """
        if not title:
            return False
            
        # 除外キーワードをチェック
        for keyword in self.excluded_title_keywords:
            if keyword in title:
                logging.debug(f"除外キーワード '{keyword}' を含むタイトルのため除外: {title}")
                return False
                
        return True

    def get_next_page_link(self, driver):
        """
        次のページのリンクを取得
        """
        try:
            logging.info("次のページリンクを検索中...")
            
            # 複数のセレクターパターンを試行
            next_selectors = [
                # 最新のGoogle検索結果ページ用セレクター
                "a[aria-label='次へ']",
                "a[aria-label='Next']", 
                "a[id='pnnext']",  # Google検索の「次へ」ボタン
                "a[aria-label='次のページ']",
                "span[aria-label='次へ'] a",
                # ページネーション内の次のページ
                "div[role='navigation'] a[aria-label='次へ']",
                "table[role='presentation'] a[aria-label='次へ']",
                # 一般的なページネーション
                "a:contains('次へ')",
                "a:contains('Next')",
                "a:contains('›')",
                "a:contains('>')"
            ]
            
            for selector in next_selectors:
                try:
                    if ':contains(' in selector:
                        # XPath版のcontainsを使用
                        text_to_find = selector.split(':contains(')[1].split(')')[0].strip("'")
                        xpath_selector = f"//a[contains(text(), '{text_to_find}')]"
                        next_buttons = driver.find_elements(By.XPATH, xpath_selector)
                    else:
                        next_buttons = driver.find_elements(By.CSS_SELECTOR, selector)
                    
                    if next_buttons:
                        href = next_buttons[0].get_attribute('href')
                        if href and 'start=' in href:  # Googleの検索結果URLにはstart=パラメータが含まれる
                            logging.info(f"次ページリンクを発見: セレクター '{selector}' -> {href}")
                            return href
                        else:
                            logging.debug(f"セレクター '{selector}' で要素は見つかったが、有効なhrefではない: {href}")
                except Exception as selector_error:
                    logging.debug(f"セレクター '{selector}' でエラー: {selector_error}")
                    continue
            
            # ページ番号のリンクも試す（改良版）
            logging.info("ページ番号リンクを検索中...")
            page_number_selectors = [
                "table[role='presentation'] a",
                "div[role='navigation'] a",
                "td a",
                "span a"
            ]
            
            for selector in page_number_selectors:
                try:
                    page_links = driver.find_elements(By.CSS_SELECTOR, selector)
                    for link in page_links:
                        text = link.text.strip()
                        href = link.get_attribute('href')
                        if text.isdigit() and href and 'start=' in href:
                            page_num = int(text)
                            logging.info(f"ページ番号リンクを発見: ページ {page_num} -> {href}")
                            return href
                except Exception as selector_error:
                    logging.debug(f"ページ番号セレクター '{selector}' でエラー: {selector_error}")
                    continue
            
            # デバッグ用: ページ内のリンクを確認
            logging.warning("次ページリンクが見つかりません。ページ内のナビゲーション要素を確認中...")
            all_links = driver.find_elements(By.TAG_NAME, "a")
            nav_links = []
            for link in all_links:
                href = link.get_attribute('href')
                text = link.text.strip()
                aria_label = link.get_attribute('aria-label')
                if href and ('start=' in href or '次' in (text + str(aria_label))):
                    nav_links.append(f"text='{text}', aria-label='{aria_label}', href='{href[:100]}'")
            
            if nav_links:
                logging.info(f"ナビゲーション関連のリンク {len(nav_links)} 件:")
                for nav_link in nav_links[:5]:  # 最初の5件だけ表示
                    logging.info(f"  {nav_link}")
            else:
                logging.warning("ナビゲーション関連のリンクが見つかりませんでした")
                        
        except Exception as e:
            logging.error(f"次ページリンク取得中に予期しないエラー: {e}")
            
        return None