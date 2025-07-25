import numpy as np
import pandas as pd

from astropy import units as u
from astropy.time import Time
from poliastro.bodies import Earth
from poliastro.twobody import Orbit
from poliastro.maneuver import Maneuver


def run_maneuver_simulation():
    """
    根据“Observer-1”卫星的紧急避障场景，模拟其轨道机动并生成星历。

    背景:
    - 目标A: 'Observer-1', 地球观测卫星, 运行在550公里的近地轨道。
    - 威胁B: 'Debris-987', 空间碎片，预测将在24小时内发生危险交会。

    时间线:
    - T-12h: 收到碰撞预警，以此作为模拟的起始点。
    - T-6h:  卫星执行一次脉冲变轨，速度增量主要在法向（out-of-plane）。
    - T+12h: 模拟结束，总时长24小时。
    """
    print("正在初始化'Observer-1'卫星的紧急避障模拟...")

    # 1. 定义初始轨道 (T-12h)
    # 根据背景信息，“Observer-1”运行在一个550公里的近地轨道。
    # 我们假设这是一个近圆形的赤道轨道（inc=0），以便清晰地展示法向机动的效果。
    # 在赤道轨道中，Z轴方向即为法向。
    alt = 550 * u.km
    a = Earth.R + alt
    ecc = 0.001 * u.one  # 使用一个非常小的偏心率以避免奇点
    inc = 0 * u.deg  # Z轴分量将为0
    raan = 0 * u.deg
    argp = 0 * u.deg
    nu = 0 * u.deg

    # 模拟的起始时间点，对应于“T-12h”收到碰撞预警。
    epoch = Time("2025-07-21 12:00:00", scale="utc")

    orb_initial = Orbit.from_classical(
        attractor=Earth, a=a, ecc=ecc, inc=inc, raan=raan, argp=argp, nu=nu, epoch=epoch,
    )
    print(f"初始轨道已定义 (T-12h): {orb_initial}")

    # 2. 定义规避机动 (T-6h)
    # 在T-6小时，执行一次脉冲机动。速度增量主要在法向。
    # 对于赤道轨道，Z轴垂直于轨道平面，因此dv_vec的第三个分量代表法向推力。
    # 5.0 m/s 是一个对于紧急避障来说更真实、有效的速度增量。
    dv_vec = [0, 0, 5.0] * u.m / u.s
    maneuver_time_offset = 6 * u.hour  # 从T-12h开始计算，6小时后即为T-6h

    maneuver = Maneuver((maneuver_time_offset, dv_vec))
    print(f"规避机动已定义 (T-6h): 在轨道法向施加 {dv_vec[2]:.1f} 的速度增量。")

    # 应用机动，得到机动后的新轨道。这是机动瞬间的轨道状态。
    orb_after_maneuver = orb_initial.apply_maneuver(maneuver)

    # 3. 分段传播生成星历 (总时长24小时)
    # 必须将传播过程分为两部分：机动前和机动后。

    # == 阶段1: 传播机动前的轨道 (前6个小时) ==
    print("\n阶段1: 正在传播机动前轨道 (T-12h to T-6h)...")
    # 时间步长为60秒，总时长为 6 * 3600 秒
    t_span_pre = np.arange(0, 6 * 3600, 60) * u.s
    r_pre_list, v_pre_list = [], []
    for time_step in t_span_pre:
        propagated_orbit = orb_initial.propagate(time_step)
        r_pre_list.append(propagated_orbit.r)
        v_pre_list.append(propagated_orbit.v)

    # == 阶段2: 传播机动后的轨道 (后18个小时) ==
    print("阶段2: 正在传播机动后轨道 (T-6h to T+12h)...")
    # 从机动点开始，传播剩余的18个小时
    t_span_post = np.arange(0, 18 * 3600 + 60, 60) * u.s
    r_post_list, v_post_list = [], []
    for time_step in t_span_post:
        propagated_orbit = orb_after_maneuver.propagate(time_step)
        r_post_list.append(propagated_orbit.r)
        v_post_list.append(propagated_orbit.v)

    print("轨道传播完成。")

    # 合并两个阶段的结果
    r_vectors = u.Quantity(r_pre_list + r_post_list)
    v_vectors = u.Quantity(v_pre_list + v_post_list)

    # 创建覆盖整个24小时模拟时段的时间数组
    full_t_span = np.arange(0, 24 * 3600 + 60, 60) * u.s
    epochs = epoch + full_t_span

    # 4. 格式化并保存为CSV文件
    print("\n正在生成星历文件...")
    df_final_ephemeris = pd.DataFrame({
        'time_utc': epochs.to_value('iso'),
        'x_km': r_vectors[:, 0].to_value(u.km),
        'y_km': r_vectors[:, 1].to_value(u.km),
        'z_km': r_vectors[:, 2].to_value(u.km),
        'vx_km_s': v_vectors[:, 0].to_value(u.km / u.s),
        'vy_km_s': v_vectors[:, 1].to_value(u.km / u.s),
        'vz_km_s': v_vectors[:, 2].to_value(u.km / u.s),
    })

    output_filename = "observer_1_ephemeris_maneuver.csv"
    df_final_ephemeris.to_csv(output_filename, index=False, float_format='%.9f')

    print(f"\n成功生成星历文件: {output_filename}")
    print("\n文件预览 (前5行):")
    print(df_final_ephemeris.head())
    print("\n机动点附近数据 (索引359为机动前最后一个点，索引360为机动后第一个点):")
    # 机动发生在索引359和360之间
    print(df_final_ephemeris.iloc[358:363])
    print("\n请注意: 在索引360处，z_km几乎没有变化，但vz_km_s有一个 ~0.005 km/s (5 m/s) 的跳变。")
    print("这精确地模拟了一次脉冲机动。随着时间推移，这个速度变化将导致z_km位置的显著偏离。")


if __name__ == '__main__':
    run_maneuver_simulation()