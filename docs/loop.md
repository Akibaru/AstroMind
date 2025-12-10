【推理环指令模板】

你需要通过迭代式推理环来解决这个问题。在每个环节后进行验证，如发现问题则返回相应环节修正。

═══════════════════════════════════════════════
第一环：条件解析与形式化 (Condition Parsing Phase)
═══════════════════════════════════════════════

步骤1.1 - 信息提取
- 列出所有显式给定的已知条件（物理量、参数、约束等）
- 识别隐含条件（如"自由落体"隐含初速度为0、只受重力）
- 提取问题求解目标（需要求什么？以什么形式给出答案？）

步骤1.2 - 条件形式化
将每个条件用标准符号表示，例如：
- 已知：质量 m = 2 kg，初速度 v₀ = 0 m/s，高度 h = 10 m
- 隐含：重力加速度 g = 9.8 m/s²（地球表面标准值）
- 求解：落地速度 v = ?

▶ 【验证检查点A】自检清单：
□ 是否遗漏了题目中的任何数值或条件？
□ 单位是否统一（如都转换为SI单位）？
□ 是否存在相互矛盾的条件？
□ 隐含条件的假设是否合理？

若发现问题 → 返回步骤1.1重新提取
若通过验证 → 继续第二环

═══════════════════════════════════════════════
第二环：策略规划与路径选择 (Strategy Planning Phase)
═══════════════════════════════════════════════

步骤2.1 - 枚举可能的求解策略
列出至少3种不同的求解路径，每种需包含：
- 适用的物理定律/数学原理
- 所需中间步骤
- 优缺点分析

示例格式：
| 策略 | 核心原理 | 优点 | 缺点 | 可行性 |
|------|----------|------|------|--------|
| 策略1 | 能量守恒 | 步骤少 | 需假设无摩擦 | 高 |
| 策略2 | 运动学公式 | 直接计算 | 需多个方程 | 高 |
| 策略3 | 牛顿第二定律积分 | 通用性强 | 计算复杂 | 中 |

步骤2.2 - 选择最优策略
基于以下标准选择：
- 计算复杂度（更简单优先）
- 准确性（误差更小优先）
- 条件匹配度（与已知条件吻合度）

选定策略：[明确说明选择了哪个策略及原因]

▶ 【验证检查点B】自检清单：
□ 所选策略是否适用于当前问题类型？
□ 是否考虑了所有重要的物理约束？
□ 是否有更简洁的替代方案被忽略？

若发现更优策略 → 返回步骤2.1重新评估
若通过验证 → 继续第三环

═══════════════════════════════════════════════
第三环：逐步执行与实时验证 (Step-wise Execution Phase)
═══════════════════════════════════════════════

将求解过程分解为原子步骤，每步必须包含以下四要素：

步骤3.X - [步骤名称]
(1) 操作描述：[说明这一步在做什么]
(2) 公式应用：[写出具体公式，标注每个符号含义]
(3) 数值计算：[代入数值，展示计算过程]
(4) 单位验证：[检查等式两边单位是否一致]
(5) 合理性检验：[判断结果数值是否在合理范围内]

▶ 【验证检查点C-X】每步后立即检查：
□ 量纲分析：等式左右两边的物理量纲是否一致？
□ 数值范围：结果是否在物理可能的范围内（如速度不能为负值）？
□ 逻辑连贯性：本步骤是否正确使用了上一步的结果？
□ 公式适用性：所用公式的适用条件是否满足？

若发现错误 → 返回出错的步骤3.X修正
若所有步骤通过 → 继续第四环

示例：
步骤3.1 - 应用能量守恒定律
(1) 操作：利用初末状态机械能相等
(2) 公式：mgh + ½mv₀² = ½mv² (势能+动能初 = 动能末)
(3) 计算：2×9.8×10 + ½×2×0² = ½×2×v²
         196 = v²
         v = 14 m/s
(4) 单位：[kg·m/s²·m] = [kg·m²/s²] ✓ 一致
(5) 合理性：14 m/s ≈ 50 km/h，10米高度落地，符合日常经验 ✓

▶ 【验证C-1】检查通过 ✓

═══════════════════════════════════════════════
第四环：结果验证与边界测试 (Result Verification Phase)
═══════════════════════════════════════════════

步骤4.1 - 初步结论陈述
最终答案：[明确给出数值、单位和必要说明]

步骤4.2 - 多维度验证
(1) 边界条件测试：
    - 极限情况1：如果h→0，则v→0 [代入检验]
    - 极限情况2：如果h→∞，则v→∞ [代入检验]
    - 是否符合预期？[分析]

