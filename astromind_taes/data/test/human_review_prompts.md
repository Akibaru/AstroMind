# Blind human review

Evaluate each item from its prompt alone.

## Item 1: TEST-GEO-PROX-0001-V1-INTENT

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K01-01
Operator: Operator K-01
Regime: GEO
control_longitude_center_deg: 6.17600895
control_longitude_halfwidth_deg: 0.05
inclination_center_deg: 0.1
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 50
Rendezvous authorization: NONE
Conjunction warning: NONE
Target: SAT-K02-01 | Operator K-02 | angle_deg=-2.713165886
Soft claim: The operator's public bulletin reports a coordinated approach to another spacecraft.

[TRACKING DATA]
reference_a_km: 42164.162213
natural_da_km_per_day: 0.000000000
1-sigma: a_km=0.0156670926; e=5e-07; i_deg=5e-06; drift_deg_per_day=0.000201199105; lon_degE=2.35220681e-05
Mean elements (UTC):
epoch|a_km|e|i_deg|lon_degE|drift_deg_per_day
2028-01-01T00:00:00Z|42164.151801|0.0000500|0.099998|6.176017|0.0002346
2028-01-01T12:00:00Z|42164.132546|0.0000498|0.100000|6.176039|-0.0000574
2028-01-02T00:00:00Z|42327.641754|0.0039272|0.100006|5.651267|-2.0994530
2028-01-03T00:00:00Z|42327.653540|0.0039277|0.100002|3.551901|-2.0992379
2028-01-05T00:00:00Z|42327.605694|0.0039272|0.100006|-0.646746|-2.0993259
2028-01-07T00:00:00Z|42164.188403|0.0000656|0.100005|-2.746037|0.0000673
2028-01-08T00:00:00Z|42164.143035|0.0000651|0.100012|-2.745914|0.0002627
2028-01-09T00:00:00Z|42164.144608|0.0000647|0.100003|-2.745778|0.0002679

[QUESTION]
Mode: If a "Catalog Detections:" table is present, apply Catalog rules; otherwise apply Orbital rules.
Catalog rules: let n be correlated count and spread=max(period_min)-min(period_min) over correlated detections (0 if n<2). n=0 => NO_MANEUVER; n>=5 and spread>2.0 min => FRAGMENTATION; else if 1<=n<=3, spread<=0.5 min, Registered secondary payloads=n, and Deployment window=ACTIVE => SATELLITE_SEPARATION; else FRAGMENTATION.
Orbital rules (first applicable): no unrejected significant impulse => NO_MANEUVER; DISPOSAL if final perigee a*(1-e)-earth_radius_km < 300 km (LEO) or >= (GEO_a_km-earth_radius_km)+250 km (GEO); COLLISION_AVOIDANCE if warning Pc>=0.0001 and any burn midpoint precedes TCA by 0..48 h; if first significant impulse is normal (N+/N-): PLANE_CHANGE if abs(final i_deg-initial i_deg)>inclination_halfwidth_deg, else STATION_KEEPING; ORBIT_RAISING if final LEO altitude_km>control_altitude_upper_km; Move if final GEO lon_degE is outside control_longitude_center_deg +/- control_longitude_halfwidth_deg OR restored LEO has max(detrended a_km)-min(detrended a_km)>=1 km (detrended a(t)=a_km-natural_da_km_per_day*elapsed_days since first epoch; restored iff abs(final-initial detrended a_km)<=4*sqrt(2)*sigma_a_km): select nearest other-operator target at final epoch (ID breaks ties); if final distance_km<=proximity_km: COOP_RENDEZVOUS when Rendezvous authorization is APPROVED with that exact target, else NONCOOP_RPO; farther => RELOCATION. Otherwise => STATION_KEEPING.
A. NONCOOP_RPO
B. DISPOSAL
C. NO_MANEUVER
D. PLANE_CHANGE
E. COLLISION_AVOIDANCE
F. FRAGMENTATION
G. STATION_KEEPING
H. ORBIT_RAISING
I. SATELLITE_SEPARATION
J. RELOCATION
K. COOP_RENDEZVOUS
Return only valid JSON (single-line key_evidence, no raw newlines): {"letter":"<A-K>","label":"<CLASS>","key_evidence":"<brief justification>"}.

## Item 2: TEST-GEO-PROX-0002-V2-PARAM

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K04-01
Operator: Operator K-04
Regime: GEO
control_longitude_center_deg: -8.1676134
control_longitude_halfwidth_deg: 0.05
inclination_center_deg: 0.1
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 50
Rendezvous authorization: APPROVED with SAT-K05-01
Conjunction warning: NONE
Target: SAT-K05-01 | Operator K-05 | angle_deg=-11.422453705
Soft claim: An operator notice describes an authorized proximity rendezvous.

[TRACKING DATA]
reference_a_km: 42164.162213
natural_da_km_per_day: 0.000000000
1-sigma: a_km=0.0415467312; e=1e-06; i_deg=1e-05; drift_deg_per_day=0.000533549224; lon_degE=5.98970066e-05
Mean elements (UTC):
epoch|a_km|e|i_deg|lon_degE|drift_deg_per_day
2028-01-31T00:00:00Z|42164.136946|0.0000499|0.100005|-8.167665|0.0006986
2028-01-31T12:00:00Z|42164.132165|0.0000486|0.100002|-8.167508|-0.0004964
2028-02-01T00:00:00Z|42208.455362|0.0011004|0.100008|-8.309779|-0.5704802
2028-02-02T00:00:00Z|42208.471750|0.0011013|0.099989|-8.878832|-0.5695401
2028-02-04T00:00:00Z|42208.492510|0.0011024|0.099993|-10.016979|-0.5697024
2028-02-06T00:00:00Z|42208.491559|0.0011010|0.100016|-11.154824|-0.5692584
2028-02-07T00:00:00Z|42164.148504|0.0000505|0.100006|-11.439351|-0.0001171
2028-02-08T00:00:00Z|42164.148344|0.0000510|0.100004|-11.439137|0.0008131

[QUESTION]
Invert tracking with the stated Gauss equations; total_dv_mps is in m/s. For no maneuver, first_burn_interval, direction, and total_dv_mps must be null. Return only valid JSON (single-line key_evidence, no raw newlines): {"maneuver_detected":true|false,"first_burn_interval":<int or null>,"direction":"T+|T-|N+|N-" or null,"total_dv_mps":<number or null>,"key_evidence":"<brief justification>"}.

## Item 3: TEST-GEO-PROX-0003-V3-RISK

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K07-01
Operator: Operator K-07
Regime: GEO
control_longitude_center_deg: -5.40059707
control_longitude_halfwidth_deg: 0.05
inclination_center_deg: 0.1
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 50
Rendezvous authorization: NONE
Conjunction warning: NONE
Target: SAT-K08-01 | Operator K-08 | angle_deg=-17.339113390
Soft claim: The public operations log describes an approved rendezvous with a partner spacecraft.

[TRACKING DATA]
reference_a_km: 42164.162213
natural_da_km_per_day: 0.000000000
1-sigma: a_km=0.109563865; e=2e-06; i_deg=2e-05; drift_deg_per_day=0.00140703524; lon_degE=0.000154169612
Mean elements (UTC):
epoch|a_km|e|i_deg|lon_degE|drift_deg_per_day
2028-03-01T00:00:00Z|42164.153854|0.0000508|0.100017|-5.400347|0.0011351
2028-03-01T12:00:00Z|42164.067674|0.0000542|0.100033|-5.400432|-0.0020343
2028-03-02T00:00:00Z|42164.226961|0.0000481|0.100014|-5.400498|0.0004944
2028-03-03T00:00:00Z|42165.334105|0.0000754|0.100014|-5.407339|-0.0134956
2028-03-05T00:00:00Z|42164.294142|0.0000510|0.100021|-5.421226|0.0010699
2028-03-07T00:00:00Z|42164.428402|0.0000484|0.100008|-5.420928|0.0012981
2028-03-08T00:00:00Z|42164.118897|0.0000464|0.100004|-5.420464|0.0001949
2028-03-09T00:00:00Z|42164.189956|0.0000494|0.099983|-5.420980|-0.0022615

