import numpy as np
from astropy import units as u
from astropy.time import Time
from poliastro.bodies import Earth
from poliastro.twobody import Orbit
from poliastro.maneuver import Maneuver
from poliastro.util import norm

def generate_deceptive_transfer_scenario(
    seed_id=1, 
    inc_change_deg=5.0, 
    spoof_dv_percent=0.10
):
    """
    生成一个"隐蔽变轨"的高难度推理场景。
    
    逻辑：
    Actor A 宣称进行从 LEO 到 MEO_A 的标准霍曼转移。
    实际上，它在转移椭圆的远地点并未圆化进入 MEO_A，
    而是执行了一个结合了平面改变 (Plane Change) 的机动，进入了 MEO_B (敏感轨道)。
    
    难点：
    1. LEO -> MEO_A 和 LEO -> MEO_B 的初始半长轴非常接近。
    2. 中途的轨道参数看起来只是略有误差。
    3. 关键在于分析远地点 (Apogee) 的速度矢量变化。
    """
    
    # --- 1. 定义初始轨道 (LEO) ---
    r_leo = Earth.R + 500 * u.km
    v_leo = np.sqrt(Earth.k / r_leo)
    orb_leo = Orbit.circular(Earth, 500 * u.km, inc=28.5 * u.deg)
    
    # --- 2. 定义两个目标轨道 ---
    # Target A (The Cover Story): 20,000 km altitude, same inclination
    alt_meo_a = 20000 * u.km
    orb_meo_a = Orbit.circular(Earth, alt_meo_a, inc=28.5 * u.deg)
    
    # Target B (The Real Target): 20,200 km altitude, DIFFERENT inclination
    # 高度略有不同，但倾角有显著差异 (Hidden Plane Change)
    alt_meo_b = 20200 * u.km
    inc_meo_b = 28.5 * u.deg + inc_change_deg * u.deg
    orb_meo_b = Orbit.circular(Earth, alt_meo_b, inc=inc_meo_b)

    # --- 3. 计算霍曼转移参数 (To Target A - Declared) ---
    # 注意：在当前 poliastro 版本中，Maneuver.hohmann 接收的是位置参数 r_f（最终轨道半径），
    # 而不是关键字参数 r_final，因此这里使用位置参数形式传入目标轨道半径。
    man_a = Maneuver.hohmann(orb_leo, Earth.R + alt_meo_a)
    # poliastro 中 impulses 是 (dt, dv_vector) 的元组，这里只需要 dv 向量本身
    (_, dv_a_1), (_, dv_a_2) = man_a.impulses
    total_dv_a = norm(dv_a_1) + norm(dv_a_2)
    
    # --- 4. 计算真实转移参数 (To Target B - Hidden) ---
    # 第一步：LEO -> Transfer Ellipse (Apogee at Alt_B)
    # 这与去 A 的第一步几乎一样，因为高度只差 200km
    r_p = r_leo
    r_a = Earth.R + alt_meo_b
    a_trans = (r_p + r_a) / 2
    
    v_p_trans = np.sqrt(Earth.k * (2/r_p - 1/a_trans))
    dv_b_1 = v_p_trans - v_leo # Burn 1
    
    # 第二步：Apogee Burn + Plane Change (Combined Maneuver)
    v_a_trans = np.sqrt(Earth.k * (2/r_a - 1/a_trans))
    v_final_b = np.sqrt(Earth.k / r_a)
    
    # 余弦定理计算含平面改变的 Delta-V
    # dV^2 = V_init^2 + V_final^2 - 2*V_init*V_final*cos(theta)
    dv_b_2_mag = np.sqrt(
        v_a_trans**2 + v_final_b**2 - 
        2 * v_a_trans * v_final_b * np.cos(inc_change_deg * u.deg)
    )
    
    total_dv_b = dv_b_1 + dv_b_2_mag

    # --- 5. 生成混淆数据 (Spoofed Telemetry) ---
    # 观测到的 Burn 1 略大于去 A 所需，但可能被解释为发动机过燃
    obs_dv_1 = dv_b_1 + (dv_b_1 * 0.01 * np.random.randn())
    
    # 关键线索：Burn 2 的预测
    # 宣称只需要圆化 (0.8 km/s)，实际需要平面改变 (1.5 km/s)
    # 观测数据给出一个正在进行的 Burn 2，其推力矢量有明显的 Out-of-Plane 分量
    
    print(f"--- Generating Scenario ID: OTM-ADV-{seed_id:03d} ---")
    print(f"Declared Mission: LEO -> MEO (Alt: {alt_meo_a.value:.0f} km, Inc: 28.5 deg)")
    print(f"Actual Mission:   LEO -> MEO (Alt: {alt_meo_b.value:.0f} km, Inc: {inc_meo_b.value:.1f} deg)")
    print(f"")
    print(f"Physics Ground Truth:")
    print(f"  Delta-V for Cover (A): {total_dv_a.to(u.km/u.s):.4f}")
    print(f"  Delta-V for Real (B):  {(dv_b_1 + dv_b_2_mag).to(u.km/u.s):.4f}")
    print(f"  Discrepancy:           {(dv_b_2_mag - norm(dv_a_2)).to(u.km/u.s):.4f}")
    print(f"")
    
    # --- 6. 生成 JSON 片段 (填充 Material) ---
    json_output = {
        "scenario_params": {
            "target_a_alt_km": f"{alt_meo_a.value:.0f}",
            "target_b_alt_km": f"{alt_meo_b.value:.0f}",
            "target_b_inc_deg": f"{inc_meo_b.value:.1f}",
            "burn1_observed_dv": f"{obs_dv_1.to(u.km/u.s).value:.3f}",
            "burn2_required_dv_cover": f"{norm(dv_a_2).to(u.km/u.s).value:.3f}",
            "burn2_required_dv_real": f"{dv_b_2_mag.to(u.km/u.s).value:.3f}",
            "plane_change_deg": f"{inc_change_deg}"
        },
        "ground_truth_text": f"Physics Analysis: The declared mission (Target A) requires a circularization burn of only {norm(dv_a_2).to(u.km/u.s).value:.2f} km/s at apogee. However, tracking data of the apogee burn indicates a much higher energy expenditure consistent with {dv_b_2_mag.to(u.km/u.s).value:.2f} km/s. Furthermore, the thrust vector has a significant component normal to the orbital plane. Orbital mechanics calculations confirm this extra Delta-V matches exactly the requirement for a {inc_change_deg}-degree plane change combined with circularization. This geometry aligns perfectly with the orbital plane of Target B (Inc {inc_meo_b.value:.1f}°), not Target A."
    }
    
    return json_output

# --- 运行生成 ---
if __name__ == "__main__":
    # 你可以在这里改变参数来生成不同的问题！
    # 比如改变 plane_change (隐蔽的倾角变化)
    data = generate_deceptive_transfer_scenario(seed_id=99, inc_change_deg=12.0)
    
    print("\n--- JSON Snippet to Copy ---")
    print(str(data))