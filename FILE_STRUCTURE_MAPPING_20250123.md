# 既存データ統合学習システム ファイル構造マッピング
**作成日**: 2025年1月23日  
**システム**: existing_data_learning_system.py

## 📁 プロジェクトルート構造

```
C:\Users\bnr39\OneDrive\AI_Medical_System\
├── 📄 existing_data_learning_system.py          # メインシステム（1,200行）
├── 🗄️ existing_data_learning.db                 # SQLiteデータベース
├── 📋 PROJECT_COMPLETION_REPORT_20250123.md     # 実行報告書
├── 📋 FILE_STRUCTURE_MAPPING_20250123.md        # このファイル
└── 📁 Existing_Data_Learning\                   # 出力ディレクトリ
    ├── 📁 Processed_Data\                       # 処理済みデータ
    │   └── 📄 guideline_textbook_processing_20250913_1043.json
    ├── 📁 Training_Datasets\                    # 学習データセット
    │   ├── 📄 comprehensive_training_dataset_20250913_1043.jsonl  # メインデータセット
    │   └── 📄 dataset_summary_20250913_1043.json                 # サマリー
    └── 📁 Analysis_Results\                     # 解析結果
        └── 📄 data_structure_analysis_20250913_1042.json
```

## 🗄️ データベース構造

### テーブル1: guideline_textbook_data
```sql
CREATE TABLE guideline_textbook_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,        -- 主キー
    source_file TEXT,                            -- ソースファイル名
    file_type TEXT,                              -- ファイルタイプ（pdf/docx/txt）
    category TEXT,                               -- カテゴリ（guideline/textbook）
    title TEXT,                                  -- タイトル
    chapter_section TEXT,                        -- 章・節
    content_text TEXT,                           -- 抽出テキスト
    page_number INTEGER,                         -- ページ番号
    extraction_date TEXT,                        -- 抽出日時
    processing_status TEXT                       -- 処理ステータス
);
```

### テーブル2: labeled_image_data
```sql
CREATE TABLE labeled_image_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,        -- 主キー
    image_path TEXT UNIQUE,                      -- 画像パス（ユニーク）
    image_filename TEXT,                         -- 画像ファイル名
    image_type TEXT,                             -- 画像タイプ（OCT/HFA/Fundus）
    category_folder TEXT,                        -- カテゴリフォルダ
    diagnosis_label TEXT,                        -- 診断ラベル
    confidence_level TEXT,                       -- 信頼度レベル
    additional_info TEXT,                        -- 追加情報
    file_size_mb REAL,                           -- ファイルサイズ（MB）
    image_dimensions TEXT,                       -- 画像サイズ
    extraction_date TEXT,                        -- 抽出日時
    processing_status TEXT                       -- 処理ステータス
);
```

### テーブル3: integrated_training_data
```sql
CREATE TABLE integrated_training_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,        -- 主キー
    data_type TEXT,                              -- データタイプ
    source_reference TEXT,                       -- ソース参照
    instruction TEXT,                            -- 指示文
    input_context TEXT,                          -- 入力コンテキスト
    expected_output TEXT,                        -- 期待出力
    medical_category TEXT,                       -- 医療カテゴリ
    difficulty_level INTEGER,                    -- 難易度レベル（1-5）
    quality_score INTEGER,                       -- 品質スコア（1-5）
    created_date TEXT                            -- 作成日時
);
```

## 📊 生成ファイル詳細

### 1. メインデータセット
**ファイル**: `comprehensive_training_dataset_20250913_1043.jsonl`  
**サイズ**: 約2-3MB（推定）  
**形式**: JSONL（JSON Lines）  
**内容**: 4,255項目のChatGPT形式学習データ

**データ構造例**:
```json
{
  "messages": [
    {
      "role": "system",
      "content": "あなたは眼科学会のガイドライン専門家です。最新のガイドラインに基づいた正確な情報を提供してください。"
    },
    {
      "role": "user", 
      "content": "緑内障の診断基準について詳しく説明してください。"
    },
    {
      "role": "assistant",
      "content": "緑内障の診断基準は以下の通りです..."
    }
  ],
  "source": "Primary Open-Angle Glaucoma PPP.pdf",
  "category": "guideline_knowledge",
  "section": "診断基準"
}
```

