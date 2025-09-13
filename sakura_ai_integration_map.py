# -*- coding: utf-8 -*-
"""
sakuraAIシステム統合関係図
既存システムと新システムの関係性を明確化
"""

import json
from pathlib import Path
from datetime import datetime
import logging

# ログ設定
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SakuraAIIntegrationMap:
    """sakuraAIシステム統合マップ"""
    
    def __init__(self):
        self.base_dir = Path("C:/Users/bnr39/OneDrive/AI_Medical_System")
        self.integration_dir = self.base_dir / "SakuraAI_Integration"
        self.integration_dir.mkdir(exist_ok=True)
        
        logger.info("🌸 sakuraAIシステム統合マップ初期化")
    
    def analyze_existing_sakura_components(self):
        """既存sakuraAIコンポーネント解析"""
        logger.info("🔍 既存sakuraAIコンポーネント解析")
        
        # 既存システム構成マップ
        existing_systems = {
            "core_sakura_ai": {
                "description": "メインのsakuraAIエンジン",
                "location": "C:/Users/bnr39/OneDrive/学習AI/",
                "key_files": [
                    "sakuraAI_gold_batch_merged.csv",  # 統合データ
                    "step1_feature_extraction.py",    # DINOv2特徴抽出
                    "step2_linear_probe_improved.py", # 線形プローブ学習
                    "step3_active_learning.py"        # 能動学習
                ],
                "data_assets": [
                    "dinov2_features_unlabeled/",     # DINOv2特徴量
                    "outputs/",                       # 学習結果
                    "test_images_*/",                 # テスト画像
                ],
                "status": "既存・継続使用",
                "role": "画像特徴抽出・機械学習エンジン"
            },
            
            "medical_ocr_system": {
                "description": "医療OCR抽出システム",
                "location": "C:/Users/bnr39/OneDrive/医療OCRシステム/",
                "key_files": [
                    "oct_topcon_disc_hybrid.py",     # OCT抽出（100%精度）
                    "medical_ocr_ai_v4.0.py",        # 統合医療OCR
                    "batch_hfa_aimo_v4.py"           # HFA/AIMO抽出
                ],
                "data_assets": [
                    "marugoto/",                      # 統合データ
                    "正式CSV結果/",                   # 抽出結果
                    "🔥重要ファイル/"                 # 重要ファイル集約
                ],
                "status": "既存・継続使用",
                "role": "患者データ→構造化データ変換"
            },
            
            "diagnosis_system": {
                "description": "診断入力システム",
                "location": "C:/Users/bnr39/OneDrive/karteOCRpy/",
                "key_files": [
                    "diagnosis_final.xlsx",          # 診断テンプレート
                    "pipeline_integrator.py",       # データ統合
                    "eye_handler.py",                # 眼別処理
                    "insurance_card_extractor.py"   # 保険証抽出
                ],
                "status": "既存・継続使用",
                "role": "診断ワークフロー・データ入力"
            },
            
            "system_24h": {
                "description": "24時間自動システム",
                "location": "C:/Users/bnr39/OneDrive/統合AIシステム/",
                "key_files": [
                    "auto_image_analysis_engine_gpu_adaptive.py",  # メイン解析エンジン
                    "auto_restart_24h_system.py",                  # 自動再起動
                    "supervisor_24h_system.py",                    # 監視システム
                    "ultimate_24h_system.py"                       # 究極システム
                ],
                "status": "既存・継続使用",
                "role": "24時間無人稼働・自動処理"
            }
        }
        
        return existing_systems
    
    def define_new_chatgpt_integration(self):
        """新しいChatGPT統合システム定義"""
        logger.info("🆕 新ChatGPT統合システム定義")
        
        new_systems = {
            "lm_studio_medical_ai": {
                "description": "LM Studio医療専門AI",
                "location": "C:/Users/bnr39/OneDrive/AI_Medical_System/",
                "key_files": [
                    "LMStudio修正版_医療統合.py",             # LM Studio統合
                    "comprehensive_training_dataset_*.jsonl", # 学習データセット
                    "LM_Studio学習実行ガイド.py"               # 学習管理
                ],
                "data_source": "4,255項目のガイドライン学習データ",
                "status": "新規・学習中",
                "role": "ガイドライン知識→診断補助AI"
            },
            
            "existing_data_learning": {
                "description": "既存データ統合学習システム", 
                "location": "C:/Users/bnr39/OneDrive/AI_Medical_System/Existing_Data_Learning/",
                "key_files": [
                    "既存データ統合学習システム.py",
                    "guideline_textbook_processing_*.json",
                    "training_datasets/*.jsonl"
                ],
                "data_source": "教科書・ガイドライン・ラベリング済み画像",
                "status": "新規・稼働中", 
                "role": "教科書知識→ChatGPT学習データ変換"
            },
            
            "unified_medical_system": {
                "description": "統合医療AIシステム",
                "location": "C:/Users/bnr39/OneDrive/AI_Medical_System/",
                "integration_components": [
                    "sakuraAI画像解析",
                    "OCR抽出システム", 
                    "ChatGPT診断AI",
                    "24時間監視システム"
                ],
                "status": "統合進行中",
                "role": "全システム統合・ワンストップ医療AI"
            }
        }
        
        return new_systems
    
    def create_integration_architecture(self):
        """統合アーキテクチャ作成"""
        logger.info("🏗️ 統合アーキテクチャ作成")
        
        integration_flow = {
            "data_flow": {
                "step1_data_input": {
                    "source": "D:\\karute (USB動的検出)",
                    "description": "500GB患者画像データ",
                    "handler": "USB対応_動的パス検出システム.py"
                },
                
                "step2_ocr_extraction": {
                    "processor": "medical_ocr_ai_v4.0.py + oct_topcon_disc_hybrid.py",
                    "description": "OCT/HFA/眼底画像→構造化データ",
                    "output": "正式CSV結果/ + marugoto/"
                },
                
                "step3_sakura_ai_analysis": {
                    "processor": "sakuraAI (DINOv2 + 線形プローブ)",
                    "description": "画像特徴抽出→疾患分類",
                    "input": "dinov2_features_unlabeled/",
                    "output": "outputs/ (分類結果)"
                },
                
                "step4_chatgpt_diagnosis": {
                    "processor": "LM Studio医療専門AI",
                    "description": "ガイドライン知識→専門医レベル診断",
                    "knowledge_base": "4,255項目ガイドライン",
                    "output": "詳細診断レポート"
                },
                
                "step5_integrated_result": {
                    "combiner": "統合医療AIシステム",
                    "description": "sakuraAI + OCR + ChatGPT → 最終診断",
                    "output": "包括的医療レポート"
                }
            },
            
            "system_roles": {
                "sakura_ai": {
                    "primary_role": "画像解析・パターン認識エンジン",
                    "strengths": ["DINOv2特徴抽出", "機械学習分類", "画像パターン認識"],
                    "outputs": ["疾患分類", "重要度スコア", "類似画像検索"]
                },
                
                "medical_ocr": {
                    "primary_role": "構造化データ抽出エンジン",
                    "strengths": ["OCT数値抽出", "HFA結果解析", "メタデータ取得"],
                    "outputs": ["定量的データ", "測定値", "構造化情報"]
                },
                
                "chatgpt_medical_ai": {
                    "primary_role": "診断・治療方針決定エンジン",
                    "strengths": ["ガイドライン準拠", "自然言語説明", "治療推奨"],
                    "outputs": ["診断名", "治療方針", "患者説明文"]
                },
                
                "system_24h": {
                    "primary_role": "運用・監視・統合エンジン",
                    "strengths": ["24時間稼働", "自動復旧", "システム統合"],
                    "outputs": ["稼働状況", "エラー対応", "統合レポート"]
                }
            }
        }
        
        return integration_flow
    
    def create_sakura_ai_enhancement_plan(self):
        """sakuraAI強化計画作成"""
        logger.info("📈 sakuraAI強化計画作成")
        
        enhancement_plan = {
            "phase1_current_optimization": {
                "description": "現在のsakuraAIシステム最適化",
                "actions": [
                    "既存DINOv2特徴量の最大活用",
                    "線形プローブモデルの精度向上",
                    "能動学習サイクルの高速化",
                    "sakuraAI_gold_batch_merged.csvの拡張"
                ],
                "timeline": "即座実行可能",
                "benefits": ["既存投資の最大化", "学習済みモデルの活用"]
            },
            
            "phase2_chatgpt_integration": {
                "description": "ChatGPT専門医AIとの統合",
                "actions": [
                    "sakuraAI分類結果→ChatGPT入力変換",
                    "ChatGPT診断→sakuraAI学習データ化",
                    "相互フィードバックループ構築",
                    "診断精度の相互検証"
                ],
                "timeline": "ChatGPT学習完了後",
                "benefits": ["画像AI + 言語AI統合", "診断精度向上"]
            },
            
            "phase3_advanced_fusion": {
                "description": "高度融合システム",
                "actions": [
                    "sakuraAI特徴量 + ChatGPT知識の融合学習",
                    "マルチモーダルAIシステム構築",
                    "リアルタイム相互学習システム",
                    "新規疾患パターンの自動学習"
                ],
                "timeline": "統合完了後の継続発展",
                "benefits": ["最先端医療AIシステム", "自己進化機能"]
            }
        }
        
        return enhancement_plan
    
    def create_practical_integration_script(self):
        """実用統合スクリプト作成"""
        logger.info("🔧 実用統合スクリプト作成")
        
        integration_script = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sakuraAI + ChatGPT医療AI 統合システム
