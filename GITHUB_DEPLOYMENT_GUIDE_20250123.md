# 🚀 AI Medical System - デプロイメントガイド

## 📋 概要

このガイドでは、AI Medical System（眼科専門医AI学習システム）のデプロイメント手順を詳しく説明します。

## 🎯 デプロイメント目標

- **4,255項目**の高品質学習データを活用
- **専門医レベル**の診断支援AI構築
- **100%成功率**の評価テスト実現
- **実用可能**な医療システム構築

## 📊 システム要件

### 最小要件
- **OS**: Windows 10/11, macOS 10.15+, Ubuntu 18.04+
- **Python**: 3.11+
- **RAM**: 8GB以上
- **ストレージ**: 10GB以上の空き容量
- **GPU**: 推奨（学習時）

### 推奨要件
- **OS**: Windows 11, macOS 12+, Ubuntu 20.04+
- **Python**: 3.11+
- **RAM**: 16GB以上
- **ストレージ**: 50GB以上の空き容量
- **GPU**: NVIDIA RTX 3060以上（学習時）

## 🔧 インストール手順

### 1. リポジトリのクローン

```bash
# GitHubからクローン
git clone https://github.com/your-username/ai-medical-system.git
cd ai-medical-system

# またはZIPファイルをダウンロードして展開
```

### 2. Python環境のセットアップ

```bash
# 仮想環境作成
python -m venv ai-medical-env

# 仮想環境アクティベート
# Windows
ai-medical-env\Scripts\activate
# macOS/Linux
source ai-medical-env/bin/activate

# 依存関係インストール
pip install -r requirements.txt
```

### 3. LM Studioのインストール

```bash
# LM Studio公式サイトからダウンロード
# https://lmstudio.ai

# インストール後、起動確認
# ローカルサーバーがポート1234で動作することを確認
```

### 4. データベースの初期化

```bash
# SQLiteデータベース作成
python -c "import sqlite3; conn = sqlite3.connect('existing_data_learning.db'); conn.close()"
```

## 🚀 デプロイメント手順

### ステップ1: 学習データ生成

```bash
# 既存データ統合学習システム実行
python existing_data_learning_system.py

# 出力確認
ls Existing_Data_Learning/Training_Datasets/
# comprehensive_training_dataset_20250913_1043.jsonl が生成される
```

### ステップ2: LM Studio学習準備

```bash
# LM Studio学習準備
python lm_studio_ophthalmology_ai_trainer.py

# 生成ファイル確認
ls LM_Studio_Training/
# lm_studio_training_config.json
# start_ophthalmology_ai_training.py
# evaluate_ophthalmology_ai_fixed.py
# DEPLOYMENT_GUIDE.md
```

### ステップ3: LM Studio学習実行

```bash
# 学習実行スクリプト実行
python LM_Studio_Training/start_ophthalmology_ai_training.py

# LM Studioで学習開始
# 1. LM Studioを起動
# 2. Fine-tuningタブを開く
# 3. 学習データファイルを指定
# 4. 学習パラメータを設定
# 5. 学習開始
```

### ステップ4: 評価実行

```bash
# 性能評価
python LM_Studio_Training/evaluate_ophthalmology_ai_fixed.py

# 評価結果確認
# ophthalmology_ai_evaluation_fixed_20250913_1147.json
```

## 🔧 設定ファイル

### 1. 学習設定 (lm_studio_training_config.json)

```json
{
  "model_name": "medical_ophthalmology_gpt_oss_20b",
  "base_model": "openai/gpt-oss-20b",
  "training_parameters": {
    "learning_rate": 2e-5,
    "batch_size": 1,
    "gradient_accumulation_steps": 8,
    "num_epochs": 3,
    "warmup_steps": 100,
    "max_length": 2048,
    "fp16": true,
    "save_steps": 500,
    "eval_steps": 250,
    "logging_steps": 10
  }
}
```

### 2. システム設定 (config.py)

```python
# システム設定
SYSTEM_CONFIG = {
    "lm_studio_url": "http://localhost:1234/v1",
    "database_path": "existing_data_learning.db",
    "training_data_path": "Existing_Data_Learning/Training_Datasets/",
    "log_level": "INFO",
    "max_retries": 3,
    "timeout": 60
}
```

