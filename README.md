# 电商零售数据清洗

## 项目简介

这是一个使用 Python 和 pandas 完成的电商零售数据清洗项目，对 UCI 在线零售数据集（`online_retail_II.csv`）进行标准化清洗，并输出清洗结果和统计报告。

## 我完成的内容

- 读取原始数据文件 `scripts/data/online_retail_II.csv`
- 删除完全重复的记录
- 删除 `Customer ID` 为空的记录
- 删除 `Quantity` 小于等于 0 的记录
- 删除 `Price` 小于等于 0 的记录
- 将 `InvoiceDate` 转换为标准日期时间格式
- 导出清洗后的数据到 `output/` 目录
- 输出清洗统计信息，并保存到日志文件和 JSON 文件

## 我的实现思路

### 1. 数据读取
使用 `pandas.read_csv()` 读取原始数据，优先尝试 `ISO-8859-1` 编码，失败则回退为 `utf-8`。

### 2. 数据清洗
- **去重**：使用 `drop_duplicates()` 删除完全重复的行。
- **过滤空客户 ID**：删除 `Customer ID` 为 `NaN` 的记录。
- **过滤无效数量**：只保留 `Quantity > 0` 的数据。
- **过滤无效价格**：只保留 `Price > 0` 的数据。
- **日期处理**：用 `pd.to_datetime()` 转换 `InvoiceDate` 列，无法解析的自动设为 `NaT`（不删除）。

### 3. 导出结果
清洗后的数据保存为 `output/cleaned_online_retail_II.csv`，编码与原始文件保持一致。

### 4. 统计信息与日志
- 在控制台和 `output/cleaning_log.log` 同时输出每一步删除的行数和最终保留数量。
- 将关键统计指标保存为 `output/cleaning_summary.json`，方便后续分析。

## 运行方式

1. **克隆或下载项目**
   确保项目目录中包含 `scripts/data/online_retail_II.csv`。

2. **创建并激活虚拟环境（推荐）**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```

3. **安装依赖**
   ```bash
   pip install pandas
   ```

4. **运行清洗程序**
   ```bash
   python main.py
   ```

5. **查看结果**
   - 清洗后的数据：`output/cleaned_online_retail_II.csv`
   - 运行日志：`output/cleaning_log.log`
   - 统计 JSON：`output/cleaning_summary.json`
