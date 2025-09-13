# -*- coding: utf-8 -*-
"""
軽量版 USB高速スキャンシステム
延々とスキャンしない改良版
"""

import os
import sys
from pathlib import Path
import logging
from datetime import datetime
import json

# シンプルなログ設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

class FastUSBScanner:
    """高速USBスキャナー"""
    
    def __init__(self):
        self.timeout_seconds = 10  # 10秒でタイムアウト
        logger.info("⚡ 高速USBスキャナー初期化")
    
    def quick_drive_scan(self):
        """高速ドライブスキャン（タイムアウト付き）"""
        logger.info("🔍 高速ドライブスキャン開始（最大10秒）")
        
        drives_found = []
        start_time = datetime.now()
        
        # C-Z のドライブレターを順番にチェック
        for drive_letter in "CDEFGHIJKLMNOPQRSTUVWXYZ":
            # タイムアウトチェック
            elapsed = (datetime.now() - start_time).seconds
            if elapsed > self.timeout_seconds:
                logger.warning(f"⏰ スキャンタイムアウト ({elapsed}秒)")
                break
                
            drive_path = f"{drive_letter}:\\"
            
            try:
                # ドライブが存在するかチェック（高速）
                if os.path.exists(drive_path):
                    # ドライブタイプをシンプルに判定
                    drive_info = {
                        'drive': drive_path,
                        'letter': drive_letter,
                        'exists': True
                    }
                    
                    # karuteフォルダの存在チェック（高速）
                    karute_path = os.path.join(drive_path, "karute")
                    if os.path.exists(karute_path):
                        drive_info['has_karute'] = True
                        drive_info['karute_path'] = karute_path
                        logger.info(f"✅ karuteフォルダ発見: {drive_letter}:\\karute")
                    else:
                        drive_info['has_karute'] = False
                    
                    drives_found.append(drive_info)
                    logger.info(f"📱 ドライブ確認: {drive_letter}:\\")
                    
            except (OSError, PermissionError) as e:
                # アクセスできないドライブは無視
                logger.debug(f"⚠️ ドライブアクセス不可 {drive_letter}:\\ - {e}")
                continue
            except Exception as e:
                logger.warning(f"⚠️ ドライブエラー {drive_letter}:\\ - {e}")
                continue
        
        elapsed_total = (datetime.now() - start_time).seconds
        logger.info(f"⚡ スキャン完了: {len(drives_found)}ドライブ ({elapsed_total}秒)")
        
        return drives_found
    
    def find_karute_folder(self, max_search_time=5):
        """karuteフォルダ高速検索"""
        logger.info(f"📁 karuteフォルダ検索開始（最大{max_search_time}秒）")
        
        start_time = datetime.now()
        karute_locations = []
        
        # よくある場所を優先的にチェック
        priority_drives = ['D', 'E', 'F', 'G', 'H']  # USB でよく使われるドライブ
        
        for drive_letter in priority_drives:
            # タイムアウトチェック
            elapsed = (datetime.now() - start_time).seconds
            if elapsed > max_search_time:
                logger.warning(f"⏰ karute検索タイムアウト ({elapsed}秒)")
                break
            
            karute_path = f"{drive_letter}:\\karute"
            
            try:
                if os.path.exists(karute_path):
                    # 簡単な検証（フォルダ内にファイルがあるか）
                    try:
                        contents = os.listdir(karute_path)
                        if contents:  # 空でない場合
                            karute_info = {
                                'path': karute_path,
                                'drive': drive_letter,
                                'folder_count': len([f for f in contents if os.path.isdir(os.path.join(karute_path, f))]),
                                'found_at': datetime.now().strftime('%H:%M:%S')
                            }
                            karute_locations.append(karute_info)
                            logger.info(f"✅ karute発見: {karute_path} ({karute_info['folder_count']}フォルダ)")
                    except PermissionError:
                        logger.warning(f"⚠️ アクセス権限なし: {karute_path}")
                        
            except Exception as e:
                logger.debug(f"⚠️ karute検索エラー {karute_path}: {e}")
        
        elapsed_total = (datetime.now() - start_time).seconds
        logger.info(f"📊 karute検索完了: {len(karute_locations)}箇所発見 ({elapsed_total}秒)")
        
        return karute_locations
    
    def quick_patient_count(self, karute_path, max_count_time=3):
        """患者フォルダ高速カウント"""
        if not karute_path or not os.path.exists(karute_path):
            return 0
            
        logger.info(f"👥 患者フォルダカウント開始: {karute_path}")
        start_time = datetime.now()
        
        try:
            contents = os.listdir(karute_path)
            patient_folders = []
            
            for item in contents:
                # タイムアウトチェック
                elapsed = (datetime.now() - start_time).seconds
                if elapsed > max_count_time:
                    logger.warning(f"⏰ 患者カウントタイムアウト ({elapsed}秒)")
                    break
                
                item_path = os.path.join(karute_path, item)
                if os.path.isdir(item_path):
                    patient_folders.append(item)
            
            logger.info(f"📊 患者フォルダ: {len(patient_folders)}個")
            return len(patient_folders)
            
        except Exception as e:
            logger.error(f"❌ 患者カウントエラー: {e}")
            return 0
    
    def create_quick_config(self):
        """高速設定ファイル作成"""
        logger.info("⚙️ 高速設定作成")
        
        # 高速スキャン実行
        karute_locations = self.find_karute_folder()
        
        config = {
            'scan_info': {
                'scan_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'scan_method': 'fast_scan',
                'timeout_seconds': self.timeout_seconds
            },
            'karute_locations': karute_locations,
            'current_karute': karute_locations[0]['path'] if karute_locations else None,
            'patient_count': 0
        }
        
        # 患者数カウント（最初のkaruteフォルダのみ）
        if karute_locations:
            first_karute = karute_locations[0]['path']
            patient_count = self.quick_patient_count(first_karute)
            config['patient_count'] = patient_count
        
        # 設定保存
        config_file = "usb_quick_config.json"
        try:
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            logger.info(f"💾 設定保存完了: {config_file}")
        except Exception as e:
            logger.error(f"❌ 設定保存エラー: {e}")
        
        return config
    
    def show_summary(self):
        """サマリー表示"""
        logger.info("📋 システムサマリー表示")
        
        config = self.create_quick_config()
        
        print("\n" + "="*50)
        print("🏥 USB高速スキャン結果")
        print("="*50)
        print(f"スキャン時刻: {config['scan_info']['scan_time']}")
        print(f"タイムアウト: {config['scan_info']['timeout_seconds']}秒")
        
        print("\n📁 karuteフォルダ:")
        if config['karute_locations']:
            for i, location in enumerate(config['karute_locations'], 1):
                print(f"  {i}. {location['path']} ({location['folder_count']}フォルダ)")
            
            print(f"\n👥 患者フォルダ数: {config['patient_count']}")
            print(f"📍 使用予定パス: {config['current_karute']}")
        else:
            print("  ❌ karuteフォルダが見つかりません")
        
        print("\n🎯 次のステップ:")
        if config['karute_locations']:
            print("  ✅ USBドライブ検出完了")
            print("  ✅ karuteフォルダ確認完了")
            print("  🚀 24時間システム起動可能")
        else:
            print("  📌 USBドライブを接続してください")
            print("  📌 karute フォルダを確認してください")
        
        print("="*50)
        
        return config

