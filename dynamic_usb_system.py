# -*- coding: utf-8 -*-
"""
USB対応・動的パス検出システム
ドライブ名変更対応 + 患者フォルダ自動検出
"""

import os
import psutil
import time
from pathlib import Path
import logging
from datetime import datetime, timedelta
import json
import threading
import win32api
import win32file

# ログ設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('usb_dynamic_system.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class USBDriveManager:
    """USB ドライブ動的管理システム"""
    
    def __init__(self):
        self.known_drives = {}  # 既知のUSBドライブ
        self.patient_folders = {}  # 患者フォルダマッピング
        self.karute_folder = None  # 現在のkaruteフォルダ
        self.diagnosis_folder = None  # 現在の診断確定フォルダ
        
        # ドライブ監視スレッド
        self.monitoring = False
        self.monitor_thread = None
        
        logger.info("🔌 USB動的管理システム初期化完了")
    
    def scan_usb_drives(self):
        """USB ドライブスキャン"""
        logger.info("🔍 USB ドライブスキャン開始")
        
        usb_drives = []
        
        try:
            # すべてのドライブを取得
            drives = win32api.GetLogicalDriveStrings()
            drives = drives.split('\000')[:-1]
            
            for drive in drives:
                drive_type = win32file.GetDriveType(drive)
                
                # USBドライブ（リムーバブル）を検出
                if drive_type == win32file.DRIVE_REMOVABLE:
                    # ドライブの詳細情報取得
                    try:
                        total, free = win32api.GetDiskFreeSpaceEx(drive)
                        total_gb = total / (1024**3)
                        free_gb = free / (1024**3)
                        
                        drive_info = {
                            'drive': drive,
                            'total_gb': total_gb,
                            'free_gb': free_gb,
                            'type': 'USB'
                        }
                        
                        # karuteフォルダの存在確認
                        karute_path = Path(drive) / "karute"
                        if karute_path.exists():
                            drive_info['has_karute'] = True
                            drive_info['karute_path'] = str(karute_path)
                            self.karute_folder = karute_path
                            logger.info(f"✅ karuteフォルダ発見: {karute_path}")
                        else:
                            drive_info['has_karute'] = False
                        
                        usb_drives.append(drive_info)
                        logger.info(f"📱 USB ドライブ: {drive} ({total_gb:.1f}GB)")
                        
                    except Exception as e:
                        logger.warning(f"⚠️ ドライブ情報取得エラー {drive}: {e}")
        
        except Exception as e:
            logger.error(f"❌ ドライブスキャンエラー: {e}")
        
        return usb_drives
    
    def find_patient_folders(self, base_path=None):
        """患者フォルダ自動検出"""
        logger.info("👥 患者フォルダ検出開始")
        
        if base_path is None:
            base_path = self.karute_folder
        
        if not base_path or not Path(base_path).exists():
            logger.warning("❌ karuteフォルダが見つかりません")
            return {}
        
        patient_folders = {}
        base_path = Path(base_path)
        
        try:
            # 患者フォルダのパターンを定義
            patient_patterns = [
                "患者*",
                "patient*", 
                "PT*",
                "[0-9][0-9][0-9][0-9][0-9][0-9]*",  # 6桁番号
                "*_*_*"  # 名前_日付_ID パターン
            ]
            
            for pattern in patient_patterns:
                for folder in base_path.glob(pattern):
                    if folder.is_dir():
                        # フォルダ内の画像ファイル数をカウント
                        image_files = []
                        for ext in ['*.jpg', '*.jpeg', '*.png', '*.tiff', '*.dcm']:
                            image_files.extend(folder.glob(f"**/{ext}"))
                        
                        if image_files:
                            patient_info = {
                                'path': str(folder),
                                'image_count': len(image_files),
                                'last_modified': datetime.fromtimestamp(folder.stat().st_mtime),
                                'pattern': pattern
                            }
                            
                            # 診断確定フォルダかどうか判定
                            is_confirmed = self._is_diagnosis_confirmed(folder)
                            patient_info['diagnosis_confirmed'] = is_confirmed
                            
                            if is_confirmed and self.diagnosis_folder is None:
                                self.diagnosis_folder = folder
                                logger.info(f"📋 診断確定フォルダ候補: {folder}")
                            
                            patient_folders[folder.name] = patient_info
                            logger.info(f"👤 患者フォルダ: {folder.name} ({len(image_files)}枚)")
            
            logger.info(f"📊 患者フォルダ検出完了: {len(patient_folders)}フォルダ")
            self.patient_folders = patient_folders
            
        except Exception as e:
            logger.error(f"❌ 患者フォルダ検出エラー: {e}")
        
        return patient_folders
    
    def _is_diagnosis_confirmed(self, folder_path):
        """診断確定フォルダかどうか判定"""
        folder_path = Path(folder_path)
        
        # 診断確定の手がかりキーワード
        confirmed_keywords = [
            '確定', '診断済', 'confirmed', 'diagnosed', 
            '完了', 'done', 'finished', 'report',
            '結果', 'result'
        ]
        
        # フォルダ名チェック
        folder_name_lower = folder_path.name.lower()
        for keyword in confirmed_keywords:
            if keyword in folder_name_lower:
                return True
        
        # 特定ファイルの存在チェック
        diagnosis_files = [
            'diagnosis.txt', 'report.txt', '診断結果.txt',
            'diagnosis.pdf', 'report.pdf', '診断結果.pdf',
            'diagnosis.json', 'result.json'
        ]
        
        for diag_file in diagnosis_files:
            if (folder_path / diag_file).exists():
                return True
        
        # 最近1週間以内に更新されていないフォルダは確定済みと判定
        last_modified = datetime.fromtimestamp(folder_path.stat().st_mtime)
        if datetime.now() - last_modified > timedelta(days=7):
            return True
        
        return False
    
    def create_dynamic_paths_config(self):
        """動的パス設定ファイル作成"""
        logger.info("⚙️ 動的パス設定作成")
        
        config = {
            'system_info': {
                'created_at': datetime.now().isoformat(),
                'scan_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            },
            'usb_drives': self.scan_usb_drives(),
            'current_paths': {
                'karute_folder': str(self.karute_folder) if self.karute_folder else None,
                'diagnosis_folder': str(self.diagnosis_folder) if self.diagnosis_folder else None,
                'ai_medical_system': 'C:\\Users\\bnr39\\OneDrive\\AI_Medical_System'
            },
            'patient_folders': self.patient_folders,
            'auto_detection_rules': {
                'karute_folder_name': 'karute',
                'diagnosis_confirmed_keywords': ['確定', '診断済', 'confirmed', 'result'],
                'patient_folder_patterns': ['患者*', 'patient*', 'PT*', '[0-9]'*6]
            }
        }
        
        # 設定ファイル保存（複数箇所に保存）
        save_locations = [
            Path('C:/Users/bnr39/OneDrive/AI_Medical_System/dynamic_paths.json'),
            Path('./dynamic_paths.json')
        ]
        
        if self.karute_folder:
            save_locations.append(Path(self.karute_folder) / 'dynamic_paths.json')
        
        for save_path in save_locations:
            try:
                save_path.parent.mkdir(parents=True, exist_ok=True)
                with open(save_path, 'w', encoding='utf-8') as f:
                    json.dump(config, f, ensure_ascii=False, indent=2)
                logger.info(f"💾 設定保存: {save_path}")
            except Exception as e:
                logger.warning(f"⚠️ 設定保存エラー {save_path}: {e}")
        
        return config
    
    def start_drive_monitoring(self):
        """ドライブ変更監視開始"""
        if self.monitoring:
            logger.warning("⚠️ 既に監視中です")
            return
        
        logger.info("👁️ USB ドライブ監視開始")
        self.monitoring = True
        self.monitor_thread = threading.Thread(target=self._monitor_drives, daemon=True)
        self.monitor_thread.start()
    
    def stop_drive_monitoring(self):
        """ドライブ変更監視停止"""
        logger.info("⏹️ USB ドライブ監視停止")
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=2.0)
    
    def _monitor_drives(self):
        """ドライブ監視メインループ"""
        last_drives = set()
        
        while self.monitoring:
            try:
                current_drives = set(drive['drive'] for drive in self.scan_usb_drives())
                
                # 新しいドライブ検出
                new_drives = current_drives - last_drives
                removed_drives = last_drives - current_drives
                
                if new_drives:
                    logger.info(f"🔌 新しいUSB ドライブ検出: {new_drives}")
                    self.find_patient_folders()
                    self.create_dynamic_paths_config()
                
                if removed_drives:
                    logger.info(f"🔌 USB ドライブ取り外し: {removed_drives}")
                    # 取り外されたドライブのパスをクリア
                    for drive in removed_drives:
                        if self.karute_folder and str(self.karute_folder).startswith(drive):
                            self.karute_folder = None
                        if self.diagnosis_folder and str(self.diagnosis_folder).startswith(drive):
                            self.diagnosis_folder = None
                
                last_drives = current_drives
                time.sleep(5)  # 5秒間隔でチェック
                
            except Exception as e:
                logger.error(f"❌ ドライブ監視エラー: {e}")
                time.sleep(10)  # エラー時は10秒待機

