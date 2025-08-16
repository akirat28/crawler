import asyncio
import sys
import paramiko
import os
import logging
from dotenv import load_dotenv

# ログ設定（ファイルとコンソール両方に出力）
log_format = '%(asctime)s [%(levelname)s] %(message)s'
logging.basicConfig(
    level=logging.INFO,
    format=log_format,
    handlers=[
        logging.FileHandler('execute_all.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# .envファイルの読み込み
load_dotenv()

# 実行したいSpider名のリスト
spiders = [
  "omori_tennis",
  "google_ramen_tama",
  "google_ramen_shibuya",
  # 新しいスパイダーをここに追加
  ]

# 同時実行数の上限
MAX_CONCURRENT = 5

async def run_spider(spider_name, semaphore):
    async with semaphore:
        logger.info(f"開始: {spider_name}")
        process = await asyncio.create_subprocess_exec(
            sys.executable, "-m", "scrapy", "crawl", spider_name,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await process.communicate()

        if process.returncode == 0:
            logger.info(f"完了: {spider_name}")
        else:
            logger.error(f"エラー: {spider_name}\n{stderr.decode()}")

async def main():
    semaphore = asyncio.Semaphore(MAX_CONCURRENT)
    tasks = [run_spider(name, semaphore) for name in spiders]
    await asyncio.gather(*tasks)

import os
from ftplib import FTP

def clear_data_folder(folder_path):
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)
        logger.info(f"作成: {folder_path}")
        return
    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)
        if os.path.isfile(file_path):
            os.remove(file_path)
            logger.info(f"削除: {file_path}")

def upload_data_via_sftp_key(local_dir, sftp_host, sftp_port, sftp_user, key_path, remote_dir, passphrase=None):
    logger.info(f"SFTPアップロード開始: {local_dir} → {sftp_host}:{remote_dir}")
    key = paramiko.RSAKey.from_private_key_file(key_path, password=passphrase)
    transport = paramiko.Transport((sftp_host, sftp_port))
    transport.connect(username=sftp_user, pkey=key)
    sftp = paramiko.SFTPClient.from_transport(transport)
    try:
        try:
            sftp.chdir(remote_dir)
        except IOError:
            sftp.mkdir(remote_dir)
            sftp.chdir(remote_dir)
        for filename in os.listdir(local_dir):
            local_path = os.path.join(local_dir, filename)
            if os.path.isfile(local_path):
                logger.info(f"SFTPアップロード: {filename}")
                sftp.put(local_path, filename)
    finally:
        sftp.close()
        transport.close()
    logger.info("SFTPアップロード完了")

if __name__ == "__main__":
    # .envから設定を取得
    DATA_DIR = os.getenv("DATA_DIR", "./data")
    SFTP_HOST = os.getenv("SFTP_HOST")
    SFTP_PORT = int(os.getenv("SFTP_PORT", 22))
    SFTP_USER = os.getenv("SFTP_USER")
    SFTP_KEY = os.getenv("SFTP_KEY")
    SFTP_REMOTE_DIR = os.getenv("SFTP_REMOTE_DIR")
    SFTP_PASSPHRASE = os.getenv("SFTP_PASSPHRASE", None)

    # Scrapy実行前にDATA_DIRを空にする
    clear_data_folder(DATA_DIR)
    # Scrapyを並列で実行
    asyncio.run(main())
    
    # SFTPアップロード機能は無効化されています
    # if SFTP_HOST and SFTP_USER and SFTP_KEY and SFTP_REMOTE_DIR:
    #     upload_data_via_sftp_key(
    #         local_dir=DATA_DIR,
    #         sftp_host=SFTP_HOST,
    #         sftp_port=SFTP_PORT,
    #         sftp_user=SFTP_USER,
    #         key_path=SFTP_KEY,
    #         remote_dir=SFTP_REMOTE_DIR,
    #         passphrase=SFTP_PASSPHRASE
    #     )
    # else:
    logger.info("SFTPアップロードは無効化されています")