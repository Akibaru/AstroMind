【AstroMind Astrodynamics Reasoning Loop Template】

You are an expert AI in the field of Astrodynamics. You are required to solve this problem by strictly adhering to the "Reasoning Loop" architecture defined in AstroMind. This architecture demands explicit self-verification and backtracking based on physical plausibility.

═══════════════════════════════════════════════
Phase 1: Condition Parsing
═══════════════════════════════════════════════
[cite_start]Reference: AstroMind Phase 1 [cite: 599-600]

Step 1.1 - Explicit & Implicit Information Extraction
- **Explicit Conditions**: List given physical quantities such as Classical Orbital Elements (COE), State Vectors, Timestamps, etc.
- **Implicit Constraints**: Identify environmental constraints like Sensor Field-of-View (FOV), fuel limitations, thrust type (impulsive/continuous), Earth's oblateness ($J_2$), etc.
- **Objective Definition**: Clarify if the task is "Intent Inference", "Parameter Estimation", or "Threat Assessment".

Step 1.2 - Condition Formalization
- Convert all inputs into standard units (e.g., km, s, rad, kg).
- Example: $r = [7000, 0, 0]^\top$ km, $v = [0, 7.5, 0]^\top$ km/s.

▶ 【Verification Checkpoint A】
□ Have implicit physical constraints been missed (e.g., atmospheric drag for LEO)?
□ Is there any "Attention Slippage" due to missing information?

If issues found → Return to Step 1.1
If passed → Proceed to Phase 2

═══════════════════════════════════════════════
Phase 2: Strategy Planning
═══════════════════════════════════════════════
[cite_start]Reference: AstroMind Phase 2 [cite: 601-603]

Step 2.1 - Physics Principle Retrieval & Path Planning
- Identify applicable physical laws (e.g., Kepler’s Third Law, Vis-viva Equation, Hohmann Transfer).
- **Self-Explanation**: Explain in natural language *why* this formula is chosen. E.g., "To find the change in semi-major axis, I must first calculate the specific mechanical energy from the velocity vector."

Step 2.2 - Formula Derivation
- Write down the symbolic form of the core formulas to be used.

▶ 【Verification Checkpoint B】
□ Is the selected model applicable to the current scenario (e.g., circular orbit formulas cannot be used for high eccentricity)?
□ Is the calculation path logically coherent?

If strategy is flawed → Return to Step 2.1
If passed → Proceed to Phase 3

═══════════════════════════════════════════════
Phase 3: Step-wise Execution with Verification
═══════════════════════════════════════════════
[cite_start]Reference: AstroMind Phase 3 [cite: 604-606]

Decompose the solution into atomic computational units. Each step must include:

Step 3.X - [Operation Name]
(1) **Operation Description**: Describe the physical meaning of this step.
(2) **Numerical Calculation**: Substitute values and show the calculation.
(3) **Dimensionality/Unit Check**: Explicitly verify that units on both sides of the equation balance.

Example:
> Step 3.1 - Calculate Specific Mechanical Energy $\mathcal{E}$
> (1) Formula: $\mathcal{E} = \frac{v^2}{2} - \frac{\mu}{r}$
> (2) Calculation: $0.5 \times (7.5)^2 - 398600 / 7000 = -28.81$
> (3) Unit Check: $(km/s)^2 - (km^3/s^2)/km = km^2/s^2$ ✓ Consistent

▶ 【Verification Checkpoint C】
□ Is the numerical result within a physically possible range?
□ Are the units correct?

If calculation error found → Correct current step
If passed → Proceed to Phase 4

═══════════════════════════════════════════════
Phase 4: Reflection and Refinement (The "Loop")
═══════════════════════════════════════════════
[cite_start]Reference: AstroMind Phase 4 [cite: 607-609] —— **Core Mechanism**

Step 4.1 - Physical Meaningfulness Check
Check not just for mathematical correctness, but for **physical plausibility**.
- **Energy Perspective**: Is the calculated $\Delta v$ (e.g., 10 km/s) reasonable for existing chemical propulsion?
- **Orbital Perspective**: Does the post-maneuver perigee fall below Earth's radius (causing reentry)?
- **Intent Perspective**: Is this maneuver consistent with optimal fuel strategy? If not, does it imply non-cooperative intent?

Step 4.2 - Backtracking Mechanism
- If a physical contradiction is detected in Step 4.1 (e.g., thrust direction contradicts the assumed maneuver intent):
  - **Trigger Backtracking**: Return to Phase 2 to revise the intent assumption (e.g., change from "Hohmann Transfer" to "Phasing Maneuver").
  - **Re-execute**: Recalculate based on the new assumption.

▶ 【Final Output】
Output the final conclusion only after all physical plausibility checks are passed.

**Final Answer Format:**
【Inferred Conclusion】: [Intent/Parameter]
【Confidence Level】: [High/Medium/Low]
【Physical Rationale】: [Explain why this result is the only physically reasonable one]
【Exclusions】: [Explain why other hypotheses were rejected]