import numpy as np
from astropy import units as u
from astropy.time import Time
from poliastro.bodies import Earth
from poliastro.twobody import Orbit
from poliastro.maneuver import Maneuver
from poliastro.util import norm

# --- 1. 初始化场景 (Tier 1: Simulation) ---
# 定义 GEO 轨道参数 (Target A at 105.0 E)
# 半长轴 42164km, 偏心率 0
a_geo = 42164 * u.km
ecc_geo = 0 * u.one
inc_geo = 0.05 * u.deg  # 稍微有一点倾角，需要南北保持
raan = 10 * u.deg
argp = 0 * u.deg
nu = 0 * u.deg  # 初始真近点角

# 创建初始轨道对象
epoch = Time("2025-10-01 08:00:00", scale="utc")
orb_initial = Orbit.from_classical(
    Earth, a_geo, ecc_geo, inc_geo, raan, argp, nu, epoch=epoch
)

print(f"Initial Orbit: {orb_initial}")

# --- 2. 模拟机动与偏差 (Tier 2: Synthetic Data) ---

# 定义标准 Station-Keeping 需要的 Delta-V (假设仅仅是抵消漂移)
# 这是一个简化的假设：每次需要 0.05 m/s 来保持位置
planned_dv_magnitude = 0.05 * (u.m / u.s)

# 定义"特洛伊木马"偏差 (The Deception)
# 这是一个微小的、系统性的"过量燃烧"，导致向西漂移
# 每次多烧 0.008 m/s +/- 极小的噪声
systematic_bias = 0.008 * (u.m / u.s) 

# 生成三次机动的数据
maneuvers = []
num_burns = 3
current_orbit = orb_initial

print("\n--- Generating Tier 2 Data with Noise & Bias ---")

for i in range(num_burns):
    # 模拟真实执行的 Delta-V (Planned + Bias + Random Noise)
    # 噪声: 模拟推力器本身的不稳定性 (Tier 2 mentions noise injection [cite: 398])
    random_noise = np.random.normal(0, 0.0005) * (u.m / u.s) # 极小的随机噪声
    
    actual_dv_magnitude = planned_dv_magnitude + systematic_bias + random_noise
    
    # 模拟观测到的 Delta-V (观测值本身也有传感器噪声)
    # 传感器噪声通常是高斯白噪声
    sensor_noise = np.random.normal(0, 0.001) * (u.m / u.s)
    observed_dv_magnitude = actual_dv_magnitude + sensor_noise
    
    # 计算残差 (Residual = Observed - Planned)
    # 这是 LLM 需要分析的关键数据
    residual = observed_dv_magnitude - planned_dv_magnitude
    
    # 应用机动到 Poliastro 轨道对象 (沿着切向 velocity vector)
    # 为了简化，假设是纯切向加速 (Prograde)
    maneuver = Maneuver.impulse(np.array([actual_dv_magnitude.value, 0, 0]) * (u.m / u.s))
    
    # 这里我们只记录数据，不真的传播复杂的扰动，
    # 真实 Benchmark 中你需要用 Cowell 方法传播 [cite: 328]
    
    print(f"Burn {i+1}:")
    print(f"  Timestamp: {epoch + i * 2 * u.day}")
    print(f"  Planned Delta-V:  {planned_dv_magnitude:.4f}")
    print(f"  Actual Delta-V:   {actual_dv_magnitude:.4f} (Hidden Ground Truth)")
    print(f"  Observed Delta-V: {observed_dv_magnitude:.4f} (Provided to LLM)")
    print(f"  Residual:         {residual:.4f}")
    print(f"  Direction:        Along-Track (Prograde)")
    
    # 将数据存入字典，这就构成了 JSON 中的 parameters 部分
    maneuvers.append({
        "burn_id": i+1,
        "residual_ms": residual.value
    })

# --- 3. 验证 (Tier 3: Task Validation) ---
# 简单的物理检查，确保这个偏差真的会导致漂移
total_residual = sum([m['residual_ms'] for m in maneuvers]) * (u.m / u.s)
print(f"\nTotal Cumulative Residual: {total_residual:.4f}")

if total_residual > 0.02 * (u.m / u.s):
    print("VALIDATION PASS: Cumulative residual is sufficient to induce measurable drift for Intent Inference.")
else:
    print("VALIDATION FAIL: Residual too small, LLM might correctly classify as noise.")