# -*- coding: utf-8 -*-
"""
大容量対応・段階的スキャンシステム
500GB画像ファイル対応版
"""

import os
import json
import time
import threading
from pathlib import Path
from datetime import datetime
import logging
import sqlite3

# ログ設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    handlers=[
        logging.FileHandler('large_scale_scan.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class LargeScaleImageManager:
    """大容量画像管理システム"""
    
    def __init__(self):
        self.db_file = "image_index.db"
        self.karute_path = None
        self.scanning = False
        self.scan_thread = None
        self.processed_count = 0
        self.total_size_gb = 0
        
        # データベース初期化
        self.init_database()
        logger.info("🗄️ 大容量画像管理システム初期化完了")
    
    def init_database(self):
        """画像インデックス用データベース初期化"""
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            # 画像ファイルテーブル
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS images (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_path TEXT UNIQUE,
                    patient_folder TEXT,
                    file_name TEXT,
                    file_size INTEGER,
                    modified_date TEXT,
                    scan_date TEXT,
                    processed BOOLEAN DEFAULT 0,
                    diagnosis_result TEXT
                )
            ''')
            
            # 患者フォルダテーブル
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS patient_folders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    folder_path TEXT UNIQUE,
                    folder_name TEXT,
                    image_count INTEGER,
                    total_size_gb REAL,
                    last_scan TEXT,
                    status TEXT DEFAULT 'pending'
                )
            ''')
            
            # スキャン進捗テーブル
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS scan_progress (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    scan_session TEXT,
                    start_time TEXT,
                    end_time TEXT,
                    folders_scanned INTEGER,
                    files_found INTEGER,
                    total_size_gb REAL,
                    status TEXT
                )
            ''')
            
            conn.commit()
            conn.close()
            logger.info("✅ データベース初期化完了")
            
        except Exception as e:
            logger.error(f"❌ データベース初期化エラー: {e}")
    
    def find_karute_quick(self):
        """karute フォルダ高速検索"""
        logger.info("🔍 karuteフォルダ高速検索")
        
        # 一般的なUSBドライブのみチェック
        priority_drives = ['D', 'E', 'F', 'G', 'H']
        
        for drive in priority_drives:
            karute_path = f"{drive}:\\karute"
            if os.path.exists(karute_path):
                # 簡単な検証（1つでもサブフォルダがあるか）
                try:
                    subdirs = [d for d in os.listdir(karute_path) 
                              if os.path.isdir(os.path.join(karute_path, d))]
                    if subdirs:
                        self.karute_path = karute_path
                        logger.info(f"✅ karute発見: {karute_path} ({len(subdirs)}フォルダ)")
                        return karute_path
                except:
                    continue
        
        logger.warning("❌ karuteフォルダが見つかりません")
        return None
    
    def start_background_indexing(self):
        """バックグラウンドインデックス作成開始"""
        if not self.karute_path:
            logger.error("❌ karuteパスが設定されていません")
            return False
        
        if self.scanning:
            logger.warning("⚠️ 既にスキャン中です")
            return False
        
        logger.info("🔄 バックグラウンドインデックス作成開始")
        self.scanning = True
        self.scan_thread = threading.Thread(target=self._background_scan_worker, daemon=True)
        self.scan_thread.start()
        
        return True
    
    def _background_scan_worker(self):
        """バックグラウンドスキャンワーカー"""
        scan_session = datetime.now().strftime('%Y%m%d_%H%M%S')
        logger.info(f"📋 スキャンセッション開始: {scan_session}")
        
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            # スキャン開始記録
            cursor.execute('''
                INSERT INTO scan_progress (scan_session, start_time, status)
                VALUES (?, ?, ?)
            ''', (scan_session, datetime.now().isoformat(), 'running'))
            conn.commit()
            
            # 患者フォルダを段階的にスキャン
            patient_folders = self._get_patient_folders()
            
            for i, folder_path in enumerate(patient_folders, 1):
                if not self.scanning:  # 停止要求チェック
                    break
                
                logger.info(f"📂 患者フォルダスキャン {i}/{len(patient_folders)}: {os.path.basename(folder_path)}")
                
                # フォルダ内画像ファイルをインデックス
                self._index_folder_images(folder_path, conn, cursor)
                
                # 進捗表示（10フォルダごと）
                if i % 10 == 0:
                    progress = (i / len(patient_folders)) * 100
                    logger.info(f"📈 進捗: {i}/{len(patient_folders)} ({progress:.1f}%)")
                
                # CPU負荷軽減のため少し待機
                time.sleep(0.1)
            
            # スキャン完了記録
            cursor.execute('''
                UPDATE scan_progress 
                SET end_time = ?, status = ?, folders_scanned = ?, files_found = ?
                WHERE scan_session = ?
            ''', (
                datetime.now().isoformat(), 'completed', 
                len(patient_folders), self.processed_count, scan_session
            ))
            conn.commit()
            conn.close()
            
            logger.info(f"✅ バックグラウンドスキャン完了: {self.processed_count}ファイル")
            
        except Exception as e:
            logger.error(f"❌ バックグラウンドスキャンエラー: {e}")
        finally:
            self.scanning = False
    
    def _get_patient_folders(self):
        """患者フォルダリスト取得"""
        patient_folders = []
        
        try:
            for item in os.listdir(self.karute_path):
                item_path = os.path.join(self.karute_path, item)
                if os.path.isdir(item_path):
                    patient_folders.append(item_path)
        except Exception as e:
            logger.error(f"❌ 患者フォルダ取得エラー: {e}")
        
        return patient_folders
    
    def _index_folder_images(self, folder_path, conn, cursor):
        """フォルダ内画像ファイルをインデックス"""
        image_extensions = {'.jpg', '.jpeg', '.png', '.tiff', '.tif', '.dcm', '.bmp'}
        folder_name = os.path.basename(folder_path)
        
        folder_images = 0
        folder_size = 0
        
        try:
            # フォルダ内を再帰的にスキャン（制限付き）
            for root, dirs, files in os.walk(folder_path):
                # 深すぎる階層は無視（パフォーマンス対策）
                level = root.replace(folder_path, '').count(os.sep)
                if level > 5:
                    dirs.clear()  # サブディレクトリをスキップ
                    continue
                
                for file in files:
                    file_path = os.path.join(root, file)
                    file_ext = Path(file).suffix.lower()
                    
                    if file_ext in image_extensions:
                        try:
                            # ファイル情報取得
                            stat_info = os.stat(file_path)
                            file_size = stat_info.st_size
                            modified_date = datetime.fromtimestamp(stat_info.st_mtime).isoformat()
                            
                            # データベースに挿入（重複チェック付き）
                            cursor.execute('''
                                INSERT OR IGNORE INTO images 
                                (file_path, patient_folder, file_name, file_size, modified_date, scan_date)
                                VALUES (?, ?, ?, ?, ?, ?)
                            ''', (
                                file_path, folder_name, file, file_size, 
                                modified_date, datetime.now().isoformat()
                            ))
                            
                            folder_images += 1
                            folder_size += file_size
                            self.processed_count += 1
                            
                        except Exception as e:
                            logger.debug(f"⚠️ ファイル情報取得エラー {file_path}: {e}")
                
                # 1000ファイルごとにコミット（メモリ節約）
                if self.processed_count % 1000 == 0:
                    conn.commit()
                    logger.info(f"💾 中間保存: {self.processed_count}ファイル処理済み")
        
        except Exception as e:
            logger.warning(f"⚠️ フォルダスキャンエラー {folder_path}: {e}")
        
        # 患者フォルダ情報を記録
        try:
            folder_size_gb = folder_size / (1024**3)
            cursor.execute('''
                INSERT OR REPLACE INTO patient_folders 
                (folder_path, folder_name, image_count, total_size_gb, last_scan)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                folder_path, folder_name, folder_images, folder_size_gb, 
                datetime.now().isoformat()
            ))
            conn.commit()
            
        except Exception as e:
            logger.error(f"❌ 患者フォルダ記録エラー: {e}")
    
    def get_scan_status(self):
        """スキャン状況取得"""
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            # 全体統計
            cursor.execute('SELECT COUNT(*), SUM(file_size) FROM images')
            total_files, total_size = cursor.fetchone()
            total_size_gb = (total_size or 0) / (1024**3)
            
            # 患者フォルダ統計
            cursor.execute('SELECT COUNT(*), SUM(image_count) FROM patient_folders')
            total_folders, total_folder_images = cursor.fetchone()
            
            # 最新スキャン情報
            cursor.execute('''
                SELECT scan_session, start_time, end_time, status 
                FROM scan_progress 
                ORDER BY start_time DESC LIMIT 1
            ''')
            latest_scan = cursor.fetchone()
            
            conn.close()
            
            return {
                'scanning': self.scanning,
                'karute_path': self.karute_path,
                'total_files': total_files or 0,
                'total_size_gb': total_size_gb,
                'total_folders': total_folders or 0,
                'processed_in_session': self.processed_count,
                'latest_scan': latest_scan
            }
            
        except Exception as e:
            logger.error(f"❌ スキャン状況取得エラー: {e}")
            return {}
    
    def stop_scanning(self):
        """スキャン停止"""
        if self.scanning:
            logger.info("⏹️ スキャン停止要求")
            self.scanning = False
            if self.scan_thread:
                self.scan_thread.join(timeout=10.0)
            logger.info("✅ スキャン停止完了")
    
    def query_images(self, patient_folder=None, limit=100):
        """画像ファイル検索"""
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            if patient_folder:
                cursor.execute('''
                    SELECT file_path, file_name, file_size, modified_date, processed
                    FROM images 
                    WHERE patient_folder = ?
                    ORDER BY modified_date DESC
                    LIMIT ?
                ''', (patient_folder, limit))
            else:
                cursor.execute('''
                    SELECT file_path, file_name, patient_folder, file_size, modified_date, processed
                    FROM images 
                    ORDER BY modified_date DESC
                    LIMIT ?
                ''', (limit,))
            
            results = cursor.fetchall()
            conn.close()
            
            return results
            
        except Exception as e:
            logger.error(f"❌ 画像検索エラー: {e}")
            return []

