# -*- coding: utf-8 -*-
"""
LM Studio状態確認スクリプト
"""

import requests
import json
import time
from datetime import datetime

def check_lm_studio_status(port=1234):
    """LM Studioの状態を詳細確認"""
    print("=" * 60)
    print("🤖 LM Studio状態確認")
    print("=" * 60)
    print(f"⏰ 確認時刻: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🔌 ポート: {port}")
    print("-" * 60)
    
    base_url = f"http://localhost:{port}/v1"
    
    # 1. 基本接続テスト
    print("1️⃣ 基本接続テスト...")
    try:
        response = requests.get(f"{base_url}/models", timeout=5)
        if response.status_code == 200:
            print("✅ 接続成功")
        else:
            print(f"❌ 接続失敗 (HTTP {response.status_code})")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ 接続エラー - LM Studioが起動していません")
        print("💡 確認事項:")
        print("   - LM Studioが起動しているか")
        print("   - ローカルサーバータブが開いているか")
        print("   - ポート1234でサーバーが起動しているか")
        return False
    except Exception as e:
        print(f"❌ 予期しないエラー: {e}")
        return False
    
    # 2. モデル一覧確認
    print("\n2️⃣ 利用可能モデル確認...")
    try:
        response = requests.get(f"{base_url}/models", timeout=5)
        models_data = response.json()
        models = models_data.get('data', [])
        
        if models:
            print(f"✅ {len(models)}個のモデルが利用可能")
            for i, model in enumerate(models, 1):
                model_id = model.get('id', 'Unknown')
                print(f"   {i}. {model_id}")
        else:
            print("⚠️ 利用可能なモデルがありません")
            print("💡 確認事項:")
            print("   - モデルが読み込まれているか")
            print("   - モデルが「Running」状態か")
    except Exception as e:
        print(f"❌ モデル一覧取得エラー: {e}")
    
    # 3. チャットAPIテスト
    print("\n3️⃣ チャットAPIテスト...")
    try:
        test_data = {
            "model": "gpt-3.5-turbo",
            "messages": [
                {"role": "user", "content": "Hello"}
            ],
            "max_tokens": 10,
            "temperature": 0.1
        }
        
        response = requests.post(
            f"{base_url}/chat/completions",
            headers={"Content-Type": "application/json"},
            json=test_data,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ チャットAPI動作正常")
            print(f"   応答時間: {response.elapsed.total_seconds():.2f}秒")
        else:
            print(f"❌ チャットAPIエラー (HTTP {response.status_code})")
            print(f"   エラー詳細: {response.text}")
    except requests.exceptions.Timeout:
        print("⏰ チャットAPIタイムアウト")
    except Exception as e:
        print(f"❌ チャットAPIエラー: {e}")
    
    # 4. サーバー情報確認
    print("\n4️⃣ サーバー情報確認...")
    try:
        # ヘルスチェックエンドポイント（存在する場合）
        health_endpoints = [
            f"{base_url}/health",
            f"{base_url}/status",
            f"{base_url}/"
        ]
        
        for endpoint in health_endpoints:
            try:
                response = requests.get(endpoint, timeout=3)
                if response.status_code == 200:
                    print(f"✅ ヘルスチェック成功: {endpoint}")
                    break
            except:
                continue
        else:
            print("⚠️ ヘルスチェックエンドポイントが見つかりません")
    except Exception as e:
        print(f"❌ サーバー情報確認エラー: {e}")
    
    print("\n" + "=" * 60)
    print("📋 確認完了")
    print("=" * 60)
    
    return True

def main():
    """メイン実行"""
    print("🔍 LM Studio状態確認を開始します...")
    
    # デフォルトポート1234で確認
    if check_lm_studio_status(1234):
        print("\n✅ LM Studioは正常に動作しています")
        print("\n🎯 次のステップ:")
        print("   1. 医療統合システムを実行")
        print("   2. 画像解析テストを実行")
    else:
        print("\n❌ LM Studioに問題があります")
        print("\n🔧 対処方法:")
        print("   1. LM Studioを起動")
        print("   2. ローカルサーバータブを開く")
        print("   3. ポート1234でサーバーを開始")
        print("   4. モデルを読み込んで「Running」状態にする")
        print("   5. 再度このスクリプトを実行")

if __name__ == "__main__":
    main()
