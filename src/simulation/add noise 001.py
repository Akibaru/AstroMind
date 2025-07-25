import pandas as pd
import numpy as np


def add_gaussian_noise_to_ephemeris(
        input_filename="observer_1_ephemeris_maneuver.csv",
        output_filename="observer_1_ephemeris_maneuver_noisy.csv"
):
    """
    读取星历文件，对位置数据添加高斯噪声，并保存为新文件。
    """
    # 1. 读取生成的星历文件
    try:
        df = pd.read_csv(input_filename)
    except FileNotFoundError:
        print(f"错误: 输入文件 '{input_filename}' 未找到。")
        return

    # 2. 定义噪声参数
    mu = 0.0
    sigma = 0.025  # 单位：公里

    # 3. 为位置数据添加噪声
    # 创建一个与位置数据形状相同的噪声矩阵
    noise = np.random.normal(mu, sigma, size=(len(df), 3))

    # 将噪声添加到 x, y, z 列
    df['x_km'] = df['x_km'] + noise[:, 0]
    df['y_km'] = df['y_km'] + noise[:, 1]
    df['z_km'] = df['z_km'] + noise[:, 2]

    # 4. 保存带有噪声的新数据
    df.to_csv(output_filename, index=False)

    print(f"\n成功为星历添加噪声并保存到: {output_filename}")
    print("带噪声的文件内容预览:")
    print(df.head())


if __name__ == '__main__':
    add_gaussian_noise_to_ephemeris()