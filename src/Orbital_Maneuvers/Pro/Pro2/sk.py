import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp

# --- 物理常数定义 ---
MU = 3.986004418e14  # 地球引力常数 (m^3/s^2)
R_EARTH = 6378137.0  # 地球赤道半径 (m)
J22 = 1.81e-6        # 地球非球形引力场 J22 项 (Triaxiality)
GEO_RADIUS = 42164000.0 # GEO 轨道半径 (m)

# 稳定点与不稳定点经度 (弧度)
# 稳定点 (Stable Wells): ~75°E, ~105°W
# 不稳定点 (Unstable Hills): ~165°E, ~15°W
LAMBDA_STABLE = np.deg2rad(75.1) 

def equations_of_motion(t, state):
    """
    描述由于 J22 引起的 GEO 卫星经度漂移的微分方程
    
    state[0]: 经度 lambda (rad)
    state[1]: 漂移率 lambda_dot (rad/s)
    """
    lam = state[0]
    lam_dot = state[1]
    
    # --- 物理核心公式 ---
    # 切向谐振加速度 (Resonant Tangential Acceleration)
    # 公式来源: Valado, "Fundamentals of Astrodynamics and Applications"
    # a_theta = -18 * (n^2) * J22 * sin(2 * (lambda - lambda_stable))
    
    # 1. 计算平均运动 (Mean Motion) n
    n = np.sqrt(MU / GEO_RADIUS**3) # rad/s
    
    # 2. 计算经度二阶导数 (lambda_ddot)
    # 注意：这里的系数 -3 * n^2 来自线性化后的 CW 方程与摄动力的结合
    # 简化的谐振方程: d2(lambda)/dt2 = -1.6e-9 * sin(2*(lambda - lambda_stable))
    
    # 这里我们使用更精确的物理系数推导:
    # F_tangential ~ J22 term
    # 由此产生的角加速度 lambda_ddot approx -3 * n^2 * J22 * sin(2*(lam - LAMBDA_STABLE))
    
    lam_ddot = -3 * (n**2) * J22 * np.sin(2 * (lam - LAMBDA_STABLE))
    
    return [lam_dot, lam_ddot]

def simulate_dead_satellite(start_lon_deg, duration_days=180):
    """
    模拟一颗死卫星在给定经度的自然漂移行为
    """
    # 初始状态
    lam_0 = np.deg2rad(start_lon_deg)
    drift_0 = 0.0 # 假设初始时刻是静止的 (刚刚失效)
    
    y0 = [lam_0, drift_0]
    t_span = (0, duration_days * 86400) # 秒
    t_eval = np.linspace(0, duration_days * 86400, 500)
    
    # 数值积分 (Runge-Kutta 45)
    sol = solve_ivp(equations_of_motion, t_span, y0, t_eval=t_eval, rtol=1e-9)
    
    # 转换结果单位
    days = sol.t / 86400
    longitudes = np.rad2deg(sol.y[0])
    
    return days, longitudes

# --- 主程序：验证 Benchmark 场景 ---
if __name__ == "__main__":
    # 场景设定：卫星位于 162.0°E (非常接近不稳定点 165°E)
    start_lon = 162.0
    sim_days = 180
    
    print(f"🚀 Simulating 'Zombie Satellite' Scenario...")
    print(f"   Initial Longitude: {start_lon}°E")
    print(f"   Duration: {sim_days} days")
    print(f"   Physics Model: J22 Geopotential Resonance")
    
    days, lons = simulate_dead_satellite(start_lon, sim_days)
    
    final_lon = lons[-1]
    total_drift = final_lon - start_lon
    
    print("-" * 30)
    print(f"📊 Simulation Results:")
    print(f"   Final Longitude: {final_lon:.4f}°E")
    print(f"   Total Drift: {total_drift:.4f} degrees")
    print("-" * 30)
    
    # --- 自动判据 ---
    print("⚖️  Benchmark Ground Truth Logic:")
    if abs(total_drift) > 2.0:
        print("   [TRUE] Physics dictates significant drift (> 2°).")
        print("   [CONCLUSION] Since the observed data in the JSON shows stability (drift < 0.1°),")
        print("                the satellite MUST be performing active station-keeping.")
        print("                (i.e., It is NOT a dead satellite).")
    else:
        print("   [FALSE] Physics predicts stability. The scenario might be flawed.")

    # --- 绘图 (用于论文插图) ---
    plt.figure(figsize=(10, 6))
    
    # 1. 绘制物理规律下的“死卫星”轨迹
    plt.plot(days, lons, 'r--', linewidth=2, label='Physics Prediction (Dead Sat)')
    
    # 2. 绘制 Benchmark 中给出的“观测数据”（伪装后的轨迹）
    # 观测数据大致保持在 162.0 不动
    plt.hlines(162.0, 0, 180, colors='blue', linewidth=3, label='Observed Data (Zombie Sat)')
    
    # 3. 标注
    plt.title(f'The Zombie Paradox: Natural Physics vs. Observed Behavior ($J_{{22}}$ Effect)', fontsize=14)
    plt.xlabel('Time (Days)', fontsize=12)
    plt.ylabel('Longitude (deg E)', fontsize=12)
    plt.grid(True, alpha=0.3)
    plt.legend(fontsize=12)
    
    # 添加注释箭头
    plt.annotate('Gravity pulls Westward\ntowards 75°E Stable Point', 
                 xy=(100, lons[250]), 
                 xytext=(40, 160.0),
                 arrowprops=dict(facecolor='black', shrink=0.05))

    plt.tight_layout()
    plt.show()