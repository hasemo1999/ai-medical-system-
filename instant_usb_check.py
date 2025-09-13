# -*- coding: utf-8 -*-
"""
瞬間USB確認システム
数秒で完了する超軽量版
"""

import os
import sys
from pathlib import Path
from datetime import datetime

def instant_karute_check():
    """瞬間karuteチェック"""
    print("⚡ 瞬間USB確認開始")
    print("=" * 30)
    
    # 一般的なUSBドライブ文字のみチェック
    usb_drives = ['D', 'E', 'F', 'G', 'H']
    karute_found = []
    
    print("🔍 USB ドライブチェック:")
    for drive in usb_drives:
        drive_path = f"{drive}:\\"
        karute_path = f"{drive}:\\karute"
        
        # ドライブ存在チェック
        if os.path.exists(drive_path):
            print(f"  📱 {drive}:\\ - 存在")
            
            # karuteフォルダチェック
            if os.path.exists(karute_path):
                try:
                    # フォルダ数カウント（タイムアウト無し・シンプル）
                    folders = [f for f in os.listdir(karute_path) 
                              if os.path.isdir(os.path.join(karute_path, f))]
                    
                    karute_info = {
                        'path': karute_path,
                        'drive': drive,
                        'folder_count': len(folders)
                    }
                    karute_found.append(karute_info)
                    
                    print(f"  ✅ karute発見: {karute_path} ({len(folders)}フォルダ)")
                except Exception as e:
                    print(f"  ⚠️ karuteアクセスエラー: {e}")
            else:
                print(f"  ❌ karuteなし: {drive}:\\")
        else:
            print(f"  💤 {drive}:\\ - なし")
    
    print("\n📊 結果:")
    if karute_found:
        best_karute = max(karute_found, key=lambda x: x['folder_count'])
        print(f"✅ 最適karute: {best_karute['path']}")
        print(f"👥 患者フォルダ: {best_karute['folder_count']}個")
        print(f"🚀 システム準備完了")
        
        # 設定ファイル作成（シンプル）
        config_data = f"""# 瞬間USB設定
KARUTE_PATH="{best_karute['path']}"
PATIENT_COUNT={best_karute['folder_count']}
SCAN_TIME="{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
"""
        
        with open("instant_usb_config.txt", "w", encoding="utf-8") as f:
            f.write(config_data)
        print("💾 設定保存: instant_usb_config.txt")
        
        return best_karute['path']
    else:
        print("❌ karuteフォルダが見つかりません")
        print("💡 確認事項:")
        print("  - USBドライブが接続されているか")
        print("  - karuteフォルダが存在するか")
        print("  - ドライブ文字がD-H以外でないか")
        return None

def show_drive_list():
    """全ドライブ一覧表示"""
    print("\n📋 全ドライブ一覧:")
    for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        drive_path = f"{letter}:\\"
        if os.path.exists(drive_path):
            print(f"  {letter}:\\ - 存在")

def main():
    print("⚡ 瞬間USB確認システム")
    print("処理時間: 数秒で完了")
    print("=" * 40)
    
    try:
        # 瞬間チェック実行
        karute_path = instant_karute_check()
        
        if not karute_path:
            print("\n🔍 詳細確認が必要な場合:")
            show_drive_list()
        
        print(f"\n⏱️ 完了時刻: {datetime.now().strftime('%H:%M:%S')}")
        
        # 継続確認
        print("\n🎯 次のアクション:")
        print("  1. 24時間システム起動")
        print("  2. 詳細スキャン実行")
        print("  3. 終了")
        
        choice = input("\n選択 (1-3): ")
        
        if choice == "1" and karute_path:
            print("🚀 24時間システム起動準備完了")
            print(f"📁 使用パス: {karute_path}")
            print("💡 別途24時間システムを起動してください")
            
        elif choice == "2":
            print("🔄 詳細スキャンには軽量版_USB高速スキャン.py を使用")
            
        else:
            print("✅ 終了")
        
    except KeyboardInterrupt:
        print("\n⏹️ 中断されました")
    except Exception as e:
        print(f"\n💥 エラー: {e}")

if __name__ == "__main__":
    main()