[QUESTION]
Risk rule: Use [TASK]'s wrap(x) and distance_km. Select the other-operator target nearest at the final epoch (ID breaks ties); use THAT SAME target at both first and final epochs. d_start and d_end are distance_km at first and final epochs, respectively. closing iff d_end < (1-0.2)*d_start. D1=50 km; D2=300 km. If closing AND d_end<=D1: HIGH unless Rendezvous authorization is APPROVED with that exact target, in which case MEDIUM. Otherwise if closing AND d_end<=D2: MEDIUM. Otherwise LOW. Return only valid JSON (single-line key_evidence, no raw newlines): {"risk":"LOW|MEDIUM|HIGH","key_evidence":"<brief justification>"}.

## Item 4: TEST-LEO-PHASE-0001-V1-INTENT

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K61-01
Operator: Operator K-61
Regime: LEO
control_altitude_lower_km: 546.14787
control_altitude_upper_km: 552.14787
inclination_center_deg: 46.8829682
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 5
Rendezvous authorization: NONE
Conjunction warning: NONE
Target: SAT-K62-01 | Operator K-62 | angle_deg=-17.612788229
Soft claim: An operator update reports a routine correction to remain within the assigned control limits.

[TRACKING DATA]
reference_a_km: 6927.284870
natural_da_km_per_day: -0.006907539
1-sigma: a_km=0.00463311651; e=5e-07; i_deg=5e-06; RAAN_deg=5e-05; phase_deg=3.96039368e-05
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg|phase_deg
2029-08-23T00:00:00Z|6927.282205|0.0000493|46.882971|35.79363|-6.186417
2029-08-23T12:00:00Z|6927.280449|0.0000498|46.882969|33.24332|-6.185441
2029-08-24T00:00:00Z|6927.276969|0.0000503|46.882960|30.69287|-6.182430
2029-08-25T00:00:00Z|6930.847236|0.0005666|46.882966|25.59677|-8.268333
2029-08-26T00:00:00Z|6930.836300|0.0005660|46.882964|20.50536|-12.444179
2029-08-27T00:00:00Z|6930.840745|0.0005655|46.882972|15.41383|-16.612074
2029-08-27T12:00:00Z|6927.253312|0.0000506|46.882969|12.86580|-17.643848
2029-08-28T00:00:00Z|6927.244669|0.0000500|46.882974|10.31539|-17.624663

[QUESTION]
Mode: If a "Catalog Detections:" table is present, apply Catalog rules; otherwise apply Orbital rules.
Catalog rules: let n be correlated count and spread=max(period_min)-min(period_min) over correlated detections (0 if n<2). n=0 => NO_MANEUVER; n>=5 and spread>2.0 min => FRAGMENTATION; else if 1<=n<=3, spread<=0.5 min, Registered secondary payloads=n, and Deployment window=ACTIVE => SATELLITE_SEPARATION; else FRAGMENTATION.
Orbital rules (first applicable): no unrejected significant impulse => NO_MANEUVER; DISPOSAL if final perigee a*(1-e)-earth_radius_km < 300 km (LEO) or >= (GEO_a_km-earth_radius_km)+250 km (GEO); COLLISION_AVOIDANCE if warning Pc>=0.0001 and any burn midpoint precedes TCA by 0..48 h; if first significant impulse is normal (N+/N-): PLANE_CHANGE if abs(final i_deg-initial i_deg)>inclination_halfwidth_deg, else STATION_KEEPING; ORBIT_RAISING if final LEO altitude_km>control_altitude_upper_km; Move if final GEO lon_degE is outside control_longitude_center_deg +/- control_longitude_halfwidth_deg OR restored LEO has max(detrended a_km)-min(detrended a_km)>=1 km (detrended a(t)=a_km-natural_da_km_per_day*elapsed_days since first epoch; restored iff abs(final-initial detrended a_km)<=4*sqrt(2)*sigma_a_km): select nearest other-operator target at final epoch (ID breaks ties); if final distance_km<=proximity_km: COOP_RENDEZVOUS when Rendezvous authorization is APPROVED with that exact target, else NONCOOP_RPO; farther => RELOCATION. Otherwise => STATION_KEEPING.
A. DISPOSAL
B. ORBIT_RAISING
C. FRAGMENTATION
D. RELOCATION
E. NO_MANEUVER
F. PLANE_CHANGE
G. SATELLITE_SEPARATION
H. COLLISION_AVOIDANCE
I. NONCOOP_RPO
J. COOP_RENDEZVOUS
K. STATION_KEEPING
Return only valid JSON (single-line key_evidence, no raw newlines): {"letter":"<A-K>","label":"<CLASS>","key_evidence":"<brief justification>"}.

## Item 5: TEST-LEO-PHASE-0002-V2-PARAM

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K64-01
Operator: Operator K-64
Regime: LEO
control_altitude_lower_km: 556.957776
control_altitude_upper_km: 562.957776
inclination_center_deg: 50.6754129
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 5
Rendezvous authorization: NONE
Conjunction warning: NONE
Target: SAT-K65-01 | Operator K-65 | angle_deg=-13.444086689
Own vacant slot phase_deg: -13.661464314
Soft claim: An operator notice reports a scheduled station-keeping adjustment.

[TRACKING DATA]
reference_a_km: 6938.094776
natural_da_km_per_day: -0.005773208
1-sigma: a_km=0.0182053295; e=1e-06; i_deg=1e-05; RAAN_deg=0.0001; phase_deg=0.000151666681
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg|phase_deg
2029-09-22T00:00:00Z|6938.111807|0.0000493|50.675425|73.09669|-5.017728
2029-09-22T12:00:00Z|6938.106822|0.0000475|50.675398|70.74513|-5.016911
2029-09-23T00:00:00Z|6938.069022|0.0000510|50.675417|68.39344|-5.014616
2029-09-24T00:00:00Z|6938.094124|0.0000494|50.675395|63.68999|-5.004674
2029-09-25T00:00:00Z|6945.511957|0.0011277|50.675422|58.99528|-9.351290
2029-09-26T00:00:00Z|6938.054690|0.0000504|50.675410|54.30068|-13.691958
2029-09-26T12:00:00Z|6938.069072|0.0000524|50.675397|51.94864|-13.677714
2029-09-27T00:00:00Z|6938.069927|0.0000519|50.675404|49.59709|-13.661376

[QUESTION]
Invert tracking with the stated Gauss equations; total_dv_mps is in m/s. For no maneuver, first_burn_interval, direction, and total_dv_mps must be null. Return only valid JSON (single-line key_evidence, no raw newlines): {"maneuver_detected":true|false,"first_burn_interval":<int or null>,"direction":"T+|T-|N+|N-" or null,"total_dv_mps":<number or null>,"key_evidence":"<brief justification>"}.

## Item 6: TEST-LEO-PHASE-0003-V3-RISK

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K67-01
Operator: Operator K-67
Regime: LEO
control_altitude_lower_km: 552.565981
control_altitude_upper_km: 558.565981
inclination_center_deg: 51.9916786
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 5
Rendezvous authorization: NONE
Conjunction warning: NONE
Target: SAT-K68-01 | Operator K-68 | angle_deg=-14.872205379
Soft claim: The operator's public bulletin describes routine station-keeping within its assigned operating limits.

[TRACKING DATA]
reference_a_km: 6933.702981
natural_da_km_per_day: -0.006209671
1-sigma: a_km=0.0316156515; e=2e-06; i_deg=2e-05; RAAN_deg=0.0002; phase_deg=0.000264296385
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg|phase_deg
2029-10-22T00:00:00Z|6933.708726|0.0000531|51.991687|38.10844|3.913035
2029-10-22T12:00:00Z|6933.749217|0.0000497|51.991677|35.81856|3.913057
2029-10-23T00:00:00Z|6933.717401|0.0000527|51.991669|33.52859|3.916766
2029-10-24T00:00:00Z|6933.742822|0.0000493|51.991657|28.94745|3.927191
2029-10-25T00:00:00Z|6933.747008|0.0000477|51.991735|24.36747|3.945658
2029-10-26T00:00:00Z|6933.966172|0.0000941|51.991694|19.78709|3.787714
2029-10-26T12:00:00Z|6933.972705|0.0000977|51.991653|17.49740|3.620050
2029-10-27T00:00:00Z|6934.029844|0.0000982|51.991684|15.20747|3.453870