def main():
    """メイン実行"""
    print("⚡ 軽量版 USB高速スキャンシステム")
    print("=" * 50)
    
    try:
        scanner = FastUSBScanner()
        
        # 高速スキャン実行
        result = scanner.show_summary()
        
        # 継続確認
        print("\n🔄 継続的な監視を開始しますか？")
        print("  Y: 24時間監視モード開始")
        print("  N: 終了")
        
        choice = input("選択 (Y/N): ").upper()
        
        if choice == 'Y':
            logger.info("🚀 24時間監視モード開始")
            
            # シンプルな監視ループ
            import time
            while True:
                try:
                    print(f"\n⏰ {datetime.now().strftime('%H:%M:%S')} - システム監視中...")
                    
                    # 軽量チェック（既知のkaruteパスのみ）
                    if result['current_karute']:
                        if os.path.exists(result['current_karute']):
                            print("✅ karute フォルダ正常")
                        else:
                            print("⚠️ karute フォルダ消失 - 再スキャン中...")
                            result = scanner.show_summary()
                    
                    # 5分待機
                    time.sleep(300)
                    
                except KeyboardInterrupt:
                    logger.info("⏹️ 監視停止")
                    break
                except Exception as e:
                    logger.error(f"❌ 監視エラー: {e}")
                    time.sleep(60)
        else:
            logger.info("✅ スキャン完了 - 終了")
        
    except KeyboardInterrupt:
        logger.info("⏹️ ユーザー中断")
    except Exception as e:
        logger.error(f"💥 システムエラー: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
