# ⚡ PromptForge

**Lightweight AI Prompt Template Management & Optimization Engine CLI**

[简体中文](#简体中文) | [繁體中文](#繁體中文) | [English](#english) | [日本語](#日本語) | [한국어](#한국어) | [Español](#español)

---

<a href="https://github.com/gitstq/PromptForge"><img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python"></a>
<a href="https://github.com/gitstq/PromptForge"><img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License"></a>
<a href="https://github.com/gitstq/PromptForge"><img src="https://img.shields.io/badge/Zero_Dependencies-✓-success.svg" alt="Zero Deps"></a>
<a href="https://github.com/gitstq/PromptForge"><img src="https://img.shields.io/badge/Cross_Platform-✓-blue.svg" alt="Cross Platform"></a>

---

## 简体中文

### 🎉 项目介绍

PromptForge 是一款**轻量级AI Prompt模板管理与智能优化引擎**，专为开发者、AI工程师和Prompt工程师设计。它提供零外部依赖的纯Python CLI工具，帮助你高效管理、分析和优化Prompt模板。

**解决的核心痛点：**
- 🔤 Prompt散落在各处，缺乏统一管理
- 📊 缺乏客观的Prompt质量评估标准
- ✏️ 手动优化Prompt效率低下，缺乏系统化方法
- 📋 缺少可复用的Prompt模板库
- 🔄 团队协作时Prompt版本管理混乱

**自研差异化亮点：**
- 🚫 **真正零依赖** — 纯Python标准库实现，无需安装任何第三方包
- 📊 **多维度质量评分** — 质量/清晰度/结构/特异性四维评分体系
- 🧠 **智能优化引擎** — 基于规则的Prompt自动优化，生成多个变体
- 📚 **10+内置模板** — 涵盖代码审查、技术写作、数据分析等场景
- 🔄 **完整版本管理** — 模板自动版本追踪，支持克隆和变体对比

### ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 📁 **模板管理** | 创建、编辑、删除、搜索、分类管理Prompt模板 |
| 🏷️ **标签系统** | 灵活的分类和标签体系，快速定位目标模板 |
| 📊 **质量分析** | 四维度评分（质量/清晰度/结构/特异性）+ 等级评定 |
| 🧠 **智能优化** | 自动去除冗余、增强结构、生成优化变体 |
| 🔑 **变量系统** | `{{variable}}` 占位符语法，支持模板渲染 |
| 📤 **多格式导出** | 支持JSON/Markdown/YAML格式导出 |
| 📥 **导入恢复** | 支持从文件导入，完整备份/恢复机制 |
| 📈 **统计仪表板** | 全局统计视图，掌握模板库概况 |
| 🎨 **精美TUI** | 彩色终端界面，直观的表格和进度展示 |
| 📦 **10+内置模板** | 开箱即用的高质量Prompt模板库 |

### 🚀 快速开始

**环境要求：** Python 3.8+

```bash
# 克隆仓库
git clone https://github.com/gitstq/PromptForge.git
cd PromptForge

# 安装（无需任何依赖）
pip install -e .

# 或直接使用
PYTHONPATH=src python -m promptforge.cli --help

# 初始化内置模板
promptforge init

# 查看所有模板
promptforge list

# 分析模板质量
promptforge analyze "Code Review Expert"

# 优化模板
promptforge optimize "Email Composer" --apply
```

### 📖 详细使用指南

#### 模板管理

```bash
# 创建新模板
promptforge add

# 查看模板详情
promptforge show <id或名称>

# 编辑模板
promptforge edit <id或名称> --content

# 删除模板
promptforge delete <id或名称>

# 搜索模板
promptforge search "python"

# 按分类/标签筛选
promptforge list --category coding
promptforge list --tag sql
```

#### 质量分析与优化

```bash
# 分析模板质量（四维评分）
promptforge analyze "Code Review Expert"

# 优化模板（查看建议）
promptforge optimize "Meeting Summarizer"

# 优化并应用更改
promptforge optimize "Bug Report Analyzer" --apply
```

#### 模板渲染

```bash
# 使用变量渲染模板
promptforge render "Code Review Expert"

# 渲染并复制到剪贴板
promptforge render "SQL Query Expert" --copy
```

#### 导入导出

```bash
# 导出为JSON
promptforge export templates.json --format json

# 导出为Markdown
promptforge export templates.md --format markdown

# 导出为YAML
promptforge export templates.yaml --format yaml

# 从文件导入
promptforge import templates.json --format json

# 创建备份
promptforge backup
```

### 💡 设计思路与迭代规划

**设计理念：**
- **零依赖优先** — 不引入任何第三方库，确保最大兼容性
- **离线可用** — 所有功能完全本地运行，无需网络连接
- **渐进式复杂度** — 简单操作零学习成本，高级功能按需发现

**技术选型原因：**
- Python标准库的`json`/`re`/`argparse`/`pathlib`已足够强大
- 无需引入click/typer/rich等重型CLI框架
- 纯标准库确保跨平台兼容（Windows/macOS/Linux）

**后续迭代计划：**
- [ ] Web UI管理界面
- [ ] Prompt A/B测试框架
- [ ] LLM集成（自动评分与优化）
- [ ] 团队协作与共享模板库
- [ ] VS Code插件
- [ ] Prompt版本Diff可视化

### 🤝 贡献指南

欢迎贡献！请遵循以下步骤：

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

**提交规范：** 遵循 Angular Commit Convention
- `feat:` 新增功能
- `fix:` 修复问题
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试相关
- `chore:` 构建/工具相关

### 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

---

## 繁體中文

### 🎉 專案介紹

PromptForge 是一款**輕量級AI Prompt模板管理與智慧優化引擎**，專為開發者、AI工程師和Prompt工程師設計。它提供零外部依賴的純Python CLI工具，幫助你高效管理、分析和優化Prompt模板。

**解決的核心痛點：**
- 🔤 Prompt散落各處，缺乏統一管理
- 📊 缺乏客觀的Prompt品質評估標準
- ✏️ 手動優化Prompt效率低下，缺乏系統化方法
- 📋 缺少可複用的Prompt模板庫
- 🔄 團隊協作時Prompt版本管理混亂

**自研差異化亮點：**
- 🚫 **真正零依賴** — 純Python標準庫實現，無需安裝任何第三方套件
- 📊 **多維度品質評分** — 品質/清晰度/結構/特異性四維評分體系
- 🧠 **智慧優化引擎** — 基於規則的Prompt自動優化，生成多個變體
- 📚 **10+內建模板** — 涵蓋程式碼審查、技術寫作、資料分析等場景
- 🔄 **完整版本管理** — 模板自動版本追蹤，支援克隆和變體對比

### ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 📁 **模板管理** | 建立、編輯、刪除、搜尋、分類管理Prompt模板 |
| 🏷️ **標籤系統** | 靈活的分類和標籤體系，快速定位目標模板 |
| 📊 **品質分析** | 四維度評分（品質/清晰度/結構/特異性）+ 等級評定 |
| 🧠 **智慧優化** | 自動去除冗餘、增強結構、生成優化變體 |
| 🔑 **變數系統** | `{{variable}}` 佔位符語法，支援模板渲染 |
| 📤 **多格式匯出** | 支援JSON/Markdown/YAML格式匯出 |
| 📥 **匯入復原** | 支援從檔案匯入，完整備份/復原機制 |
| 📈 **統計儀表板** | 全域統計視圖，掌握模板庫概況 |
| 🎨 **精美TUI** | 彩色終端介面，直觀的表格和進度展示 |
| 📦 **10+內建模板** | 開箱即用的高品質Prompt模板庫 |

### 🚀 快速開始

**環境要求：** Python 3.8+

```bash
# 克隆倉庫
git clone https://github.com/gitstq/PromptForge.git
cd PromptForge

# 安裝（無需任何依賴）
pip install -e .

# 初始化內建模板
promptforge init

# 查看所有模板
promptforge list

# 分析模板品質
promptforge analyze "Code Review Expert"

# 優化模板
promptforge optimize "Email Composer" --apply
```

### 📖 詳細使用指南

```bash
# 建立新模板
promptforge add

# 查看模板詳情
promptforge show <id或名稱>

# 編輯模板
promptforge edit <id或名稱> --content

# 搜尋模板
promptforge search "python"

# 分析模板品質
promptforge analyze "Code Review Expert"

# 優化模板
promptforge optimize "Meeting Summarizer" --apply

# 渲染模板
promptforge render "SQL Query Expert"

# 匯出為JSON
promptforge export templates.json --format json

# 建立備份
promptforge backup
```

### 💡 設計思路與迭代規劃

**設計理念：**
- **零依賴優先** — 不引入任何第三方庫，確保最大相容性
- **離線可用** — 所有功能完全本地運行，無需網路連接
- **漸進式複雜度** — 簡單操作零學習成本，高級功能按需發現

**後續迭代計劃：**
- [ ] Web UI管理介面
- [ ] Prompt A/B測試框架
- [ ] LLM整合（自動評分與優化）
- [ ] 團隊協作與共享模板庫

### 🤝 貢獻指南

歡迎貢獻！請遵循 Angular Commit Convention 提交規範。

### 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

---

## English

### 🎉 Introduction

PromptForge is a **Lightweight AI Prompt Template Management & Optimization Engine CLI** designed for developers, AI engineers, and prompt engineers. It provides a zero-dependency pure Python CLI tool to help you efficiently manage, analyze, and optimize prompt templates.

**Core Pain Points Solved:**
- 🔤 Prompts scattered everywhere without unified management
- 📊 Lack of objective prompt quality assessment standards
- ✏️ Inefficient manual prompt optimization without systematic methods
- 📋 No reusable prompt template library
- 🔄 Chaotic prompt version management during team collaboration

**Differentiated Advantages:**
- 🚫 **Truly Zero Dependencies** — Pure Python standard library, no third-party packages needed
- 📊 **Multi-dimensional Quality Scoring** — 4-axis scoring system (Quality/Clarity/Structure/Specificity)
- 🧠 **Smart Optimization Engine** — Rule-based automatic prompt optimization with variant generation
- 📚 **10+ Built-in Templates** — Covering code review, technical writing, data analysis, and more
- 🔄 **Full Version Management** — Automatic version tracking with clone and variant comparison

### ✨ Core Features

| Feature | Description |
|---------|-------------|
| 📁 **Template Management** | Create, edit, delete, search, and categorize prompt templates |
| 🏷️ **Tag System** | Flexible categorization and tagging for quick template discovery |
| 📊 **Quality Analysis** | 4-axis scoring (Quality/Clarity/Structure/Specificity) + grade rating |
| 🧠 **Smart Optimization** | Auto-remove redundancy, enhance structure, generate optimized variants |
| 🔑 **Variable System** | `{{variable}}` placeholder syntax with template rendering |
| 📤 **Multi-format Export** | Support JSON/Markdown/YAML export formats |
| 📥 **Import & Restore** | Import from files with full backup/restore mechanism |
| 📈 **Statistics Dashboard** | Global statistics view for template library overview |
| 🎨 **Beautiful TUI** | Colorful terminal interface with intuitive tables and progress display |
| 📦 **10+ Built-in Templates** | Ready-to-use high-quality prompt template library |

### 🚀 Quick Start

**Requirements:** Python 3.8+

```bash
# Clone the repository
git clone https://github.com/gitstq/PromptForge.git
cd PromptForge

# Install (no dependencies needed)
pip install -e .

# Initialize built-in templates
promptforge init

# List all templates
promptforge list

# Analyze template quality
promptforge analyze "Code Review Expert"

# Optimize a template
promptforge optimize "Email Composer" --apply
```

### 📖 Detailed Usage Guide

#### Template Management

```bash
# Create a new template
promptforge add

# View template details
promptforge show <id_or_name>

# Edit a template
promptforge edit <id_or_name> --content

# Delete a template
promptforge delete <id_or_name>

# Search templates
promptforge search "python"

# Filter by category/tag
promptforge list --category coding
promptforge list --tag sql
```

#### Quality Analysis & Optimization

```bash
# Analyze template quality (4-axis scoring)
promptforge analyze "Code Review Expert"

# Optimize template (view suggestions)
promptforge optimize "Meeting Summarizer"

# Optimize and apply changes
promptforge optimize "Bug Report Analyzer" --apply
```

#### Template Rendering

```bash
# Render template with variables
promptforge render "Code Review Expert"

# Render and copy to clipboard
promptforge render "SQL Query Expert" --copy
```

#### Import & Export

```bash
# Export as JSON
promptforge export templates.json --format json

# Export as Markdown
promptforge export templates.md --format markdown

# Export as YAML
promptforge export templates.yaml --format yaml

# Import from file
promptforge import templates.json --format json

# Create backup
promptforge backup
```

### 💡 Design Philosophy & Roadmap

**Design Principles:**
- **Zero Dependencies First** — No third-party libraries for maximum compatibility
- **Offline Capable** — All features run entirely locally, no internet required
- **Progressive Complexity** — Simple operations with zero learning curve, advanced features on demand

**Why These Tech Choices:**
- Python standard library's `json`/`re`/`argparse`/`pathlib` are powerful enough
- No need for heavy CLI frameworks like click/typer/rich
- Pure standard library ensures cross-platform compatibility (Windows/macOS/Linux)

**Roadmap:**
- [ ] Web UI management interface
- [ ] Prompt A/B testing framework
- [ ] LLM integration (auto-scoring & optimization)
- [ ] Team collaboration & shared template library
- [ ] VS Code extension
- [ ] Prompt version diff visualization

### 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork this repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Create a Pull Request

**Commit Convention:** Follow Angular Commit Convention
- `feat:` New features
- `fix:` Bug fixes
- `docs:` Documentation updates
- `refactor:` Code refactoring
- `test:` Test-related changes
- `chore:` Build/tooling changes

### 📄 License

This project is licensed under the [MIT License](LICENSE).

---

## 日本語

### 🎉 プロジェクト紹介

PromptForgeは、開発者、AIエンジニア、プロンプトエンジニアのために設計された**軽量AIプロンプトテンプレート管理・最適化エンジンCLI**です。外部依存関係ゼロのPure Python CLIツールを提供し、プロンプトテンプレートの効率的な管理、分析、最適化を支援します。

### ✨ 主な機能

| 機能 | 説明 |
|------|------|
| 📁 **テンプレート管理** | 作成、編集、削除、検索、分類 |
| 🏷️ **タグシステム** | 柔軟なカテゴリ分類とタグ付け |
| 📊 **品質分析** | 4軸スコアリング（品質/明瞭性/構造/具体性）+ グレード評価 |
| 🧠 **スマート最適化** | 冗長性の自動除去、構造の強化、最適化バリアントの生成 |
| 🔑 **変数システム** | `{{variable}}` プレースホルダー構文とテンプレートレンダリング |
| 📤 **多形式エクスポート** | JSON/Markdown/YAML形式に対応 |
| 📦 **10+内蔵テンプレート** | コードレビュー、技術文書、データ分析等を網羅 |

### 🚀 クイックスタート

```bash
git clone https://github.com/gitstq/PromptForge.git
cd PromptForge
pip install -e .
promptforge init
promptforge list
promptforge analyze "Code Review Expert"
```

### 📄 ライセンス

[MIT License](LICENSE) の下でオープンソースとして公開されています。

---

## 한국어

### 🎉 프로젝트 소개

PromptForge는 개발자, AI 엔지니어, 프롬프트 엔지니어를 위해 설계된 **경량 AI 프롬프트 템플릿 관리 및 최적화 엔진 CLI**입니다. 외부 의존성이 없는 순수 Python CLI 도구를 제공하여 프롬프트 템플릿의 효율적인 관리, 분석, 최적화를 지원합니다.

### ✨ 핵심 기능

| 기능 | 설명 |
|------|------|
| 📁 **템플릿 관리** | 생성, 편집, 삭제, 검색, 분류 |
| 🏷️ **태그 시스템** | 유연한 카테고리 분류 및 태깅 |
| 📊 **품질 분석** | 4차원 스코어링 (품질/명확성/구조/구체성) + 등급 평가 |
| 🧠 **스마트 최적화** | 중복 자동 제거, 구조 강화, 최적화 변형 생성 |
| 🔑 **변수 시스템** | `{{variable}}` 플레이스홀더 구문 및 템플릿 렌더링 |
| 📤 **다중 형식 내보내기** | JSON/Markdown/YAML 형식 지원 |
| 📦 **10+ 내장 템플릿** | 코드 리뷰, 기술 문서, 데이터 분석 등 포괄 |

### 🚀 빠른 시작

```bash
git clone https://github.com/gitstq/PromptForge.git
cd PromptForge
pip install -e .
promptforge init
promptforge list
promptforge analyze "Code Review Expert"
```

### 📄 라이선스

[MIT License](LICENSE) 하에 오픈소스로 공개됩니다.

---

## Español

### 🎉 Introducción

PromptForge es un **Motor CLI de Gestión y Optimización de Plantillas Prompt de IA Ligero** diseñado para desarrolladores, ingenieros de IA e ingenieros de prompts. Proporciona una herramienta CLI de Python puro sin dependencias externas para gestionar, analizar y optimizar plantillas de prompts de manera eficiente.

### ✨ Características Principales

| Característica | Descripción |
|----------------|-------------|
| 📁 **Gestión de Plantillas** | Crear, editar, eliminar, buscar, categorizar |
| 🏷️ **Sistema de Etiquetas** | Categorización flexible con etiquetas |
| 📊 **Análisis de Calidad** | Puntuación 4D (Calidad/Claridad/Estructura/Especificidad) + calificación |
| 🧠 **Optimización Inteligente** | Eliminación automática de redundancia, mejora de estructura, generación de variantes |
| 🔑 **Sistema de Variables** | Sintaxis `{{variable}}` con renderizado de plantillas |
| 📤 **Exportación Multi-formato** | Soporte para JSON/Markdown/YAML |
| 📦 **10+ Plantillas Integradas** | Revisión de código, escritura técnica, análisis de datos y más |

### 🚀 Inicio Rápido

```bash
git clone https://github.com/gitstq/PromptForge.git
cd PromptForge
pip install -e .
promptforge init
promptforge list
promptforge analyze "Code Review Expert"
```

### 📄 Licencia

Este proyecto está publicado como código abierto bajo la [Licencia MIT](LICENSE).