def main():
    """メイン実行"""
    print("🗂️ 大容量対応・段階的スキャンシステム")
    print("💾 500GB画像ファイル対応版")
    print("=" * 50)
    
    try:
        manager = LargeScaleImageManager()
        
        # karuteフォルダ検索
        karute_path = manager.find_karute_quick()
        if not karute_path:
            print("❌ karuteフォルダが見つかりません")
            return
        
        print(f"📁 karute発見: {karute_path}")
        
        # 現在の状況確認
        status = manager.get_scan_status()
        print(f"📊 現在の状況:")
        print(f"  インデックス済み画像: {status.get('total_files', 0):,}ファイル")
        print(f"  総サイズ: {status.get('total_size_gb', 0):.1f}GB")
        print(f"  患者フォルダ: {status.get('total_folders', 0)}個")
        
        # 動作選択
        print("\n🎯 動作選択:")
        print("  1. バックグラウンドインデックス作成開始")
        print("  2. 現在の状況確認のみ")
        print("  3. 患者画像検索テスト")
        print("  4. 終了")
        
        choice = input("\n選択 (1-4): ")
        
        if choice == "1":
            print("🔄 バックグラウンドインデックス作成開始...")
            print("💡 この処理は数時間かかる場合があります")
            print("💡 Ctrl+C で安全に停止できます")
            
            success = manager.start_background_indexing()
            if success:
                try:
                    while manager.scanning:
                        time.sleep(10)
                        status = manager.get_scan_status()
                        print(f"📈 進行中: {status.get('processed_in_session', 0):,}ファイル処理済み")
                        
                except KeyboardInterrupt:
                    print("\n⏹️ 停止要求受信...")
                    manager.stop_scanning()
                    print("✅ 安全に停止しました")
            else:
                print("❌ バックグラウンド処理開始失敗")
        
        elif choice == "2":
            status = manager.get_scan_status()
            print(f"\n📋 詳細状況:")
            for key, value in status.items():
                print(f"  {key}: {value}")
        
        elif choice == "3":
            images = manager.query_images(limit=10)
            print(f"\n🖼️ 最新画像サンプル ({len(images)}件):")
            for i, img in enumerate(images, 1):
                size_mb = img[3] / (1024*1024) if len(img) > 3 else 0
                print(f"  {i}. {img[1]} ({size_mb:.1f}MB)")
        
        else:
            print("✅ 終了")
        
    except KeyboardInterrupt:
        print("\n⏹️ ユーザー中断")
    except Exception as e:
        logger.error(f"💥 システムエラー: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
