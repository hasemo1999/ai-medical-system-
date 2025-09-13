# -*- coding: utf-8 -*-
"""
LM Studio + 医療システム統合版 (Enhanced)
ChatGPT OSS (LM Studio経由) + 500GB医療データ + 既存OCRシステム統合
"""

import requests
import json
import sqlite3
import time
import threading
import hashlib
import cv2
import numpy as np
from pathlib import Path
from datetime import datetime
import logging
from typing import List, Dict, Optional, Tuple
import pandas as pd
import os
import sys

# 既存医療OCRシステムの統合
sys.path.append(str(Path("C:/Users/bnr39/OneDrive/学習AI")))
sys.path.append(str(Path("C:/Users/bnr39/OneDrive/karteOCRpy")))

try:
    from clinical_oct_extractor_v1_5 import ClinicalOCTExtractor
    from clinical_hfa_extractor_v1_0 import ClinicalHFAExtractor
    from clinical_octa_extractor_v1_0 import ClinicalOCTAExtractor
    from clinical_fundus_extractor_v1_0 import ClinicalFundusExtractor
    OCR_SYSTEMS_AVAILABLE = True
except ImportError as e:
    logging.warning(f"既存OCRシステムの読み込みに失敗: {e}")
    OCR_SYSTEMS_AVAILABLE = False

