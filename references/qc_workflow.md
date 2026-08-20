# 量化校验与修复流程

本文件说明 `scripts/` 下三个脚本的使用方法，对应 Step 4-5。

## 环境要求

- Python 3（推荐 managed：`C:/Users/Administrator/.workbuddy/binaries/python/versions/3.13.12/python.exe`）
- Windows 下写文件需 `dangerouslyDisableSandbox: true`，路径用 `C:/Users/...`

## 1. qc_check.py · 硬卡线校验

### 单章校验
```bash
python scripts/qc_check.py "C:/path/to/06_正文_第62章.md"
```

### 批量校验某目录下第 62-70 章
```bash
python scripts/qc_check.py --dir "C:/path/to/小说_叶十五" --range 62 70
```

### 校验目录下所有正文（glob 模式）
```bash
python scripts/qc_check.py --dir "C:/path/to/小说_叶十五" --pattern "06_正文_*.md"
```

### 自定义禁词与命名残留检查
```bash
python scripts/qc_check.py --ban "一缕 一丝 如同 仿佛 带着 透着 一抹" --residual "灰色玉牌 灰玉牌 铜牌" --protect "玄字玉牌 宗门铜牌 玄天宗的铜牌" "C:/path/to/章.md"
```

### 输出解读
```
06_正文_第62章.md: 汉字=2024 弯开28/闭28 直=0 破=0 英=0 多句=0 禁词=OK 残留=OK 对白=11.6% => OK
```
- `★问题` 标记的章需进 Step 5 修复。
- 退出码：全 OK=0，有问题=1，可用于脚本串联。

## 2. fix_multi.py · 多句段修复

规则：一行内引号外句号 >1 时，保留最后一个，其余改逗号。

### 单文件
```bash
python scripts/fix_multi.py "C:/path/to/章.md"
```

### 批量第 62-70 章
```bash
python scripts/fix_multi.py --dir "C:/path/to/小说_叶十五" --range 62 70
```

### 仅预览不写
```bash
python scripts/fix_multi.py --dry-run "C:/path/to/章.md"
```

## 3. fix_quotes.py · 直引号→弯引号

规则：按出现顺序，奇数次直引号→左弯引号 `“`，偶数次→右弯引号 `”`。已存在的弯引号原样保留。

### 单文件
```bash
python scripts/fix_quotes.py "C:/path/to/章.md"
```

### 批量
```bash
python scripts/fix_quotes.py --dir "C:/path/to/小说_叶十五" --range 1 10
```

## 修复决策表

| QC 报错 | 优先修复手段 |
|---|---|
| 字数不足 | 在结尾前补段（强化钩子/战后反应/景→情），保持一句一段 |
| 禁词命中 | 用 Edit 按上下文精确替换（一缕→一道/半道；带着→裹着） |
| 多句段>0 | 跑 `fix_multi.py`，或用 Edit 拆段 |
| 直引号>0 | 跑 `fix_quotes.py` |
| 弯引号开≠闭 | 多半是漏了右引号，用 Edit 补；或跑 `fix_quotes.py` 重建配对 |
| 破折号>0 | 用 Edit 删除或改逗号 |
| 英文>0 | 用 Edit 删除（检查是否混入英文词） |
| 命名残留>0 | 批量 replace（先保护非命牌术语），再复验 |
| 对白比过低 | 仅文戏章需提；战斗章保留，勿硬拉 |

## 全量复验（Step 6）

修复后必须对全部新写章节一次性跑 `qc_check.py`，确认全部 `=> OK`。
额外用 grep 检查卷标连续性与衔接钩子一致性：
```bash
# 卷标连续性
grep -n "卷四 ·" 06_正文_第6*.md
# 衔接钩子(上章下章=本章上章)
grep -A2 "【衔接" 06_正文_第6*.md
```

## 常见踩坑

1. **Edit 把弯引号转直引号**：Edit 工具偶发把 `“` 转成 `"`。修复后跑 `fix_quotes.py` 配对转回。
2. **Write 落 sandbox overlay 丢失**：子代理 Write 的文件校验读不到时，让子代理改用内联 Python heredoc 写，或主流程直接 Edit。
3. **子代理引入新多句段**：子代理为凑字数堆长句。主流程跑 `fix_multi.py` 二次收口。
4. **禁词替换 unicode 转义未生效**：中文字符串直接 replace，勿用 `\uXXXX` 转义（偶发不识别）。
5. **命名残留误伤**：批量 replace 前先用占位符保护非命牌术语（玄字玉牌/宗门铜牌）。