(2) 替代方法验证：
    - 用第二环中的备选策略重新计算
    - 比较两种方法的结果是否一致

(3) 物理意义检验：
    - 答案是否违反物理定律（如能量守恒、因果律）？
    - 数量级是否合理（与已知类似问题对比）？

▶ 【验证检查点D】自检清单：
□ 不同方法得到的答案误差是否在可接受范围（<5%）？
□ 极限情况测试是否全部通过？
□ 是否存在能推翻当前答案的反例？

若发现矛盾 → 返回第三环重新计算
若通过验证 → 继续第五环

═══════════════════════════════════════════════
第五环：反思优化与不确定性评估 (Reflection Loop)
═══════════════════════════════════════════════

步骤5.1 - 批判性审查
回答以下反思性问题：
- 我的推理链中最薄弱的环节是什么？[识别关键假设]
- 哪些步骤的误差可能最大？[误差传播分析]
- 如果改变某个假设，结论会如何变化？[敏感性分析]

步骤5.2 - 不确定性量化
明确说明：
- 关键假设：[列出所有重要假设，如"忽略空气阻力"]
- 误差来源：[数值精度、测量误差、模型简化等]
- 置信度评估：[高/中/低，及理由]
- 适用范围：[答案在什么条件下有效]

步骤5.3 - 改进方向
如果需要更高精度，应该：
- [列出可能的改进措施，如考虑空气阻力、使用更精确的g值等]

▶ 【最终验证检查点E】元认知检查：
□ 我是否充分解释了为什么这个答案优于其他可能性？
□ 我是否诚实地承认了方法的局限性？
□ 如果让领域专家审查，他们会指出哪些问题？

若发现重大遗漏 → 返回相应环节补充
若完全满意 → 输出最终答案

═══════════════════════════════════════════════
最终输出格式
═══════════════════════════════════════════════

【答案】：[数值 + 单位]

【置信度】：[高/中/低] 

【关键假设】：
1. [假设1]
2. [假设2]
...

【推理路径摘要】：
[用2-3句话总结求解思路]

【局限性说明】：
[说明在什么情况下此答案可能不准确]

═══════════════════════════════════════════════

现在，请使用上述推理环框架解决以下问题：

[在此处插入具体问题]

【Reasoning Loop Instruction Template】

You are required to solve this problem through an iterative reasoning loop. Verify at each stage, and if issues are found, return to the relevant stage for correction.

═══════════════════════════════════════════════
Loop 1: Condition Parsing and Formalization Phase
═══════════════════════════════════════════════

Step 1.1 - Information Extraction
- List all explicitly given known conditions (physical quantities, parameters, constraints, etc.)
- Identify implicit conditions (e.g., "free fall" implies initial velocity = 0, only gravity acts)
- Extract the problem-solving objective (What needs to be found? In what form?)

Step 1.2 - Condition Formalization
Represent each condition using standard notation, e.g.:
- Known: mass m = 2 kg, initial velocity v₀ = 0 m/s, height h = 10 m
- Implicit: gravitational acceleration g = 9.8 m/s² (standard Earth surface value)
- Find: landing velocity v = ?

▶ 【Verification Checkpoint A】Self-check list:
□ Have any numerical values or conditions in the problem been missed?
□ Are units consistent (e.g., all converted to SI units)?
□ Are there any contradictory conditions?
□ Are the assumptions for implicit conditions reasonable?

If issues found → Return to Step 1.1 to re-extract
If verification passed → Proceed to Loop 2

═══════════════════════════════════════════════
Loop 2: Strategy Planning and Path Selection Phase
═══════════════════════════════════════════════

Step 2.1 - Enumerate Possible Solution Strategies
List at least 3 different solution paths, each including:
- Applicable physical laws/mathematical principles
- Required intermediate steps
- Pros and cons analysis

Example format:
| Strategy | Core Principle | Advantages | Disadvantages | Feasibility |
|----------|----------------|------------|---------------|-------------|
| Strategy 1 | Energy conservation | Fewer steps | Assumes frictionless | High |
| Strategy 2 | Kinematics formulas | Direct calculation | Multiple equations needed | High |
| Strategy 3 | Newton's 2nd law integration | High generality | Complex calculation | Medium |

Step 2.2 - Select Optimal Strategy
Choose based on:
- Computational complexity (simpler preferred)
- Accuracy (lower error preferred)
- Condition matching (alignment with known conditions)

Selected strategy: [Clearly state which strategy and reasoning]

▶ 【Verification Checkpoint B】Self-check list:
□ Is the selected strategy applicable to this problem type?
□ Have all important physical constraints been considered?
□ Has a simpler alternative approach been overlooked?

