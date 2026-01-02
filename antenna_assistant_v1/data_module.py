import os
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from io import BytesIO

def process_data_web(file_path):
    """
    Web 版本的数据处理函数，返回结构化数据
    """
    try:
        # 数据读取逻辑
        if file_path.endswith('.csv'):
            df = pd.read_csv(file_path)
            freq = df['Frequency'].values
            s11 = df['S11'].values
        elif file_path.endswith(('.s1p', '.s2p')):
            freq = []
            s11 = []
            with open(file_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith(('!', '#')):
                        continue
                    parts = line.split()
                    if len(parts) >= 2:
                        try:
                            freq.append(float(parts[0]))
                            s11.append(float(parts[1]))
                        except ValueError:
                            continue
            freq = np.array(freq)
            s11 = np.array(s11)
        else:
            return {'success': False, 'error': '不支持的文件格式'}

        if len(freq) == 0:
            return {'success': False, 'error': '未能从文件中提取到有效数据'}

        # 核心计算
        mask = s11 < -10
        if np.any(mask):
            bw_freqs = freq[mask]
            f_low, f_high = bw_freqs.min(), bw_freqs.max()
            bandwidth = f_high - f_low
            idx_min = np.argmin(s11)
            f_center = freq[idx_min]
            s11_min = s11[idx_min]
        else:
            f_low, f_high, bandwidth, f_center, s11_min = None, None, 0, None, None

        # 绘图
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(freq, s11, label='S11 (dB)', color='#1f77b4', linewidth=2)
        ax.axhline(y=-10, color='red', linestyle='--', label='-10 dB Limit')
        
        if bandwidth > 0:
            ax.axvspan(f_low, f_high, color='gray', alpha=0.2, label=f'BW: {bandwidth:.3f}')
            ax.scatter(f_center, s11_min, color='green', zorder=5, s=100)
            ax.annotate(f'Resonance: {f_center:.2f}', (f_center, s11_min), 
                       textcoords="offset points", xytext=(0,10), ha='center', fontweight='bold')

        ax.set_title('Antenna S11 Parameter Analysis', fontsize=14)
        ax.set_xlabel('Frequency', fontsize=12)
        ax.set_ylabel('S11 (dB)', fontsize=12)
        ax.grid(True, which='both', linestyle=':', alpha=0.7)
        ax.legend()
        
        # 保存为字节流
        plot_bytes = BytesIO()
        fig.savefig(plot_bytes, format='png', dpi=100, bbox_inches='tight')
        plot_bytes.seek(0)
        plot_bytes_data = plot_bytes.getvalue()
        
        # 生成 Markdown 报告
        markdown = f"""# 实验数据分析报告

## 分析结果

"""
        if bandwidth > 0:
            markdown += f"""- **中心谐振频率**: {f_center:.4f} (S11 = {s11_min:.2f} dB)
- **阻抗带宽 (S11 < -10dB)**: {bandwidth:.4f} ({f_low:.4f} - {f_high:.4f})
"""
        else:
            markdown += "- **分析结果**: S11 未达到 -10dB 阈值。\n"
        
        plt.close(fig)
        
        return {
            'success': True,
            'f_center': f"{f_center:.4f}" if f_center else "N/A",
            'f_center_unit': "GHz",
            's11_min': f"{s11_min:.2f}" if s11_min else "N/A",
            'bandwidth': f"{bandwidth:.4f}" if bandwidth > 0 else "N/A",
            'bw_unit': "GHz",
            'figure': fig,
            'plot_bytes': plot_bytes_data,
            'markdown': markdown
        }
        
    except Exception as e:
        return {'success': False, 'error': str(e)}

def process_data(file_path):
    """
    处理实验数据文件 (.s1p, .s2p, .csv)
    """
    print("--- 模块二：实验报告生成 ---")
    print(f"正在解析数据文件: {os.path.basename(file_path)}")
    
    try:
        # 数据读取逻辑
        if file_path.endswith('.csv'):
            df = pd.read_csv(file_path)
            freq = df['Frequency'].values
            s11 = df['S11'].values
        elif file_path.endswith(('.s1p', '.s2p')):
            freq = []
            s11 = []
            with open(file_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith(('!', '#')):
                        continue
                    parts = line.split()
                    if len(parts) >= 2:
                        try:
                            freq.append(float(parts[0]))
                            s11.append(float(parts[1]))
                        except ValueError:
                            continue
            freq = np.array(freq)
            s11 = np.array(s11)
        else:
            print("不支持的文件格式。")
            return

        if len(freq) == 0:
            print("未能从文件中提取到有效数据。")
            return

        print(f"基本参数：频率范围 {freq.min():.2f} - {freq.max():.2f}, 数据点数 {len(freq)}")

        # 核心计算
        mask = s11 < -10
        if np.any(mask):
            bw_freqs = freq[mask]
            f_low, f_high = bw_freqs.min(), bw_freqs.max()
            bandwidth = f_high - f_low
            idx_min = np.argmin(s11)
            f_center = freq[idx_min]
            s11_min = s11[idx_min]
        else:
            f_low, f_high, bandwidth, f_center, s11_min = None, None, 0, None, None

        # 自动绘图
        plt.figure(figsize=(10, 6))
        plt.plot(freq, s11, label='S11 (dB)', color='#1f77b4', linewidth=2)
        plt.axhline(y=-10, color='red', linestyle='--', label='-10 dB Limit')
        
        if bandwidth > 0:
            plt.axvspan(f_low, f_high, color='gray', alpha=0.2, label=f'BW: {bandwidth:.3f}')
            plt.scatter(f_center, s11_min, color='green', zorder=5)
            plt.annotate(f'Resonance: {f_center:.2f}', (f_center, s11_min), 
                         textcoords="offset points", xytext=(0,10), ha='center', fontweight='bold')

        plt.title('Antenna S11 Parameter Analysis', fontsize=14)
        plt.xlabel('Frequency', fontsize=12)
        plt.ylabel('S11 (dB)', fontsize=12)
        plt.grid(True, which='both', linestyle=':', alpha=0.7)
        plt.legend()
        
        plot_path = os.path.splitext(file_path)[0] + '_s11_plot.png'
        plt.savefig(plot_path)
        plt.close()

        # 报告整合输出
        print("\n【实验分析报告】")
        if bandwidth > 0:
            print(f"- **中心谐振频率**: {f_center:.4f} (S11 = {s11_min:.2f} dB)")
            print(f"- **阻抗带宽 (S11 < -10dB)**: {bandwidth:.4f} ({f_low:.4f} - {f_high:.4f})")
        else:
            print("- **分析结果**: S11 未达到 -10dB 阈值。")
        print(f"- **分析图表**: 已生成并保存至 {os.path.basename(plot_path)}")
        
    except Exception as e:
        print(f"处理数据时出错: {e}")

    print("\n--- 处理完成 ---")