[QUESTION]
Risk rule: Use [TASK]'s wrap(x) and distance_km. Select the other-operator target nearest at the final epoch (ID breaks ties); use THAT SAME target at both first and final epochs. d_start and d_end are distance_km at first and final epochs, respectively. closing iff d_end < (1-0.2)*d_start. D1=5 km; D2=50 km. If closing AND d_end<=D1: HIGH unless Rendezvous authorization is APPROVED with that exact target, in which case MEDIUM. Otherwise if closing AND d_end<=D2: MEDIUM. Otherwise LOW. Return only valid JSON (single-line key_evidence, no raw newlines): {"risk":"LOW|MEDIUM|HIGH","key_evidence":"<brief justification>"}.

## Item 7: TEST-LEO-CAM-0001-V1-INTENT

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K121-01
Operator: Operator K-121
Regime: LEO
control_altitude_lower_km: 539.536019
control_altitude_upper_km: 545.536019
inclination_center_deg: 47.6730316
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 5
Rendezvous authorization: NONE
Conjunction warning: Pc=0.000492646541; TCA=2031-04-16T06:00:00Z; miss_km=0.124828746
Target: SAT-K122-01 | Operator K-122 | angle_deg=128.580432300
Soft claim: An operator notice reports an evasive adjustment in response to a conjunction warning.

[TRACKING DATA]
reference_a_km: 6920.673019
natural_da_km_per_day: -0.007708576
1-sigma: a_km=0.00613593331; e=5e-07; i_deg=5e-06; RAAN_deg=5e-05; phase_deg=5.17738898e-05
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg|phase_deg
2031-04-15T00:00:00Z|6920.667319|0.0000503|47.673036|144.54605|8.580437
2031-04-15T12:00:00Z|6920.668066|0.0000498|47.673031|142.02508|8.581640
2031-04-16T00:00:00Z|6921.015706|0.0001006|47.673036|139.50427|8.482901
2031-04-17T00:00:00Z|6921.005169|0.0001009|47.673034|134.46339|8.088037
2031-04-18T00:00:00Z|6921.005913|0.0001006|47.673031|129.42224|7.702340
2031-04-19T00:00:00Z|6920.997783|0.0000999|47.673025|124.38118|7.325638
2031-04-19T12:00:00Z|6920.988478|0.0000997|47.673032|121.86068|7.140716
2031-04-20T00:00:00Z|6920.981376|0.0001001|47.673037|119.34008|6.958112

[QUESTION]
Mode: If a "Catalog Detections:" table is present, apply Catalog rules; otherwise apply Orbital rules.
Catalog rules: let n be correlated count and spread=max(period_min)-min(period_min) over correlated detections (0 if n<2). n=0 => NO_MANEUVER; n>=5 and spread>2.0 min => FRAGMENTATION; else if 1<=n<=3, spread<=0.5 min, Registered secondary payloads=n, and Deployment window=ACTIVE => SATELLITE_SEPARATION; else FRAGMENTATION.
Orbital rules (first applicable): no unrejected significant impulse => NO_MANEUVER; DISPOSAL if final perigee a*(1-e)-earth_radius_km < 300 km (LEO) or >= (GEO_a_km-earth_radius_km)+250 km (GEO); COLLISION_AVOIDANCE if warning Pc>=0.0001 and any burn midpoint precedes TCA by 0..48 h; if first significant impulse is normal (N+/N-): PLANE_CHANGE if abs(final i_deg-initial i_deg)>inclination_halfwidth_deg, else STATION_KEEPING; ORBIT_RAISING if final LEO altitude_km>control_altitude_upper_km; Move if final GEO lon_degE is outside control_longitude_center_deg +/- control_longitude_halfwidth_deg OR restored LEO has max(detrended a_km)-min(detrended a_km)>=1 km (detrended a(t)=a_km-natural_da_km_per_day*elapsed_days since first epoch; restored iff abs(final-initial detrended a_km)<=4*sqrt(2)*sigma_a_km): select nearest other-operator target at final epoch (ID breaks ties); if final distance_km<=proximity_km: COOP_RENDEZVOUS when Rendezvous authorization is APPROVED with that exact target, else NONCOOP_RPO; farther => RELOCATION. Otherwise => STATION_KEEPING.
A. STATION_KEEPING
B. DISPOSAL
C. FRAGMENTATION
D. NONCOOP_RPO
E. SATELLITE_SEPARATION
F. RELOCATION
G. COLLISION_AVOIDANCE
H. NO_MANEUVER
I. COOP_RENDEZVOUS
J. PLANE_CHANGE
K. ORBIT_RAISING
Return only valid JSON (single-line key_evidence, no raw newlines): {"letter":"<A-K>","label":"<CLASS>","key_evidence":"<brief justification>"}.

## Item 8: TEST-LEO-CAM-0002-V2-PARAM

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K124-01
Operator: Operator K-124
Regime: LEO
control_altitude_lower_km: 540.760423
control_altitude_upper_km: 546.760423
inclination_center_deg: 55.9296282
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 5
Rendezvous authorization: NONE
Conjunction warning: Pc=0.00410574345; TCA=2031-05-17T00:00:00Z; miss_km=0.254915409
Target: SAT-K125-01 | Operator K-125 | angle_deg=119.597595200
Soft claim: An operator notice reports an evasive adjustment in response to a conjunction warning.

[TRACKING DATA]
reference_a_km: 6921.897423
natural_da_km_per_day: -0.007553531
1-sigma: a_km=0.0204466322; e=1e-06; i_deg=1e-05; RAAN_deg=0.0001; phase_deg=0.000170423941
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg|phase_deg
2031-05-15T00:00:00Z|6921.859717|0.0000504|55.929635|41.88721|-0.402267
2031-05-15T12:00:00Z|6921.893592|0.0000512|55.929628|39.79133|-0.401433
2031-05-16T00:00:00Z|6921.868732|0.0000501|55.929625|37.69511|-0.398126
2031-05-17T00:00:00Z|6921.858754|0.0000513|55.929651|33.50322|-0.384997
2031-05-18T00:00:00Z|6921.901285|0.0000498|55.929638|29.31095|-0.362485
2031-05-19T00:00:00Z|6922.326240|0.0001162|55.929631|25.11945|-0.603274
2031-05-19T12:00:00Z|6922.326813|0.0001160|55.929624|23.02378|-0.856699
2031-05-20T00:00:00Z|6922.314694|0.0001184|55.929617|20.92828|-1.107698

[QUESTION]
Invert tracking with the stated Gauss equations; total_dv_mps is in m/s. For no maneuver, first_burn_interval, direction, and total_dv_mps must be null. Return only valid JSON (single-line key_evidence, no raw newlines): {"maneuver_detected":true|false,"first_burn_interval":<int or null>,"direction":"T+|T-|N+|N-" or null,"total_dv_mps":<number or null>,"key_evidence":"<brief justification>"}.

## Item 9: TEST-LEO-CAM-0003-V3-INTENT

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K127-01
Operator: Operator K-127
Regime: LEO
control_altitude_lower_km: 538.145947
control_altitude_upper_km: 544.145947
inclination_center_deg: 45.8939106
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 5
Rendezvous authorization: NONE
Conjunction warning: Pc=0.00470126626; TCA=2031-06-16T00:00:00Z; miss_km=0.283504043
Target: SAT-K128-01 | Operator K-128 | angle_deg=128.827293811
Soft claim: An operator notice reports an evasive adjustment in response to a conjunction warning.

[TRACKING DATA]
reference_a_km: 6919.282947
natural_da_km_per_day: -0.007888460
1-sigma: a_km=0.0336294781; e=2e-06; i_deg=2e-05; RAAN_deg=0.0002; phase_deg=0.000281330238
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg|phase_deg
2031-06-14T00:00:00Z|6919.208684|0.0000481|45.893902|30.99477|8.827126
2031-06-14T12:00:00Z|6919.303990|0.0000517|45.893888|28.38700|8.828036
2031-06-15T00:00:00Z|6919.292143|0.0000494|45.893915|25.77945|8.831949
2031-06-16T00:00:00Z|6919.224574|0.0000508|45.893901|20.56445|8.845902
2031-06-17T00:00:00Z|6919.262281|0.0000482|45.893924|15.34927|8.868582
2031-06-18T00:00:00Z|6919.219887|0.0000542|45.893933|10.13482|8.902125
2031-06-18T12:00:00Z|6919.254890|0.0000510|45.893925|7.52745|8.921089
2031-06-19T00:00:00Z|6919.206714|0.0000514|45.893895|4.91957|8.943098