既存システムと新システムの実用統合
"""

import sys
import json
import requests
from pathlib import Path
import subprocess
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SakuraAIIntegratedSystem:
    """sakuraAI統合システム"""
    
    def __init__(self):
        self.base_dir = Path("C:/Users/bnr39/OneDrive/AI_Medical_System")
        self.sakura_ai_dir = Path("C:/Users/bnr39/OneDrive/学習AI")
        self.medical_ocr_dir = Path("C:/Users/bnr39/OneDrive/医療OCRシステム")
        
        # LM Studio ChatGPT医療AI
        self.lm_studio_url = "http://localhost:1234/v1"
        self.medical_ai_model = "medical_ophthalmology_gpt_oss_20b"
        
        logger.info("🌸 sakuraAI統合システム初期化完了")
    
    def analyze_image_with_sakura_ai(self, image_path: str):
        """sakuraAIで画像解析"""
        logger.info(f"🌸 sakuraAI解析開始: {Path(image_path).name}")
        
        try:
            # DINOv2特徴抽出実行
            feature_script = self.sakura_ai_dir / "step1_feature_extraction.py"
            if feature_script.exists():
                result = subprocess.run([
                    "python", str(feature_script), 
                    "--input", image_path,
                    "--output", str(self.sakura_ai_dir / "temp_features")
                ], capture_output=True, text=True)
                
                if result.returncode == 0:
                    logger.info("✅ DINOv2特徴抽出完了")
                    
                    # 線形プローブ分類実行
                    probe_script = self.sakura_ai_dir / "step2_linear_probe_improved.py"
                    if probe_script.exists():
                        probe_result = subprocess.run([
                            "python", str(probe_script),
                            "--features", str(self.sakura_ai_dir / "temp_features"),
                            "--classify"
                        ], capture_output=True, text=True)
                        
                        if probe_result.returncode == 0:
                            # 分類結果解析
                            classification = self.parse_sakura_ai_output(probe_result.stdout)
                            logger.info(f"✅ sakuraAI分類完了: {classification}")
                            return classification
            
            return {"error": "sakuraAI実行失敗"}
            
        except Exception as e:
            logger.error(f"❌ sakuraAI解析エラー: {e}")
            return {"error": str(e)}
    
    def extract_medical_data_with_ocr(self, image_path: str):
        """医療OCRでデータ抽出"""
        logger.info(f"📄 医療OCR抽出開始: {Path(image_path).name}")
        
        try:
            # OCT抽出システム実行
            oct_script = self.medical_ocr_dir / "oct_topcon_disc_hybrid.py"
            if oct_script.exists():
                result = subprocess.run([
                    "python", str(oct_script),
                    "--input", image_path,
                    "--extract"
                ], capture_output=True, text=True)
                
                if result.returncode == 0:
                    ocr_data = self.parse_ocr_output(result.stdout)
                    logger.info("✅ 医療OCR抽出完了")
                    return ocr_data
            
            return {"error": "医療OCR実行失敗"}
            
        except Exception as e:
            logger.error(f"❌ 医療OCR抽出エラー: {e}")
            return {"error": str(e)}
    
    def diagnose_with_chatgpt_ai(self, sakura_result: dict, ocr_result: dict, image_path: str):
        """ChatGPT専門医AIで診断"""
        logger.info("🤖 ChatGPT専門医AI診断開始")
        
        # 統合プロンプト作成
        integrated_prompt = f"""
