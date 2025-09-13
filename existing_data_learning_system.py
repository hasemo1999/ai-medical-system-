# -*- coding: utf-8 -*-
"""
既存データ統合学習システム
ガイドライン + 教科書 + ラベリング済み画像 → ChatGPT学習データ
"""

import os
import json
import sqlite3
import requests
import time
from pathlib import Path
from datetime import datetime
import logging
from typing import List, Dict, Optional, Tuple
import pandas as pd
import PyPDF2
from docx import Document
import csv
import re
from PIL import Image

# ログ設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('existing_data_learning.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ExistingDataLearningSystem:
    """既存データ統合学習システム"""
    
    def __init__(self):
        self.base_dir = Path("C:/Users/bnr39/OneDrive/AI_Medical_System")
        self.diagnosis_dir = self.base_dir / "Diagnosis"
        self.textbook_guideline_dir = self.diagnosis_dir / "教科書" / "ガイドライン"
        
        # 学習データ出力ディレクトリ
        self.learning_output_dir = self.base_dir / "Existing_Data_Learning"
        self.processed_data_dir = self.learning_output_dir / "Processed_Data"
        self.training_datasets_dir = self.learning_output_dir / "Training_Datasets"
        self.analysis_results_dir = self.learning_output_dir / "Analysis_Results"
        
        # ディレクトリ作成
        for dir_path in [self.learning_output_dir, self.processed_data_dir, 
                        self.training_datasets_dir, self.analysis_results_dir]:
            dir_path.mkdir(parents=True, exist_ok=True)
        
        # LM Studio接続
        self.lm_studio_url = "http://localhost:1234/v1"
        self.current_model = self.get_current_model()
        
        # データベース初期化
        self.db_file = self.learning_output_dir / "existing_data_learning.db"
        self.init_database()
        
        logger.info("📚 既存データ統合学習システム初期化完了")
    
    def get_current_model(self) -> str:
        """現在のLM Studioモデル取得"""
        try:
            response = requests.get(f"{self.lm_studio_url}/models", timeout=5)
            if response.status_code == 200:
                models = response.json().get('data', [])
                for model in models:
                    model_id = model.get('id', '')
                    if 'gpt-oss-20b' in model_id:
                        return model_id
                return models[0].get('id', '') if models else ''
        except:
            return ''
    
    def init_database(self):
        """データベース初期化"""
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            # ガイドライン・教科書データ
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS guideline_textbook_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_file TEXT,
                    file_type TEXT,
                    category TEXT,  -- 'guideline', 'textbook'
                    title TEXT,
                    chapter_section TEXT,
                    content_text TEXT,
                    page_number INTEGER,
                    extraction_date TEXT,
                    processing_status TEXT  -- 'extracted', 'processed', 'trained'
                )
            ''')
            
            # ラベリング済み画像データ
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS labeled_image_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    image_path TEXT UNIQUE,
                    image_filename TEXT,
                    image_type TEXT,  -- 'OCT', 'HFA', 'Fundus' etc
                    category_folder TEXT,
                    diagnosis_label TEXT,
                    confidence_level TEXT,
                    additional_info TEXT,
                    file_size_mb REAL,
                    image_dimensions TEXT,
                    extraction_date TEXT,
                    processing_status TEXT
                )
            ''')
            
            # 統合学習データ
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS integrated_training_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    data_type TEXT,  -- 'guideline_qa', 'textbook_explanation', 'image_diagnosis'
                    source_reference TEXT,
                    instruction TEXT,
                    input_context TEXT,
                    expected_output TEXT,
                    medical_category TEXT,
                    difficulty_level INTEGER,  -- 1-5
                    quality_score INTEGER,  -- 1-5
                    created_date TEXT
                )
            ''')
            
            conn.commit()
            conn.close()
            logger.info("✅ データベース初期化完了")
            
        except Exception as e:
            logger.error(f"❌ データベース初期化エラー: {e}")
    
    def analyze_existing_data_structure(self):
        """既存データ構造解析"""
        logger.info("🔍 既存データ構造解析開始")
        
        analysis_result = {
            "scan_date": datetime.now().isoformat(),
            "base_directory": str(self.textbook_guideline_dir),
            "found_files": [],
            "folder_structure": {},
            "file_statistics": {
                "total_files": 0,
                "pdf_files": 0,
                "docx_files": 0,
                "txt_files": 0,
                "image_files": 0,
                "other_files": 0
            },
            "estimated_learning_items": 0
        }
        
        try:
            if not self.textbook_guideline_dir.exists():
                logger.error(f"❌ ディレクトリが見つかりません: {self.textbook_guideline_dir}")
                return analysis_result
            
            # ディレクトリ構造解析
            for root, dirs, files in os.walk(self.textbook_guideline_dir):
                current_path = Path(root)
                relative_path = current_path.relative_to(self.textbook_guideline_dir)
                
                folder_info = {
                    "path": str(relative_path),
                    "files": [],
                    "subfolders": dirs.copy()
                }
                
                for file in files:
                    file_path = current_path / file
                    file_ext = file_path.suffix.lower()
                    
                    # ファイル統計更新
                    analysis_result["file_statistics"]["total_files"] += 1
                    
                    if file_ext == '.pdf':
                        analysis_result["file_statistics"]["pdf_files"] += 1
                    elif file_ext == '.docx':
                        analysis_result["file_statistics"]["docx_files"] += 1
                    elif file_ext == '.txt':
                        analysis_result["file_statistics"]["txt_files"] += 1
                    elif file_ext in ['.jpg', '.jpeg', '.png', '.tiff', '.dcm']:
                        analysis_result["file_statistics"]["image_files"] += 1
                    else:
                        analysis_result["file_statistics"]["other_files"] += 1
                    
                    # ファイル詳細情報
                    try:
                        file_size = file_path.stat().st_size / (1024*1024)  # MB
                        file_info = {
                            "filename": file,
                            "extension": file_ext,
                            "size_mb": round(file_size, 2),
                            "modified_date": datetime.fromtimestamp(file_path.stat().st_mtime).strftime('%Y-%m-%d'),
                            "category": self.categorize_file(file, str(relative_path))
                        }
                        
                        folder_info["files"].append(file_info)
                        analysis_result["found_files"].append({
                            "full_path": str(file_path),
                            **file_info
                        })
                        
                    except Exception as e:
                        logger.warning(f"⚠️ ファイル情報取得エラー {file}: {e}")
                
                if folder_info["files"] or folder_info["subfolders"]:
                    analysis_result["folder_structure"][str(relative_path)] = folder_info
            
            # 学習項目数推定
            analysis_result["estimated_learning_items"] = self.estimate_learning_items(analysis_result)
            
            # 解析結果保存
            analysis_file = self.analysis_results_dir / f"data_structure_analysis_{datetime.now().strftime('%Y%m%d_%H%M')}.json"
            with open(analysis_file, 'w', encoding='utf-8') as f:
                json.dump(analysis_result, f, ensure_ascii=False, indent=2)
            
            logger.info(f"🔍 データ構造解析完了")
            logger.info(f"📊 総ファイル数: {analysis_result['file_statistics']['total_files']}")
            logger.info(f"📚 推定学習項目: {analysis_result['estimated_learning_items']}")
            logger.info(f"💾 解析結果保存: {analysis_file}")
            
            return analysis_result
            
        except Exception as e:
            logger.error(f"❌ データ構造解析エラー: {e}")
            return analysis_result
    
    def categorize_file(self, filename: str, folder_path: str) -> str:
        """ファイルカテゴリ分類"""
        filename_lower = filename.lower()
        folder_lower = folder_path.lower()
        
        # ガイドライン判定
        if any(keyword in filename_lower or keyword in folder_lower 
               for keyword in ['guideline', 'ガイドライン', '指針', '基準']):
            return "guideline"
        
        # 教科書判定
        if any(keyword in filename_lower or keyword in folder_lower 
               for keyword in ['textbook', '教科書', 'manual', 'マニュアル']):
            return "textbook"
        
        # 画像データ判定
        if filename_lower.split('.')[-1] in ['jpg', 'jpeg', 'png', 'tiff', 'dcm']:
            return "labeled_image"
        
        # 疾患別分類
        if any(keyword in filename_lower for keyword in ['amd', '加齢黄斑変性']):
            return "amd_related"
        elif any(keyword in filename_lower for keyword in ['glaucoma', '緑内障']):
            return "glaucoma_related"
        elif any(keyword in filename_lower for keyword in ['diabetes', '糖尿病']):
            return "diabetes_related"
        
        return "general"
    
    def estimate_learning_items(self, analysis_result: Dict) -> int:
        """学習項目数推定"""
        estimated_items = 0
        
        # PDFファイル: 平均50項目/ファイル
        estimated_items += analysis_result["file_statistics"]["pdf_files"] * 50
        
        # Word文書: 平均30項目/ファイル  
        estimated_items += analysis_result["file_statistics"]["docx_files"] * 30
        
        # テキストファイル: 平均20項目/ファイル
        estimated_items += analysis_result["file_statistics"]["txt_files"] * 20
        
        # 画像ファイル: 1項目/ファイル
        estimated_items += analysis_result["file_statistics"]["image_files"] * 1
        
        return estimated_items
    
    def process_guideline_textbook_files(self):
        """ガイドライン・教科書ファイル処理"""
        logger.info("📚 ガイドライン・教科書ファイル処理開始")
        
        processed_files = []
        total_items = 0
        
        # PDFファイル処理
        for pdf_file in self.textbook_guideline_dir.glob("**/*.pdf"):
            logger.info(f"📄 PDF処理中: {pdf_file.name}")
            try:
                content_items = self.process_pdf_file(pdf_file)
                for item in content_items:
                    self.save_guideline_textbook_data(pdf_file.name, "pdf", item)
                
                processed_files.append({
                    "file": pdf_file.name,
                    "type": "pdf",
                    "items": len(content_items),
                    "status": "success"
                })
                total_items += len(content_items)
                
                logger.info(f"✅ PDF処理完了: {pdf_file.name} ({len(content_items)}項目)")
                
            except Exception as e:
                logger.error(f"❌ PDF処理エラー {pdf_file.name}: {e}")
                processed_files.append({
                    "file": pdf_file.name,
                    "type": "pdf",
                    "status": "error",
                    "error": str(e)
                })
        
        # Word文書処理
        for docx_file in self.textbook_guideline_dir.glob("**/*.docx"):
            logger.info(f"📄 Word文書処理中: {docx_file.name}")
            try:
                content_items = self.process_docx_file(docx_file)
                for item in content_items:
                    self.save_guideline_textbook_data(docx_file.name, "docx", item)
                
                processed_files.append({
                    "file": docx_file.name,
                    "type": "docx",
                    "items": len(content_items),
                    "status": "success"
                })
                total_items += len(content_items)
                
                logger.info(f"✅ Word文書処理完了: {docx_file.name} ({len(content_items)}項目)")
                
            except Exception as e:
                logger.error(f"❌ Word文書処理エラー {docx_file.name}: {e}")
                processed_files.append({
                    "file": docx_file.name,
                    "type": "docx",
                    "status": "error",
                    "error": str(e)
                })
        
        # テキストファイル処理
        for txt_file in self.textbook_guideline_dir.glob("**/*.txt"):
            logger.info(f"📄 テキストファイル処理中: {txt_file.name}")
            try:
                content_items = self.process_txt_file(txt_file)
                for item in content_items:
                    self.save_guideline_textbook_data(txt_file.name, "txt", item)
                
                processed_files.append({
                    "file": txt_file.name,
                    "type": "txt",
                    "items": len(content_items),
                    "status": "success"
                })
                total_items += len(content_items)
                
                logger.info(f"✅ テキストファイル処理完了: {txt_file.name} ({len(content_items)}項目)")
                
            except Exception as e:
                logger.error(f"❌ テキストファイル処理エラー {txt_file.name}: {e}")
                processed_files.append({
                    "file": txt_file.name,
                    "type": "txt",
                    "status": "error",
                    "error": str(e)
                })
        
        # 処理結果保存
        result_summary = {
            "processing_date": datetime.now().isoformat(),
            "total_files_processed": len(processed_files),
            "successful_files": len([f for f in processed_files if f.get("status") == "success"]),
            "total_learning_items": total_items,
            "processed_files": processed_files
        }
        
        result_file = self.processed_data_dir / f"guideline_textbook_processing_{datetime.now().strftime('%Y%m%d_%H%M')}.json"
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(result_summary, f, ensure_ascii=False, indent=2)
        
        logger.info(f"📚 ガイドライン・教科書処理完了")
        logger.info(f"📊 処理ファイル: {len(processed_files)}")
        logger.info(f"✅ 成功: {result_summary['successful_files']}")
        logger.info(f"📝 学習項目: {total_items}")
        logger.info(f"💾 結果保存: {result_file}")
        
        return result_summary
    
    def process_pdf_file(self, pdf_path: Path) -> List[Dict]:
        """PDF ファイル処理"""
        content_items = []
        
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                for page_num, page in enumerate(pdf_reader.pages, 1):
                    try:
                        text = page.extract_text()
                        if text.strip() and len(text.strip()) > 100:  # 意味のあるテキストのみ
                            
                            # 長いテキストを適切なサイズに分割
                            text_chunks = self.intelligent_text_split(text)
                            
                            for chunk_num, chunk in enumerate(text_chunks, 1):
                                content_items.append({
                                    "page_number": page_num,
                                    "chunk_number": chunk_num,
                                    "content_text": chunk,
                                    "chapter_section": self.extract_section_title(chunk),
                                    "category": self.categorize_file(pdf_path.name, str(pdf_path.parent))
                                })
                    
                    except Exception as e:
                        logger.warning(f"⚠️ PDFページ{page_num}処理エラー: {e}")
        
        except Exception as e:
            logger.error(f"❌ PDF処理エラー: {e}")
        
        return content_items
    
    def process_docx_file(self, docx_path: Path) -> List[Dict]:
        """Word文書処理"""
        content_items = []
        
        try:
            doc = Document(docx_path)
            current_section = "序章"
            paragraph_num = 0
            
            for para in doc.paragraphs:
                text = para.text.strip()
                if not text or len(text) < 50:
                    continue
                
                paragraph_num += 1
                
                # 見出し判定
                if self.is_heading(text, para):
                    current_section = text
                    continue
                
                # テキスト分割
                text_chunks = self.intelligent_text_split(text)
                
                for chunk_num, chunk in enumerate(text_chunks, 1):
                    content_items.append({
                        "page_number": paragraph_num,
                        "chunk_number": chunk_num,
                        "content_text": chunk,
                        "chapter_section": current_section,
                        "category": self.categorize_file(docx_path.name, str(docx_path.parent))
                    })
        
        except Exception as e:
            logger.error(f"❌ Word文書処理エラー: {e}")
        
        return content_items
    
    def process_txt_file(self, txt_path: Path) -> List[Dict]:
        """テキストファイル処理"""
        content_items = []
        
        try:
            # 様々なエンコーディングを試行
            encodings = ['utf-8', 'shift_jis', 'cp932', 'euc-jp']
            text_content = None
            
            for encoding in encodings:
                try:
                    with open(txt_path, 'r', encoding=encoding) as file:
                        text_content = file.read()
                    break
                except UnicodeDecodeError:
                    continue
            
            if text_content is None:
                logger.error(f"❌ テキストファイルエンコーディング読み取り失敗: {txt_path.name}")
                return content_items
            
            # 段落分割
            paragraphs = [p.strip() for p in text_content.split('\n\n') if p.strip()]
            current_section = "序章"
            
            for para_num, paragraph in enumerate(paragraphs, 1):
                if len(paragraph) < 50:
                    continue
                
                # 見出し判定
                if self.is_section_title(paragraph):
                    current_section = paragraph
                    continue
                
                # テキスト分割
                text_chunks = self.intelligent_text_split(paragraph)
                
                for chunk_num, chunk in enumerate(text_chunks, 1):
                    content_items.append({
                        "page_number": para_num,
                        "chunk_number": chunk_num,
                        "content_text": chunk,
                        "chapter_section": current_section,
                        "category": self.categorize_file(txt_path.name, str(txt_path.parent))
                    })
        
        except Exception as e:
            logger.error(f"❌ テキストファイル処理エラー: {e}")
        
        return content_items
    
    def intelligent_text_split(self, text: str, max_length: int = 1500) -> List[str]:
        """インテリジェント テキスト分割"""
        if len(text) <= max_length:
            return [text]
        
        chunks = []
        
        # 文単位で分割
        sentences = re.split(r'[。！？\.\!\?]', text)
        current_chunk = ""
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            sentence_with_period = sentence + '。'
            
            if len(current_chunk + sentence_with_period) <= max_length:
                current_chunk += sentence_with_period
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = sentence_with_period
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def extract_section_title(self, text: str) -> str:
        """セクション タイトル抽出"""
        lines = text.strip().split('\n')
        first_line = lines[0].strip()
        
        # タイトルらしいパターン
        title_patterns = [
            r'^第\d+章',
            r'^Chapter\s+\d+',
            r'^\d+\.',
            r'^[１-９]',
            r'概要|序論|結論|まとめ'
        ]
        
        for pattern in title_patterns:
            if re.match(pattern, first_line):
                return first_line
        
        # 短い最初の行をタイトルとみなす
        if len(first_line) < 50 and len(lines) > 1:
            return first_line
        
        return "一般"
    
    def is_heading(self, text: str, para) -> bool:
        """見出し判定（Word文書用）"""
        # スタイル チェック
        if hasattr(para, 'style') and 'Heading' in para.style.name:
            return True
        
        return self.is_section_title(text)
    
    def is_section_title(self, text: str) -> bool:
        """セクション タイトル判定"""
        if len(text) < 5 or len(text) > 100:
            return False
        
        title_indicators = [
            '第', '章', 'Chapter', '項', '節', '部', '編',
            '概要', '序論', '序章', '結論', 'まとめ', '要約'
        ]
        
        return any(indicator in text for indicator in title_indicators)
    
    def save_guideline_textbook_data(self, source_file: str, file_type: str, content_item: Dict):
        """ガイドライン・教科書データ保存"""
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO guideline_textbook_data 
                (source_file, file_type, category, chapter_section, content_text, 
                 page_number, extraction_date, processing_status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                source_file,
                file_type,
                content_item.get("category", "general"),
                content_item.get("chapter_section", "一般"),
                content_item["content_text"],
                content_item["page_number"],
                datetime.now().isoformat(),
                "extracted"
            ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logger.error(f"❌ ガイドライン・教科書データ保存エラー: {e}")
    
    def process_labeled_images(self):
        """ラベリング済み画像処理"""
        logger.info("🖼️ ラベリング済み画像処理開始")
        
        processed_images = []
        
        # 画像ファイル検索
        image_extensions = ['.jpg', '.jpeg', '.png', '.tiff', '.dcm']
        
        for ext in image_extensions:
            for image_file in self.textbook_guideline_dir.glob(f"**/*{ext}"):
                try:
                    # 画像情報収集
                    image_info = self.analyze_image_file(image_file)
                    
                    # データベース保存
                    self.save_labeled_image_data(image_info)
                    
                    processed_images.append({
                        "file": image_file.name,
                        "path": str(image_file),
                        "type": image_info["image_type"],
                        "category": image_info["category_folder"],
                        "status": "success"
                    })
                    
                    logger.info(f"🖼️ 画像処理完了: {image_file.name}")
                    
                except Exception as e:
                    logger.error(f"❌ 画像処理エラー {image_file.name}: {e}")
                    processed_images.append({
                        "file": image_file.name,
                        "status": "error",
                        "error": str(e)
                    })
        
        logger.info(f"🖼️ 画像処理完了: {len(processed_images)}ファイル")
        
        return processed_images
    
    def analyze_image_file(self, image_path: Path) -> Dict:
        """画像ファイル解析"""
        image_info = {
            "image_path": str(image_path),
            "image_filename": image_path.name,
            "category_folder": image_path.parent.name,
            "file_size_mb": image_path.stat().st_size / (1024*1024),
            "extraction_date": datetime.now().isoformat(),
            "processing_status": "extracted"
        }
        
        # 画像タイプ判定
        filename_lower = image_path.name.lower()
        if 'oct' in filename_lower:
            image_info["image_type"] = "OCT"
        elif 'hfa' in filename_lower or 'visual' in filename_lower:
            image_info["image_type"] = "HFA"
        elif 'fundus' in filename_lower:
            image_info["image_type"] = "Fundus"
        else:
            image_info["image_type"] = "Other"
        
        # フォルダ名から診断ラベル推定
        folder_name = image_path.parent.name.lower()
        if 'amd' in folder_name or '加齢黄斑変性' in folder_name:
            image_info["diagnosis_label"] = "加齢黄斑変性症"
        elif 'glaucoma' in folder_name or '緑内障' in folder_name:
            image_info["diagnosis_label"] = "緑内障"
        elif 'diabetes' in folder_name or '糖尿病' in folder_name:
            image_info["diagnosis_label"] = "糖尿病網膜症"
        elif 'normal' in folder_name or '正常' in folder_name:
            image_info["diagnosis_label"] = "正常"
        else:
            image_info["diagnosis_label"] = "要分類"
        
        # 画像サイズ取得（可能な場合）
        try:
            with Image.open(image_path) as img:
                image_info["image_dimensions"] = f"{img.width}x{img.height}"
        except:
            image_info["image_dimensions"] = "Unknown"
        
        return image_info
    
    def save_labeled_image_data(self, image_info: Dict):
        """ラベリング済み画像データ保存"""
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO labeled_image_data 
                (image_path, image_filename, image_type, category_folder,
                 diagnosis_label, file_size_mb, image_dimensions, 
                 extraction_date, processing_status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                image_info["image_path"],
                image_info["image_filename"],
                image_info["image_type"],
                image_info["category_folder"],
                image_info["diagnosis_label"],
                image_info["file_size_mb"],
                image_info["image_dimensions"],
                image_info["extraction_date"],
                image_info["processing_status"]
            ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logger.error(f"❌ 画像データ保存エラー: {e}")
    
    def create_comprehensive_training_dataset(self):
        """包括的学習データセット作成"""
        logger.info("🎓 包括的学習データセット作成開始")
        
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            # ガイドライン・教科書データ取得
            cursor.execute('''
                SELECT source_file, category, chapter_section, content_text 
                FROM guideline_textbook_data 
                WHERE processing_status = 'extracted'
                ORDER BY source_file, page_number
            ''')
            textbook_data = cursor.fetchall()
            
            # ラベリング済み画像データ取得
            cursor.execute('''
                SELECT image_filename, image_type, category_folder, diagnosis_label
                FROM labeled_image_data 
                WHERE processing_status = 'extracted'
                ORDER BY image_type, diagnosis_label
            ''')
            image_data = cursor.fetchall()
            
            conn.close()
            
            training_dataset = []
            
            # 1. ガイドライン・教科書データをChatGPT形式に変換
            for source_file, category, chapter_section, content_text in textbook_data:
                
                if len(content_text.strip()) < 100:
                    continue
                
                # 質疑応答形式の学習データ作成
                if category == "guideline":
                    instruction = f"{chapter_section}に関するガイドラインについて詳しく説明してください。"
                    system_msg = "あなたは眼科学会のガイドライン専門家です。最新のガイドラインに基づいた正確な情報を提供してください。"
                else:
                    instruction = f"{chapter_section}について教科書的な知識で詳しく説明してください。"
                    system_msg = "あなたは眼科学の教授です。医学部学生にもわかりやすく、正確で体系的な説明をしてください。"
                
                training_item = {
                    "messages": [
                        {
                            "role": "system",
                            "content": system_msg
                        },
                        {
                            "role": "user",
                            "content": instruction
                        },
                        {
                            "role": "assistant",
                            "content": content_text
                        }
                    ],
                    "source": source_file,
                    "category": f"{category}_knowledge",
                    "section": chapter_section
                }
                
                training_dataset.append(training_item)
            
            # 2. ラベリング済み画像データをChatGPT形式に変換
            for image_filename, image_type, category_folder, diagnosis_label in image_data:
                
                if diagnosis_label == "要分類":
                    continue
                
                # 画像診断の学習データ作成
                system_msg = "あなたは経験豊富な眼科専門医です。画像所見から正確な診断を行い、治療方針も含めて説明してください。"
                
                instruction = f"以下の{image_type}画像について診断してください。\n画像ファイル: {image_filename}\nカテゴリ: {category_folder}"
                
                # 診断別の詳細回答作成
                if diagnosis_label == "加齢黄斑変性症":
                    response = f"""診断: {diagnosis_label}

所見:
- {image_type}画像にて加齢黄斑変性症の特徴的所見を認めます
- 網膜色素上皮の変化や脈絡膜新生血管の可能性があります

治療方針:
- 滲出型の場合は抗VEGF治療を検討
- 萎縮型の場合はサプリメント療法と経過観察
- 定期的なOCT検査でのフォローアップが必要

患者説明:
- 加齢に伴う目の病気で、中心視野に影響することがあります
- 早期発見・早期治療により視力維持が可能です"""

                elif diagnosis_label == "緑内障":
                    response = f"""診断: {diagnosis_label}

所見:
- {image_type}画像にて緑内障性変化を認めます
- 視神経乳頭陥凹の拡大や視野欠損パターンが特徴的です

治療方針:
- 眼圧下降治療（点眼薬、レーザー治療、手術）
- 定期的な視野検査とOCT検査
- 進行抑制が治療目標

患者説明:
- 視神経が徐々に障害される病気です
- 初期は自覚症状がないため定期検査が重要です"""

                else:
                    response = f"""診断: {diagnosis_label}

所見:
- {image_type}画像にて{diagnosis_label}の特徴的変化を認めます

治療方針:
- 病態に応じた適切な治療を行います
- 定期的な経過観察が必要です

患者説明:
- 詳細な検査結果に基づいて適切な治療を行います"""

                training_item = {
                    "messages": [
                        {
                            "role": "system",
                            "content": system_msg
                        },
                        {
                            "role": "user",
                            "content": instruction
                        },
                        {
                            "role": "assistant",
                            "content": response
                        }
                    ],
                    "source": image_filename,
                    "category": f"{image_type}_diagnosis",
                    "diagnosis": diagnosis_label
                }
                
                training_dataset.append(training_item)
            
            # データセットファイル保存
            dataset_file = self.training_datasets_dir / f"comprehensive_training_dataset_{datetime.now().strftime('%Y%m%d_%H%M')}.jsonl"
            
            with open(dataset_file, 'w', encoding='utf-8') as f:
                for item in training_dataset:
                    f.write(json.dumps(item, ensure_ascii=False) + '\n')
            
            # 統計情報
            textbook_items = len([item for item in training_dataset if 'knowledge' in item['category']])
            image_items = len([item for item in training_dataset if 'diagnosis' in item['category']])
            
            summary = {
                "dataset_creation_date": datetime.now().isoformat(),
                "dataset_file": str(dataset_file),
                "total_training_items": len(training_dataset),
                "textbook_guideline_items": textbook_items,
                "labeled_image_items": image_items,
                "source_summary": {
                    "textbook_sources": len(set(item[0] for item in textbook_data)),
                    "image_sources": len(set(item[0] for item in image_data))
                }
            }
            
            # サマリー保存
            summary_file = self.training_datasets_dir / f"dataset_summary_{datetime.now().strftime('%Y%m%d_%H%M')}.json"
            with open(summary_file, 'w', encoding='utf-8') as f:
                json.dump(summary, f, ensure_ascii=False, indent=2)
            
            logger.info(f"🎓 包括的学習データセット作成完了")
            logger.info(f"📊 総学習項目: {summary['total_training_items']}")
            logger.info(f"📚 教科書項目: {textbook_items}")
            logger.info(f"🖼️ 画像項目: {image_items}")
            logger.info(f"💾 データセット: {dataset_file}")
            logger.info(f"📋 サマリー: {summary_file}")
            
            return summary
            
        except Exception as e:
            logger.error(f"❌ 包括的学習データセット作成エラー: {e}")
            return {"error": str(e)}

def main():
    """メイン実行"""
    print("📚 既存データ統合学習システム")
    print("=" * 60)
    
    try:
        # システム初期化
        learning_system = ExistingDataLearningSystem()
        
        # データ構造確認
        if not learning_system.textbook_guideline_dir.exists():
            print(f"❌ ディレクトリが見つかりません:")
            print(f"   {learning_system.textbook_guideline_dir}")
            print("💡 正しいパスを確認してください")
            return
        
        print(f"✅ データディレクトリ確認: {learning_system.textbook_guideline_dir}")
        
        print("\n🎯 実行モード選択:")
        print("  1. データ構造解析")
        print("  2. ガイドライン・教科書処理")
        print("  3. ラベリング済み画像処理")
        print("  4. 包括的学習データセット作成")
        print("  5. 全処理実行")
        
        choice = input("\n選択 (1-5): ").strip()
        
        if choice == "1":
            # データ構造解析
            print("\n🔍 データ構造解析実行中...")
            analysis_result = learning_system.analyze_existing_data_structure()
            
            print(f"\n📊 解析結果:")
            print(f"  総ファイル数: {analysis_result['file_statistics']['total_files']}")
            print(f"  PDFファイル: {analysis_result['file_statistics']['pdf_files']}")
            print(f"  Wordファイル: {analysis_result['file_statistics']['docx_files']}")
            print(f"  テキストファイル: {analysis_result['file_statistics']['txt_files']}")
            print(f"  画像ファイル: {analysis_result['file_statistics']['image_files']}")
            print(f"  推定学習項目: {analysis_result['estimated_learning_items']}")
        
        elif choice == "2":
            # ガイドライン・教科書処理
            print("\n📚 ガイドライン・教科書処理実行中...")
            result = learning_system.process_guideline_textbook_files()
            
            print(f"\n✅ 処理完了:")
            print(f"  処理ファイル数: {result['total_files_processed']}")
            print(f"  成功ファイル数: {result['successful_files']}")
            print(f"  学習項目数: {result['total_learning_items']}")
        
        elif choice == "3":
            # ラベリング済み画像処理
            print("\n🖼️ ラベリング済み画像処理実行中...")
            result = learning_system.process_labeled_images()
            
            success_count = len([r for r in result if r.get("status") == "success"])
            print(f"\n✅ 画像処理完了:")
            print(f"  処理画像数: {len(result)}")
            print(f"  成功数: {success_count}")
        
        elif choice == "4":
            # 包括的学習データセット作成
            print("\n🎓 包括的学習データセット作成実行中...")
            result = learning_system.create_comprehensive_training_dataset()
            
            if result.get("error"):
                print(f"\n❌ エラー: {result['error']}")
            else:
                print(f"\n✅ データセット作成完了:")
                print(f"  総学習項目: {result['total_training_items']}")
                print(f"  教科書項目: {result['textbook_guideline_items']}")
                print(f"  画像項目: {result['labeled_image_items']}")
                print(f"  データセットファイル: {result['dataset_file']}")
                
                print(f"\n🚀 次のステップ:")
                print(f"1. 生成されたJSONLファイルをLM Studioでファインチューニング")
                print(f"2. または他のChatGPT学習サービスで使用")
        
        elif choice == "5":
            # 全処理実行
            print("\n🚀 全処理実行開始...")
            
            # 1. データ構造解析
            print("1️⃣ データ構造解析...")
            analysis_result = learning_system.analyze_existing_data_structure()
            
            # 2. ガイドライン・教科書処理
            print("2️⃣ ガイドライン・教科書処理...")
            textbook_result = learning_system.process_guideline_textbook_files()
            
            # 3. 画像処理
            print("3️⃣ ラベリング済み画像処理...")
            image_result = learning_system.process_labeled_images()
            
            # 4. 学習データセット作成
            print("4️⃣ 包括的学習データセット作成...")
            dataset_result = learning_system.create_comprehensive_training_dataset()
            
            print(f"\n🎉 全処理完了!")
            print(f"📊 最終結果:")
            if not dataset_result.get("error"):
                print(f"  総学習項目: {dataset_result['total_training_items']}")
                print(f"  データセットファイル: {dataset_result['dataset_file']}")
            print(f"  解析ファイル数: {analysis_result['file_statistics']['total_files']}")
            print(f"  処理された教科書項目: {textbook_result['total_learning_items']}")
        
        else:
            print("❌ 無効な選択です")
    
    except KeyboardInterrupt:
        print("\n⏹️ ユーザー中断")
    except Exception as e:
        logger.error(f"💥 システムエラー: {e}")
        print(f"💥 予期しないエラー: {e}")

if __name__ == "__main__":
    main()