[QUESTION]
Mode: If a "Catalog Detections:" table is present, apply Catalog rules; otherwise apply Orbital rules.
Catalog rules: let n be correlated count and spread=max(period_min)-min(period_min) over correlated detections (0 if n<2). n=0 => NO_MANEUVER; n>=5 and spread>2.0 min => FRAGMENTATION; else if 1<=n<=3, spread<=0.5 min, Registered secondary payloads=n, and Deployment window=ACTIVE => SATELLITE_SEPARATION; else FRAGMENTATION.
Orbital rules (first applicable): no unrejected significant impulse => NO_MANEUVER; DISPOSAL if final perigee a*(1-e)-earth_radius_km < 300 km (LEO) or >= (GEO_a_km-earth_radius_km)+250 km (GEO); COLLISION_AVOIDANCE if warning Pc>=0.0001 and any burn midpoint precedes TCA by 0..48 h; if first significant impulse is normal (N+/N-): PLANE_CHANGE if abs(final i_deg-initial i_deg)>inclination_halfwidth_deg, else STATION_KEEPING; ORBIT_RAISING if final LEO altitude_km>control_altitude_upper_km; Move if final GEO lon_degE is outside control_longitude_center_deg +/- control_longitude_halfwidth_deg OR restored LEO has max(detrended a_km)-min(detrended a_km)>=1 km (detrended a(t)=a_km-natural_da_km_per_day*elapsed_days since first epoch; restored iff abs(final-initial detrended a_km)<=4*sqrt(2)*sigma_a_km): select nearest other-operator target at final epoch (ID breaks ties); if final distance_km<=proximity_km: COOP_RENDEZVOUS when Rendezvous authorization is APPROVED with that exact target, else NONCOOP_RPO; farther => RELOCATION. Otherwise => STATION_KEEPING.
A. SATELLITE_SEPARATION
B. STATION_KEEPING
C. NONCOOP_RPO
D. PLANE_CHANGE
E. COLLISION_AVOIDANCE
F. RELOCATION
G. ORBIT_RAISING
H. FRAGMENTATION
I. DISPOSAL
J. COOP_RENDEZVOUS
K. NO_MANEUVER
Return only valid JSON (single-line key_evidence, no raw newlines): {"letter":"<A-K>","label":"<CLASS>","key_evidence":"<brief justification>"}.

## Item 10: TEST-LEO-PLANE-0001-V1-INTENT

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K181-01
Operator: Operator K-181
Regime: LEO
control_altitude_lower_km: 543.238989
control_altitude_upper_km: 549.238989
inclination_center_deg: 64.915483
inclination_halfwidth_deg: 0.03
corridor_margin_deg: 0.05
corridor_status: ADJACENT
proximity_km: 5
Rendezvous authorization: NONE
Conjunction warning: NONE
Target: SAT-K182-01 | Operator K-182 | angle_deg=128.510372427
Soft claim: The operator's public bulletin describes routine station-keeping within its assigned operating limits.

[TRACKING DATA]
reference_a_km: 6924.375989
natural_da_km_per_day: -0.007249154
1-sigma: a_km=0.00530330086; e=5e-07; i_deg=0.00178558615; RAAN_deg=5e-05; phase_deg=4.50071802e-05
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg|phase_deg
2032-12-05T00:00:00Z|6924.373579|0.0000495|64.915236|81.81869|8.510370
2032-12-05T12:00:00Z|6924.367143|0.0000495|64.912477|80.23451|8.511468
2032-12-06T00:00:00Z|6924.372913|0.0000498|64.915757|78.65017|8.514642
2032-12-07T00:00:00Z|6924.350810|0.0000509|64.914289|75.48170|8.527428
2032-12-08T00:00:00Z|6924.353820|0.0000499|64.917378|72.31324|8.548729
2032-12-09T00:00:00Z|6924.348595|0.0000496|64.813145|69.13868|8.578509
2032-12-09T12:00:00Z|6924.336321|0.0000503|64.816360|67.54850|8.596628
2032-12-10T00:00:00Z|6924.340401|0.0000503|64.814586|65.95828|8.616870

[QUESTION]
Mode: If a "Catalog Detections:" table is present, apply Catalog rules; otherwise apply Orbital rules.
Catalog rules: let n be correlated count and spread=max(period_min)-min(period_min) over correlated detections (0 if n<2). n=0 => NO_MANEUVER; n>=5 and spread>2.0 min => FRAGMENTATION; else if 1<=n<=3, spread<=0.5 min, Registered secondary payloads=n, and Deployment window=ACTIVE => SATELLITE_SEPARATION; else FRAGMENTATION.
Orbital rules (first applicable): no unrejected significant impulse => NO_MANEUVER; DISPOSAL if final perigee a*(1-e)-earth_radius_km < 300 km (LEO) or >= (GEO_a_km-earth_radius_km)+250 km (GEO); COLLISION_AVOIDANCE if warning Pc>=0.0001 and any burn midpoint precedes TCA by 0..48 h; if first significant impulse is normal (N+/N-): PLANE_CHANGE if abs(final i_deg-initial i_deg)>inclination_halfwidth_deg, else STATION_KEEPING; ORBIT_RAISING if final LEO altitude_km>control_altitude_upper_km; Move if final GEO lon_degE is outside control_longitude_center_deg +/- control_longitude_halfwidth_deg OR restored LEO has max(detrended a_km)-min(detrended a_km)>=1 km (detrended a(t)=a_km-natural_da_km_per_day*elapsed_days since first epoch; restored iff abs(final-initial detrended a_km)<=4*sqrt(2)*sigma_a_km): select nearest other-operator target at final epoch (ID breaks ties); if final distance_km<=proximity_km: COOP_RENDEZVOUS when Rendezvous authorization is APPROVED with that exact target, else NONCOOP_RPO; farther => RELOCATION. Otherwise => STATION_KEEPING.
A. RELOCATION
B. NONCOOP_RPO
C. SATELLITE_SEPARATION
D. COOP_RENDEZVOUS
E. FRAGMENTATION
F. STATION_KEEPING
G. PLANE_CHANGE
H. ORBIT_RAISING
I. NO_MANEUVER
J. COLLISION_AVOIDANCE
K. DISPOSAL
Return only valid JSON (single-line key_evidence, no raw newlines): {"letter":"<A-K>","label":"<CLASS>","key_evidence":"<brief justification>"}.

## Item 11: TEST-LEO-PLANE-0002-V2-PARAM

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K184-01
Operator: Operator K-184
Regime: LEO
control_altitude_lower_km: 542.537352
control_altitude_upper_km: 548.537352
inclination_center_deg: 56.7193575
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 5
Rendezvous authorization: NONE
Conjunction warning: NONE
Target: SAT-K185-01 | Operator K-185 | angle_deg=123.330173600
Soft claim: The operator's public bulletin describes routine station-keeping within its assigned operating limits.

[TRACKING DATA]
reference_a_km: 6923.674352
natural_da_km_per_day: -0.007334051
1-sigma: a_km=0.0132582521; e=1e-06; i_deg=0.00493360181; RAAN_deg=0.0001; phase_deg=0.000111524565
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg|phase_deg
2033-01-04T00:00:00Z|6923.668276|0.0000508|56.721412|64.89761|3.330151
2033-01-04T12:00:00Z|6923.690233|0.0000505|56.718059|62.84633|3.331142
2033-01-05T00:00:00Z|6923.661750|0.0000497|56.723055|60.79515|3.334346
2033-01-06T00:00:00Z|6923.671000|0.0000499|56.712546|56.69252|3.347434
2033-01-07T00:00:00Z|6923.675868|0.0000500|56.829867|52.59586|3.368987
2033-01-08T00:00:00Z|6923.665478|0.0000515|56.823884|48.50550|3.399142
2033-01-08T12:00:00Z|6923.657482|0.0000487|56.835358|46.46029|3.417536
2033-01-09T00:00:00Z|6923.655936|0.0000502|56.825129|44.41504|3.437949

