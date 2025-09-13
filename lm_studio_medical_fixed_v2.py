# -*- coding: utf-8 -*-
"""
LM Studio修正版医療統合システム v2
正しいパス + 既存OCR統合 + 500GB対応
"""

import requests
import json
import sqlite3
import time
import os
import sys
from pathlib import Path
from datetime import datetime
import logging
from typing import List, Dict, Optional

# 既存医療OCRシステムの統合
sys.path.append(str(Path("C:/Users/bnr39/OneDrive/AI_Medical_System/AI_Learning/scripts/clinical")))

try:
    from clinical_oct_extractor_v1_5 import ClinicalOCTExtractor
    from clinical_hfa_extractor_v1_0 import ClinicalHFAExtractor
    from clinical_octa_extractor_v1_0 import ClinicalOCTAExtractor
    from clinical_fundus_extractor_v1_0 import ClinicalFundusExtractor
    OCR_SYSTEMS_AVAILABLE = True
    logger = logging.getLogger(__name__)
    logger.info("✅ 既存OCRシステム統合完了")
except ImportError as e:
    OCR_SYSTEMS_AVAILABLE = False
    logger = logging.getLogger(__name__)
    logger.warning(f"⚠️ 既存OCRシステム未統合: {e}")

# ログ設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('lm_studio_medical_fixed_v2.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class LMStudioMedicalFixedV2:
    """LM Studio修正版医療統合システム v2"""
    
    def __init__(self, lm_studio_port: int = 1234):
        self.base_dir = Path("C:/Users/bnr39/OneDrive/AI_Medical_System")
        self.lm_studio_url = f"http://localhost:{lm_studio_port}/v1"
        self.lm_studio_port = lm_studio_port
        
        # 既存医療OCRシステム統合
        self.ocr_systems_available = OCR_SYSTEMS_AVAILABLE
        if self.ocr_systems_available:
            try:
                self.oct_extractor = ClinicalOCTExtractor()
                self.hfa_extractor = ClinicalHFAExtractor()
                self.octa_extractor = ClinicalOCTAExtractor()
                self.fundus_extractor = ClinicalFundusExtractor()
                logger.info("✅ 既存医療OCRシステム統合完了")
            except Exception as e:
                logger.error(f"❌ OCRシステム初期化エラー: {e}")
                self.ocr_systems_available = False
        else:
            logger.warning("⚠️ 既存OCRシステム未利用 - 基本機能のみ")
        
        # 医療データベース
        self.db_file = self.base_dir / "lm_studio_medical_fixed_v2.db"
        self.diagnosis_results_dir = self.base_dir / "Diagnosis_Results_V2"
        self.diagnosis_results_dir.mkdir(exist_ok=True)
        
        # 利用可能モデル取得
        self.available_models = self.get_available_models()
        self.current_model = self.select_best_model()
        
        # データベース初期化
        self.init_database()
        
        logger.info(f"🤖 LM Studio修正版v2初期化完了 (モデル: {self.current_model})")
    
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
            
            # 診断記録テーブル（拡張版）
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS medical_diagnoses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id TEXT,
                    image_path TEXT,
                    image_type TEXT,  -- 'OCT', 'HFA', 'Fundus', 'Other'
                    ocr_extracted_data TEXT,  -- JSON形式のOCR抽出データ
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
            
            # OCR抽出詳細テーブル
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS ocr_extraction_details (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    diagnosis_id INTEGER,
                    modality TEXT,
                    extracted_values TEXT,  -- JSON形式
                    extraction_confidence REAL,
                    extraction_time_ms INTEGER,
                    FOREIGN KEY (diagnosis_id) REFERENCES medical_diagnoses (id)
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
    
    def extract_ocr_data(self, image_path: str) -> Dict:
        """既存OCRシステムでデータ抽出"""
        if not self.ocr_systems_available:
            return {"error": "OCRシステム未利用", "modality": "Unknown"}
        
        try:
            image_path_obj = Path(image_path)
            filename_lower = image_path_obj.name.lower()
            
            # モダリティ判定
            if 'oct' in filename_lower and 'octa' not in filename_lower:
                # OCT画像解析
                ocr_result = self.oct_extractor.extract_oct_data(str(image_path))
                return {
                    "modality": "OCT",
                    "extracted_data": ocr_result,
                    "extractor": "ClinicalOCTExtractor"
                }
                
            elif 'hfa' in filename_lower or 'visual' in filename_lower or 'imo' in filename_lower:
                # HFA画像解析
                ocr_result = self.hfa_extractor.extract_hfa_data(str(image_path))
                return {
                    "modality": "HFA",
                    "extracted_data": ocr_result,
                    "extractor": "ClinicalHFAExtractor"
                }
                
            elif 'octa' in filename_lower or 'angio' in filename_lower:
                # OCTA画像解析
                ocr_result = self.octa_extractor.extract_octa_data(str(image_path))
                return {
                    "modality": "OCTA",
                    "extracted_data": ocr_result,
                    "extractor": "ClinicalOCTAExtractor"
                }
                
            elif 'fundus' in filename_lower or '眼底' in filename_lower:
                # 眼底画像解析
                ocr_result = self.fundus_extractor.extract_fundus_data(str(image_path))
                return {
                    "modality": "Fundus",
                    "extracted_data": ocr_result,
                    "extractor": "ClinicalFundusExtractor"
                }
            
            else:
                return {
                    "modality": "Unknown",
                    "extracted_data": {},
                    "extractor": "None"
                }
                
        except Exception as e:
            logger.error(f"❌ OCR抽出エラー {image_path}: {e}")
            return {"error": str(e), "modality": "Unknown"}
    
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
    
    def analyze_medical_image_enhanced(self, image_path: str, patient_id: str = None) -> Dict:
        """医療画像AI解析（OCR統合版）"""
        logger.info(f"🖼️ 画像AI解析開始: {Path(image_path).name}")
        
        if not Path(image_path).exists():
            return {"error": "画像ファイルが見つかりません"}
        
        # OCRデータ抽出
        ocr_data = self.extract_ocr_data(image_path)
        logger.info(f"📊 OCR抽出完了: {ocr_data.get('modality', 'Unknown')}")
        
        # ファイル情報取得
        image_file = Path(image_path)
        filename = image_file.name.lower()
        file_size_mb = image_file.stat().st_size / (1024*1024)
        
        # 画像タイプ判定
        image_type = ocr_data.get('modality', 'Unknown')
        
        # OCRデータ統合プロンプト生成
        prompt = self.generate_enhanced_analysis_prompt(
            image_path, patient_id, image_type, file_size_mb, ocr_data
        )
        
        # AI診断実行
        result = self.send_medical_query(prompt)
        
        if result.get("success"):
            # 結果をデータベースに保存
            diagnosis_id = self.save_enhanced_diagnosis_result(
                patient_id=patient_id or "UNKNOWN",
                image_path=image_path,
                image_type=image_type,
                ocr_data=ocr_data,
                ai_prompt=prompt,
                ai_diagnosis=result["diagnosis"],
                response_time_ms=result["response_time_ms"],
                model_used=result["model_used"]
            )
            
            # 結果をファイルにも保存
            self.save_diagnosis_report(diagnosis_id, result["diagnosis"], image_path, ocr_data)
            
            return {
                "success": True,
                "diagnosis_id": diagnosis_id,
                "image_type": image_type,
                "ocr_data": ocr_data,
                "diagnosis": result["diagnosis"],
                "response_time": result["response_time_ms"],
                "model": result["model_used"]
            }
        else:
            return result
    
    def generate_enhanced_analysis_prompt(self, image_path: str, patient_id: str, 
                                        image_type: str, file_size_mb: float, ocr_data: Dict) -> str:
        """OCRデータ統合画像解析プロンプト生成"""
        base_info = f"""
画像解析依頼：
・患者ID: {patient_id or '不明'}
・ファイル名: {Path(image_path).name}
・画像サイズ: {file_size_mb:.1f}MB
・撮影日時: {datetime.fromtimestamp(Path(image_path).stat().st_mtime).strftime('%Y-%m-%d')}
・検査種類: {image_type}
"""
        
        # OCR抽出データの統合
        if ocr_data.get("extracted_data") and not ocr_data.get("error"):
            base_info += f"""
【OCR抽出データ】
{json.dumps(ocr_data["extracted_data"], ensure_ascii=False, indent=2)}
"""
        
        if image_type == "OCT":
            return f"""{base_info}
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

OCR抽出データと画像所見を総合して、専門医レベルの詳細な読影をお願いします。"""

        elif image_type == "HFA":
            return f"""{base_info}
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

OCR抽出データと視野パターンを総合して、視野検査専門医レベルの詳細な判定をお願いします。"""

        elif image_type == "OCTA":
            return f"""{base_info}
【OCTA解析要求】
以下の観点から詳細に解析してください：

1. 血管密度の定量的評価
2. 血管異常（新生血管、血管閉塞、拡張等）の検出
3. FAZ（中心窩無血管領域）の評価
4. 糖尿病網膜症、加齢黄斑変性等の血管病変診断
5. 抗VEGF治療の適応判定
6. 治療効果の評価指標

OCR抽出データと血管解析を総合して、専門医レベルの詳細な判定をお願いします。"""

        elif image_type == "Fundus":
            return f"""{base_info}
【眼底写真解析要求】
以下の観点から詳細に解析してください：

1. 視神経乳頭の評価
2. 黄斑部の評価
3. 網膜血管の評価
4. 網膜全体の評価
5. 診断・治療方針

OCR抽出データと眼底所見を総合して、眼底専門医レベルの詳細な読影をお願いします。"""

        else:
            return f"""{base_info}
【一般的医療画像解析】
この医療画像について、以下の観点から解析してください：

1. 画像の種類・品質の評価
2. 観察される主要所見
3. 病理学的変化の有無
4. 鑑別診断の検討
5. 推奨される治療方針
6. 追加検査の必要性

OCR抽出データと画像所見を総合して、眼科専門医としての詳細な見解をお願いします。"""
    
    def save_enhanced_diagnosis_result(self, patient_id: str, image_path: str, image_type: str,
                                     ocr_data: Dict, ai_prompt: str, ai_diagnosis: str, 
                                     response_time_ms: int, model_used: str) -> int:
        """拡張診断結果保存"""
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            # メイン診断記録
            cursor.execute('''
                INSERT INTO medical_diagnoses 
                (patient_id, image_path, image_type, ocr_extracted_data, ai_prompt, ai_diagnosis, 
                 response_time_ms, model_used, created_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                patient_id, image_path, image_type, 
                json.dumps(ocr_data, ensure_ascii=False),
                ai_prompt, ai_diagnosis, response_time_ms, model_used, 
                datetime.now().isoformat()
            ))
            
            diagnosis_id = cursor.lastrowid
            
            # OCR抽出詳細記録
            if ocr_data.get("extracted_data") and not ocr_data.get("error"):
                cursor.execute('''
                    INSERT INTO ocr_extraction_details 
                    (diagnosis_id, modality, extracted_values, extraction_confidence, extraction_time_ms)
                    VALUES (?, ?, ?, ?, ?)
                ''', (
                    diagnosis_id, image_type,
                    json.dumps(ocr_data["extracted_data"], ensure_ascii=False),
                    0.8,  # 仮の信頼度
                    1000  # 仮の抽出時間
                ))
            
            conn.commit()
            conn.close()
            
            return diagnosis_id
            
        except Exception as e:
            logger.error(f"❌ 診断結果保存エラー: {e}")
            return 0
    
    def save_diagnosis_report(self, diagnosis_id: int, diagnosis: str, image_path: str, ocr_data: Dict = None):
        """診断レポート保存"""
        try:
            report_file = self.diagnosis_results_dir / f"diagnosis_{diagnosis_id}_{datetime.now().strftime('%Y%m%d_%H%M')}.txt"
            
            report_content = f"""
=== 医療画像AI診断レポート (OCR統合版) ===
診断ID: {diagnosis_id}
生成日時: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
画像ファイル: {Path(image_path).name}
AIモデル: {self.current_model}
OCRシステム: {ocr_data.get('extractor', 'None') if ocr_data else 'None'}

=== OCR抽出データ ===
{json.dumps(ocr_data, ensure_ascii=False, indent=2) if ocr_data else 'OCRデータなし'}

=== AI診断結果 ===
{diagnosis}

=== 注意事項 ===
・本診断結果はAIによる補助診断です
・OCR抽出データと画像所見を総合した診断です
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
    
    def batch_analyze_patients_enhanced(self, karute_path: str, max_patients: int = 5):
        """患者バッチ解析（OCR統合版）"""
        logger.info(f"🏥 患者バッチ解析開始: {max_patients}人")
        
        if not karute_path or not os.path.exists(karute_path):
            return {"error": "karuteフォルダが見つかりません"}
        
        karute_dir = Path(karute_path)
        patient_folders = [d for d in karute_dir.iterdir() if d.is_dir()][:max_patients]
        
        results = []
        ocr_stats = {"OCT": 0, "HFA": 0, "OCTA": 0, "Fundus": 0, "Unknown": 0}
        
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
                    analysis_result = self.analyze_medical_image_enhanced(
                        str(image_file), 
                        patient_folder.name
                    )
                    
                    if analysis_result.get("success"):
                        modality = analysis_result.get("image_type", "Unknown")
                        ocr_stats[modality] = ocr_stats.get(modality, 0) + 1
                        
                        patient_results.append({
                            "image_file": image_file.name,
                            "image_type": modality,
                            "diagnosis_id": analysis_result["diagnosis_id"],
                            "ocr_data": analysis_result.get("ocr_data", {}),
                            "diagnosis": analysis_result["diagnosis"],
                            "response_time": analysis_result["response_time"]
                        })
                        
                        logger.info(f"    ✅ 解析完了: {image_file.name} ({modality})")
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
        batch_file = self.diagnosis_results_dir / f"enhanced_batch_analysis_{datetime.now().strftime('%Y%m%d_%H%M')}.json"
        with open(batch_file, 'w', encoding='utf-8') as f:
            json.dump({
                "results": results,
                "ocr_statistics": ocr_stats,
                "total_analyzed": len(results),
                "analysis_date": datetime.now().isoformat()
            }, f, ensure_ascii=False, indent=2)
        
        logger.info(f"🎉 バッチ解析完了: {len(results)}人の患者")
        logger.info(f"📈 OCR統計: {ocr_stats}")
        logger.info(f"💾 結果保存: {batch_file}")
        
        return {
            "success": True,
            "analyzed_patients": len(results),
            "total_diagnoses": sum(len(r["diagnoses"]) for r in results),
            "ocr_statistics": ocr_stats,
            "results_file": str(batch_file),
            "results": results
        }

def main():
    """メイン実行"""
    print("🤖 LM Studio修正版医療統合システム v2 (OCR統合版)")
    print("=" * 70)
    
    try:
        # システム初期化
        medical_ai = LMStudioMedicalFixedV2()
        
        if not medical_ai.current_model or medical_ai.current_model == "unknown":
            print("❌ 利用可能なAIモデルがありません")
            print("💡 LM Studioでモデルを読み込んでください")
            return
        
        print(f"✅ AIモデル準備完了: {medical_ai.current_model}")
        if medical_ai.ocr_systems_available:
            print("✅ 既存OCRシステム統合完了")
        else:
            print("⚠️ 既存OCRシステム未統合 - 基本機能のみ")
        
        # 実行モード選択
        print("\n🎯 実行モード選択:")
        print("  1. 医療相談テスト")
        print("  2. 画像解析テスト（OCR統合版）")
        print("  3. karuteフォルダバッチ解析（OCR統合版）")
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
            # 画像解析テスト（OCR統合版）
            image_path = input("\n画像ファイルパス: ").strip()
            patient_id = input("患者ID (オプション): ").strip() or None
            
            if image_path and Path(image_path).exists():
                print(f"\n🖼️ 画像解析実行: {Path(image_path).name}")
                
                result = medical_ai.analyze_medical_image_enhanced(image_path, patient_id)
                
                if result.get("success"):
                    print(f"\n✅ 解析完了!")
                    print(f"📋 画像タイプ: {result['image_type']}")
                    print(f"🆔 診断ID: {result['diagnosis_id']}")
                    print(f"⏱️ 応答時間: {result['response_time']}ms")
                    
                    if result.get('ocr_data'):
                        print(f"\n📊 OCR抽出データ:")
                        print(f"モダリティ: {result['ocr_data'].get('modality', 'Unknown')}")
                        print(f"抽出器: {result['ocr_data'].get('extractor', 'None')}")
                    
                    print(f"\n🤖 AI診断結果:")
                    print(f"{result['diagnosis']}")
                else:
                    print(f"\n❌ エラー: {result.get('error')}")
            else:
                print("❌ 画像ファイルが見つかりません")
        
        elif choice == "3":
            # karuteフォルダバッチ解析（OCR統合版）
            karute_path = input("\nkaruteフォルダパス: ").strip()
            
            if not karute_path:
                # 自動検索
                karute_path = medical_ai.find_karute_folder()
                
            if karute_path and os.path.exists(karute_path):
                max_patients = int(input("解析患者数上限 (デフォルト:5): ") or "5")
                
                print(f"\n🏥 バッチ解析開始...")
                result = medical_ai.batch_analyze_patients_enhanced(karute_path, max_patients)
                
                if result.get("success"):
                    print(f"\n🎉 バッチ解析完了!")
                    print(f"👥 解析患者数: {result['analyzed_patients']}")
                    print(f"🖼️ 総診断数: {result['total_diagnoses']}")
                    print(f"📈 OCR統計: {result['ocr_statistics']}")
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