class DynamicPipelineIntegrator:
    """動的Pipeline Integrator"""
    
    def __init__(self):
        self.usb_manager = USBDriveManager()
        self.current_config = None
        logger.info("🚀 動的Pipeline Integrator初期化完了")
    
    def initialize_system(self):
        """システム初期化"""
        logger.info("🔧 システム初期化開始")
        
        # USB ドライブスキャン
        usb_drives = self.usb_manager.scan_usb_drives()
        
        # 患者フォルダ検出
        patient_folders = self.usb_manager.find_patient_folders()
        
        # 動的パス設定作成
        self.current_config = self.usb_manager.create_dynamic_paths_config()
        
        # ドライブ監視開始
        self.usb_manager.start_drive_monitoring()
        
        logger.info("✅ システム初期化完了")
        return len(usb_drives) > 0 and len(patient_folders) > 0
    
    def get_current_karute_path(self):
        """現在のkaruteパス取得"""
        if self.usb_manager.karute_folder and Path(self.usb_manager.karute_folder).exists():
            return str(self.usb_manager.karute_folder)
        
        # 再スキャンして見つける
        usb_drives = self.usb_manager.scan_usb_drives()
        for drive_info in usb_drives:
            if drive_info.get('has_karute'):
                return drive_info['karute_path']
        
        return None
    
    def get_diagnosis_confirmed_path(self):
        """診断確定フォルダパス取得"""
        if self.usb_manager.diagnosis_folder and Path(self.usb_manager.diagnosis_folder).exists():
            return str(self.usb_manager.diagnosis_folder)
        
        # 患者フォルダから診断確定済みを探す
        for folder_name, folder_info in self.usb_manager.patient_folders.items():
            if folder_info.get('diagnosis_confirmed'):
                return folder_info['path']
        
        return None
    
    def process_patient_images(self, patient_folder=None):
        """患者画像処理"""
        if not patient_folder:
            patient_folder = self.get_current_karute_path()
        
        if not patient_folder:
            logger.error("❌ 患者フォルダが見つかりません")
            return False
        
        logger.info(f"🖼️ 患者画像処理開始: {patient_folder}")
        
        try:
            patient_path = Path(patient_folder)
            
            # 画像ファイル検索
            image_extensions = ['.jpg', '.jpeg', '.png', '.tiff', '.dcm']
            image_files = []
            
            for ext in image_extensions:
                image_files.extend(patient_path.glob(f"**/*{ext}"))
            
            logger.info(f"📊 検出画像: {len(image_files)}ファイル")
            
            # 画像処理ロジック（ここに実際の処理を追加）
            processed_count = 0
            for image_file in image_files:
                try:
                    # 実際の画像処理をここに実装
                    logger.info(f"🔄 処理中: {image_file.name}")
                    processed_count += 1
                    
                    # 進捗表示
                    if processed_count % 10 == 0:
                        progress = (processed_count / len(image_files)) * 100
                        logger.info(f"📈 進捗: {processed_count}/{len(image_files)} ({progress:.1f}%)")
                        
                except Exception as e:
                    logger.warning(f"⚠️ 画像処理エラー {image_file}: {e}")
            
            logger.info(f"✅ 画像処理完了: {processed_count}/{len(image_files)}")
            return processed_count > 0
            
        except Exception as e:
            logger.error(f"❌ 患者画像処理エラー: {e}")
            return False
    
    def create_status_report(self):
        """ステータスレポート作成"""
        report = f"""
====================================================
🏥 USB対応・動的システム ステータスレポート  
====================================================
生成日時: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

=== USB ドライブ状況 ===
"""
        
        usb_drives = self.usb_manager.scan_usb_drives()
        for drive in usb_drives:
            report += f"📱 {drive['drive']} - {drive['total_gb']:.1f}GB"
            if drive.get('has_karute'):
                report += " ✅ karuteフォルダ有り"
            report += "\n"
        
        report += f"""
=== 現在のパス ===
karuteフォルダ: {self.get_current_karute_path() or '❌ 未検出'}
診断確定フォルダ: {self.get_diagnosis_confirmed_path() or '❌ 未検出'}

=== 患者フォルダ ===
"""
        
        for folder_name, folder_info in self.usb_manager.patient_folders.items():
            status = "✅ 診断確定" if folder_info.get('diagnosis_confirmed') else "🔄 処理中"
            report += f"{status} {folder_name}: {folder_info['image_count']}枚\n"
        
        report += f"""
=== システム状態 ===
ドライブ監視: {'🟢 ON' if self.usb_manager.monitoring else '🔴 OFF'}
患者フォルダ数: {len(self.usb_manager.patient_folders)}
処理可能画像: {sum(info['image_count'] for info in self.usb_manager.patient_folders.values())}枚
"""
        
        return report

