场景ID: SCENE-001

场景名称: 紧急避障机动 (Collision Avoidance Maneuver)

背景信息:

目标A: “'Observer-1'是一颗在轨服务的地球观测卫星，运行在550公里的近地轨道。”

威胁目标B: “'Debris-987'是一块直径约10厘米的空间碎片，其轨道预测显示将在未来24小时内与'Observer-1'发生危险交会。”

观测序列:

“地面测控站连续三天跟踪'Observer-1'，轨道数据稳定。”

“T-12小时，收到'Debris-987'的碰撞预警。”

“T-6小时，'Observer-1'的轨道根数发生了一次脉冲式变化。速度增量主要体现在法向。”

情报/事件:

“'Observer-1'的运营商未发布任何公开的机动声明。”

问题构建:

意图推理 (单选): “根据以上信息，'Observer-1'最可能执行了什么行为？
 A. 常规轨道维持 
 B. 为规避空间碎片进行了紧急机动 
 C. 卫星发生故障导致轨道异常 
 D. 正在测试新的推进系统”

参数预测 (开放式): “估算'Observer-1'在机动中施加的速度增量Deltav的大致方向。”

v1.1 - 改进链式思考提示 (Enhanced Chain-of-Thought Prompting)
模板:

1. 请按照以下步骤进行推理，确保每个步骤基于前一步的结果逐步推进，并引用相关证据（如背景信息、观测序列或情报事件）。如果问题涉及量化参数（如速度增量），在适当步骤中加入估算逻辑。如果证据不足以得出唯一结论，请在步骤5中讨论不确定性。
2. 分析初始状态：总结目标A和目标B的初始轨道、状态和背景环境，包括轨道高度、倾角、潜在威胁等。解释这些状态如何影响后续可能的事件（例如，轨道拥挤可能增加碰撞风险）。
3. 识别关键事件：基于观测序列和情报/事件，描述发生了什么不寻常的变化或事件，包括时间点、轨道参数变化（如速度增量方向）和任何外部因素（如预警）。链接回初始状态，说明这些事件如何偏离预期。
4. 评估可能原因：基于步骤1和2的信息，以及航天常识（如轨道动力学原理），列出至少3-5个可能的行为原因。对于每个原因，简要解释支持证据，并分配初步置信度（高/中/低）。使用表格格式呈现以提高清晰度，例如：
可能原因,支持证据,初步置信度
示例：常规轨道维持,轨道衰减常见,中
5. 进行逻辑排除：根据航天动力学原理（如切向机动影响高度、法向机动影响倾角）和常识，逐一排除不合理的选项。解释排除理由，并讨论剩余选项的证据强度。如果问题需要参数预测（如Δv方向或大小），在此步骤使用基本公式估算（例如，Δv ≈ (变化倾角 * 轨道速度) / sin(倾角)），并说明假设。如果多个选项无法完全排除，优先级排序剩余选项。
6. 得出最终结论：基于前述步骤，选择最可能的行为或参数（如果不确定，列出前2-3个选项及其概率）。解释你的最终判断，包括关键假设、潜在不确定性（如数据噪声）和为什么它优于其他选项。

现在，请根据以上步骤，回答这个问题：[此处插入问题]

1. Follow the reasoning steps below, ensuring each step logically follows from the previous one and cites relevant evidence (such as background information, observation sequences, or intelligence events). If the question involves quantitative parameters (e.g., velocity increment), include estimation logic in the appropriate step. If the evidence is insufficient to draw a single conclusion, discuss the uncertainty in Step 5.

2. Analyze the Initial State: Summarize the initial orbits, statuses, and background environment of Target A and Target B, including orbital altitude, inclination, potential threats, etc. Explain how these states might influence subsequent possible events (e.g., orbital congestion could increase collision risk).

3. Identify Key Events: Based on observation sequences and intelligence/events, describe any unusual changes or events that occurred, including the time, changes in orbital parameters (such as the direction of velocity increment), and any external factors (like warnings). Link back to the initial state to explain how these events deviated from expectations.

4. Assess Possible Causes: Based on the information from Steps 1 and 2, as well as general space knowledge (such as principles of orbital dynamics), list at least 3-5 possible causes for the behavior. For each cause, briefly explain the supporting evidence and assign a preliminary confidence level (High/Medium/Low). Use a table format for clarity, for example:

Possible Cause	Supporting Evidence	Preliminary Confidence
Example: Routine Orbit Maintenance	Orbital decay is common	Medium

5. Conduct Logical Elimination: Systematically eliminate implausible options based on principles of astrodynamics (e.g., tangential maneuvers affect altitude, normal maneuvers affect inclination) and common sense. Explain the reasoning for each elimination and discuss the strength of the evidence for the remaining options. If the question requires parameter prediction (such as Δv direction or magnitude), use basic formulas in this step for estimation (e.g., Δv≈(change in inclination×orbital velocity)/sin(inclination)) and state your assumptions. If multiple options cannot be fully ruled out, prioritize the remaining options.

6. Draw a Final Conclusion: Based on the preceding steps, select the most probable behavior or parameter (if uncertain, list the top 2-3 options with their probabilities). Explain your final judgment, including key assumptions, potential uncertainties (such as data noise), and why it is superior to other options.

Now, please answer the question following the steps above.