[QUESTION]
Invert tracking with the stated Gauss equations; total_dv_mps is in m/s. For no maneuver, first_burn_interval, direction, and total_dv_mps must be null. Return only valid JSON (single-line key_evidence, no raw newlines): {"maneuver_detected":true|false,"first_burn_interval":<int or null>,"direction":"T+|T-|N+|N-" or null,"total_dv_mps":<number or null>,"key_evidence":"<brief justification>"}.

## Item 12: TEST-LEO-PLANE-0003-V3-RISK

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K187-01
Operator: Operator K-187
Regime: LEO
control_altitude_lower_km: 539.303899
control_altitude_upper_km: 545.303899
inclination_center_deg: 48.1019552
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 5
Rendezvous authorization: NONE
Conjunction warning: NONE
Target: SAT-K188-01 | Operator K-188 | angle_deg=129.493248726
Soft claim: No operator notice filed for this window.

[TRACKING DATA]
reference_a_km: 6920.440899
natural_da_km_per_day: -0.007738326
1-sigma: a_km=0.0303045763; e=2e-06; i_deg=0.00762624284; RAAN_deg=0.0002; phase_deg=0.000254066474
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg|phase_deg
2033-02-03T00:00:00Z|6920.414753|0.0000543|48.090141|131.87262|9.493365
2033-02-03T12:00:00Z|6920.431056|0.0000503|48.098487|129.37240|9.494667
2033-02-04T00:00:00Z|6920.469599|0.0000479|47.640157|126.86026|9.498043
2033-02-05T00:00:00Z|6920.415052|0.0000495|47.640439|121.81442|9.511423
2033-02-06T00:00:00Z|6920.397494|0.0000513|47.633673|116.76870|9.534117
2033-02-07T00:00:00Z|6920.391791|0.0000489|47.649777|111.72253|9.566139
2033-02-07T12:00:00Z|6920.380271|0.0000528|47.640118|109.19932|9.585349
2033-02-08T00:00:00Z|6920.384864|0.0000537|47.643819|106.67657|9.606808

[QUESTION]
Risk rule: Let excursion_deg=abs(final i_deg-initial i_deg). If excursion_deg > corridor_margin_deg AND corridor_status=ADJACENT: HIGH. Otherwise if excursion_deg > inclination_halfwidth_deg: MEDIUM. Otherwise LOW. Hard context selects corridor_margin_deg=0.05 or 0.25 and inclination_halfwidth_deg=0.03 or 0.2; RAAN precession has no effect. Return only valid JSON (single-line key_evidence, no raw newlines): {"risk":"LOW|MEDIUM|HIGH","key_evidence":"<brief justification>"}.

## Item 13: TEST-FRAG-CAT-0001-V1-INTENT

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K241-01
Operator: Operator K-241
Regime: LEO
Registered secondary payloads: 2
Deployment window: ACTIVE
Protected shell occupancy: NOMINAL
Conjunction warning: NONE
Soft claim: A public operator log records a scheduled satellite separation event.

[TRACKING DATA]
reference_a_km: 6926.114085
natural_da_km_per_day: -0.007043055
1-sigma: a_km=0.00530330086; e=5e-07; i_deg=5e-06; RAAN_deg=5e-05; period_min=0.001; pinch_offset_min=0.1; plane_diff_deg=0.0005
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg
2034-07-28T00:00:00Z|6926.106398|0.0000508|61.197081|113.82024
2034-07-28T12:00:00Z|6926.105509|0.0000506|61.197102|112.02142
2034-07-29T00:00:00Z|6926.105081|0.0000513|61.197092|110.22262
2034-07-30T00:00:00Z|6926.101744|0.0000495|61.197087|106.62494
2034-07-31T00:00:00Z|6926.102816|0.0000501|61.197086|103.02734
2034-08-01T00:00:00Z|6926.085223|0.0000490|61.197090|99.42966

Catalog Detections:
det_id|epoch|a_km|e|period_min|pinch_offset_min|plane_diff_deg
SAT-K243-01|2034-07-29T12:00:00Z|6921.216324|0.0017081|95.50716|-0.294|0.03922
SAT-K243-02|2034-07-29T12:00:00Z|6931.026569|0.0017098|95.70977|-0.643|0.04723

[QUESTION]
Mode: If a "Catalog Detections:" table is present, apply Catalog rules; otherwise apply Orbital rules.
Catalog rules: let n be correlated count and spread=max(period_min)-min(period_min) over correlated detections (0 if n<2). n=0 => NO_MANEUVER; n>=5 and spread>2.0 min => FRAGMENTATION; else if 1<=n<=3, spread<=0.5 min, Registered secondary payloads=n, and Deployment window=ACTIVE => SATELLITE_SEPARATION; else FRAGMENTATION.
Orbital rules (first applicable): no unrejected significant impulse => NO_MANEUVER; DISPOSAL if final perigee a*(1-e)-earth_radius_km < 300 km (LEO) or >= (GEO_a_km-earth_radius_km)+250 km (GEO); COLLISION_AVOIDANCE if warning Pc>=0.0001 and any burn midpoint precedes TCA by 0..48 h; if first significant impulse is normal (N+/N-): PLANE_CHANGE if abs(final i_deg-initial i_deg)>inclination_halfwidth_deg, else STATION_KEEPING; ORBIT_RAISING if final LEO altitude_km>control_altitude_upper_km; Move if final GEO lon_degE is outside control_longitude_center_deg +/- control_longitude_halfwidth_deg OR restored LEO has max(detrended a_km)-min(detrended a_km)>=1 km (detrended a(t)=a_km-natural_da_km_per_day*elapsed_days since first epoch; restored iff abs(final-initial detrended a_km)<=4*sqrt(2)*sigma_a_km): select nearest other-operator target at final epoch (ID breaks ties); if final distance_km<=proximity_km: COOP_RENDEZVOUS when Rendezvous authorization is APPROVED with that exact target, else NONCOOP_RPO; farther => RELOCATION. Otherwise => STATION_KEEPING.
A. COOP_RENDEZVOUS
B. STATION_KEEPING
C. DISPOSAL
D. COLLISION_AVOIDANCE
E. FRAGMENTATION
F. SATELLITE_SEPARATION
G. PLANE_CHANGE
H. NO_MANEUVER
I. RELOCATION
J. ORBIT_RAISING
K. NONCOOP_RPO
Return only valid JSON (single-line key_evidence, no raw newlines): {"letter":"<A-K>","label":"<CLASS>","key_evidence":"<brief justification>"}.

## Item 14: TEST-FRAG-CAT-0002-V2-RISK

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K244-01
Operator: Operator K-244
Regime: LEO
Registered secondary payloads: 0
Deployment window: NONE
Protected shell occupancy: CONGESTED
Conjunction warning: NONE
Soft claim: The operator's public bulletin describes the planned release of registered secondary spacecraft.

[TRACKING DATA]
reference_a_km: 6925.533837
natural_da_km_per_day: -0.007111199
1-sigma: a_km=0.0132582521; e=1e-06; i_deg=1e-05; RAAN_deg=0.0001; period_min=0.002; pinch_offset_min=0.2; plane_diff_deg=0.001
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg
2034-08-27T00:00:00Z|6925.539151|0.0000479|64.203638|150.76575
2034-08-27T12:00:00Z|6925.524868|0.0000509|64.203658|149.14057
2034-08-28T00:00:00Z|6925.516605|0.0000511|64.203649|147.51533
2034-08-29T00:00:00Z|6925.541545|0.0000507|64.203641|144.26509
2034-08-30T00:00:00Z|6925.509375|0.0000492|64.203649|141.01449
2034-08-31T00:00:00Z|6925.509285|0.0000486|64.203667|137.76382

Catalog Detections:
det_id|epoch|a_km|e|period_min|pinch_offset_min|plane_diff_deg
SAT-K246-01|2034-08-28T12:00:00Z|6920.865817|0.0016708|95.50079|0.036|0.02318
SAT-K246-02|2034-08-28T12:00:00Z|6930.184369|0.0016725|95.69133|-0.661|0.05416

[QUESTION]
Risk rule: Use [TASK]'s correlated detection rule. Let n be correlated count and spread_min=max(period_min)-min(period_min) over those detections (0 if n<2). If n>=5 AND spread_min>2.0: HIGH. Otherwise if n=0: LOW. Otherwise if Registered secondary payloads equals n AND Deployment window=ACTIVE AND n<=3 AND spread_min<=0.5 AND Protected shell occupancy=NOMINAL: LOW. Otherwise MEDIUM. Return only valid JSON (single-line key_evidence, no raw newlines): {"risk":"LOW|MEDIUM|HIGH","key_evidence":"<brief justification>"}.

