#!/usr/bin/env python3
"""
自动化数据处理与分析工具
功能：数据清洗、转换、分析、可视化

使用场景：
- CSV/Excel 数据处理
- 客户数据整理
- 销售数据分析
- 日志文件分析
"""

import pandas as pd
import json
import os
from datetime import datetime
from typing import Dict, List, Any, Optional
import re

class DataProcessor:
    """数据处理与分析工具"""
    
    def __init__(self):
        self.data: Optional[pd.DataFrame] = None
        self.original_data: Optional[pd.DataFrame] = None
        self.filename = ""
        
    def load_csv(self, filepath: str) -> bool:
        """加载CSV文件"""
        try:
            self.data = pd.read_csv(filepath)
            self.original_data = self.data.copy()
            self.filename = filepath
            print(f"✅ 已加载 {len(self.data)} 条数据，{len(self.data.columns)} 列")
            return True
        except Exception as e:
            print(f"❌ 加载失败: {e}")
            return False
    
    def load_excel(self, filepath: str, sheet: str = 0) -> bool:
        """加载Excel文件"""
        try:
            self.data = pd.read_excel(filepath, sheet_name=sheet)
            self.original_data = self.data.copy()
            self.filename = filepath
            print(f"✅ 已加载 {len(self.data)} 条数据")
            return True
        except Exception as e:
            print(f"❌ 加载失败: {e}")
            return False
    
    def clean_data(self) -> Dict[str, Any]:
        """数据清洗"""
        if self.data is None:
            return {"error": "请先加载数据"}
        
        original_count = len(self.data)
        
        # 删除完全重复的行
        self.data = self.data.drop_duplicates()
        
        # 删除全为空的行
        self.data = self.data.dropna(how='all')
        
        # 填充空值
        self.data = self.data.fillna("")
        
        # 清理文本字段的首尾空格
        for col in self.data.select_dtypes(include=['object']).columns:
            self.data[col] = self.data[col].str.strip()
        
        # 删除完全为空的列
        self.data = self.data.dropna(axis=1, how='all')
        
        removed_count = original_count - len(self.data)
        
        return {
            "original_rows": original_count,
            "final_rows": len(self.data),
            "removed": removed_count,
            "columns": list(self.data.columns)
        }
    
    def analyze(self) -> Dict[str, Any]:
        """基础数据分析"""
        if self.data is None:
            return {"error": "请先加载数据"}
        
        # 基本统计
        stats = {
            "总记录数": len(self.data),
            "总列数": len(self.data.columns),
            "列名": list(self.data.columns),
        }
        
        # 数值列统计
        numeric_cols = self.data.select_dtypes(include=['number']).columns
        if len(numeric_cols) > 0:
            stats["数值列统计"] = self.data[numeric_cols].describe().to_dict()
        
        # 文本列统计
        text_cols = self.data.select_dtypes(include=['object']).columns
        if len(text_cols) > 0:
            stats["文本列数"] = len(text_cols)
            stats["文本列"] = list(text_cols)
        
        # 缺失值统计
        stats["缺失值"] = self.data.isnull().sum().to_dict()
        
        return stats
    
    def filter_data(self, column: str, value: str) -> pd.DataFrame:
        """筛选数据"""
        if self.data is None:
            return pd.DataFrame()
        return self.data[self.data[column].astype(str).str.contains(value, case=False, na=False)]
    
    def sort_data(self, column: str, ascending: bool = True) -> pd.DataFrame:
        """排序数据"""
        if self.data is None:
            return pd.DataFrame()
        return self.data.sort_values(by=column, ascending=ascending)
    
    def add_column(self, column_name: str, default_value: Any = ""):
        """添加新列"""
        if self.data is not None:
            self.data[column_name] = default_value
            print(f"✅ 已添加列: {column_name}")
    
    def rename_column(self, old_name: str, new_name: str):
        """重命名列"""
        if self.data is not None and old_name in self.data.columns:
            self.data = self.data.rename(columns={old_name: new_name})
            print(f"✅ 列重命名: {old_name} -> {new_name}")
    
    def export_csv(self, filename: str = None) -> str:
        """导出CSV"""
        if self.data is None:
            return "没有数据可导出"
        
        filename = filename or f"output_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        self.data.to_csv(filename, index=False, encoding='utf-8')
        return f"✅ 已导出到 {filename}"
    
    def export_excel(self, filename: str = None) -> str:
        """导出Excel"""
        if self.data is None:
            return "没有数据可导出"
        
        filename = filename or f"output_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        self.data.to_excel(filename, index=False)
        return f"✅ 已导出到 {filename}"
    
    def export_report(self, filename: str = "analysis_report.json") -> str:
        """导出分析报告"""
        report = {
            "生成时间": datetime.now().isoformat(),
            "源文件": self.filename,
            "分析结果": self.analyze(),
            "数据预览": self.data.head(10).to_dict() if self.data is not None else None
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
            
        return f"📊 报告已保存到 {filename}"


def interactive_menu():
    """交互式菜单"""
    processor = DataProcessor()
    
    while True:
        print("\n" + "=" * 50)
        print("📊 数据处理工具")
        print("=" * 50)
        print("1. 加载 CSV 文件")
        print("2. 加载 Excel 文件")  
        print("3. 数据清洗")
        print("4. 数据分析")
        print("5. 筛选数据")
        print("6. 导出 CSV")
        print("7. 导出报告")
        print("0. 退出")
        
        choice = input("\n请选择: ").strip()
        
        if choice == "1":
            filepath = input("请输入CSV文件路径: ").strip()
            processor.load_csv(filepath)
            
        elif choice == "2":
            filepath = input("请输入Excel文件路径: ").strip()
            processor.load_excel(filepath)
            
        elif choice == "3":
            result = processor.clean_data()
            print(f"✅ 清洗完成: 删除 {result.get('removed', 0)} 条")
            
        elif choice == "4":
            stats = processor.analyze()
            print(json.dumps(stats, ensure_ascii=False, indent=2))
            
        elif choice == "5":
            col = input("请输入要筛选的列名: ").strip()
            val = input("请输入筛选值: ").strip()
            filtered = processor.filter_data(col, val)
            print(f"找到 {len(filtered)} 条记录")
            print(filtered.head())
            
        elif choice == "6":
            filename = processor.export_csv()
            print(filename)
            
        elif choice == "7":
            filename = processor.export_report()
            print(filename)
            
        elif choice == "0":
            print("👋 再见！")
            break


if __name__ == "__main__":
    interactive_menu()