def main():
    """メイン実行"""
    logger.info("=" * 60)
    logger.info("🔌 USB対応・動的パス検出システム")
    logger.info("=" * 60)
    
    try:
        # 動的システム初期化
        integrator = DynamicPipelineIntegrator()
        
        # システム初期化
        success = integrator.initialize_system()
        
        if success:
            logger.info("✅ USB対応システム初期化完了")
            
            # 現在のパス表示
            karute_path = integrator.get_current_karute_path()
            diagnosis_path = integrator.get_diagnosis_confirmed_path()
            
            logger.info(f"📁 現在のkaruteパス: {karute_path}")
            logger.info(f"📋 診断確定パス: {diagnosis_path}")
            
            # ステータスレポート表示
            report = integrator.create_status_report()
            print(report)
            
            # 処理継続確認
            logger.info("🚀 24時間システム準備完了")
            logger.info("💡 ドライブ名が変わっても自動対応します")
            
        else:
            logger.error("❌ システム初期化失敗")
            logger.info("🔍 USB ドライブの接続を確認してください")
        
        # 終了時にドライブ監視停止
        input("\n⏸️ エンターキーで終了...")
        integrator.usb_manager.stop_drive_monitoring()
        
    except Exception as e:
        logger.error(f"💥 システムエラー: {e}")
        raise

if __name__ == "__main__":
    main()