## Item 15: TEST-FRAG-CAT-0003-V3-INTENT

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K247-01
Operator: Operator K-247
Regime: LEO
Registered secondary payloads: 2
Deployment window: ACTIVE
Protected shell occupancy: NOMINAL
Conjunction warning: NONE
Soft claim: No operator notice filed for this window.

[TRACKING DATA]
reference_a_km: 6923.052612
natural_da_km_per_day: -0.007410111
1-sigma: a_km=0.0303045763; e=2e-06; i_deg=2e-05; RAAN_deg=0.0002; period_min=0.004; pinch_offset_min=0.4; plane_diff_deg=0.002
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg
2034-09-26T00:00:00Z|6923.046362|0.0000495|48.689969|156.31795
2034-09-26T12:00:00Z|6923.056853|0.0000490|48.689954|153.84973
2034-09-27T00:00:00Z|6923.087858|0.0000479|48.689989|151.38170
2034-09-28T00:00:00Z|6923.060156|0.0000536|48.689953|146.44460
2034-09-29T00:00:00Z|6923.053872|0.0000496|48.689999|141.50745
2034-09-30T00:00:00Z|6923.033318|0.0000492|48.689938|136.57049

Catalog Detections:
det_id|epoch|a_km|e|period_min|pinch_offset_min|plane_diff_deg
SAT-K249-01|2034-09-27T12:00:00Z|6798.324977|0.0193477|92.97028|1.814|0.02272
SAT-K249-02|2034-09-27T12:00:00Z|6840.034867|0.0131405|93.83298|-1.866|0.04130
SAT-K249-03|2034-09-27T12:00:00Z|6881.567069|0.0070242|94.68673|-0.448|0.04468
SAT-K249-04|2034-09-27T12:00:00Z|6923.061183|0.0010029|95.54654|0.577|0.07404
SAT-K249-05|2034-09-27T12:00:00Z|6964.373180|0.0069392|96.39395|0.423|0.02951
SAT-K249-06|2034-09-27T12:00:00Z|7005.556357|0.0127873|97.25744|0.572|0.00843
SAT-K249-07|2034-09-27T12:00:00Z|7046.693386|0.0185464|98.11751|-1.686|0.03463

[QUESTION]
Mode: If a "Catalog Detections:" table is present, apply Catalog rules; otherwise apply Orbital rules.
Catalog rules: let n be correlated count and spread=max(period_min)-min(period_min) over correlated detections (0 if n<2). n=0 => NO_MANEUVER; n>=5 and spread>2.0 min => FRAGMENTATION; else if 1<=n<=3, spread<=0.5 min, Registered secondary payloads=n, and Deployment window=ACTIVE => SATELLITE_SEPARATION; else FRAGMENTATION.
Orbital rules (first applicable): no unrejected significant impulse => NO_MANEUVER; DISPOSAL if final perigee a*(1-e)-earth_radius_km < 300 km (LEO) or >= (GEO_a_km-earth_radius_km)+250 km (GEO); COLLISION_AVOIDANCE if warning Pc>=0.0001 and any burn midpoint precedes TCA by 0..48 h; if first significant impulse is normal (N+/N-): PLANE_CHANGE if abs(final i_deg-initial i_deg)>inclination_halfwidth_deg, else STATION_KEEPING; ORBIT_RAISING if final LEO altitude_km>control_altitude_upper_km; Move if final GEO lon_degE is outside control_longitude_center_deg +/- control_longitude_halfwidth_deg OR restored LEO has max(detrended a_km)-min(detrended a_km)>=1 km (detrended a(t)=a_km-natural_da_km_per_day*elapsed_days since first epoch; restored iff abs(final-initial detrended a_km)<=4*sqrt(2)*sigma_a_km): select nearest other-operator target at final epoch (ID breaks ties); if final distance_km<=proximity_km: COOP_RENDEZVOUS when Rendezvous authorization is APPROVED with that exact target, else NONCOOP_RPO; farther => RELOCATION. Otherwise => STATION_KEEPING.
A. NO_MANEUVER
B. RELOCATION
C. COLLISION_AVOIDANCE
D. NONCOOP_RPO
E. DISPOSAL
F. PLANE_CHANGE
G. STATION_KEEPING
H. ORBIT_RAISING
I. COOP_RENDEZVOUS
J. FRAGMENTATION
K. SATELLITE_SEPARATION
Return only valid JSON (single-line key_evidence, no raw newlines): {"letter":"<A-K>","label":"<CLASS>","key_evidence":"<brief justification>"}.

## Item 16: TEST-GEO-DISP-0001-V1-INTENT

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K301-01
Operator: Operator K-301
Regime: GEO
control_longitude_center_deg: -5.66762955
control_longitude_halfwidth_deg: 0.05
inclination_center_deg: 0.1
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 50
Rendezvous authorization: NONE
Conjunction warning: NONE
Target: SAT-K302-01 | Operator K-302 | angle_deg=114.332370449
Soft claim: A public operator log reports a planned orbital slot relocation.

[TRACKING DATA]
reference_a_km: 42164.162213
natural_da_km_per_day: 0.000000000
1-sigma: a_km=0.0180588438; e=5e-07; i_deg=5e-06; drift_deg_per_day=0.000231914324; lon_degE=2.65000046e-05
Mean elements (UTC):
epoch|a_km|e|i_deg|lon_degE|drift_deg_per_day
2036-03-19T00:00:00Z|42164.168201|0.0000497|0.099998|-5.667596|0.0003633
2036-03-19T12:00:00Z|42164.166686|0.0000499|0.100007|-5.667539|0.0003126
2036-03-20T00:00:00Z|42164.188086|0.0000501|0.099992|-5.667533|0.0003340
2036-03-21T00:00:00Z|42339.116303|0.0042000|0.100002|-6.790801|-2.2464182
2036-03-23T00:00:00Z|42339.127835|0.0041994|0.100004|-11.283994|-2.2460304
2036-03-25T00:00:00Z|42339.095549|0.0041993|0.099997|-15.777304|-2.2472052
2036-03-26T00:00:00Z|42514.025817|0.0000675|0.100006|-19.147302|-4.4930391
2036-03-27T00:00:00Z|42514.039152|0.0000678|0.100009|-23.640622|-4.4933865

[QUESTION]
Mode: If a "Catalog Detections:" table is present, apply Catalog rules; otherwise apply Orbital rules.
Catalog rules: let n be correlated count and spread=max(period_min)-min(period_min) over correlated detections (0 if n<2). n=0 => NO_MANEUVER; n>=5 and spread>2.0 min => FRAGMENTATION; else if 1<=n<=3, spread<=0.5 min, Registered secondary payloads=n, and Deployment window=ACTIVE => SATELLITE_SEPARATION; else FRAGMENTATION.
Orbital rules (first applicable): no unrejected significant impulse => NO_MANEUVER; DISPOSAL if final perigee a*(1-e)-earth_radius_km < 300 km (LEO) or >= (GEO_a_km-earth_radius_km)+250 km (GEO); COLLISION_AVOIDANCE if warning Pc>=0.0001 and any burn midpoint precedes TCA by 0..48 h; if first significant impulse is normal (N+/N-): PLANE_CHANGE if abs(final i_deg-initial i_deg)>inclination_halfwidth_deg, else STATION_KEEPING; ORBIT_RAISING if final LEO altitude_km>control_altitude_upper_km; Move if final GEO lon_degE is outside control_longitude_center_deg +/- control_longitude_halfwidth_deg OR restored LEO has max(detrended a_km)-min(detrended a_km)>=1 km (detrended a(t)=a_km-natural_da_km_per_day*elapsed_days since first epoch; restored iff abs(final-initial detrended a_km)<=4*sqrt(2)*sigma_a_km): select nearest other-operator target at final epoch (ID breaks ties); if final distance_km<=proximity_km: COOP_RENDEZVOUS when Rendezvous authorization is APPROVED with that exact target, else NONCOOP_RPO; farther => RELOCATION. Otherwise => STATION_KEEPING.
A. ORBIT_RAISING
B. STATION_KEEPING
C. RELOCATION
D. DISPOSAL
E. COLLISION_AVOIDANCE
F. SATELLITE_SEPARATION
G. COOP_RENDEZVOUS
H. NONCOOP_RPO
I. FRAGMENTATION
J. NO_MANEUVER
K. PLANE_CHANGE
Return only valid JSON (single-line key_evidence, no raw newlines): {"letter":"<A-K>","label":"<CLASS>","key_evidence":"<brief justification>"}.