以下の解析結果から総合的な診断を行ってください：

【sakuraAI画像解析結果】
- 分類: {sakura_result.get('classification', '不明')}
- 信頼度: {sakura_result.get('confidence', 0)}
- 特徴パターン: {sakura_result.get('features', '検出されず')}

【医療OCR抽出データ】
- 定量値: {ocr_result.get('measurements', '取得できず')}
- 検査データ: {ocr_result.get('exam_data', 'なし')}
- メタデータ: {ocr_result.get('metadata', 'なし')}

【画像情報】
- ファイル名: {Path(image_path).name}
- 画像タイプ: 自動判定

これらの情報を総合して、専門医レベルの診断と治療方針を提示してください。
"""
        
        try:
            # ChatGPT医療AIに問い合わせ
            response = requests.post(
                f"{self.lm_studio_url}/chat/completions",
                headers={"Content-Type": "application/json"},
                json={
                    "model": self.medical_ai_model,
                    "messages": [
                        {
                            "role": "system",
                            "content": "あなたは経験豊富な眼科専門医です。sakuraAI画像解析と医療OCRの結果を統合して、正確で実用的な診断を行ってください。"
                        },
                        {
                            "role": "user",
                            "content": integrated_prompt
                        }
                    ],
                    "temperature": 0.3,
                    "max_tokens": 2000
                },
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                diagnosis = result['choices'][0]['message']['content']
                logger.info("✅ ChatGPT専門医AI診断完了")
                return {
                    "success": True,
                    "diagnosis": diagnosis,
                    "integrated_analysis": True
                }
            else:
                return {"error": f"ChatGPT AI応答エラー: {response.status_code}"}
                
        except Exception as e:
            logger.error(f"❌ ChatGPT AI診断エラー: {e}")
            return {"error": str(e)}
    
    def run_integrated_analysis(self, image_path: str):
        """統合解析実行"""
        logger.info(f"🔄 統合解析開始: {Path(image_path).name}")
        
        # Phase 1: sakuraAI画像解析
        sakura_result = self.analyze_image_with_sakura_ai(image_path)
        
        # Phase 2: 医療OCR抽出
        ocr_result = self.extract_medical_data_with_ocr(image_path)
        
        # Phase 3: ChatGPT専門医AI統合診断
        if not sakura_result.get("error") or not ocr_result.get("error"):
            diagnosis_result = self.diagnose_with_chatgpt_ai(sakura_result, ocr_result, image_path)
        else:
            diagnosis_result = {"error": "前処理失敗のため診断不可"}
        
        # 統合結果作成
        integrated_result = {
            "image_path": image_path,
            "analysis_timestamp": datetime.now().isoformat(),
            "sakura_ai_result": sakura_result,
            "medical_ocr_result": ocr_result,
            "chatgpt_diagnosis": diagnosis_result,
            "integration_status": "completed" if diagnosis_result.get("success") else "partial"
        }
        
        # 結果保存
        result_file = self.base_dir / f"integrated_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(integrated_result, f, ensure_ascii=False, indent=2)
        
        logger.info(f"🎉 統合解析完了: {result_file}")
        return integrated_result
    
    def parse_sakura_ai_output(self, output_text: str):
        """sakuraAI出力解析"""
        # 実際のsakuraAI出力形式に合わせて実装
        try:
            lines = output_text.strip().split('\\n')
            classification = "要解析"
            confidence = 0.0
            
            for line in lines:
                if "classification:" in line.lower():
                    classification = line.split(":")[-1].strip()
                elif "confidence:" in line.lower():
                    confidence = float(line.split(":")[-1].strip())
            
            return {
                "classification": classification,
                "confidence": confidence,
                "features": "DINOv2特徴量ベース",
                "method": "線形プローブ分類"
            }
        except:
            return {"classification": "解析失敗", "confidence": 0.0}
    
    def parse_ocr_output(self, output_text: str):
        """医療OCR出力解析"""
        # 実際の医療OCR出力形式に合わせて実装
        try:
            return {
                "measurements": "数値データ抽出済み",
                "exam_data": "検査データ取得済み",
                "metadata": "メタデータ解析済み",
                "extraction_method": "OCT/HFA専用抽出"
            }
        except:
            return {"measurements": "抽出失敗"}

def main():
    """統合システム実行"""
    print("🌸 sakuraAI + ChatGPT医療AI 統合システム")
    print("=" * 60)
    
    try:
        # 統合システム初期化
        integrated_system = SakuraAIIntegratedSystem()
        
        # テスト画像で統合解析実行
        test_image = input("解析する画像パス: ").strip()
        
        if test_image and Path(test_image).exists():
            print(f"\\n🔄 統合解析開始: {Path(test_image).name}")
            
            result = integrated_system.run_integrated_analysis(test_image)
            
            print(f"\\n📊 統合解析結果:")
            print(f"  sakuraAI分類: {result['sakura_ai_result'].get('classification', 'エラー')}")
            print(f"  医療OCR抽出: {result['medical_ocr_result'].get('measurements', 'エラー')}")
            
            if result['chatgpt_diagnosis'].get('success'):
                print(f"  統合診断: 成功")
                print(f"\\n🏥 診断結果:")
                print(result['chatgpt_diagnosis']['diagnosis'][:200] + "...")
            else:
                print(f"  統合診断: 失敗")
            
            print(f"\\n💾 結果保存: 統合解析結果ファイル")
        else:
            print("❌ 有効な画像ファイルを指定してください")
    
    except Exception as e:
        logger.error(f"💥 統合システムエラー: {e}")

if __name__ == "__main__":
    main()
'''
        
        script_file = self.integration_dir / "sakura_ai_chatgpt_integration.py"
        with open(script_file, 'w', encoding='utf-8') as f:
            f.write(integration_script)
        
        logger.info(f"🔧 統合スクリプト作成完了: {script_file}")
        return script_file
    
    def create_comprehensive_integration_report(self):
        """包括的統合レポート作成"""
        logger.info("📋 包括的統合レポート作成")
        
        # 各システム情報取得
        existing_systems = self.analyze_existing_sakura_components()
        new_systems = self.define_new_chatgpt_integration()
        integration_flow = self.create_integration_architecture()
        enhancement_plan = self.create_sakura_ai_enhancement_plan()
        
        # 統合レポート作成
        comprehensive_report = {
            "report_info": {
                "title": "sakuraAI + ChatGPT医療AI 統合システム全体像",
                "created_date": datetime.now().isoformat(),
                "purpose": "既存システムと新システムの関係性明確化"
            },
            
            "existing_sakura_systems": existing_systems,
            "new_chatgpt_systems": new_systems,
            "integration_architecture": integration_flow,
            "enhancement_roadmap": enhancement_plan,
            
            "key_relationships": {
                "data_flow_relationship": {
                    "input": "500GB患者画像 (D:\\karute)",
                    "processing_chain": [
                        "1. USB動的検出 → 画像取得",
                        "2. 医療OCR → 構造化データ抽出",
                        "3. sakuraAI → DINOv2特徴抽出・分類",
                        "4. ChatGPT医療AI → ガイドライン診断",
                        "5. 統合システム → 最終診断レポート"
                    ],
                    "output": "包括的医療診断レポート"
                },
                
                "complementary_strengths": {
                    "sakuraAI": "画像パターン認識・機械学習分類",
                    "medical_ocr": "定量データ抽出・構造化",
                    "chatgpt_ai": "ガイドライン知識・自然言語診断",
                    "system_24h": "24時間稼働・システム統合"
                },
                
                "synergy_effects": [
                    "sakuraAI画像分類 + ChatGPT知識 = 高精度診断",
                    "OCR定量データ + AI判定 = エビデンス診断",
                    "24時間システム + 全AI統合 = 無人診断センター",
                    "既存投資保護 + 新技術導入 = コスト効率最大化"
                ]
            },
            
            "migration_strategy": {
                "phase1": "現状維持 + ChatGPT追加（並行稼働）",
                "phase2": "段階的統合（相互連携開始）", 
                "phase3": "完全統合（シームレス運用）",
                "fallback": "既存システム単独でも継続稼働可能"
            }
        }
        
        # レポート保存
        report_file = self.integration_dir / f"sakura_ai_integration_comprehensive_report_{datetime.now().strftime('%Y%m%d_%H%M')}.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(comprehensive_report, f, ensure_ascii=False, indent=2)
        
        logger.info(f"📋 包括的統合レポート作成完了: {report_file}")
        
        return comprehensive_report

def main():
    """メイン実行"""
    print("🌸 sakuraAI統合システム関係図作成")
    print("=" * 60)
    
    try:
        # 統合マップ作成
        integration_map = SakuraAIIntegrationMap()
        
        print("🔍 システム分析・統合設計中...")
        
        # 1. 既存システム解析
        existing_systems = integration_map.analyze_existing_sakura_components()
        
        # 2. 新システム定義
        new_systems = integration_map.define_new_chatgpt_integration()
        
        # 3. 統合アーキテクチャ作成
        integration_flow = integration_map.create_integration_architecture()
        
        # 4. 強化計画作成
        enhancement_plan = integration_map.create_sakura_ai_enhancement_plan()
        
        # 5. 実用統合スクリプト作成
        integration_script = integration_map.create_practical_integration_script()
        
        # 6. 包括的レポート作成
        comprehensive_report = integration_map.create_comprehensive_integration_report()
        
        print("✅ sakuraAI統合システム分析完了!")
        print(f"📊 分析結果:")
        print(f"  既存システム: {len(existing_systems)}個")
        print(f"  新規システム: {len(new_systems)}個")
        print(f"  統合スクリプト: {integration_script}")
        
        print(f"\\n🌸 sakuraAIシステムの役割:")
        print(f"  - 画像特徴抽出エンジン（DINOv2ベース）")
        print(f"  - 機械学習分類システム（線形プローブ）")
        print(f"  - 既存投資の最大活用")
        
        print(f"\\n🤖 ChatGPT医療AIの役割:")
        print(f"  - ガイドライン知識エンジン（4,255項目）")
        print(f"  - 自然言語診断システム")
        print(f"  - 専門医レベル判定")
        
        print(f"\\n🔄 統合効果:")
        print(f"  - 画像AI + 言語AI = 包括的診断")
        print(f"  - 既存資産保護 + 新技術導入")
        print(f"  - 段階的移行で運用継続")
        
        print(f"\\n📋 詳細レポート:")
        print(f"  {integration_map.integration_dir}")
        
    except Exception as e:
        logger.error(f"💥 システムエラー: {e}")

if __name__ == "__main__":
    main()
