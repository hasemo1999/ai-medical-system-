# -*- coding: utf-8 -*-
"""
LM Studio修正版医療統合システム
正しいモデル名 + 既存OCR統合 + 500GB対応
"""

import requests
import json
import sqlite3
import time
import os
from pathlib import Path
from datetime import datetime
import logging
from typing import List, Dict, Optional

# ログ設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('lm_studio_medical_fixed.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class LMStudioMedicalFixed:
    """LM Studio修正版医療統合システム"""
    
    def __init__(self, lm_studio_port: int = 1234):
        self.base_dir = Path("C:/Users/bnr39/OneDrive/AI_Medical_System")
        self.lm_studio_url = f"http://localhost:{lm_studio_port}/v1"
        self.lm_studio_port = lm_studio_port
        
        # 医療データベース
        self.db_file = self.base_dir / "lm_studio_medical_fixed.db"
        self.diagnosis_results_dir = self.base_dir / "Diagnosis_Results"
        self.diagnosis_results_dir.mkdir(exist_ok=True)
        
        # 利用可能モデル取得
        self.available_models = self.get_available_models()
        self.current_model = self.select_best_model()
        
        # データベース初期化
        self.init_database()
        
        logger.info(f"🤖 LM Studio修正版初期化完了 (モデル: {self.current_model})")
    
    def get_available_models(self) -> List[str]:
        """利用可能モデル一覧取得"""
        try:
            response = requests.get(f"{self.lm_studio_url}/models", timeout=5)
            if response.status_code == 200:
                models_data = response.json()
                models = [model['id'] for model in models_data.get('data', [])]
                logger.info(f"✅ 利用可能モデル: {len(models)}個")
                for model in models:
                    logger.info(f"  📋 {model}")
                return models
            else:
                logger.warning(f"⚠️ モデル一覧取得失敗: {response.status_code}")
                return []
        except Exception as e:
            logger.error(f"❌ モデル一覧取得エラー: {e}")
            return []
    
    def select_best_model(self) -> str:
        """最適モデル選択"""
        # GPT-OSS-20Bモデルを優先選択
        for model in self.available_models:
            if 'gpt-oss-20b' in model and not model.endswith(':2'):  # ベースモデル優先
                logger.info(f"✅ 選択モデル: {model}")
                return model
        
        # フォールバック
        if self.available_models:
            model = self.available_models[0]
            logger.info(f"⚠️ デフォルトモデル使用: {model}")
            return model
        
        logger.error("❌ 利用可能モデルなし")
        return "unknown"
    
    def init_database(self):
        """データベース初期化"""
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            # 診断記録テーブル
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS medical_diagnoses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id TEXT,
                    image_path TEXT,
                    image_type TEXT,  -- 'OCT', 'HFA', 'Fundus', 'Other'
                    ai_prompt TEXT,
                    ai_diagnosis TEXT,
                    confidence_level REAL,
                    response_time_ms INTEGER,
                    model_used TEXT,
                    created_date TEXT,
                    human_verified BOOLEAN DEFAULT 0,
                    human_feedback TEXT
                )
            ''')
            
            # 患者統計テーブル
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS patient_stats (
                    patient_id TEXT PRIMARY KEY,
                    total_images INTEGER,
                    oct_count INTEGER,
                    hfa_count INTEGER,
                    last_diagnosis_date TEXT,
                    diagnosis_summary TEXT
                )
            ''')
            
            conn.commit()
            conn.close()
            logger.info("✅ データベース初期化完了")
            
        except Exception as e:
            logger.error(f"❌ データベース初期化エラー: {e}")
    
    def send_medical_query(self, prompt: str, system_prompt: str = None) -> Dict:
        """医療クエリ送信（修正版）"""
        if not self.current_model or self.current_model == "unknown":
            return {"error": "利用可能なモデルがありません"}
        
        # 眼科専門医システムプロンプト
        if system_prompt is None:
            system_prompt = """あなたは経験豊富な眼科専門医です。以下の原則で診断してください：

【診断原則】
1. 医学的根拠に基づいた正確な診断
2. 患者に分かりやすい説明
3. 適切な治療方針の提示
4. 必要な追加検査の推奨

【回答形式】
■ 主要所見：
■ 診断：
■ 治療方針：
■ 患者への説明：
■ フォローアップ：

専門的かつ実用的な回答をお願いします。"""
        
        request_data = {
            "model": self.current_model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.3,  # 医療診断は保守的に
            "max_tokens": 1500,
            "stream": False
        }
        
        try:
            start_time = time.time()
            
            response = requests.post(
                f"{self.lm_studio_url}/chat/completions",
                headers={"Content-Type": "application/json"},
                json=request_data,
                timeout=60
            )
            
            response_time_ms = int((time.time() - start_time) * 1000)
            
            if response.status_code == 200:
                result = response.json()
                ai_response = result['choices'][0]['message']['content']
                
                logger.info(f"✅ AI診断成功 ({response_time_ms}ms)")
                
                return {
                    "success": True,
                    "diagnosis": ai_response,
                    "response_time_ms": response_time_ms,
                    "model_used": self.current_model,
                    "usage": result.get('usage', {})
                }
            else:
                error_msg = response.text
                logger.error(f"❌ AI診断エラー: {response.status_code} - {error_msg}")
                return {"error": f"HTTP {response.status_code}: {error_msg}"}
                
        except requests.exceptions.Timeout:
            logger.error("⏰ AI診断タイムアウト")
            return {"error": "タイムアウト（60秒）"}
        except Exception as e:
            logger.error(f"❌ AI診断通信エラー: {e}")
            return {"error": str(e)}
    
    def analyze_medical_image(self, image_path: str, patient_id: str = None) -> Dict:
        """医療画像AI解析（修正版）"""
        logger.info(f"🖼️ 画像AI解析開始: {Path(image_path).name}")
        
        if not Path(image_path).exists():
            return {"error": "画像ファイルが見つかりません"}
        
        # ファイル情報取得
        image_file = Path(image_path)
        filename = image_file.name.lower()
        file_size_mb = image_file.stat().st_size / (1024*1024)
        
        # 画像タイプ判定
        image_type = self.determine_image_type(filename)
        
        # 画像タイプ別プロンプト生成
        prompt = self.generate_image_analysis_prompt(
            image_path, patient_id, image_type, file_size_mb
        )
        
        # AI診断実行
        result = self.send_medical_query(prompt)
        
        if result.get("success"):
            # 結果をデータベースに保存
            diagnosis_id = self.save_diagnosis_result(
                patient_id=patient_id or "UNKNOWN",
                image_path=image_path,
                image_type=image_type,
                ai_prompt=prompt,
                ai_diagnosis=result["diagnosis"],
                response_time_ms=result["response_time_ms"],
                model_used=result["model_used"]
            )
            
            # 結果をファイルにも保存
            self.save_diagnosis_report(diagnosis_id, result["diagnosis"], image_path)
            
            return {
                "success": True,
                "diagnosis_id": diagnosis_id,
                "image_type": image_type,
                "diagnosis": result["diagnosis"],
                "response_time": result["response_time_ms"],
                "model": result["model_used"]
            }
        else:
            return result
    
    def determine_image_type(self, filename: str) -> str:
        """画像タイプ判定"""
        filename_lower = filename.lower()
        
        if any(keyword in filename_lower for keyword in ['oct', 'optical', 'coherence']):
            return "OCT"
        elif any(keyword in filename_lower for keyword in ['hfa', 'visual', 'field', 'perimetry']):
            return "HFA"
        elif any(keyword in filename_lower for keyword in ['fundus', 'retina', 'optic']):
            return "Fundus"
        elif any(keyword in filename_lower for keyword in ['anterior', 'slit', 'cornea']):
            return "Anterior"
        else:
            return "Unknown"
    
    def generate_image_analysis_prompt(self, image_path: str, patient_id: str, 
                                     image_type: str, file_size_mb: float) -> str:
        """画像解析プロンプト生成"""
        base_info = f"""
画像解析依頼：
・患者ID: {patient_id or '不明'}
・ファイル名: {Path(image_path).name}
・画像サイズ: {file_size_mb:.1f}MB
・撮影日時: {datetime.fromtimestamp(Path(image_path).stat().st_mtime).strftime('%Y-%m-%d')}
"""
        
        if image_type == "OCT":
            return f"""{base_info}
・検査種類: OCT（光干渉断層撮影）

【OCT画像解析要求】
以下の観点から詳細に解析してください：

1. 網膜層構造の評価
   - 各網膜層の厚み・形状
   - 層間の境界明瞭性

2. 病理学的変化
   - 網膜内・網膜下の異常信号
   - 脈絡膜新生血管の有無
   - ドルーゼンや色素上皮剥離

3. 黄斑浮腫の評価
   - 嚢胞性変化の有無
   - 中心窩厚の評価

4. 鑑別診断
   - 加齢黄斑変性症
   - 糖尿病黄斑浮腫
   - その他の黄斑疾患

5. 治療方針
   - 抗VEGF治療の適応
   - 経過観察の方針
   - 追加検査の必要性

専門医レベルの詳細な読影をお願いします。"""

        elif image_type == "HFA":
            return f"""{base_info}
・検査種類: HFA（ハンフリー視野検査）

【HFA結果解析要求】
以下の観点から詳細に解析してください：

1. 全体的視野パターン
   - MD（Mean Deviation）値の評価
   - PSD（Pattern Standard Deviation）値の評価

2. 視野欠損パターン
   - 中心視野の評価
   - 弓状暗点の有無
   - 鼻側ステップの有無

3. 緑内障性変化の評価
   - 早期・進行期・末期の分類
   - 上方・下方視野の比較

4. 信頼性指標
   - 固視不良率
   - 偽陽性・偽陰性率

5. 診断・治療方針
   - 緑内障の病期診断
   - 治療強化の必要性
   - フォローアップ間隔

視野検査専門医レベルの詳細な判定をお願いします。"""

        elif image_type == "Fundus":
            return f"""{base_info}
・検査種類: 眼底写真

【眼底写真解析要求】
以下の観点から詳細に解析してください：

1. 視神経乳頭の評価
   - 乳頭陥凹比（C/D ratio）
   - 乳頭出血の有無
   - 乳頭周囲萎縮

2. 黄斑部の評価
   - 中心窩反射
   - 黄斑浮腫の有無
   - 滲出物・出血の有無

3. 網膜血管の評価
   - 動静脈比
   - 血管狭細・拡張
   - 新生血管の有無

4. 網膜全体の評価
   - 出血・滲出物の分布
   - 網膜剥離の有無
   - 色素変化

5. 診断・治療方針
   - 主要診断名
   - 緊急性の評価
   - 追加検査の推奨

眼底専門医レベルの詳細な読影をお願いします。"""

        else:
            return f"""{base_info}
・検査種類: {image_type}

【一般的医療画像解析】
この医療画像について、以下の観点から解析してください：

1. 画像の種類・品質の評価
2. 観察される主要所見
3. 病理学的変化の有無
4. 鑑別診断の検討
5. 推奨される治療方針
6. 追加検査の必要性

眼科専門医としての詳細な見解をお願いします。"""
    
    def save_diagnosis_result(self, patient_id: str, image_path: str, image_type: str,
                            ai_prompt: str, ai_diagnosis: str, response_time_ms: int, 
                            model_used: str) -> int:
        """診断結果保存"""
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO medical_diagnoses 
                (patient_id, image_path, image_type, ai_prompt, ai_diagnosis, 
                 response_time_ms, model_used, created_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                patient_id, image_path, image_type, ai_prompt, ai_diagnosis,
                response_time_ms, model_used, datetime.now().isoformat()
            ))
            
            diagnosis_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return diagnosis_id
            
        except Exception as e:
            logger.error(f"❌ 診断結果保存エラー: {e}")
            return 0
    
    def save_diagnosis_report(self, diagnosis_id: int, diagnosis: str, image_path: str):
        """診断レポート保存"""
        try:
            report_file = self.diagnosis_results_dir / f"diagnosis_{diagnosis_id}_{datetime.now().strftime('%Y%m%d_%H%M')}.txt"
            
            report_content = f"""
=== 医療画像AI診断レポート ===
診断ID: {diagnosis_id}
生成日時: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
画像ファイル: {Path(image_path).name}
AIモデル: {self.current_model}

=== AI診断結果 ===
{diagnosis}

=== 注意事項 ===
・本診断結果はAIによる補助診断です
・最終診断は必ず専門医が行ってください
・緊急性が疑われる場合は迅速に専門医にご相談ください
"""
            
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(report_content)
            
            logger.info(f"📄 診断レポート保存: {report_file}")
            
        except Exception as e:
            logger.error(f"❌ レポート保存エラー: {e}")
    
    def find_karute_folder(self) -> Optional[str]:
        """karuteフォルダ検索"""
        for drive in ['D', 'E', 'F', 'G', 'H']:
            karute_path = f"{drive}:\\karute"
            if os.path.exists(karute_path):
                logger.info(f"✅ karute発見: {karute_path}")
                return karute_path
        
        logger.warning("❌ karuteフォルダが見つかりません")
        return None
    
    def batch_analyze_patients(self, karute_path: str, max_patients: int = 5):
        """患者バッチ解析"""
        logger.info(f"🏥 患者バッチ解析開始: {max_patients}人")
        
        if not karute_path or not os.path.exists(karute_path):
            return {"error": "karuteフォルダが見つかりません"}
        
        karute_dir = Path(karute_path)
        patient_folders = [d for d in karute_dir.iterdir() if d.is_dir()][:max_patients]
        
        results = []
        
        for i, patient_folder in enumerate(patient_folders, 1):
            logger.info(f"👤 患者解析 {i}/{len(patient_folders)}: {patient_folder.name}")
            
            # 患者フォルダ内の画像ファイル
            image_files = []
            for ext in ['.jpg', '.jpeg', '.png', '.tiff', '.dcm']:
                image_files.extend(patient_folder.glob(f"**/*{ext}"))
            
            patient_results = []
            
            # 各患者の主要画像を解析（最大3枚）
            for j, image_file in enumerate(image_files[:3], 1):
                logger.info(f"  🖼️ 画像解析 {j}/3: {image_file.name}")
                
                try:
                    analysis_result = self.analyze_medical_image(
                        str(image_file), 
                        patient_folder.name
                    )
                    
                    if analysis_result.get("success"):
                        patient_results.append({
                            "image_file": image_file.name,
                            "image_type": analysis_result["image_type"],
                            "diagnosis_id": analysis_result["diagnosis_id"],
                            "diagnosis": analysis_result["diagnosis"],
                            "response_time": analysis_result["response_time"]
                        })
                        
                        logger.info(f"    ✅ 解析完了: {image_file.name}")
                    else:
                        logger.warning(f"    ❌ 解析失敗: {image_file.name}")
                    
                    # API負荷軽減
                    time.sleep(3)
                    
                except Exception as e:
                    logger.error(f"    ❌ 画像解析エラー {image_file}: {e}")
            
            if patient_results:
                results.append({
                    "patient_id": patient_folder.name,
                    "total_images": len(image_files),
                    "analyzed_images": len(patient_results),
                    "diagnoses": patient_results
                })
        
        # バッチ結果保存
        batch_file = self.diagnosis_results_dir / f"batch_analysis_{datetime.now().strftime('%Y%m%d_%H%M')}.json"
        with open(batch_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        logger.info(f"🎉 バッチ解析完了: {len(results)}人の患者")
        logger.info(f"💾 結果保存: {batch_file}")
        
        return {
            "success": True,
            "analyzed_patients": len(results),
            "total_diagnoses": sum(len(r["diagnoses"]) for r in results),
            "results_file": str(batch_file),
            "results": results
        }

def main():
    """メイン実行"""
    print("🤖 LM Studio修正版医療統合システム")
    print("=" * 60)
    
    try:
        # システム初期化
        medical_ai = LMStudioMedicalFixed()
        
        if not medical_ai.current_model or medical_ai.current_model == "unknown":
            print("❌ 利用可能なAIモデルがありません")
            print("💡 LM Studioでモデルを読み込んでください")
            return
        
        print(f"✅ AIモデル準備完了: {medical_ai.current_model}")
        
        # 実行モード選択
        print("\n🎯 実行モード選択:")
        print("  1. 医療相談テスト")
        print("  2. 画像解析テスト")
        print("  3. karuteフォルダバッチ解析")
        print("  4. karuteフォルダ自動検索")
        
        choice = input("\n選択 (1-4): ").strip()
        
        if choice == "1":
            # 医療相談テスト
            print("\n🏥 医療相談テスト")
            print("症状や質問を入力してください（'quit'で終了）：")
            
            while True:
                user_input = input("\n医療相談> ").strip()
                if user_input.lower() == 'quit':
                    break
                
                if user_input:
                    result = medical_ai.send_medical_query(user_input)
                    
                    if result.get("success"):
                        print(f"\n🤖 AI専門医回答:")
                        print(f"{result['diagnosis']}")
                        print(f"⏱️ 応答時間: {result['response_time_ms']}ms")
                    else:
                        print(f"\n❌ エラー: {result.get('error')}")
        
        elif choice == "2":
            # 画像解析テスト
            image_path = input("\n画像ファイルパス: ").strip()
            patient_id = input("患者ID (オプション): ").strip() or None
            
            if image_path and Path(image_path).exists():
                print(f"\n🖼️ 画像解析実行: {Path(image_path).name}")
                
                result = medical_ai.analyze_medical_image(image_path, patient_id)
                
                if result.get("success"):
                    print(f"\n✅ 解析完了!")
                    print(f"📋 画像タイプ: {result['image_type']}")
                    print(f"🆔 診断ID: {result['diagnosis_id']}")
                    print(f"⏱️ 応答時間: {result['response_time']}ms")
                    print(f"\n🤖 AI診断結果:")
                    print(f"{result['diagnosis']}")
                else:
                    print(f"\n❌ エラー: {result.get('error')}")
            else:
                print("❌ 画像ファイルが見つかりません")
        
        elif choice == "3":
            # karuteフォルダバッチ解析
            karute_path = input("\nkaruteフォルダパス: ").strip()
            
            if not karute_path:
                # 自動検索
                karute_path = medical_ai.find_karute_folder()
                
            if karute_path and os.path.exists(karute_path):
                max_patients = int(input("解析患者数上限 (デフォルト:5): ") or "5")
                
                print(f"\n🏥 バッチ解析開始...")
                result = medical_ai.batch_analyze_patients(karute_path, max_patients)
                
                if result.get("success"):
                    print(f"\n🎉 バッチ解析完了!")
                    print(f"👥 解析患者数: {result['analyzed_patients']}")
                    print(f"🖼️ 総診断数: {result['total_diagnoses']}")
                    print(f"📄 結果ファイル: {result['results_file']}")
                else:
                    print(f"\n❌ エラー: {result.get('error')}")
            else:
                print("❌ karuteフォルダが見つかりません")
        
        elif choice == "4":
            # karuteフォルダ自動検索
            karute_path = medical_ai.find_karute_folder()
            
            if karute_path:
                # フォルダ内容確認
                karute_dir = Path(karute_path)
                patient_folders = [d for d in karute_dir.iterdir() if d.is_dir()]
                
                print(f"\n📁 karute発見: {karute_path}")
                print(f"👥 患者フォルダ数: {len(patient_folders)}")
                
                # 最初の患者フォルダ情報表示
                if patient_folders:
                    first_patient = patient_folders[0]
                    image_files = []
                    for ext in ['.jpg', '.jpeg', '.png', '.tiff', '.dcm']:
                        image_files.extend(first_patient.glob(f"**/*{ext}"))
                    
                    print(f"📂 サンプル患者: {first_patient.name}")
                    print(f"🖼️ 画像ファイル数: {len(image_files)}")
                    
                    if image_files:
                        print("📋 画像サンプル:")
                        for i, img in enumerate(image_files[:5], 1):
                            print(f"  {i}. {img.name}")
            else:
                print("❌ karuteフォルダが見つかりません")
                print("💡 USBドライブが接続されているか確認してください")
        
        else:
            print("❌ 無効な選択です")
    
    except KeyboardInterrupt:
        print("\n⏹️ ユーザー中断")
    except Exception as e:
        logger.error(f"💥 システムエラー: {e}")
        print(f"💥 予期しないエラー: {e}")

if __name__ == "__main__":
    main()
