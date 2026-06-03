# 词达人 (CiDaRen)

一个集 **中文猜词游戏** 与 **英语词汇学习** 于一体的命令行工具。

## 功能

### 🎮 猜词模式 (Wordle-style)
- 猜成语（4字）或词语（2-3字），类似 Wordle 的中文猜词游戏
- 彩色网格反馈：🟢 绿色=字在正确位置，🟡 黄色=字存在但位置不对，⬜ 灰色=字不在词中
- 渐进式提示系统（词义 → 拼音 → 逐字揭示）
- 多种难度等级（简单/中等/困难）
- 严格模式（猜测必须在词库中）
- 得分系统和历史记录

### 📚 词汇学习模式
- CET-4 / CET-6 词汇库
- 两种学习模式：
  - **闪卡模式**：看单词 → 猜意思 → 自我评分
  - **选择题测验**：看释义 → 选正确答案 → 自动评分
- SM-2 间隔重复算法（科学记忆曲线）
- 学习进度追踪

## 安装

```bash
# 克隆仓库
git clone https://github.com/YOUR_USERNAME/ciclaren.git
cd ciclaren

# 安装
pip install -e .
```

或者直接运行：

```bash
pip install colorama
python -m cidaren
```

## 使用

### 猜词游戏

```bash
# 猜成语（4字）
cidaren game --mode idiom

# 猜词语（2-3字），中等难度
cidaren game --mode word --difficulty medium

# 严格模式 + 禁用提示
cidaren game --mode idiom --strict --no-hints
```

### 词汇学习

```bash
# CET-4 选择题测验
cidaren learn --level cet4 --mode quiz --count 20

# CET-6 闪卡模式
cidaren learn --level cet6 --mode flashcard --count 30

# 自定义新词比例
cidaren learn --level cet4 --new-ratio 0.5
```

### 其他命令

```bash
cidaren stats          # 查看学习统计
cidaren reset --all    # 重置所有数据
cidaren --version      # 显示版本
```

## 游戏内操作

| 命令 | 说明 |
|------|------|
| `/hint` 或 `/h` | 获取提示 |
| `/giveup` 或 `/gg` | 放弃本局 |
| `/quit` 或 `/q` | 退出游戏 |

## 项目结构

```
ciclaren/
├── README.md
├── pyproject.toml
├── requirements.txt
├── .gitignore
└── cidaren/
    ├── __init__.py
    ├── __main__.py
    ├── cli.py              # 命令行入口
    ├── config.py           # 全局配置
    ├── display.py          # 颜色和显示
    ├── game/               # 猜词游戏模块
    │   ├── engine.py       # 游戏状态机
    │   ├── checker.py      # 字符比对算法
    │   ├── validator.py    # 输入校验
    │   └── hints.py        # 提示系统
    ├── vocab/              # 词汇学习模块
    │   ├── session.py      # 学习会话
    │   ├── flashcard.py    # 闪卡模式
    │   ├── quiz.py         # 选择题测验
    │   └── srs.py          # SM-2记忆算法
    ├── data/               # 词库数据
    │   ├── idioms.json     # 成语词库
    │   ├── words.json      # 词语词库
    │   ├── cet4.json       # CET-4词汇
    │   └── cet6.json       # CET-6词汇
    └── storage/            # 数据持久化
        └── manager.py
```

## 依赖

- Python >= 3.9
- [colorama](https://github.com/tartley/colorama) >= 0.4.6

## 技术亮点

- **两遍扫描算法**：正确处理重复字符的猜词对比（避免误判和漏判）
- **SM-2 间隔重复**：基于 SuperMemo 的科学记忆算法
- **原子写入**：数据持久化使用临时文件+重命名，防止文件损坏
- **跨平台彩色输出**：基于 colorama，支持 Windows/Linux/macOS

## 许可

MIT License