## 📊 性能監視

### 1. 学習進捗監視

```bash
# 学習ログ確認
tail -f logs/training.log

# 性能メトリクス確認
python scripts/monitor_training.py
```

### 2. 評価結果監視

```bash
# 評価結果確認
python scripts/check_evaluation_results.py

# 性能レポート生成
python scripts/generate_performance_report.py
```

## 🚨 トラブルシューティング

### よくある問題と解決方法

#### 1. LM Studio接続エラー

**問題**: HTTP 404エラー
```
❌ エラー: HTTP 404
```

**解決方法**:
```bash
# 接続確認
python lm_studio_status_check.py

# LM Studio起動確認
# 1. LM Studioを起動
# 2. ローカルサーバータブを開く
# 3. ポート1234でサーバーが起動しているか確認
```

#### 2. 学習データ生成エラー

**問題**: PDF処理エラー
```
❌ PDF処理エラー: Permission denied
```

**解決方法**:
```bash
# ファイル権限確認
ls -la Existing_Data_Learning/

# 権限修正
chmod 755 Existing_Data_Learning/
```

#### 3. メモリ不足エラー

**問題**: 学習時のメモリ不足
```
❌ CUDA out of memory
```

**解決方法**:
```bash
# バッチサイズを小さくする
# lm_studio_training_config.jsonでbatch_sizeを1に設定

# またはCPUモードで実行
# LM StudioでCPUモードを選択
```

## 📈 スケーリング

### 1. 水平スケーリング

```bash
# 複数インスタンス実行
python existing_data_learning_system.py --instances 4

# 負荷分散設定
python scripts/load_balancer.py
```

### 2. 垂直スケーリング

```bash
# より大きなモデル使用
# lm_studio_training_config.jsonでbase_modelを変更

# より多くの学習データ使用
python existing_data_learning_system.py --max_items 10000
```

## 🔒 セキュリティ

### 1. データ保護

```bash
# データベース暗号化
python scripts/encrypt_database.py

# アクセス制御
python scripts/setup_access_control.py
```

### 2. API セキュリティ

```bash
# API認証設定
python scripts/setup_api_auth.py

# レート制限設定
python scripts/setup_rate_limiting.py
```

## 📊 監視とログ

### 1. ログ設定

```python
# ログ設定
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/ai_medical_system.log'),
        logging.StreamHandler()
    ]
)
```

### 2. メトリクス収集

```bash
# 性能メトリクス収集
python scripts/collect_metrics.py

# ダッシュボード表示
python scripts/dashboard.py
```

## 🚀 本番環境デプロイメント

### 1. Docker デプロイメント

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["python", "main.py"]
```

```bash
# Docker ビルド
docker build -t ai-medical-system .

# Docker 実行
docker run -p 8000:8000 ai-medical-system
```

### 2. Kubernetes デプロイメント

```yaml
# k8s-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ai-medical-system
spec:
  replicas: 3
  selector:
    matchLabels:
      app: ai-medical-system
  template:
    metadata:
      labels:
        app: ai-medical-system
    spec:
      containers:
      - name: ai-medical-system
        image: ai-medical-system:latest
        ports:
        - containerPort: 8000
```

## 📞 サポート

### 1. ドキュメント

- **API ドキュメント**: `/docs/api.md`
- **ユーザーガイド**: `/docs/user_guide.md`
- **開発者ガイド**: `/docs/developer_guide.md`

### 2. コミュニティ

- **GitHub Issues**: https://github.com/your-username/ai-medical-system/issues
- **Discord**: https://discord.gg/ai-medical-system
- **Stack Overflow**: `ai-medical-system` タグ

### 3. 商用サポート

- **メール**: support@ai-medical-system.com
- **電話**: +1-800-AI-MEDICAL
- **営業時間**: 月-金 9:00-17:00 (JST)

---

**作成日**: 2025年1月23日  
**バージョン**: 1.0  
**ステータス**: 完成・実用可能  
**ライセンス**: MIT License
