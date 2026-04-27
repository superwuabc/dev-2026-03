import pandas as pd
import os
import json
import logging


def setup_logging(output_dir: str):
    log_file = os.path.join(output_dir, 'cleaning_log.log')
    logger = logging.getLogger('data_cleaner')
    logger.setLevel(logging.INFO)

    fmt_file = logging.Formatter('%(asctime)s - %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
    fmt_console = logging.Formatter('%(message)s')

    fh = logging.FileHandler(log_file, mode='w', encoding='utf-8')
    fh.setFormatter(fmt_file)

    ch = logging.StreamHandler()
    ch.setFormatter(fmt_console)

    logger.addHandler(fh)
    logger.addHandler(ch)
    return logger


def clean_data(df: pd.DataFrame, logger: logging.Logger):
    initial = len(df)
    logger.info(f"读取原始数据，共 {initial} 行。")

    # 去重
    df = df.drop_duplicates()
    removed_dup = initial - len(df)
    logger.info(f"删除重复记录: {removed_dup} 行，剩余 {len(df)} 行。")

    # 过滤 Customer ID 为空
    df = df.dropna(subset=['CustomerID'])
    removed_cust = initial - removed_dup - len(df)
    logger.info(f"删除 Customer ID 为空记录: {removed_cust} 行，剩余 {len(df)} 行。")

    # 过滤 Quantity <= 0
    df = df[df['Quantity'] > 0]
    removed_qty = initial - removed_dup - removed_cust - len(df)
    logger.info(f"删除 Quantity <= 0 记录: {removed_qty} 行，剩余 {len(df)} 行。")

    # 过滤 Price <= 0
    df = df[df['Price'] > 0]
    removed_price = initial - removed_dup - removed_cust - removed_qty - len(df)
    logger.info(f"删除 Price <= 0 记录: {removed_price} 行，剩余 {len(df)} 行。")

    # 日期处理
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'], errors='coerce')
    invalid_dates = df['InvoiceDate'].isna().sum()
    if invalid_dates:
        logger.warning(f"有 {invalid_dates} 行 InvoiceDate 无法解析，已删除。")
    df = df.dropna(subset=['InvoiceDate'])

    return df, {
        'initial_count': initial,
        'removed_duplicates': removed_dup,
        'removed_empty_customer_id': removed_cust,
        'removed_quantity_le_0': removed_qty,
        'removed_price_le_0': removed_price,
        'final_count': len(df),
        'invalid_dates_count': invalid_dates,
    }


def main():
    output_dir = 'output'
    os.makedirs(output_dir, exist_ok=True)
    logger = setup_logging(output_dir)

    input_file = 'scripts/data/online_retail_II.csv'
    if not os.path.exists(input_file):
        logger.error(f"错误：找不到文件 {input_file}")
        return

    try:
        df = pd.read_csv(input_file, encoding='ISO-8859-1')
    except UnicodeDecodeError:
        df = pd.read_csv(input_file, encoding='utf-8')

    if 'Customer ID' in df.columns:
        df = df.rename(columns={'Customer ID': 'CustomerID'})
    if 'CustomerID' not in df.columns:
        raise KeyError("数据中未找到 'Customer ID' 或 'CustomerID' 列，请检查表头。")
    if 'InvoiceDate' not in df.columns:
        raise KeyError("数据中未找到 'InvoiceDate' 列。")

    df, stats = clean_data(df, logger)

    output_csv = os.path.join(output_dir, 'cleaned_online_retail_II.csv')
    df.to_csv(output_csv, index=False, encoding='utf-8-sig')
    logger.info(f"\n清洗后数据已保存至: {output_csv}")
    logger.info(f"最终保留数据行数: {len(df)}")

    for line in [
        "========== 清洗统计汇总 ==========",
        f"原始记录数:              {stats['initial_count']}",
        f"删除重复:                {stats['removed_duplicates']}",
        f"删除 Customer ID 为空:   {stats['removed_empty_customer_id']}",
        f"删除 Quantity ≤ 0:      {stats['removed_quantity_le_0']}",
        f"删除 Price ≤ 0:         {stats['removed_price_le_0']}",
        f"最终剩余:                {stats['final_count']}",
        "=================================="
    ]:
        logger.info(line)

    # 将 stats 中的 numpy 类型转换为 Python 原生类型
    stats_serializable = {}
    for key, value in stats.items():
        if hasattr(value, 'item'):  # 判断是否为 numpy 类型
            stats_serializable[key] = value.item()
        else:
            stats_serializable[key] = value

    json_file = os.path.join(output_dir, 'cleaning_summary.json')
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(stats_serializable, f, indent=4, ensure_ascii=False)
    logger.info(f"统计信息已保存为 JSON: {json_file}")


if __name__ == "__main__":
    main()