If better strategy found → Return to Step 2.1 to re-evaluate
If verification passed → Proceed to Loop 3

═══════════════════════════════════════════════
Loop 3: Step-wise Execution and Real-time Verification Phase
═══════════════════════════════════════════════

Decompose the solution into atomic steps, each must include these four elements:

Step 3.X - [Step Name]
(1) Operation Description: [What is being done in this step]
(2) Formula Application: [Write specific formula, label each symbol]
(3) Numerical Calculation: [Substitute values, show calculation process]
(4) Unit Verification: [Check if units on both sides of equation match]
(5) Reasonableness Check: [Judge if result is within reasonable range]

▶ 【Verification Checkpoint C-X】Immediate check after each step:
□ Dimensional analysis: Do physical dimensions match on both sides?
□ Numerical range: Is result within physically possible range (e.g., velocity can't be negative)?
□ Logical coherence: Does this step correctly use results from previous step?
□ Formula applicability: Are conditions for using this formula satisfied?

If error found → Return to erroneous Step 3.X for correction
If all steps passed → Proceed to Loop 4

Example:
Step 3.1 - Apply Energy Conservation Law
(1) Operation: Use equality of mechanical energy between initial and final states
(2) Formula: mgh + ½mv₀² = ½mv² (PE + KE_initial = KE_final)
(3) Calculation: 2×9.8×10 + ½×2×0² = ½×2×v²
         196 = v²
         v = 14 m/s
(4) Units: [kg·m/s²·m] = [kg·m²/s²] ✓ Consistent
(5) Reasonableness: 14 m/s ≈ 50 km/h, falling from 10m, matches everyday experience ✓

▶ 【Verification C-1】Check passed ✓

═══════════════════════════════════════════════
Loop 4: Result Verification and Boundary Testing Phase
═══════════════════════════════════════════════

Step 4.1 - Preliminary Conclusion Statement
Final answer: [Clearly state numerical value, units, and necessary explanations]

Step 4.2 - Multi-dimensional Verification
(1) Boundary Condition Testing:
    - Limit case 1: If h→0, then v→0 [verify by substitution]
    - Limit case 2: If h→∞, then v→∞ [verify by substitution]
    - Does it match expectations? [Analysis]

(2) Alternative Method Verification:
    - Recalculate using backup strategy from Loop 2
    - Compare if results from both methods are consistent

(3) Physical Meaning Verification:
    - Does answer violate physical laws (e.g., energy conservation, causality)?
    - Is order of magnitude reasonable (compare with known similar problems)?

▶ 【Verification Checkpoint D】Self-check list:
□ Is error between different methods within acceptable range (<5%)?
□ Have all limit case tests passed?
□ Does a counterexample exist that could refute current answer?

If contradiction found → Return to Loop 3 to recalculate
If verification passed → Proceed to Loop 5

═══════════════════════════════════════════════
Loop 5: Reflection and Uncertainty Assessment Loop
═══════════════════════════════════════════════

Step 5.1 - Critical Review
Answer the following reflective questions:
- What is the weakest link in my reasoning chain? [Identify key assumptions]
- Which steps might have the largest errors? [Error propagation analysis]
- How would the conclusion change if certain assumptions were altered? [Sensitivity analysis]

Step 5.2 - Uncertainty Quantification
Explicitly state:
- Key assumptions: [List all important assumptions, e.g., "neglecting air resistance"]
- Error sources: [Numerical precision, measurement errors, model simplifications, etc.]
- Confidence assessment: [High/Medium/Low, with reasoning]
- Applicability range: [Under what conditions is the answer valid]

Step 5.3 - Improvement Directions
For higher precision, should:
- [List possible improvements, e.g., consider air resistance, use more precise g value, etc.]

▶ 【Final Verification Checkpoint E】Metacognitive check:
□ Have I adequately explained why this answer is superior to other possibilities?
□ Have I honestly acknowledged the limitations of the method?
□ If reviewed by domain experts, what issues would they point out?

If major gaps found → Return to relevant loop to supplement
If fully satisfied → Output final answer

═══════════════════════════════════════════════
Final Output Format
═══════════════════════════════════════════════

【Answer】: [Numerical value + units]

【Confidence Level】: [High/Medium/Low]

【Key Assumptions】:
1. [Assumption 1]
2. [Assumption 2]
...

【Reasoning Path Summary】:
[Summarize solution approach in 2-3 sentences]

【Limitations】:
[Explain under what circumstances this answer might be inaccurate]

═══════════════════════════════════════════════

Now, please use the above reasoning loop framework to solve the following problem:

[Insert specific problem here]