# ログ設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('lm_studio_medical_enhanced.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class LMStudioMedicalIntegratorEnhanced:
    """LM Studio医療システム統合 (Enhanced版)"""
    
    def __init__(self, lm_studio_port: int = 1234):
        self.base_dir = Path("C:/Users/bnr39/OneDrive/AI_Medical_System")
        self.lm_studio_url = f"http://localhost:{lm_studio_port}/v1"
        self.lm_studio_port = lm_studio_port
        
        # 既存医療OCRシステム統合
        self.ocr_systems_available = OCR_SYSTEMS_AVAILABLE
        if self.ocr_systems_available:
            self.oct_extractor = ClinicalOCTExtractor()
            self.hfa_extractor = ClinicalHFAExtractor()
            self.octa_extractor = ClinicalOCTAExtractor()
            self.fundus_extractor = ClinicalFundusExtractor()
            logger.info("✅ 既存医療OCRシステム統合完了")
        else:
            logger.warning("⚠️ 既存OCRシステム未利用 - 基本機能のみ")
        
        # 医療データベース
        self.db_file = self.base_dir / "lm_studio_medical_enhanced.db"
        self.medical_responses_dir = self.base_dir / "Medical_AI_Responses_Enhanced"
        self.medical_responses_dir.mkdir(exist_ok=True)
        
        # LM Studio接続テスト
        self.is_connected = self.test_lm_studio_connection()
        
        # データベース初期化
        self.init_enhanced_medical_database()
        
        # 画像ハッシュキャッシュ（重複解析防止）
        self.image_hash_cache = set()
        
        logger.info(f"🤖 LM Studio医療統合システム (Enhanced) 初期化完了 (ポート: {lm_studio_port})")
    
    def test_lm_studio_connection(self) -> bool:
        """LM Studio接続テスト"""
        try:
            response = requests.get(f"{self.lm_studio_url}/models", timeout=5)
            if response.status_code == 200:
                models = response.json()
                logger.info(f"✅ LM Studio接続成功 (利用可能モデル: {len(models.get('data', []))}個)")
                
                # 利用可能モデル表示
                for model in models.get('data', []):
                    logger.info(f"  📋 モデル: {model.get('id', 'Unknown')}")
                
                return True
            else:
                logger.warning(f"⚠️ LM Studio接続異常 (ステータス: {response.status_code})")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ LM Studio接続失敗: {e}")
            logger.info("💡 LM Studioが起動しているか確認してください")
            return False
    
    def init_enhanced_medical_database(self):
        """拡張医療データベース初期化"""
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            # LM Studio診断履歴 (拡張版)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS lm_studio_diagnoses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id TEXT,
                    image_path TEXT,
                    image_hash TEXT,
                    modality TEXT,  -- 'OCT', 'HFA', 'OCTA', 'Fundus'
                    ocr_extracted_data TEXT,  -- JSON形式のOCR抽出データ
                    prompt TEXT,
                    ai_response TEXT,
                    confidence_score REAL,
                    response_time_ms INTEGER,
                    model_used TEXT,
                    timestamp TEXT,
                    human_feedback INTEGER,
                    ocr_quality_score REAL,
                    ai_quality_score REAL
                )
            ''')
            
            # OCR抽出データ詳細
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS ocr_extraction_details (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    diagnosis_id INTEGER,
                    modality TEXT,
                    extracted_values TEXT,  -- JSON形式
                    extraction_confidence REAL,
                    extraction_time_ms INTEGER,
                    FOREIGN KEY (diagnosis_id) REFERENCES lm_studio_diagnoses (id)
                )
            ''')
            
            # 学習用会話ログ (拡張版)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS conversation_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_type TEXT,
                    user_message TEXT,
                    ai_response TEXT,
                    medical_category TEXT,
                    accuracy_rating INTEGER,
                    ocr_context TEXT,  -- OCR抽出データの文脈
                    created_date TEXT
                )
            ''')
            
            # モデル性能追跡 (拡張版)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS model_performance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    model_name TEXT,
                    modality TEXT,
                    test_date TEXT,
                    accuracy_score REAL,
                    response_time_avg REAL,
                    ocr_integration_score REAL,
                    total_diagnoses INTEGER,
                    correct_diagnoses INTEGER,
                    notes TEXT
                )
            ''')
            
            # 患者統合データ
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS patient_integrated_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id TEXT,
                    visit_date TEXT,
                    modality TEXT,
                    image_path TEXT,
                    ocr_data TEXT,
                    ai_diagnosis TEXT,
                    confidence_score REAL,
                    created_date TEXT,
                    UNIQUE(patient_id, visit_date, modality, image_path)
                )
            ''')
            
            conn.commit()
            conn.close()
            logger.info("✅ 拡張医療データベース初期化完了")
            
        except Exception as e:
            logger.error(f"❌ データベース初期化エラー: {e}")
    
    def calculate_image_hash(self, image_path: str) -> str:
        """画像ハッシュ計算（重複検出用）"""
        try:
            with open(image_path, 'rb') as f:
                return hashlib.md5(f.read()).hexdigest()
        except Exception as e:
            logger.error(f"❌ 画像ハッシュ計算エラー: {e}")
            return ""
    
    def extract_ocr_data(self, image_path: str) -> Dict:
        """既存OCRシステムでデータ抽出"""
        if not self.ocr_systems_available:
            return {"error": "OCRシステム未利用"}
        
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
            return {"error": str(e)}
    
    def create_enhanced_medical_prompt(self, image_path: str, patient_id: str, ocr_data: Dict) -> str:
        """OCRデータ統合医療プロンプト作成"""
        filename = Path(image_path).name
        modality = ocr_data.get("modality", "Unknown")
        extracted_values = ocr_data.get("extracted_data", {})
        
        # 基本プロンプト
        base_prompt = f"""
以下の{modality}画像について、OCR抽出データと合わせて総合的に解析してください：

【基本情報】
- ファイル名: {filename}
- 患者ID: {patient_id or 'Unknown'}
- 検査種類: {modality}
"""
        
        # OCR抽出データの統合
        if extracted_values and not extracted_values.get("error"):
            base_prompt += f"""
【OCR抽出データ】
{json.dumps(extracted_values, ensure_ascii=False, indent=2)}
"""
        
        # モダリティ別の詳細プロンプト
        if modality == "OCT":
            base_prompt += """
【OCT解析指示】
1. 網膜の層構造の詳細評価
2. RNFL厚、黄斑厚の数値解釈
3. 病的変化（浮腫、出血、滲出、新生血管等）の検出
4. 加齢黄斑変性、糖尿病網膜症、黄斑円孔等の鑑別診断
5. 治療方針の推奨（抗VEGF、レーザー、手術等）
6. フォローアップの必要性と間隔
"""
            
        elif modality == "HFA":
            base_prompt += """
【HFA解析指示】
1. 視野欠損パターンの詳細評価
2. MD値、PSD値、VFI値の解釈
3. 緑内障性変化の有無と病期評価
4. 視神経乳頭所見との対応
5. 治療方針（点眼薬、レーザー、手術等）
6. 視野検査の頻度と進行判定
"""
            
        elif modality == "OCTA":
            base_prompt += """
【OCTA解析指示】
1. 血管密度の定量的評価
2. 血管異常（新生血管、血管閉塞、拡張等）の検出
3. FAZ（中心窩無血管領域）の評価
4. 糖尿病網膜症、加齢黄斑変性等の血管病変診断
5. 抗VEGF治療の適応判定
6. 治療効果の評価指標
"""
            
        elif modality == "Fundus":
            base_prompt += """
【眼底解析指示】
1. 視神経乳頭所見の詳細評価
2. 血管走行と血管径の評価
3. 網膜出血、滲出、硬性白斑等の検出
4. 緑内障、糖尿病網膜症、高血圧網膜症等の診断
5. 治療方針の推奨
6. 定期的な眼底検査の必要性
"""
        
        base_prompt += """
【総合診断指示】
上記のOCR抽出データと画像所見を総合して、以下を含む詳細な診断レポートを作成してください：

1. 主要診断と鑑別診断
2. 病期・重症度の評価
3. 推奨される治療方針（具体的な薬剤、手技、頻度）
4. 患者への説明内容（分かりやすい言葉で）
5. フォローアップ計画（次回検査時期、検査項目）
6. 注意すべき症状や緊急時の対応

医学的根拠に基づいた、実用的で具体的な診断レポートをお願いします。
"""
        
        return base_prompt
    
    def send_enhanced_medical_prompt(self, prompt: str, system_message: str = None, model: str = None) -> Dict:
        """拡張医療プロンプト送信"""
        if not self.is_connected:
            logger.error("❌ LM Studio未接続")
            return {"error": "LM Studio not connected"}
        
        # 拡張システムメッセージ
        if system_message is None:
            system_message = """あなたは経験豊富な眼科専門医です。
OCR抽出データと画像所見を総合的に解析し、正確で実用的な診断と治療方針を提供してください。

【診断レポート作成指針】
1. OCR抽出データの数値を正確に解釈し、医学的意義を説明
2. 画像所見とOCRデータの整合性を確認
3. 鑑別診断を考慮した包括的な評価
4. 患者の状態に応じた個別化された治療方針
5. 実用的で具体的なフォローアップ計画
6. 患者への分かりやすい説明内容

【品質基準】
- 医学的根拠に基づいた診断
- 実用的で実行可能な治療方針
- 患者の安全性を最優先とした判断
- 最新の医学的知見に基づいた推奨事項"""
        
        # リクエストデータ準備
        request_data = {
            "model": model or "gpt-3.5-turbo",
            "messages": [
                {"role": "system", "content": system_message},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.6,  # 医療診断ではより保守的に
            "max_tokens": 1500,  # 詳細な診断レポートのため増量
            "stream": False
        }
        
        try:
            start_time = time.time()
            
            response = requests.post(
                f"{self.lm_studio_url}/chat/completions",
                headers={"Content-Type": "application/json"},
                json=request_data,
                timeout=60  # 詳細な解析のためタイムアウト延長
            )
            
            response_time_ms = int((time.time() - start_time) * 1000)
            
            if response.status_code == 200:
                result = response.json()
                ai_response = result['choices'][0]['message']['content']
                
                logger.info(f"✅ LM Studio応答成功 ({response_time_ms}ms)")
                
                return {
                    "success": True,
                    "response": ai_response,
                    "response_time_ms": response_time_ms,
                    "model_used": result.get('model', 'unknown'),
                    "usage": result.get('usage', {})
                }
            else:
                logger.error(f"❌ LM Studio応答エラー: {response.status_code}")
                return {"error": f"HTTP {response.status_code}: {response.text}"}
                
        except requests.exceptions.Timeout:
            logger.error("⏰ LM Studio応答タイムアウト")
            return {"error": "Timeout"}
        except Exception as e:
            logger.error(f"❌ LM Studio通信エラー: {e}")
            return {"error": str(e)}
    
    def analyze_patient_image_enhanced(self, image_path: str, patient_id: str = None) -> Dict:
        """患者画像の拡張AI解析（OCR統合版）"""
        logger.info(f"🖼️ 患者画像拡張AI解析: {Path(image_path).name}")
        
        if not Path(image_path).exists():
            return {"error": "画像ファイルが見つかりません"}
        
        # 重複解析チェック
        image_hash = self.calculate_image_hash(image_path)
        if image_hash in self.image_hash_cache:
            logger.info("⚠️ 重複画像 - スキップ")
            return {"error": "重複画像"}
        
        # OCRデータ抽出
        ocr_data = self.extract_ocr_data(image_path)
        logger.info(f"📊 OCR抽出完了: {ocr_data.get('modality', 'Unknown')}")
        
        # 拡張医療プロンプト作成
        prompt = self.create_enhanced_medical_prompt(image_path, patient_id, ocr_data)
        
        # LM StudioにAI診断を依頼
        result = self.send_enhanced_medical_prompt(prompt)
        
        if result.get("success"):
            # 診断結果をデータベースに記録
            self.save_enhanced_diagnosis_to_db(
                patient_id=patient_id,
                image_path=image_path,
                image_hash=image_hash,
                modality=ocr_data.get("modality", "Unknown"),
                ocr_data=ocr_data,
                prompt=prompt,
                ai_response=result["response"],
                response_time_ms=result["response_time_ms"],
                model_used=result["model_used"]
            )
            
            # ハッシュキャッシュに追加
            self.image_hash_cache.add(image_hash)
            
            return {
                "success": True,
                "diagnosis": result["response"],
                "ocr_data": ocr_data,
                "analysis_time": result["response_time_ms"],
                "model": result["model_used"],
                "modality": ocr_data.get("modality", "Unknown")
            }
        else:
            return result
    
    def save_enhanced_diagnosis_to_db(self, patient_id: str, image_path: str, image_hash: str,
                                    modality: str, ocr_data: Dict, prompt: str, 
                                    ai_response: str, response_time_ms: int, model_used: str):
        """拡張診断結果をデータベースに保存"""
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            # メイン診断記録
            cursor.execute('''
                INSERT INTO lm_studio_diagnoses 
                (patient_id, image_path, image_hash, modality, ocr_extracted_data, 
                 prompt, ai_response, response_time_ms, model_used, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                patient_id, image_path, image_hash, modality, 
                json.dumps(ocr_data, ensure_ascii=False),
                prompt, ai_response, response_time_ms, model_used, 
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
                    diagnosis_id, modality,
                    json.dumps(ocr_data["extracted_data"], ensure_ascii=False),
                    0.8,  # 仮の信頼度
                    1000  # 仮の抽出時間
                ))
            
            # 患者統合データ更新
            cursor.execute('''
                INSERT OR REPLACE INTO patient_integrated_data 
                (patient_id, visit_date, modality, image_path, ocr_data, ai_diagnosis, confidence_score, created_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                patient_id, datetime.now().strftime('%Y-%m-%d'), modality, image_path,
                json.dumps(ocr_data, ensure_ascii=False),
                ai_response, 0.8, datetime.now().isoformat()
            ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logger.error(f"❌ 拡張診断記録エラー: {e}")
    
    def batch_analyze_karute_folder_enhanced(self, karute_path: str, max_patients: int = 10):
        """karuteフォルダの拡張バッチ解析"""
        logger.info(f"📁 karuteフォルダ拡張バッチ解析開始: {karute_path}")
        
        if not Path(karute_path).exists():
            logger.error("❌ karuteフォルダが見つかりません")
            return
        
        karute_dir = Path(karute_path)
        patient_folders = [d for d in karute_dir.iterdir() if d.is_dir()][:max_patients]
        
        results = []
        ocr_stats = {"OCT": 0, "HFA": 0, "OCTA": 0, "Fundus": 0, "Unknown": 0}
        
        for i, patient_folder in enumerate(patient_folders, 1):
            logger.info(f"🔄 患者解析 {i}/{len(patient_folders)}: {patient_folder.name}")
            
            # 患者フォルダ内の画像ファイル検索
            image_files = []
            for ext in ['.jpg', '.jpeg', '.png', '.tiff', '.dcm']:
                image_files.extend(patient_folder.glob(f"**/*{ext}"))
            
            # 各患者の代表画像を解析（最大5枚）
            for image_file in image_files[:5]:
                try:
                    analysis_result = self.analyze_patient_image_enhanced(
                        str(image_file), 
                        patient_folder.name
                    )
                    
                    if analysis_result.get("success"):
                        modality = analysis_result.get("modality", "Unknown")
                        ocr_stats[modality] = ocr_stats.get(modality, 0) + 1
                        
                        results.append({
                            "patient_id": patient_folder.name,
                            "image_path": str(image_file),
                            "modality": modality,
                            "diagnosis": analysis_result["diagnosis"],
                            "ocr_data": analysis_result.get("ocr_data", {}),
                            "analysis_time": analysis_result["analysis_time"]
                        })
                        
                        logger.info(f"✅ 画像解析完了: {image_file.name} ({modality})")
                    else:
                        logger.warning(f"⚠️ 画像解析失敗: {image_file.name}")
                    
                    # API負荷軽減のため少し待機
                    time.sleep(3)
                    
                except Exception as e:
                    logger.error(f"❌ 画像解析エラー {image_file}: {e}")
        
        # バッチ解析結果保存
        results_file = self.medical_responses_dir / f"enhanced_batch_analysis_{datetime.now().strftime('%Y%m%d_%H%M')}.json"
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump({
                "results": results,
                "ocr_statistics": ocr_stats,
                "total_analyzed": len(results),
                "analysis_date": datetime.now().isoformat()
            }, f, ensure_ascii=False, indent=2)
        
        logger.info(f"📊 拡張バッチ解析完了: {len(results)}件の診断結果")
        logger.info(f"📈 OCR統計: {ocr_stats}")
        logger.info(f"💾 結果保存: {results_file}")
        
        return results
    
    def create_medical_dashboard(self):
        """医療ダッシュボード作成"""
        logger.info("📊 医療ダッシュボード作成")
        
        try:
            conn = sqlite3.connect(self.db_file)
            
            # 診断統計
            diagnosis_stats = pd.read_sql_query('''
                SELECT 
                    modality,
                    COUNT(*) as total_diagnoses,
                    AVG(response_time_ms) as avg_response_time,
                    AVG(confidence_score) as avg_confidence
                FROM lm_studio_diagnoses 
                WHERE timestamp >= date('now', '-30 days')
                GROUP BY modality
            ''', conn)
            
            # 患者別統計
            patient_stats = pd.read_sql_query('''
                SELECT 
                    patient_id,
                    COUNT(*) as total_images,
                    COUNT(DISTINCT modality) as modality_count,
                    MAX(timestamp) as last_analysis
                FROM lm_studio_diagnoses 
                GROUP BY patient_id
                ORDER BY total_images DESC
                LIMIT 20
            ''', conn)
            
            # OCR抽出統計
            ocr_stats = pd.read_sql_query('''
                SELECT 
                    modality,
                    COUNT(*) as ocr_extractions,
                    AVG(extraction_confidence) as avg_confidence
                FROM ocr_extraction_details 
                GROUP BY modality
            ''', conn)
            
            conn.close()
            
            # ダッシュボードHTML作成
            dashboard_html = f"""
<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LM Studio医療AI統合ダッシュボード</title>
    <style>
        body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 20px; background-color: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 10px; margin-bottom: 20px; }}
        .card {{ background: white; padding: 20px; margin: 10px 0; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        .stats-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 20px; }}
        .stat-item {{ text-align: center; padding: 15px; background: #f8f9fa; border-radius: 8px; }}
        .stat-number {{ font-size: 2em; font-weight: bold; color: #667eea; }}
        .stat-label {{ color: #666; margin-top: 5px; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 10px; }}
        th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }}
        th {{ background-color: #f8f9fa; font-weight: 600; }}
        .status-good {{ color: #28a745; }}
        .status-warning {{ color: #ffc107; }}
        .status-error {{ color: #dc3545; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 LM Studio医療AI統合ダッシュボード</h1>
            <p>生成日時: {datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}</p>
        </div>
        
        <div class="stats-grid">
            <div class="stat-item">
                <div class="stat-number">{len(diagnosis_stats)}</div>
                <div class="stat-label">対応モダリティ数</div>
            </div>
            <div class="stat-item">
                <div class="stat-number">{diagnosis_stats['total_diagnoses'].sum() if not diagnosis_stats.empty else 0}</div>
                <div class="stat-label">総診断数（30日間）</div>
            </div>
            <div class="stat-item">
                <div class="stat-number">{len(patient_stats)}</div>
                <div class="stat-label">解析患者数</div>
            </div>
            <div class="stat-item">
                <div class="stat-number">{self.ocr_systems_available}</div>
                <div class="stat-label">OCRシステム統合</div>
            </div>
        </div>
        
        <div class="card">
            <h2>📊 モダリティ別診断統計</h2>
            {diagnosis_stats.to_html(index=False, classes='table', escape=False) if not diagnosis_stats.empty else '<p>データなし</p>'}
        </div>
        
        <div class="card">
            <h2>👥 患者別解析統計（上位20名）</h2>
            {patient_stats.to_html(index=False, classes='table', escape=False) if not patient_stats.empty else '<p>データなし</p>'}
        </div>
        
        <div class="card">
            <h2>🔍 OCR抽出統計</h2>
            {ocr_stats.to_html(index=False, classes='table', escape=False) if not ocr_stats.empty else '<p>データなし</p>'}
        </div>
        
        <div class="card">
            <h2>⚙️ システム状態</h2>
            <p><strong>LM Studio接続:</strong> <span class="{'status-good' if self.is_connected else 'status-error'}">{'✅ 接続中' if self.is_connected else '❌ 未接続'}</span></p>
            <p><strong>OCRシステム:</strong> <span class="{'status-good' if self.ocr_systems_available else 'status-warning'}">{'✅ 統合済み' if self.ocr_systems_available else '⚠️ 未統合'}</span></p>
            <p><strong>データベース:</strong> <span class="status-good">✅ 正常</span></p>
        </div>
    </div>
</body>
</html>
"""
            
            dashboard_file = self.medical_responses_dir / "medical_dashboard.html"
            with open(dashboard_file, 'w', encoding='utf-8') as f:
                f.write(dashboard_html)
            
            logger.info(f"📊 ダッシュボード作成完了: {dashboard_file}")
            return str(dashboard_file)
            
        except Exception as e:
            logger.error(f"❌ ダッシュボード作成エラー: {e}")
            return None
    
    def create_enhanced_consultation_interface(self):
        """拡張医療相談インターフェース"""
        logger.info("🏥 拡張医療相談インターフェース起動")
        
        print("=" * 80)
        print("🤖 LM Studio医療AI統合システム (Enhanced)")
        print("=" * 80)
        print("💡 使用方法:")
        print("  - 症状や検査結果について相談できます")
        print("  - 'analyze [画像パス]'でOCR統合画像解析")
        print("  - 'dashboard'で統計ダッシュボード表示")
        print("  - 'quit'で終了")
        print("-" * 80)
        
        while True:
            try:
                user_input = input("\n🏥 医療相談> ").strip()
                
                if user_input.lower() == 'quit':
                    break
                
                elif user_input.lower() == 'dashboard':
                    dashboard_file = self.create_medical_dashboard()
                    if dashboard_file:
                        print(f"\n📊 ダッシュボード作成完了: {dashboard_file}")
                    else:
                        print("\n❌ ダッシュボード作成失敗")
                
                elif user_input.startswith('analyze '):
                    image_path = user_input[8:].strip()
                    result = self.analyze_patient_image_enhanced(image_path)
                    
                    if result.get("success"):
                        print(f"\n🤖 AI診断結果 ({result.get('modality', 'Unknown')}):")
                        print(f"{result['diagnosis']}")
                        
                        if result.get('ocr_data'):
                            print(f"\n📊 OCR抽出データ:")
                            print(f"{json.dumps(result['ocr_data'], ensure_ascii=False, indent=2)}")
                    else:
                        print(f"\n❌ エラー: {result.get('error')}")
                
                else:
                    # 一般的な医療相談
                    result = self.send_enhanced_medical_prompt(user_input)
                    
                    if result.get("success"):
                        print(f"\n🤖 専門医回答:")
                        print(f"{result['response']}")
                        
                        # 会話ログに記録
                        self.save_conversation_log(user_input, result['response'])
                    else:
                        print(f"\n❌ エラー: {result.get('error')}")
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"\n❌ エラー: {e}")
        
        print("\n✅ 医療相談システム終了")
    
    def save_conversation_log(self, user_message: str, ai_response: str):
        """会話ログ保存"""
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO conversation_logs 
                (conversation_type, user_message, ai_response, created_date)
                VALUES (?, ?, ?, ?)
            ''', ('consultation', user_message, ai_response, datetime.now().isoformat()))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logger.error(f"❌ 会話ログ保存エラー: {e}")