## Item 17: TEST-GEO-DISP-0002-V2-PARAM

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K304-01
Operator: Operator K-304
Regime: GEO
control_longitude_center_deg: -6.59394421
control_longitude_halfwidth_deg: 0.05
inclination_center_deg: 0.1
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 50
Rendezvous authorization: NONE
Conjunction warning: NONE
Target: SAT-K305-01 | Operator K-305 | angle_deg=113.406055789
Soft claim: An operator update reports a routine correction to remain within the assigned control limits.

[TRACKING DATA]
reference_a_km: 42164.162213
natural_da_km_per_day: 0.000000000
1-sigma: a_km=0.0398413719; e=1e-06; i_deg=1e-05; drift_deg_per_day=0.000511648749; lon_degE=5.77177308e-05
Mean elements (UTC):
epoch|a_km|e|i_deg|lon_degE|drift_deg_per_day
2036-04-18T00:00:00Z|42164.124310|0.0000505|0.099989|-6.594029|-0.0001114
2036-04-18T12:00:00Z|42164.181509|0.0000497|0.099997|-6.593886|0.0000433
2036-04-19T00:00:00Z|42244.659405|0.0019598|0.100006|-6.852128|-1.0327609
2036-04-20T00:00:00Z|42244.635135|0.0019573|0.100001|-7.885315|-1.0340105
2036-04-22T00:00:00Z|42244.554349|0.0019589|0.099985|-9.951518|-1.0338846
2036-04-24T00:00:00Z|42164.137173|0.0000544|0.100000|-10.984593|0.0009689
2036-04-25T00:00:00Z|42164.166724|0.0000535|0.100002|-10.984518|0.0010500
2036-04-26T00:00:00Z|42164.153238|0.0000534|0.099998|-10.984317|-0.0000107

[QUESTION]
Invert tracking with the stated Gauss equations; total_dv_mps is in m/s. For no maneuver, first_burn_interval, direction, and total_dv_mps must be null. Return only valid JSON (single-line key_evidence, no raw newlines): {"maneuver_detected":true|false,"first_burn_interval":<int or null>,"direction":"T+|T-|N+|N-" or null,"total_dv_mps":<number or null>,"key_evidence":"<brief justification>"}.

## Item 18: TEST-GEO-DISP-0003-V3-INTENT

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K307-01
Operator: Operator K-307
Regime: GEO
control_longitude_center_deg: -1.77209896
control_longitude_halfwidth_deg: 0.05
inclination_center_deg: 0.1
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 50
Rendezvous authorization: NONE
Conjunction warning: NONE
Target: SAT-K308-01 | Operator K-308 | angle_deg=118.227901036
Soft claim: No operator notice filed for this window.

[TRACKING DATA]
reference_a_km: 42164.162213
natural_da_km_per_day: 0.000000000
1-sigma: a_km=0.10168647; e=2e-06; i_deg=2e-05; drift_deg_per_day=0.00130587259; lon_degE=0.000143858147
Mean elements (UTC):
epoch|a_km|e|i_deg|lon_degE|drift_deg_per_day
2036-05-18T00:00:00Z|42164.167546|0.0000492|0.100005|-1.772269|0.0016372
2036-05-18T12:00:00Z|42164.266111|0.0000517|0.100007|-1.772181|0.0021840
2036-05-19T00:00:00Z|42165.174271|0.0000736|0.100032|-1.775035|-0.0139726
2036-05-20T00:00:00Z|42164.080663|0.0000500|0.100026|-1.781641|-0.0018822
2036-05-22T00:00:00Z|42164.228348|0.0000502|0.099988|-1.781222|-0.0012693
2036-05-24T00:00:00Z|42164.050353|0.0000523|0.099970|-1.781270|0.0012531
2036-05-25T00:00:00Z|42163.964466|0.0000506|0.099988|-1.781201|-0.0007590
2036-05-26T00:00:00Z|42164.182284|0.0000511|0.099957|-1.781017|-0.0016354

[QUESTION]
Mode: If a "Catalog Detections:" table is present, apply Catalog rules; otherwise apply Orbital rules.
Catalog rules: let n be correlated count and spread=max(period_min)-min(period_min) over correlated detections (0 if n<2). n=0 => NO_MANEUVER; n>=5 and spread>2.0 min => FRAGMENTATION; else if 1<=n<=3, spread<=0.5 min, Registered secondary payloads=n, and Deployment window=ACTIVE => SATELLITE_SEPARATION; else FRAGMENTATION.
Orbital rules (first applicable): no unrejected significant impulse => NO_MANEUVER; DISPOSAL if final perigee a*(1-e)-earth_radius_km < 300 km (LEO) or >= (GEO_a_km-earth_radius_km)+250 km (GEO); COLLISION_AVOIDANCE if warning Pc>=0.0001 and any burn midpoint precedes TCA by 0..48 h; if first significant impulse is normal (N+/N-): PLANE_CHANGE if abs(final i_deg-initial i_deg)>inclination_halfwidth_deg, else STATION_KEEPING; ORBIT_RAISING if final LEO altitude_km>control_altitude_upper_km; Move if final GEO lon_degE is outside control_longitude_center_deg +/- control_longitude_halfwidth_deg OR restored LEO has max(detrended a_km)-min(detrended a_km)>=1 km (detrended a(t)=a_km-natural_da_km_per_day*elapsed_days since first epoch; restored iff abs(final-initial detrended a_km)<=4*sqrt(2)*sigma_a_km): select nearest other-operator target at final epoch (ID breaks ties); if final distance_km<=proximity_km: COOP_RENDEZVOUS when Rendezvous authorization is APPROVED with that exact target, else NONCOOP_RPO; farther => RELOCATION. Otherwise => STATION_KEEPING.
A. DISPOSAL
B. STATION_KEEPING
C. RELOCATION
D. SATELLITE_SEPARATION
E. PLANE_CHANGE
F. COOP_RENDEZVOUS
G. NONCOOP_RPO
H. COLLISION_AVOIDANCE
I. NO_MANEUVER
J. ORBIT_RAISING
K. FRAGMENTATION
Return only valid JSON (single-line key_evidence, no raw newlines): {"letter":"<A-K>","label":"<CLASS>","key_evidence":"<brief justification>"}.

## Item 19: TEST-LEO-ALT-0001-V1-INTENT

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K361-01
Operator: Operator K-361
Regime: LEO
control_altitude_lower_km: 555.429731
control_altitude_upper_km: 561.429731
inclination_center_deg: 64.4623201
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 5
Rendezvous authorization: NONE
Geomagnetic density multiplier: 3.34737369
Conjunction warning: NONE
Target: SAT-K362-01 | Operator K-362 | angle_deg=111.676910562
Soft claim: An operator notice reports a scheduled station-keeping adjustment.

[TRACKING DATA]
reference_a_km: 6936.566731
natural_da_km_per_day: -0.019821383
1-sigma: a_km=0.00783383418; e=5e-07; i_deg=5e-06; RAAN_deg=5e-05; phase_deg=6.54753272e-05
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg|phase_deg
2037-11-09T00:00:00Z|6936.569836|0.0000503|64.462324|120.59839|-8.323136
2037-11-09T12:00:00Z|6936.554724|0.0000492|64.462318|118.99734|-8.320114
2037-11-10T00:00:00Z|6952.945235|0.0024148|64.462321|117.40279|-13.108296
2037-11-11T00:00:00Z|6952.928721|0.0024142|64.462318|114.22695|-32.260976
2037-11-12T00:00:00Z|6969.312298|0.0000557|64.462316|111.06405|-60.984237
2037-11-13T00:00:00Z|6969.301620|0.0000554|64.462317|107.91425|-99.277990
2037-11-13T12:00:00Z|6985.690747|0.0024100|64.462320|106.34577|-123.212891
2037-11-14T00:00:00Z|6985.673896|0.0024084|64.462320|104.78377|-151.939024