### 2. サマリーファイル
**ファイル**: `dataset_summary_20250913_1043.json`  
**内容**: データセット作成の統計情報

**構造**:
```json
{
  "dataset_creation_date": "2025-01-23T10:43:20.243000",
  "dataset_file": "comprehensive_training_dataset_20250913_1043.jsonl",
  "total_training_items": 4255,
  "textbook_guideline_items": 4255,
  "labeled_image_items": 0,
  "source_summary": {
    "textbook_sources": 26,
    "image_sources": 0
  }
}
```

### 3. 解析結果ファイル
**ファイル**: `data_structure_analysis_20250913_1042.json`  
**内容**: データ構造解析の詳細結果

**構造**:
```json
{
  "scan_date": "2025-01-23T10:42:21.379000",
  "base_directory": "C:/Users/bnr39/OneDrive/AI_Medical_System/Diagnosis/教科書/ガイドライン",
  "found_files": [...],
  "folder_structure": {...},
  "file_statistics": {
    "total_files": 26,
    "pdf_files": 26,
    "docx_files": 0,
    "txt_files": 0,
    "image_files": 0,
    "other_files": 0
  },
  "estimated_learning_items": 1300
}
```

### 4. 処理結果ファイル
**ファイル**: `guideline_textbook_processing_20250913_1043.json`  
**内容**: ガイドライン・教科書処理の詳細結果

**構造**:
```json
{
  "processing_date": "2025-01-23T10:43:08.423000",
  "total_files_processed": 26,
  "successful_files": 26,
  "total_learning_items": 4297,
  "processed_files": [
    {
      "file": "Primary Open-Angle Glaucoma PPP.pdf",
      "type": "pdf",
      "items": 256,
      "status": "success"
    },
    ...
  ]
}
```

## 🔧 システムファイル

### メインシステム
**ファイル**: `existing_data_learning_system.py`  
**サイズ**: 約1,200行  
**機能**:
- データ構造解析
- PDF/Word/テキストファイル処理
- 画像ファイル処理
- 学習データセット生成
- データベース管理

**主要クラス**:
- `ExistingDataLearningSystem`: メインシステムクラス

**主要メソッド**:
- `analyze_existing_data_structure()`: データ構造解析
- `process_guideline_textbook_files()`: ガイドライン・教科書処理
- `process_labeled_images()`: 画像処理
- `create_comprehensive_training_dataset()`: 学習データセット作成

## 📈 データフロー

```
入力データ
├── PDFファイル（26個）
├── Wordファイル（0個）
├── テキストファイル（0個）
└── 画像ファイル（0個）
    ↓
データ処理
├── テキスト抽出（PyPDF2, python-docx）
├── インテリジェント分割（1,500文字単位）
├── セクションタイトル抽出
└── カテゴリ分類
    ↓
データベース保存
├── guideline_textbook_data（4,297項目）
├── labeled_image_data（0項目）
└── integrated_training_data（0項目）
    ↓
学習データセット生成
├── ChatGPT形式変換
├── JSONL出力
└── サマリー生成
    ↓
出力ファイル
├── comprehensive_training_dataset_20250913_1043.jsonl
├── dataset_summary_20250913_1043.json
├── data_structure_analysis_20250913_1042.json
└── guideline_textbook_processing_20250913_1043.json
```

## 🎯 利用方法

### 1. 学習データセットの使用
```python
import json

# JSONLファイルの読み込み
with open('comprehensive_training_dataset_20250913_1043.jsonl', 'r', encoding='utf-8') as f:
    for line in f:
        data = json.loads(line)
        # ChatGPT学習用データとして使用
```

### 2. データベースの活用
```python
import sqlite3

# データベース接続
conn = sqlite3.connect('existing_data_learning.db')
cursor = conn.cursor()

# ガイドラインデータの取得
cursor.execute("SELECT * FROM guideline_textbook_data WHERE category = 'guideline'")
guidelines = cursor.fetchall()
```

### 3. 統計情報の確認
```python
import json

# サマリーファイルの読み込み
with open('dataset_summary_20250913_1043.json', 'r', encoding='utf-8') as f:
    summary = json.load(f)
    print(f"総学習項目: {summary['total_training_items']}")
```

---

**作成日時**: 2025年1月23日  
**システム**: existing_data_learning_system.py  
**データベース**: SQLite3  
**出力形式**: JSONL, JSON