def main():
    """メイン実行"""
    logger.info("=" * 80)
    logger.info("🤖 LM Studio医療統合システム (Enhanced)")
    logger.info("=" * 80)
    
    try:
        # LM Studio統合システム初期化
        integrator = LMStudioMedicalIntegratorEnhanced()
        
        if not integrator.is_connected:
            print("❌ LM Studioに接続できません")
            print("💡 LM Studioが起動し、モデルが読み込まれているか確認してください")
            return
        
        print("✅ LM Studio接続成功")
        if integrator.ocr_systems_available:
            print("✅ 既存OCRシステム統合完了")
        else:
            print("⚠️ 既存OCRシステム未統合 - 基本機能のみ")
        
        print("\n🎯 実行モード選択:")
        print("  1. 拡張医療相談インターフェース")
        print("  2. karuteフォルダ拡張バッチ解析")
        print("  3. 画像解析テスト")
        print("  4. 医療ダッシュボード作成")
        
        choice = input("\n選択 (1-4): ").strip()
        
        if choice == "1":
            integrator.create_enhanced_consultation_interface()
            
        elif choice == "2":
            karute_path = input("karuteフォルダパス: ").strip()
            if karute_path and Path(karute_path).exists():
                max_patients = int(input("解析患者数上限 (デフォルト:10): ") or "10")
                integrator.batch_analyze_karute_folder_enhanced(karute_path, max_patients)
            else:
                print("❌ 無効なパスです")
                
        elif choice == "3":
            image_path = input("テスト画像パス: ").strip()
            if image_path and Path(image_path).exists():
                result = integrator.analyze_patient_image_enhanced(image_path, "TEST_PATIENT")
                
                if result.get("success"):
                    print(f"\n🤖 AI診断結果 ({result.get('modality', 'Unknown')}):")
                    print(result['diagnosis'])
                    
                    if result.get('ocr_data'):
                        print(f"\n📊 OCR抽出データ:")
                        print(json.dumps(result['ocr_data'], ensure_ascii=False, indent=2))
                else:
                    print(f"\n❌ エラー: {result.get('error')}")
            else:
                print("❌ 画像ファイルが見つかりません")
                
        elif choice == "4":
            dashboard_file = integrator.create_medical_dashboard()
            if dashboard_file:
                print(f"\n📊 ダッシュボード作成完了: {dashboard_file}")
            else:
                print("\n❌ ダッシュボード作成失敗")
        
        else:
            print("❌ 無効な選択です")
        
    except KeyboardInterrupt:
        logger.info("⏹️ ユーザー中断")
    except Exception as e:
        logger.error(f"💥 システムエラー: {e}")

if __name__ == "__main__":
    main()