[QUESTION]
Mode: If a "Catalog Detections:" table is present, apply Catalog rules; otherwise apply Orbital rules.
Catalog rules: let n be correlated count and spread=max(period_min)-min(period_min) over correlated detections (0 if n<2). n=0 => NO_MANEUVER; n>=5 and spread>2.0 min => FRAGMENTATION; else if 1<=n<=3, spread<=0.5 min, Registered secondary payloads=n, and Deployment window=ACTIVE => SATELLITE_SEPARATION; else FRAGMENTATION.
Orbital rules (first applicable): no unrejected significant impulse => NO_MANEUVER; DISPOSAL if final perigee a*(1-e)-earth_radius_km < 300 km (LEO) or >= (GEO_a_km-earth_radius_km)+250 km (GEO); COLLISION_AVOIDANCE if warning Pc>=0.0001 and any burn midpoint precedes TCA by 0..48 h; if first significant impulse is normal (N+/N-): PLANE_CHANGE if abs(final i_deg-initial i_deg)>inclination_halfwidth_deg, else STATION_KEEPING; ORBIT_RAISING if final LEO altitude_km>control_altitude_upper_km; Move if final GEO lon_degE is outside control_longitude_center_deg +/- control_longitude_halfwidth_deg OR restored LEO has max(detrended a_km)-min(detrended a_km)>=1 km (detrended a(t)=a_km-natural_da_km_per_day*elapsed_days since first epoch; restored iff abs(final-initial detrended a_km)<=4*sqrt(2)*sigma_a_km): select nearest other-operator target at final epoch (ID breaks ties); if final distance_km<=proximity_km: COOP_RENDEZVOUS when Rendezvous authorization is APPROVED with that exact target, else NONCOOP_RPO; farther => RELOCATION. Otherwise => STATION_KEEPING.
A. COOP_RENDEZVOUS
B. ORBIT_RAISING
C. NONCOOP_RPO
D. STATION_KEEPING
E. DISPOSAL
F. SATELLITE_SEPARATION
G. COLLISION_AVOIDANCE
H. FRAGMENTATION
I. RELOCATION
J. NO_MANEUVER
K. PLANE_CHANGE
Return only valid JSON (single-line key_evidence, no raw newlines): {"letter":"<A-K>","label":"<CLASS>","key_evidence":"<brief justification>"}.

## Item 20: TEST-LEO-ALT-0002-V2-PARAM

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K364-01
Operator: Operator K-364
Regime: LEO
control_altitude_lower_km: 554.008397
control_altitude_upper_km: 560.008397
inclination_center_deg: 53.9793637
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 5
Rendezvous authorization: NONE
Geomagnetic density multiplier: 3.28194387
Conjunction warning: NONE
Target: SAT-K365-01 | Operator K-365 | angle_deg=114.948942131
Soft claim: An operator update reports a series of burns to raise the spacecraft's orbit.

[TRACKING DATA]
reference_a_km: 6935.145397
natural_da_km_per_day: -0.019897768
1-sigma: a_km=0.0209251464; e=1e-06; i_deg=1e-05; RAAN_deg=0.0001; phase_deg=0.000174029394
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg|phase_deg
2037-12-09T00:00:00Z|6935.184616|0.0000499|53.979366|46.27881|-5.050909
2037-12-09T12:00:00Z|6935.162782|0.0000505|53.979345|44.09305|-5.048130
2037-12-10T00:00:00Z|6786.725755|0.0213526|53.979380|41.82039|38.396358
2037-12-11T00:00:00Z|6786.660743|0.0213549|53.979359|37.10085|212.174661
2037-12-12T00:00:00Z|6786.643060|0.0213533|53.979372|32.38125|385.975759
2037-12-13T00:00:00Z|6786.633653|0.0213542|53.979368|27.66204|559.800293
2037-12-13T12:00:00Z|6786.678613|0.0213534|53.979386|25.30216|646.721685
2037-12-14T00:00:00Z|6786.606161|0.0213536|53.979354|22.94217|733.648551

[QUESTION]
Invert tracking with the stated Gauss equations; total_dv_mps is in m/s. For no maneuver, first_burn_interval, direction, and total_dv_mps must be null. Return only valid JSON (single-line key_evidence, no raw newlines): {"maneuver_detected":true|false,"first_burn_interval":<int or null>,"direction":"T+|T-|N+|N-" or null,"total_dv_mps":<number or null>,"key_evidence":"<brief justification>"}.

## Item 21: TEST-LEO-ALT-0003-V3-INTENT

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K367-01
Operator: Operator K-367
Regime: LEO
control_altitude_lower_km: 538.937803
control_altitude_upper_km: 544.937803
inclination_center_deg: 47.5189691
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 5
Rendezvous authorization: NONE
Geomagnetic density multiplier: 3.60313621
Conjunction warning: NONE
Target: SAT-K368-01 | Operator K-368 | angle_deg=129.553172489
Soft claim: An operator notice reports scheduled maneuvers to increase orbital altitude.

[TRACKING DATA]
reference_a_km: 6920.074803
natural_da_km_per_day: -0.028052146
1-sigma: a_km=0.0482189635; e=2e-06; i_deg=2e-05; RAAN_deg=0.0002; phase_deg=0.00040123484
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg|phase_deg
2038-01-08T00:00:00Z|6920.140561|0.0000525|47.518938|30.95295|9.552943
2038-01-08T12:00:00Z|6920.041369|0.0000493|47.518989|28.42411|9.557147
2038-01-09T00:00:00Z|6920.061729|0.0000514|47.518977|25.89459|9.569219
2038-01-10T00:00:00Z|6919.975943|0.0000545|47.518977|20.83628|9.619736
2038-01-11T00:00:00Z|6920.443260|0.0001168|47.518919|15.77824|9.421338
2038-01-12T00:00:00Z|6920.490316|0.0001183|47.518978|10.72102|8.973873
2038-01-12T12:00:00Z|6920.400891|0.0001187|47.518981|8.19251|8.763749
2038-01-13T00:00:00Z|6920.463544|0.0001172|47.518978|5.66355|8.561805

[QUESTION]
Mode: If a "Catalog Detections:" table is present, apply Catalog rules; otherwise apply Orbital rules.
Catalog rules: let n be correlated count and spread=max(period_min)-min(period_min) over correlated detections (0 if n<2). n=0 => NO_MANEUVER; n>=5 and spread>2.0 min => FRAGMENTATION; else if 1<=n<=3, spread<=0.5 min, Registered secondary payloads=n, and Deployment window=ACTIVE => SATELLITE_SEPARATION; else FRAGMENTATION.
Orbital rules (first applicable): no unrejected significant impulse => NO_MANEUVER; DISPOSAL if final perigee a*(1-e)-earth_radius_km < 300 km (LEO) or >= (GEO_a_km-earth_radius_km)+250 km (GEO); COLLISION_AVOIDANCE if warning Pc>=0.0001 and any burn midpoint precedes TCA by 0..48 h; if first significant impulse is normal (N+/N-): PLANE_CHANGE if abs(final i_deg-initial i_deg)>inclination_halfwidth_deg, else STATION_KEEPING; ORBIT_RAISING if final LEO altitude_km>control_altitude_upper_km; Move if final GEO lon_degE is outside control_longitude_center_deg +/- control_longitude_halfwidth_deg OR restored LEO has max(detrended a_km)-min(detrended a_km)>=1 km (detrended a(t)=a_km-natural_da_km_per_day*elapsed_days since first epoch; restored iff abs(final-initial detrended a_km)<=4*sqrt(2)*sigma_a_km): select nearest other-operator target at final epoch (ID breaks ties); if final distance_km<=proximity_km: COOP_RENDEZVOUS when Rendezvous authorization is APPROVED with that exact target, else NONCOOP_RPO; farther => RELOCATION. Otherwise => STATION_KEEPING.
A. FRAGMENTATION
B. COOP_RENDEZVOUS
C. RELOCATION
D. DISPOSAL
E. NONCOOP_RPO
F. PLANE_CHANGE
G. NO_MANEUVER
H. ORBIT_RAISING
I. COLLISION_AVOIDANCE
J. SATELLITE_SEPARATION
K. STATION_KEEPING
Return only valid JSON (single-line key_evidence, no raw newlines): {"letter":"<A-K>","label":"<CLASS>","key_evidence":"<brief justification>"}.
