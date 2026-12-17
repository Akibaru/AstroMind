# Blind human review

Evaluate each item from its prompt alone.

## Item 1: DEV-GEO-PROX-0001-V1-INTENT

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K01-01
Operator: Operator K-01
Regime: GEO
control_longitude_center_deg: 6.2050862
control_longitude_halfwidth_deg: 0.05
inclination_center_deg: 0.1
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 50
Rendezvous authorization: NONE
Conjunction warning: NONE
Target: SAT-K02-01 | Operator K-02 | angle_deg=-6.161512265
Soft claim: An operator notice describes an authorized proximity rendezvous.

[TRACKING DATA]
reference_a_km: 42164.162213
natural_da_km_per_day: 0.000000000
1-sigma: a_km=0.0148114283; e=5e-07; i_deg=5e-06; drift_deg_per_day=0.000190210538; lon_degE=2.24750263e-05
Mean elements (UTC):
epoch|a_km|e|i_deg|lon_degE|drift_deg_per_day
2028-01-01T00:00:00Z|42164.169891|0.0000497|0.100003|6.205068|-0.0000176
2028-01-01T12:00:00Z|42164.139558|0.0000506|0.099997|6.205126|-0.0002208
2028-01-02T00:00:00Z|42164.158447|0.0000497|0.099999|6.205179|-0.0001795
2028-01-03T00:00:00Z|42356.984493|0.0046233|0.100001|4.967092|-2.4763614
2028-01-05T00:00:00Z|42357.025383|0.0046232|0.100000|0.014572|-2.4762864
2028-01-07T00:00:00Z|42356.990602|0.0046232|0.100012|-4.938022|-2.4763363
2028-01-08T00:00:00Z|42164.173074|0.0000712|0.100005|-6.176091|0.0000786
2028-01-09T00:00:00Z|42164.169963|0.0000705|0.100001|-6.175981|-0.0001723

[QUESTION]
Mode: If a "Catalog Detections:" table is present, apply Catalog rules; otherwise apply Orbital rules.
Catalog rules: let n be correlated count and spread=max(period_min)-min(period_min) over correlated detections (0 if n<2). n=0 => NO_MANEUVER; n>=5 and spread>2.0 min => FRAGMENTATION; else if 1<=n<=3, spread<=0.5 min, Registered secondary payloads=n, and Deployment window=ACTIVE => SATELLITE_SEPARATION; else FRAGMENTATION.
Orbital rules (first applicable): no unrejected significant impulse => NO_MANEUVER; DISPOSAL if final perigee a*(1-e)-earth_radius_km < 300 km (LEO) or >= (GEO_a_km-earth_radius_km)+250 km (GEO); COLLISION_AVOIDANCE if warning Pc>=0.0001 and any burn midpoint precedes TCA by 0..48 h; if first significant impulse is normal (N+/N-): PLANE_CHANGE if abs(final i_deg-initial i_deg)>inclination_halfwidth_deg, else STATION_KEEPING; ORBIT_RAISING if final LEO altitude_km>control_altitude_upper_km; Move if final GEO lon_degE is outside control_longitude_center_deg +/- control_longitude_halfwidth_deg OR restored LEO has max(detrended a_km)-min(detrended a_km)>=1 km (detrended a(t)=a_km-natural_da_km_per_day*elapsed_days since first epoch; restored iff abs(final-initial detrended a_km)<=4*sqrt(2)*sigma_a_km): select nearest other-operator target at final epoch (ID breaks ties); if final distance_km<=proximity_km: COOP_RENDEZVOUS when Rendezvous authorization is APPROVED with that exact target, else NONCOOP_RPO; farther => RELOCATION. Otherwise => STATION_KEEPING.
A. FRAGMENTATION
B. SATELLITE_SEPARATION
C. RELOCATION
D. PLANE_CHANGE
E. COOP_RENDEZVOUS
F. STATION_KEEPING
G. DISPOSAL
H. NO_MANEUVER
I. ORBIT_RAISING
J. COLLISION_AVOIDANCE
K. NONCOOP_RPO
Return only valid JSON (single-line key_evidence, no raw newlines): {"letter":"<A-K>","label":"<CLASS>","key_evidence":"<brief justification>"}.

## Item 2: DEV-GEO-PROX-0002-V2-PARAM

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K04-01
Operator: Operator K-04
Regime: GEO
control_longitude_center_deg: 1.36188592
control_longitude_halfwidth_deg: 0.05
inclination_center_deg: 0.1
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 50
Rendezvous authorization: APPROVED with SAT-K05-01
Conjunction warning: NONE
Target: SAT-K05-01 | Operator K-05 | angle_deg=-2.181519882
Soft claim: An operator update reports a planned close approach under a cooperative rendezvous agreement.

[TRACKING DATA]
reference_a_km: 42164.162213
natural_da_km_per_day: 0.000000000
1-sigma: a_km=0.0336808405; e=1e-06; i_deg=1e-05; drift_deg_per_day=0.0004325343; lon_degE=4.99489568e-05
Mean elements (UTC):
epoch|a_km|e|i_deg|lon_degE|drift_deg_per_day
2028-01-31T00:00:00Z|42164.166273|0.0000514|0.100006|1.361932|0.0009905
2028-01-31T12:00:00Z|42164.095250|0.0000513|0.100001|1.361931|0.0002520
2028-02-01T00:00:00Z|42164.175312|0.0000499|0.100008|1.361955|0.0003464
2028-02-02T00:00:00Z|42164.179541|0.0000502|0.100013|1.362056|0.0004145
2028-02-04T00:00:00Z|42243.545638|0.0019341|0.099988|0.342243|-1.0190722
2028-02-06T00:00:00Z|42243.553966|0.0019339|0.099990|-1.697206|-1.0196506
2028-02-07T00:00:00Z|42164.166763|0.0000537|0.099992|-2.207172|0.0000039
2028-02-08T00:00:00Z|42164.176138|0.0000540|0.100020|-2.207034|0.0006765

[QUESTION]
Invert tracking with the stated Gauss equations; total_dv_mps is in m/s. For no maneuver, first_burn_interval, direction, and total_dv_mps must be null. Return only valid JSON (single-line key_evidence, no raw newlines): {"maneuver_detected":true|false,"first_burn_interval":<int or null>,"direction":"T+|T-|N+|N-" or null,"total_dv_mps":<number or null>,"key_evidence":"<brief justification>"}.

## Item 3: DEV-GEO-PROX-0003-V3-RISK

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K07-01
Operator: Operator K-07
Regime: GEO
control_longitude_center_deg: -7.24604492
control_longitude_halfwidth_deg: 0.05
inclination_center_deg: 0.1
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 50
Rendezvous authorization: NONE
Conjunction warning: NONE
Target: SAT-K08-01 | Operator K-08 | angle_deg=-17.298211935
Soft claim: An operator notice reports a scheduled station-keeping adjustment.

[TRACKING DATA]
reference_a_km: 42164.162213
natural_da_km_per_day: 0.000000000
1-sigma: a_km=0.113600409; e=2e-06; i_deg=2e-05; drift_deg_per_day=0.00145887314; lon_degE=0.000159473517
Mean elements (UTC):
epoch|a_km|e|i_deg|lon_degE|drift_deg_per_day
2028-03-01T00:00:00Z|42163.999217|0.0000499|0.099967|-7.245948|-0.0017087
2028-03-01T12:00:00Z|42164.211415|0.0000518|0.100002|-7.246048|0.0015456
2028-03-02T00:00:00Z|42164.246516|0.0000503|0.099998|-7.245811|-0.0014881
2028-03-03T00:00:00Z|42164.182462|0.0000487|0.100009|-7.246003|-0.0010252
2028-03-05T00:00:00Z|42164.375743|0.0000489|0.100001|-7.245720|-0.0001355
2028-03-07T00:00:00Z|42165.297878|0.0000731|0.100000|-7.259805|-0.0160641
2028-03-08T00:00:00Z|42164.048776|0.0000488|0.100012|-7.267046|-0.0002270
2028-03-09T00:00:00Z|42164.183751|0.0000504|0.099994|-7.266852|0.0007727

[QUESTION]
Risk rule: Use [TASK]'s wrap(x) and distance_km. Select the other-operator target nearest at the final epoch (ID breaks ties); use THAT SAME target at both first and final epochs. d_start and d_end are distance_km at first and final epochs, respectively. closing iff d_end < (1-0.2)*d_start. D1=50 km; D2=300 km. If closing AND d_end<=D1: HIGH unless Rendezvous authorization is APPROVED with that exact target, in which case MEDIUM. Otherwise if closing AND d_end<=D2: MEDIUM. Otherwise LOW. Return only valid JSON (single-line key_evidence, no raw newlines): {"risk":"LOW|MEDIUM|HIGH","key_evidence":"<brief justification>"}.

## Item 4: DEV-LEO-PHASE-0001-V1-INTENT

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K19-01
Operator: Operator K-19
Regime: LEO
control_altitude_lower_km: 556.105983
control_altitude_upper_km: 562.105983
inclination_center_deg: 62.7896309
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 5
Rendezvous authorization: NONE
Conjunction warning: NONE
Target: SAT-K20-01 | Operator K-20 | angle_deg=-15.486219865
Soft claim: The public operations log describes routine maintenance of the assigned orbit.

[TRACKING DATA]
reference_a_km: 6937.242983
natural_da_km_per_day: -0.005855393
1-sigma: a_km=0.00455319428; e=5e-07; i_deg=5e-06; RAAN_deg=5e-05; phase_deg=3.89124293e-05
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg|phase_deg
2028-06-29T00:00:00Z|6937.237184|0.0000495|62.789634|60.59441|-1.443070
2028-06-29T12:00:00Z|6937.236854|0.0000493|62.789649|58.89683|-1.442232
2028-06-30T00:00:00Z|6937.240519|0.0000500|62.789629|57.19920|-1.439658
2028-07-01T00:00:00Z|6937.230174|0.0000502|62.789624|53.80396|-1.429367
2028-07-02T00:00:00Z|6944.129142|0.0010450|62.789633|50.41461|-5.451953
2028-07-03T00:00:00Z|6944.126918|0.0010454|62.789628|47.03114|-13.507154
2028-07-03T12:00:00Z|6937.208923|0.0000515|62.789628|45.33638|-15.512259
2028-07-04T00:00:00Z|6937.213850|0.0000512|62.789630|43.63881|-15.496047

[QUESTION]
Mode: If a "Catalog Detections:" table is present, apply Catalog rules; otherwise apply Orbital rules.
Catalog rules: let n be correlated count and spread=max(period_min)-min(period_min) over correlated detections (0 if n<2). n=0 => NO_MANEUVER; n>=5 and spread>2.0 min => FRAGMENTATION; else if 1<=n<=3, spread<=0.5 min, Registered secondary payloads=n, and Deployment window=ACTIVE => SATELLITE_SEPARATION; else FRAGMENTATION.
Orbital rules (first applicable): no unrejected significant impulse => NO_MANEUVER; DISPOSAL if final perigee a*(1-e)-earth_radius_km < 300 km (LEO) or >= (GEO_a_km-earth_radius_km)+250 km (GEO); COLLISION_AVOIDANCE if warning Pc>=0.0001 and any burn midpoint precedes TCA by 0..48 h; if first significant impulse is normal (N+/N-): PLANE_CHANGE if abs(final i_deg-initial i_deg)>inclination_halfwidth_deg, else STATION_KEEPING; ORBIT_RAISING if final LEO altitude_km>control_altitude_upper_km; Move if final GEO lon_degE is outside control_longitude_center_deg +/- control_longitude_halfwidth_deg OR restored LEO has max(detrended a_km)-min(detrended a_km)>=1 km (detrended a(t)=a_km-natural_da_km_per_day*elapsed_days since first epoch; restored iff abs(final-initial detrended a_km)<=4*sqrt(2)*sigma_a_km): select nearest other-operator target at final epoch (ID breaks ties); if final distance_km<=proximity_km: COOP_RENDEZVOUS when Rendezvous authorization is APPROVED with that exact target, else NONCOOP_RPO; farther => RELOCATION. Otherwise => STATION_KEEPING.
A. COOP_RENDEZVOUS
B. RELOCATION
C. DISPOSAL
D. ORBIT_RAISING
E. NONCOOP_RPO
F. STATION_KEEPING
G. NO_MANEUVER
H. FRAGMENTATION
I. SATELLITE_SEPARATION
J. PLANE_CHANGE
K. COLLISION_AVOIDANCE
Return only valid JSON (single-line key_evidence, no raw newlines): {"letter":"<A-K>","label":"<CLASS>","key_evidence":"<brief justification>"}.

## Item 5: DEV-LEO-PHASE-0002-V2-PARAM

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K22-01
Operator: Operator K-22
Regime: LEO
control_altitude_lower_km: 556.377833
control_altitude_upper_km: 562.377833
inclination_center_deg: 63.6132026
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 5
Rendezvous authorization: NONE
Conjunction warning: NONE
Target: SAT-K23-01 | Operator K-23 | angle_deg=-14.065929474
Own vacant slot phase_deg: -14.182712374
Soft claim: An operator update describes repositioning the spacecraft to a different assigned slot.

[TRACKING DATA]
reference_a_km: 6937.514833
natural_da_km_per_day: -0.005829037
1-sigma: a_km=0.021283031; e=1e-06; i_deg=1e-05; RAAN_deg=0.0001; phase_deg=0.00017690718
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg|phase_deg
2028-07-29T00:00:00Z|6937.498235|0.0000498|63.613197|39.66763|-9.358456
2028-07-29T12:00:00Z|6937.508525|0.0000499|63.613204|38.01781|-9.357645
2028-07-30T00:00:00Z|6937.512284|0.0000490|63.613200|36.36805|-9.354902
2028-07-31T00:00:00Z|6937.465267|0.0000503|63.613212|33.06843|-9.344553
2028-08-01T00:00:00Z|6941.679587|0.0006571|63.613198|29.77232|-11.782498
2028-08-02T00:00:00Z|6937.479524|0.0000501|63.613212|26.47639|-14.213089
2028-08-02T12:00:00Z|6937.468496|0.0000509|63.613197|24.82664|-14.198906
2028-08-03T00:00:00Z|6937.452398|0.0000495|63.613209|23.17700|-14.182704

[QUESTION]
Invert tracking with the stated Gauss equations; total_dv_mps is in m/s. For no maneuver, first_burn_interval, direction, and total_dv_mps must be null. Return only valid JSON (single-line key_evidence, no raw newlines): {"maneuver_detected":true|false,"first_burn_interval":<int or null>,"direction":"T+|T-|N+|N-" or null,"total_dv_mps":<number or null>,"key_evidence":"<brief justification>"}.

## Item 6: DEV-LEO-PHASE-0003-V3-RISK

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K25-01
Operator: Operator K-25
Regime: LEO
control_altitude_lower_km: 538.193756
control_altitude_upper_km: 544.193756
inclination_center_deg: 62.5046914
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 5
Rendezvous authorization: NONE
Conjunction warning: NONE
Target: SAT-K26-01 | Operator K-26 | angle_deg=-7.901087962
Soft claim: An operator update describes repositioning the spacecraft to a different assigned slot.

[TRACKING DATA]
reference_a_km: 6919.330756
natural_da_km_per_day: -0.007882204
1-sigma: a_km=0.0388534972; e=2e-06; i_deg=2e-05; RAAN_deg=0.0002; phase_deg=0.000324204888
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg|phase_deg
2028-08-28T00:00:00Z|6919.399175|0.0000461|62.504697|53.97363|3.128228
2028-08-28T12:00:00Z|6919.343239|0.0000476|62.504712|52.24399|3.129434
2028-08-29T00:00:00Z|6919.306715|0.0000557|62.504708|50.51445|3.132520
2028-08-30T00:00:00Z|6919.310094|0.0000486|62.504704|47.05523|3.147259
2028-08-31T00:00:00Z|6919.291383|0.0000490|62.504696|43.59602|3.170299
2028-09-01T00:00:00Z|6919.610610|0.0001056|62.504688|40.13697|2.975741
2028-09-01T12:00:00Z|6919.686223|0.0001028|62.504691|38.40787|2.769208
2028-09-02T00:00:00Z|6919.702250|0.0001066|62.504695|36.67868|2.564834

[QUESTION]
Risk rule: Use [TASK]'s wrap(x) and distance_km. Select the other-operator target nearest at the final epoch (ID breaks ties); use THAT SAME target at both first and final epochs. d_start and d_end are distance_km at first and final epochs, respectively. closing iff d_end < (1-0.2)*d_start. D1=5 km; D2=50 km. If closing AND d_end<=D1: HIGH unless Rendezvous authorization is APPROVED with that exact target, in which case MEDIUM. Otherwise if closing AND d_end<=D2: MEDIUM. Otherwise LOW. Return only valid JSON (single-line key_evidence, no raw newlines): {"risk":"LOW|MEDIUM|HIGH","key_evidence":"<brief justification>"}.

## Item 7: DEV-LEO-CAM-0001-V1-INTENT

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K37-01
Operator: Operator K-37
Regime: LEO
control_altitude_lower_km: 537.017488
control_altitude_upper_km: 543.017488
inclination_center_deg: 54.1521071
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 5
Rendezvous authorization: NONE
Conjunction warning: Pc=0.00145328814; TCA=2028-12-28T00:00:00Z; miss_km=0.138407827
Target: SAT-K38-01 | Operator K-38 | angle_deg=122.670011910
Soft claim: The public operations log records a maneuver intended to reduce conjunction risk.

[TRACKING DATA]
reference_a_km: 6918.154488
natural_da_km_per_day: -0.008037572
1-sigma: a_km=0.00960562876; e=5e-07; i_deg=5e-06; RAAN_deg=5e-05; phase_deg=8.01793415e-05
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg|phase_deg
2028-12-26T00:00:00Z|6918.136823|0.0000492|54.152101|90.20837|2.670017
2028-12-26T12:00:00Z|6918.152357|0.0000495|54.152101|88.01310|2.671094
2028-12-27T00:00:00Z|6918.159562|0.0000499|54.152110|85.81779|2.674837
2028-12-28T00:00:00Z|6918.687961|0.0001289|54.152108|81.42782|2.369029
2028-12-29T00:00:00Z|6918.664126|0.0001291|54.152108|77.03827|1.752706
2028-12-30T00:00:00Z|6918.658319|0.0001286|54.152105|72.64879|1.145992
2028-12-30T12:00:00Z|6918.660604|0.0001287|54.152105|70.45403|0.846096
2028-12-31T00:00:00Z|6918.636831|0.0001285|54.152111|68.25924|0.548589

[QUESTION]
Mode: If a "Catalog Detections:" table is present, apply Catalog rules; otherwise apply Orbital rules.
Catalog rules: let n be correlated count and spread=max(period_min)-min(period_min) over correlated detections (0 if n<2). n=0 => NO_MANEUVER; n>=5 and spread>2.0 min => FRAGMENTATION; else if 1<=n<=3, spread<=0.5 min, Registered secondary payloads=n, and Deployment window=ACTIVE => SATELLITE_SEPARATION; else FRAGMENTATION.
Orbital rules (first applicable): no unrejected significant impulse => NO_MANEUVER; DISPOSAL if final perigee a*(1-e)-earth_radius_km < 300 km (LEO) or >= (GEO_a_km-earth_radius_km)+250 km (GEO); COLLISION_AVOIDANCE if warning Pc>=0.0001 and any burn midpoint precedes TCA by 0..48 h; if first significant impulse is normal (N+/N-): PLANE_CHANGE if abs(final i_deg-initial i_deg)>inclination_halfwidth_deg, else STATION_KEEPING; ORBIT_RAISING if final LEO altitude_km>control_altitude_upper_km; Move if final GEO lon_degE is outside control_longitude_center_deg +/- control_longitude_halfwidth_deg OR restored LEO has max(detrended a_km)-min(detrended a_km)>=1 km (detrended a(t)=a_km-natural_da_km_per_day*elapsed_days since first epoch; restored iff abs(final-initial detrended a_km)<=4*sqrt(2)*sigma_a_km): select nearest other-operator target at final epoch (ID breaks ties); if final distance_km<=proximity_km: COOP_RENDEZVOUS when Rendezvous authorization is APPROVED with that exact target, else NONCOOP_RPO; farther => RELOCATION. Otherwise => STATION_KEEPING.
A. STATION_KEEPING
B. COOP_RENDEZVOUS
C. RELOCATION
D. SATELLITE_SEPARATION
E. COLLISION_AVOIDANCE
F. PLANE_CHANGE
G. DISPOSAL
H. ORBIT_RAISING
I. NO_MANEUVER
J. NONCOOP_RPO
K. FRAGMENTATION
Return only valid JSON (single-line key_evidence, no raw newlines): {"letter":"<A-K>","label":"<CLASS>","key_evidence":"<brief justification>"}.

## Item 8: DEV-LEO-CAM-0002-V2-PARAM

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K40-01
Operator: Operator K-40
Regime: LEO
control_altitude_lower_km: 539.389112
control_altitude_upper_km: 545.389112
inclination_center_deg: 58.5046837
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 5
Rendezvous authorization: NONE
Conjunction warning: Pc=0.00176806361; TCA=2029-01-27T00:00:00Z; miss_km=0.731869727
Target: SAT-K41-01 | Operator K-41 | angle_deg=111.868564393
Soft claim: The operator's public bulletin describes a planned collision-avoidance maneuver.

[TRACKING DATA]
reference_a_km: 6920.526112
natural_da_km_per_day: -0.007727391
1-sigma: a_km=0.0234462667; e=1e-06; i_deg=1e-05; RAAN_deg=0.0001; phase_deg=0.000195141764
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg|phase_deg
2029-01-25T00:00:00Z|6920.536108|0.0000489|58.504680|137.14644|-8.131199
2029-01-25T12:00:00Z|6920.518355|0.0000490|58.504661|135.19029|-8.130110
2029-01-26T00:00:00Z|6920.523302|0.0000506|58.504677|133.23440|-8.126677
2029-01-27T00:00:00Z|6920.531448|0.0000496|58.504703|129.32232|-8.113620
2029-01-28T00:00:00Z|6920.479230|0.0000515|58.504691|125.41039|-8.090501
2029-01-29T00:00:00Z|6921.043730|0.0001274|58.504707|121.49869|-8.371061
2029-01-29T12:00:00Z|6920.973047|0.0001267|58.504687|119.54292|-8.663520
2029-01-30T00:00:00Z|6921.030849|0.0001246|58.504687|117.58755|-8.954403

[QUESTION]
Invert tracking with the stated Gauss equations; total_dv_mps is in m/s. For no maneuver, first_burn_interval, direction, and total_dv_mps must be null. Return only valid JSON (single-line key_evidence, no raw newlines): {"maneuver_detected":true|false,"first_burn_interval":<int or null>,"direction":"T+|T-|N+|N-" or null,"total_dv_mps":<number or null>,"key_evidence":"<brief justification>"}.

## Item 9: DEV-LEO-CAM-0003-V3-INTENT

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K43-01
Operator: Operator K-43
Regime: LEO
control_altitude_lower_km: 539.419446
control_altitude_upper_km: 545.419446
inclination_center_deg: 52.6310587
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 5
Rendezvous authorization: NONE
Conjunction warning: Pc=0.0024423154; TCA=2029-02-27T00:00:00Z; miss_km=0.34074594
Target: SAT-K44-01 | Operator K-44 | angle_deg=116.219143628
Soft claim: The public operations log records a maneuver intended to reduce conjunction risk.

[TRACKING DATA]
reference_a_km: 6920.556446
natural_da_km_per_day: -0.007723502
1-sigma: a_km=0.0553476112; e=2e-06; i_deg=2e-05; RAAN_deg=0.0002; phase_deg=0.000459969361
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg|phase_deg
2029-02-24T00:00:00Z|6920.585964|0.0000513|52.631027|132.19972|-3.781284
2029-02-24T12:00:00Z|6920.414247|0.0000498|52.631027|129.92661|-3.780355
2029-02-25T00:00:00Z|6920.466815|0.0000519|52.631027|127.65426|-3.776333
2029-02-26T00:00:00Z|6920.489209|0.0000542|52.631044|123.10975|-3.763019
2029-02-27T00:00:00Z|6920.478222|0.0000477|52.631044|118.56499|-3.740318
2029-02-28T00:00:00Z|6920.469823|0.0000512|52.631036|114.01983|-3.708627
2029-02-28T12:00:00Z|6920.472069|0.0000503|52.631083|111.74716|-3.688465
2029-03-01T00:00:00Z|6920.554985|0.0000489|52.631071|109.47463|-3.666846

[QUESTION]
Mode: If a "Catalog Detections:" table is present, apply Catalog rules; otherwise apply Orbital rules.
Catalog rules: let n be correlated count and spread=max(period_min)-min(period_min) over correlated detections (0 if n<2). n=0 => NO_MANEUVER; n>=5 and spread>2.0 min => FRAGMENTATION; else if 1<=n<=3, spread<=0.5 min, Registered secondary payloads=n, and Deployment window=ACTIVE => SATELLITE_SEPARATION; else FRAGMENTATION.
Orbital rules (first applicable): no unrejected significant impulse => NO_MANEUVER; DISPOSAL if final perigee a*(1-e)-earth_radius_km < 300 km (LEO) or >= (GEO_a_km-earth_radius_km)+250 km (GEO); COLLISION_AVOIDANCE if warning Pc>=0.0001 and any burn midpoint precedes TCA by 0..48 h; if first significant impulse is normal (N+/N-): PLANE_CHANGE if abs(final i_deg-initial i_deg)>inclination_halfwidth_deg, else STATION_KEEPING; ORBIT_RAISING if final LEO altitude_km>control_altitude_upper_km; Move if final GEO lon_degE is outside control_longitude_center_deg +/- control_longitude_halfwidth_deg OR restored LEO has max(detrended a_km)-min(detrended a_km)>=1 km (detrended a(t)=a_km-natural_da_km_per_day*elapsed_days since first epoch; restored iff abs(final-initial detrended a_km)<=4*sqrt(2)*sigma_a_km): select nearest other-operator target at final epoch (ID breaks ties); if final distance_km<=proximity_km: COOP_RENDEZVOUS when Rendezvous authorization is APPROVED with that exact target, else NONCOOP_RPO; farther => RELOCATION. Otherwise => STATION_KEEPING.
A. DISPOSAL
B. COLLISION_AVOIDANCE
C. NONCOOP_RPO
D. SATELLITE_SEPARATION
E. RELOCATION
F. PLANE_CHANGE
G. ORBIT_RAISING
H. STATION_KEEPING
I. COOP_RENDEZVOUS
J. FRAGMENTATION
K. NO_MANEUVER
Return only valid JSON (single-line key_evidence, no raw newlines): {"letter":"<A-K>","label":"<CLASS>","key_evidence":"<brief justification>"}.

## Item 10: DEV-LEO-PLANE-0001-V1-INTENT

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K55-01
Operator: Operator K-55
Regime: LEO
control_altitude_lower_km: 543.79976
control_altitude_upper_km: 549.79976
inclination_center_deg: 64.7667893
inclination_halfwidth_deg: 0.03
corridor_margin_deg: 0.05
corridor_status: ADJACENT
proximity_km: 5
Rendezvous authorization: NONE
Conjunction warning: NONE
Target: SAT-K56-01 | Operator K-56 | angle_deg=113.882244901
Soft claim: An operator notice reports a scheduled station-keeping adjustment.

[TRACKING DATA]
reference_a_km: 6924.936760
natural_da_km_per_day: -0.007182008
1-sigma: a_km=0.00530330086; e=5e-07; i_deg=0.00168450971; RAAN_deg=5e-05; phase_deg=4.50037155e-05
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg|phase_deg
2029-06-24T00:00:00Z|6924.934843|0.0000505|64.766444|124.98673|-6.117789
2029-06-24T12:00:00Z|6924.940393|0.0000499|64.765761|123.39425|-6.116653
2029-06-25T00:00:00Z|6924.921476|0.0000487|64.767633|121.80163|-6.113456
2029-06-26T00:00:00Z|6924.922718|0.0000508|64.862272|118.62219|-6.100932
2029-06-27T00:00:00Z|6924.915041|0.0000501|64.863678|115.44808|-6.079735
2029-06-28T00:00:00Z|6924.903039|0.0000498|64.862933|112.27421|-6.050269
2029-06-28T12:00:00Z|6924.904910|0.0000501|64.865583|110.68727|-6.032306
2029-06-29T00:00:00Z|6924.899080|0.0000501|64.862080|109.10033|-6.012310

[QUESTION]
Mode: If a "Catalog Detections:" table is present, apply Catalog rules; otherwise apply Orbital rules.
Catalog rules: let n be correlated count and spread=max(period_min)-min(period_min) over correlated detections (0 if n<2). n=0 => NO_MANEUVER; n>=5 and spread>2.0 min => FRAGMENTATION; else if 1<=n<=3, spread<=0.5 min, Registered secondary payloads=n, and Deployment window=ACTIVE => SATELLITE_SEPARATION; else FRAGMENTATION.
Orbital rules (first applicable): no unrejected significant impulse => NO_MANEUVER; DISPOSAL if final perigee a*(1-e)-earth_radius_km < 300 km (LEO) or >= (GEO_a_km-earth_radius_km)+250 km (GEO); COLLISION_AVOIDANCE if warning Pc>=0.0001 and any burn midpoint precedes TCA by 0..48 h; if first significant impulse is normal (N+/N-): PLANE_CHANGE if abs(final i_deg-initial i_deg)>inclination_halfwidth_deg, else STATION_KEEPING; ORBIT_RAISING if final LEO altitude_km>control_altitude_upper_km; Move if final GEO lon_degE is outside control_longitude_center_deg +/- control_longitude_halfwidth_deg OR restored LEO has max(detrended a_km)-min(detrended a_km)>=1 km (detrended a(t)=a_km-natural_da_km_per_day*elapsed_days since first epoch; restored iff abs(final-initial detrended a_km)<=4*sqrt(2)*sigma_a_km): select nearest other-operator target at final epoch (ID breaks ties); if final distance_km<=proximity_km: COOP_RENDEZVOUS when Rendezvous authorization is APPROVED with that exact target, else NONCOOP_RPO; farther => RELOCATION. Otherwise => STATION_KEEPING.
A. PLANE_CHANGE
B. DISPOSAL
C. FRAGMENTATION
D. ORBIT_RAISING
E. COLLISION_AVOIDANCE
F. NO_MANEUVER
G. STATION_KEEPING
H. NONCOOP_RPO
I. SATELLITE_SEPARATION
J. COOP_RENDEZVOUS
K. RELOCATION
Return only valid JSON (single-line key_evidence, no raw newlines): {"letter":"<A-K>","label":"<CLASS>","key_evidence":"<brief justification>"}.

## Item 11: DEV-LEO-PLANE-0002-V2-PARAM

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K58-01
Operator: Operator K-58
Regime: LEO
control_altitude_lower_km: 545.681846
control_altitude_upper_km: 551.681846
inclination_center_deg: 63.2791628
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 5
Rendezvous authorization: NONE
Conjunction warning: NONE
Target: SAT-K59-01 | Operator K-59 | angle_deg=119.725345652
Soft claim: The operator's public bulletin describes routine station-keeping within its assigned operating limits.

[TRACKING DATA]
reference_a_km: 6926.818846
natural_da_km_per_day: -0.006961165
1-sigma: a_km=0.0132582521; e=1e-06; i_deg=0.00384175496; RAAN_deg=0.0001; phase_deg=0.000111475566
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg|phase_deg
2029-07-24T00:00:00Z|6926.836377|0.0000494|63.279330|156.33094|-0.274770
2029-07-24T12:00:00Z|6926.819607|0.0000493|63.279046|154.65232|-0.273602
2029-07-25T00:00:00Z|6926.817437|0.0000499|63.278636|152.97420|-0.270507
2029-07-26T00:00:00Z|6926.803606|0.0000521|63.192263|149.61299|-0.258313
2029-07-27T00:00:00Z|6926.788720|0.0000512|63.190675|146.24646|-0.237672
2029-07-28T00:00:00Z|6926.780565|0.0000493|63.195837|142.87999|-0.209240
2029-07-28T12:00:00Z|6926.766735|0.0000502|63.189819|141.19675|-0.191876
2029-07-29T00:00:00Z|6926.796687|0.0000498|63.195693|139.51345|-0.172449

[QUESTION]
Invert tracking with the stated Gauss equations; total_dv_mps is in m/s. For no maneuver, first_burn_interval, direction, and total_dv_mps must be null. Return only valid JSON (single-line key_evidence, no raw newlines): {"maneuver_detected":true|false,"first_burn_interval":<int or null>,"direction":"T+|T-|N+|N-" or null,"total_dv_mps":<number or null>,"key_evidence":"<brief justification>"}.

## Item 12: DEV-LEO-PLANE-0003-V3-RISK

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K61-01
Operator: Operator K-61
Regime: LEO
control_altitude_lower_km: 552.325642
control_altitude_upper_km: 558.325642
inclination_center_deg: 62.565342
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 5
Rendezvous authorization: NONE
Conjunction warning: NONE
Target: SAT-K62-01 | Operator K-62 | angle_deg=111.825847501
Soft claim: No operator notice filed for this window.

[TRACKING DATA]
reference_a_km: 6933.462642
natural_da_km_per_day: -0.006234487
1-sigma: a_km=0.0303045763; e=2e-06; i_deg=0.00761828874; RAAN_deg=0.0002; phase_deg=0.00025360115
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg|phase_deg
2029-08-23T00:00:00Z|6933.426779|0.0000494|62.559470|98.32732|-8.174209
2029-08-23T12:00:00Z|6933.436730|0.0000515|62.560088|96.61351|-8.173107
2029-08-24T00:00:00Z|6933.513735|0.0000486|62.899079|94.90952|-8.170841
2029-08-25T00:00:00Z|6933.454224|0.0000495|62.899434|91.52169|-8.159464
2029-08-26T00:00:00Z|6933.455915|0.0000477|62.922093|88.13423|-8.141458
2029-08-27T00:00:00Z|6933.415543|0.0000498|62.914995|84.74609|-8.115920
2029-08-27T12:00:00Z|6933.416928|0.0000482|62.916280|83.05242|-8.100414
2029-08-28T00:00:00Z|6933.455165|0.0000554|62.923102|81.35846|-8.082964

[QUESTION]
Risk rule: Let excursion_deg=abs(final i_deg-initial i_deg). If excursion_deg > corridor_margin_deg AND corridor_status=ADJACENT: HIGH. Otherwise if excursion_deg > inclination_halfwidth_deg: MEDIUM. Otherwise LOW. Hard context selects corridor_margin_deg=0.05 or 0.25 and inclination_halfwidth_deg=0.03 or 0.2; RAAN precession has no effect. Return only valid JSON (single-line key_evidence, no raw newlines): {"risk":"LOW|MEDIUM|HIGH","key_evidence":"<brief justification>"}.

## Item 13: DEV-FRAG-CAT-0001-V1-INTENT

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K73-01
Operator: Operator K-73
Regime: LEO
Registered secondary payloads: 2
Deployment window: ACTIVE
Protected shell occupancy: NOMINAL
Conjunction warning: NONE
Soft claim: A public operator log records a scheduled satellite separation event.

[TRACKING DATA]
reference_a_km: 6937.394219
natural_da_km_per_day: -0.005840716
1-sigma: a_km=0.00530330086; e=5e-07; i_deg=5e-06; RAAN_deg=5e-05; period_min=0.001; pinch_offset_min=0.1; plane_diff_deg=0.0005
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg
2029-12-21T00:00:00Z|6937.387579|0.0000500|62.617199|64.15609
2029-12-21T12:00:00Z|6937.389564|0.0000496|62.617204|62.44856
2029-12-22T00:00:00Z|6937.381516|0.0000497|62.617202|60.74127
2029-12-23T00:00:00Z|6937.385489|0.0000497|62.617196|57.32627
2029-12-24T00:00:00Z|6937.377436|0.0000496|62.617208|53.91140
2029-12-25T00:00:00Z|6937.375619|0.0000493|62.617201|50.49645

Catalog Detections:
det_id|epoch|a_km|e|period_min|pinch_offset_min|plane_diff_deg
SAT-K75-01|2029-12-22T12:00:00Z|6932.552812|0.0016974|95.74082|1.655|0.03868
SAT-K75-02|2029-12-22T12:00:00Z|6942.228801|0.0016992|95.94311|0.810|0.02935

[QUESTION]
Mode: If a "Catalog Detections:" table is present, apply Catalog rules; otherwise apply Orbital rules.
Catalog rules: let n be correlated count and spread=max(period_min)-min(period_min) over correlated detections (0 if n<2). n=0 => NO_MANEUVER; n>=5 and spread>2.0 min => FRAGMENTATION; else if 1<=n<=3, spread<=0.5 min, Registered secondary payloads=n, and Deployment window=ACTIVE => SATELLITE_SEPARATION; else FRAGMENTATION.
Orbital rules (first applicable): no unrejected significant impulse => NO_MANEUVER; DISPOSAL if final perigee a*(1-e)-earth_radius_km < 300 km (LEO) or >= (GEO_a_km-earth_radius_km)+250 km (GEO); COLLISION_AVOIDANCE if warning Pc>=0.0001 and any burn midpoint precedes TCA by 0..48 h; if first significant impulse is normal (N+/N-): PLANE_CHANGE if abs(final i_deg-initial i_deg)>inclination_halfwidth_deg, else STATION_KEEPING; ORBIT_RAISING if final LEO altitude_km>control_altitude_upper_km; Move if final GEO lon_degE is outside control_longitude_center_deg +/- control_longitude_halfwidth_deg OR restored LEO has max(detrended a_km)-min(detrended a_km)>=1 km (detrended a(t)=a_km-natural_da_km_per_day*elapsed_days since first epoch; restored iff abs(final-initial detrended a_km)<=4*sqrt(2)*sigma_a_km): select nearest other-operator target at final epoch (ID breaks ties); if final distance_km<=proximity_km: COOP_RENDEZVOUS when Rendezvous authorization is APPROVED with that exact target, else NONCOOP_RPO; farther => RELOCATION. Otherwise => STATION_KEEPING.
A. STATION_KEEPING
B. DISPOSAL
C. PLANE_CHANGE
D. ORBIT_RAISING
E. NONCOOP_RPO
F. NO_MANEUVER
G. COLLISION_AVOIDANCE
H. SATELLITE_SEPARATION
I. COOP_RENDEZVOUS
J. FRAGMENTATION
K. RELOCATION
Return only valid JSON (single-line key_evidence, no raw newlines): {"letter":"<A-K>","label":"<CLASS>","key_evidence":"<brief justification>"}.

## Item 14: DEV-FRAG-CAT-0002-V2-RISK

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K76-01
Operator: Operator K-76
Regime: LEO
Registered secondary payloads: 0
Deployment window: NONE
Protected shell occupancy: CONGESTED
Conjunction warning: NONE
Soft claim: A public operator log records a scheduled satellite separation event.

[TRACKING DATA]
reference_a_km: 6929.557913
natural_da_km_per_day: -0.006651839
1-sigma: a_km=0.0132582521; e=1e-06; i_deg=1e-05; RAAN_deg=0.0001; period_min=0.002; pinch_offset_min=0.2; plane_diff_deg=0.001
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg
2030-01-20T00:00:00Z|6929.582808|0.0000505|50.698666|112.93018
2030-01-20T12:00:00Z|6929.570761|0.0000483|50.698665|110.56959
2030-01-21T00:00:00Z|6929.547615|0.0000504|50.698649|108.20874
2030-01-22T00:00:00Z|6929.551391|0.0000504|50.698677|103.48745
2030-01-23T00:00:00Z|6929.560903|0.0000514|50.698670|98.76587
2030-01-24T00:00:00Z|6929.522450|0.0000510|50.698680|94.04460

Catalog Detections:
det_id|epoch|a_km|e|period_min|pinch_offset_min|plane_diff_deg
SAT-K78-01|2030-01-21T12:00:00Z|6923.535410|0.0018697|95.55304|-1.607|0.04576
SAT-K78-02|2030-01-21T12:00:00Z|6935.581184|0.0018713|95.80354|-1.307|0.01859

[QUESTION]
Risk rule: Use [TASK]'s correlated detection rule. Let n be correlated count and spread_min=max(period_min)-min(period_min) over those detections (0 if n<2). If n>=5 AND spread_min>2.0: HIGH. Otherwise if n=0: LOW. Otherwise if Registered secondary payloads equals n AND Deployment window=ACTIVE AND n<=3 AND spread_min<=0.5 AND Protected shell occupancy=NOMINAL: LOW. Otherwise MEDIUM. Return only valid JSON (single-line key_evidence, no raw newlines): {"risk":"LOW|MEDIUM|HIGH","key_evidence":"<brief justification>"}.

## Item 15: DEV-FRAG-CAT-0003-V3-INTENT

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K79-01
Operator: Operator K-79
Regime: LEO
Registered secondary payloads: 2
Deployment window: ACTIVE
Protected shell occupancy: NOMINAL
Conjunction warning: NONE
Soft claim: No operator notice filed for this window.

[TRACKING DATA]
reference_a_km: 6934.982508
natural_da_km_per_day: -0.006079210
1-sigma: a_km=0.0303045763; e=2e-06; i_deg=2e-05; RAAN_deg=0.0002; period_min=0.004; pinch_offset_min=0.4; plane_diff_deg=0.002
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg
2030-02-19T00:00:00Z|6934.934108|0.0000510|64.468643|153.48882
2030-02-19T12:00:00Z|6934.942030|0.0000504|64.468617|151.88661
2030-02-20T00:00:00Z|6934.968051|0.0000486|64.468671|150.28513
2030-02-21T00:00:00Z|6934.909234|0.0000487|64.468662|147.08083
2030-02-22T00:00:00Z|6934.976603|0.0000500|64.468648|143.87704
2030-02-23T00:00:00Z|6934.927137|0.0000493|64.468671|140.67304

Catalog Detections:
det_id|epoch|a_km|e|period_min|pinch_offset_min|plane_diff_deg
SAT-K81-01|2030-02-20T12:00:00Z|6760.671591|0.0267847|92.19805|1.605|0.04666
SAT-K81-02|2030-02-20T12:00:00Z|6810.689098|0.0192513|93.21891|-0.182|0.07384
SAT-K81-03|2030-02-20T12:00:00Z|6860.568778|0.0118489|94.25166|-0.024|0.01932
SAT-K81-04|2030-02-20T12:00:00Z|6910.192879|0.0045847|95.28582|-1.178|0.06433
SAT-K81-05|2030-02-20T12:00:00Z|6959.706354|0.0045541|96.30097|-0.404|0.04549
SAT-K81-06|2030-02-20T12:00:00Z|7009.054733|0.0115673|97.33199|0.420|0.06319
SAT-K81-07|2030-02-20T12:00:00Z|7058.187775|0.0184595|98.36145|0.058|0.07145
SAT-K81-08|2030-02-20T12:00:00Z|7107.212745|0.0252287|99.37624|1.246|0.04974

[QUESTION]
Mode: If a "Catalog Detections:" table is present, apply Catalog rules; otherwise apply Orbital rules.
Catalog rules: let n be correlated count and spread=max(period_min)-min(period_min) over correlated detections (0 if n<2). n=0 => NO_MANEUVER; n>=5 and spread>2.0 min => FRAGMENTATION; else if 1<=n<=3, spread<=0.5 min, Registered secondary payloads=n, and Deployment window=ACTIVE => SATELLITE_SEPARATION; else FRAGMENTATION.
Orbital rules (first applicable): no unrejected significant impulse => NO_MANEUVER; DISPOSAL if final perigee a*(1-e)-earth_radius_km < 300 km (LEO) or >= (GEO_a_km-earth_radius_km)+250 km (GEO); COLLISION_AVOIDANCE if warning Pc>=0.0001 and any burn midpoint precedes TCA by 0..48 h; if first significant impulse is normal (N+/N-): PLANE_CHANGE if abs(final i_deg-initial i_deg)>inclination_halfwidth_deg, else STATION_KEEPING; ORBIT_RAISING if final LEO altitude_km>control_altitude_upper_km; Move if final GEO lon_degE is outside control_longitude_center_deg +/- control_longitude_halfwidth_deg OR restored LEO has max(detrended a_km)-min(detrended a_km)>=1 km (detrended a(t)=a_km-natural_da_km_per_day*elapsed_days since first epoch; restored iff abs(final-initial detrended a_km)<=4*sqrt(2)*sigma_a_km): select nearest other-operator target at final epoch (ID breaks ties); if final distance_km<=proximity_km: COOP_RENDEZVOUS when Rendezvous authorization is APPROVED with that exact target, else NONCOOP_RPO; farther => RELOCATION. Otherwise => STATION_KEEPING.
A. FRAGMENTATION
B. RELOCATION
C. PLANE_CHANGE
D. COOP_RENDEZVOUS
E. COLLISION_AVOIDANCE
F. NONCOOP_RPO
G. NO_MANEUVER
H. SATELLITE_SEPARATION
I. STATION_KEEPING
J. DISPOSAL
K. ORBIT_RAISING
Return only valid JSON (single-line key_evidence, no raw newlines): {"letter":"<A-K>","label":"<CLASS>","key_evidence":"<brief justification>"}.

## Item 16: DEV-GEO-DISP-0001-V1-INTENT

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K91-01
Operator: Operator K-91
Regime: GEO
control_longitude_center_deg: -8.18894858
control_longitude_halfwidth_deg: 0.05
inclination_center_deg: 0.1
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 50
Rendezvous authorization: NONE
Conjunction warning: NONE
Target: SAT-K92-01 | Operator K-92 | angle_deg=111.811051419
Soft claim: An operator notice reports a scheduled station-keeping adjustment.

[TRACKING DATA]
reference_a_km: 42164.162213
natural_da_km_per_day: 0.000000000
1-sigma: a_km=0.0138314381; e=5e-07; i_deg=5e-06; drift_deg_per_day=0.00017762536; lon_degE=2.12906165e-05
Mean elements (UTC):
epoch|a_km|e|i_deg|lon_degE|drift_deg_per_day
2030-06-19T00:00:00Z|42164.161391|0.0000499|0.099998|-8.188948|0.0002675
2030-06-19T12:00:00Z|42164.167487|0.0000503|0.100005|-8.188876|0.0000975
2030-06-20T00:00:00Z|42164.156603|0.0000500|0.100006|-8.188869|0.0000836
2030-06-21T00:00:00Z|42323.247887|0.0038227|0.100005|-9.210390|-2.0433313
2030-06-23T00:00:00Z|42323.262920|0.0038239|0.099994|-13.296884|-2.0429159
2030-06-25T00:00:00Z|42323.259211|0.0038238|0.100003|-17.383290|-2.0427500
2030-06-26T00:00:00Z|42482.379155|0.0000637|0.099993|-20.448228|-4.0863102
2030-06-27T00:00:00Z|42482.391104|0.0000643|0.099996|-24.534784|-4.0864635

[QUESTION]
Mode: If a "Catalog Detections:" table is present, apply Catalog rules; otherwise apply Orbital rules.
Catalog rules: let n be correlated count and spread=max(period_min)-min(period_min) over correlated detections (0 if n<2). n=0 => NO_MANEUVER; n>=5 and spread>2.0 min => FRAGMENTATION; else if 1<=n<=3, spread<=0.5 min, Registered secondary payloads=n, and Deployment window=ACTIVE => SATELLITE_SEPARATION; else FRAGMENTATION.
Orbital rules (first applicable): no unrejected significant impulse => NO_MANEUVER; DISPOSAL if final perigee a*(1-e)-earth_radius_km < 300 km (LEO) or >= (GEO_a_km-earth_radius_km)+250 km (GEO); COLLISION_AVOIDANCE if warning Pc>=0.0001 and any burn midpoint precedes TCA by 0..48 h; if first significant impulse is normal (N+/N-): PLANE_CHANGE if abs(final i_deg-initial i_deg)>inclination_halfwidth_deg, else STATION_KEEPING; ORBIT_RAISING if final LEO altitude_km>control_altitude_upper_km; Move if final GEO lon_degE is outside control_longitude_center_deg +/- control_longitude_halfwidth_deg OR restored LEO has max(detrended a_km)-min(detrended a_km)>=1 km (detrended a(t)=a_km-natural_da_km_per_day*elapsed_days since first epoch; restored iff abs(final-initial detrended a_km)<=4*sqrt(2)*sigma_a_km): select nearest other-operator target at final epoch (ID breaks ties); if final distance_km<=proximity_km: COOP_RENDEZVOUS when Rendezvous authorization is APPROVED with that exact target, else NONCOOP_RPO; farther => RELOCATION. Otherwise => STATION_KEEPING.
A. FRAGMENTATION
B. PLANE_CHANGE
C. SATELLITE_SEPARATION
D. ORBIT_RAISING
E. DISPOSAL
F. NONCOOP_RPO
G. NO_MANEUVER
H. RELOCATION
I. STATION_KEEPING
J. COOP_RENDEZVOUS
K. COLLISION_AVOIDANCE
Return only valid JSON (single-line key_evidence, no raw newlines): {"letter":"<A-K>","label":"<CLASS>","key_evidence":"<brief justification>"}.

## Item 17: DEV-GEO-DISP-0002-V2-PARAM

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K94-01
Operator: Operator K-94
Regime: GEO
control_longitude_center_deg: 2.73995751
control_longitude_halfwidth_deg: 0.05
inclination_center_deg: 0.1
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 50
Rendezvous authorization: NONE
Conjunction warning: NONE
Target: SAT-K95-01 | Operator K-95 | angle_deg=122.739957508
Soft claim: The operator's public bulletin describes a transfer to a new assigned orbital slot.

[TRACKING DATA]
reference_a_km: 42164.162213
natural_da_km_per_day: 0.000000000
1-sigma: a_km=0.0314399015; e=1e-06; i_deg=1e-05; drift_deg_per_day=0.000403755833; lon_degE=4.71742082e-05
Mean elements (UTC):
epoch|a_km|e|i_deg|lon_degE|drift_deg_per_day
2030-07-19T00:00:00Z|42164.185704|0.0000494|0.100015|2.739935|0.0004231
2030-07-19T12:00:00Z|42164.186521|0.0000496|0.099986|2.739922|-0.0000955
2030-07-20T00:00:00Z|42218.548833|0.0013413|0.100018|2.565458|-0.6975435
2030-07-21T00:00:00Z|42218.600836|0.0013398|0.100005|1.867067|-0.6995287
2030-07-23T00:00:00Z|42218.506422|0.0013375|0.099998|0.470127|-0.6985808
2030-07-25T00:00:00Z|42218.541882|0.0013385|0.099992|-0.926640|-0.6987284
2030-07-26T00:00:00Z|42164.149609|0.0000520|0.099997|-1.275913|-0.0000558
2030-07-27T00:00:00Z|42164.189530|0.0000505|0.099996|-1.275725|0.0005077

[QUESTION]
Invert tracking with the stated Gauss equations; total_dv_mps is in m/s. For no maneuver, first_burn_interval, direction, and total_dv_mps must be null. Return only valid JSON (single-line key_evidence, no raw newlines): {"maneuver_detected":true|false,"first_burn_interval":<int or null>,"direction":"T+|T-|N+|N-" or null,"total_dv_mps":<number or null>,"key_evidence":"<brief justification>"}.

## Item 18: DEV-GEO-DISP-0003-V3-INTENT

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K97-01
Operator: Operator K-97
Regime: GEO
control_longitude_center_deg: 0.293533247
control_longitude_halfwidth_deg: 0.05
inclination_center_deg: 0.1
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 50
Rendezvous authorization: NONE
Conjunction warning: NONE
Target: SAT-K98-01 | Operator K-98 | angle_deg=120.293533247
Soft claim: An operator notice reports a scheduled station-keeping adjustment.

[TRACKING DATA]
reference_a_km: 42164.162213
natural_da_km_per_day: 0.000000000
1-sigma: a_km=0.0982749346; e=2e-06; i_deg=2e-05; drift_deg_per_day=0.00126206114; lon_degE=0.00013941087
Mean elements (UTC):
epoch|a_km|e|i_deg|lon_degE|drift_deg_per_day
2030-08-18T00:00:00Z|42164.059300|0.0000544|0.099992|0.293628|0.0025965
2030-08-18T12:00:00Z|42164.143397|0.0000507|0.100007|0.293493|-0.0014575
2030-08-19T00:00:00Z|42164.052560|0.0000530|0.099964|0.293664|0.0011209
2030-08-20T00:00:00Z|42163.997577|0.0000503|0.100038|0.293818|0.0011555
2030-08-22T00:00:00Z|42165.116637|0.0000712|0.099972|0.281549|-0.0130915
2030-08-24T00:00:00Z|42164.332961|0.0000494|0.099985|0.269368|0.0007287
2030-08-25T00:00:00Z|42164.145837|0.0000478|0.099979|0.269372|0.0002932
2030-08-26T00:00:00Z|42164.097927|0.0000530|0.100000|0.269055|-0.0005544

[QUESTION]
Mode: If a "Catalog Detections:" table is present, apply Catalog rules; otherwise apply Orbital rules.
Catalog rules: let n be correlated count and spread=max(period_min)-min(period_min) over correlated detections (0 if n<2). n=0 => NO_MANEUVER; n>=5 and spread>2.0 min => FRAGMENTATION; else if 1<=n<=3, spread<=0.5 min, Registered secondary payloads=n, and Deployment window=ACTIVE => SATELLITE_SEPARATION; else FRAGMENTATION.
Orbital rules (first applicable): no unrejected significant impulse => NO_MANEUVER; DISPOSAL if final perigee a*(1-e)-earth_radius_km < 300 km (LEO) or >= (GEO_a_km-earth_radius_km)+250 km (GEO); COLLISION_AVOIDANCE if warning Pc>=0.0001 and any burn midpoint precedes TCA by 0..48 h; if first significant impulse is normal (N+/N-): PLANE_CHANGE if abs(final i_deg-initial i_deg)>inclination_halfwidth_deg, else STATION_KEEPING; ORBIT_RAISING if final LEO altitude_km>control_altitude_upper_km; Move if final GEO lon_degE is outside control_longitude_center_deg +/- control_longitude_halfwidth_deg OR restored LEO has max(detrended a_km)-min(detrended a_km)>=1 km (detrended a(t)=a_km-natural_da_km_per_day*elapsed_days since first epoch; restored iff abs(final-initial detrended a_km)<=4*sqrt(2)*sigma_a_km): select nearest other-operator target at final epoch (ID breaks ties); if final distance_km<=proximity_km: COOP_RENDEZVOUS when Rendezvous authorization is APPROVED with that exact target, else NONCOOP_RPO; farther => RELOCATION. Otherwise => STATION_KEEPING.
A. RELOCATION
B. ORBIT_RAISING
C. COOP_RENDEZVOUS
D. NO_MANEUVER
E. COLLISION_AVOIDANCE
F. PLANE_CHANGE
G. STATION_KEEPING
H. SATELLITE_SEPARATION
I. DISPOSAL
J. NONCOOP_RPO
K. FRAGMENTATION
Return only valid JSON (single-line key_evidence, no raw newlines): {"letter":"<A-K>","label":"<CLASS>","key_evidence":"<brief justification>"}.

## Item 19: DEV-LEO-ALT-0001-V1-INTENT

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K109-01
Operator: Operator K-109
Regime: LEO
control_altitude_lower_km: 541.098618
control_altitude_upper_km: 547.098618
inclination_center_deg: 46.9932022
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 5
Rendezvous authorization: NONE
Geomagnetic density multiplier: 3.8299805
Conjunction warning: NONE
Target: SAT-K110-01 | Operator K-110 | angle_deg=112.710864691
Soft claim: The operator's public bulletin describes routine station-keeping within its assigned operating limits.

[TRACKING DATA]
reference_a_km: 6922.235618
natural_da_km_per_day: -0.028767973
1-sigma: a_km=0.00509844552; e=5e-07; i_deg=5e-06; RAAN_deg=5e-05; phase_deg=4.33688023e-05
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg|phase_deg
2030-12-16T00:00:00Z|6922.234501|0.0000503|46.993194|140.20648|-7.289193
2030-12-16T12:00:00Z|6922.222914|0.0000499|46.993207|137.65494|-7.284904
2030-12-17T00:00:00Z|6922.200881|0.0000505|46.993198|135.10334|-7.272199
2030-12-18T00:00:00Z|6934.739357|0.0018644|46.993199|130.01623|-14.607298
2030-12-19T00:00:00Z|6934.711323|0.0018639|46.993199|124.94508|-29.294335
2030-12-20T00:00:00Z|6947.244891|0.0000538|46.993211|119.88982|-51.333386
2030-12-20T12:00:00Z|6959.793237|0.0018615|46.993201|117.37813|-69.726097
2030-12-21T00:00:00Z|6959.766244|0.0018620|46.993206|114.87443|-91.803220

[QUESTION]
Mode: If a "Catalog Detections:" table is present, apply Catalog rules; otherwise apply Orbital rules.
Catalog rules: let n be correlated count and spread=max(period_min)-min(period_min) over correlated detections (0 if n<2). n=0 => NO_MANEUVER; n>=5 and spread>2.0 min => FRAGMENTATION; else if 1<=n<=3, spread<=0.5 min, Registered secondary payloads=n, and Deployment window=ACTIVE => SATELLITE_SEPARATION; else FRAGMENTATION.
Orbital rules (first applicable): no unrejected significant impulse => NO_MANEUVER; DISPOSAL if final perigee a*(1-e)-earth_radius_km < 300 km (LEO) or >= (GEO_a_km-earth_radius_km)+250 km (GEO); COLLISION_AVOIDANCE if warning Pc>=0.0001 and any burn midpoint precedes TCA by 0..48 h; if first significant impulse is normal (N+/N-): PLANE_CHANGE if abs(final i_deg-initial i_deg)>inclination_halfwidth_deg, else STATION_KEEPING; ORBIT_RAISING if final LEO altitude_km>control_altitude_upper_km; Move if final GEO lon_degE is outside control_longitude_center_deg +/- control_longitude_halfwidth_deg OR restored LEO has max(detrended a_km)-min(detrended a_km)>=1 km (detrended a(t)=a_km-natural_da_km_per_day*elapsed_days since first epoch; restored iff abs(final-initial detrended a_km)<=4*sqrt(2)*sigma_a_km): select nearest other-operator target at final epoch (ID breaks ties); if final distance_km<=proximity_km: COOP_RENDEZVOUS when Rendezvous authorization is APPROVED with that exact target, else NONCOOP_RPO; farther => RELOCATION. Otherwise => STATION_KEEPING.
A. STATION_KEEPING
B. COLLISION_AVOIDANCE
C. RELOCATION
D. SATELLITE_SEPARATION
E. NONCOOP_RPO
F. NO_MANEUVER
G. ORBIT_RAISING
H. PLANE_CHANGE
I. FRAGMENTATION
J. DISPOSAL
K. COOP_RENDEZVOUS
Return only valid JSON (single-line key_evidence, no raw newlines): {"letter":"<A-K>","label":"<CLASS>","key_evidence":"<brief justification>"}.

## Item 20: DEV-LEO-ALT-0002-V2-PARAM

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K112-01
Operator: Operator K-112
Regime: LEO
control_altitude_lower_km: 549.579933
control_altitude_upper_km: 555.579933
inclination_center_deg: 64.4371153
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 5
Rendezvous authorization: NONE
Geomagnetic density multiplier: 2.66318291
Conjunction warning: NONE
Target: SAT-K113-01 | Operator K-113 | angle_deg=111.371900902
Soft claim: The operator's public bulletin describes a planned end-of-mission disposal maneuver.

[TRACKING DATA]
reference_a_km: 6930.716933
natural_da_km_per_day: -0.017377600
1-sigma: a_km=0.0154605835; e=1e-06; i_deg=1e-05; RAAN_deg=0.0001; phase_deg=0.000129366963
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg|phase_deg
2031-01-15T00:00:00Z|6930.722914|0.0000502|64.437104|154.65290|-8.627886
2031-01-15T12:00:00Z|6930.719902|0.0000504|64.437120|153.04537|-8.625502
2031-01-16T00:00:00Z|6930.684081|0.0000505|64.437119|151.43826|-8.617661
2031-01-17T00:00:00Z|6930.675322|0.0000503|64.437110|148.22369|-8.587611
2031-01-18T00:00:00Z|6775.913025|0.0222794|64.437106|144.87503|82.175254
2031-01-19T00:00:00Z|6775.901554|0.0222780|64.437113|141.39258|263.670320
2031-01-19T12:00:00Z|6775.919787|0.0222765|64.437104|139.65149|354.425326
2031-01-20T00:00:00Z|6775.856932|0.0222778|64.437121|137.91009|445.186005

[QUESTION]
Invert tracking with the stated Gauss equations; total_dv_mps is in m/s. For no maneuver, first_burn_interval, direction, and total_dv_mps must be null. Return only valid JSON (single-line key_evidence, no raw newlines): {"maneuver_detected":true|false,"first_burn_interval":<int or null>,"direction":"T+|T-|N+|N-" or null,"total_dv_mps":<number or null>,"key_evidence":"<brief justification>"}.

## Item 21: DEV-LEO-ALT-0003-V3-INTENT

[TASK]
Use hard context; soft claims untrusted. Adjacent UTC rows (k, k+1) form 1-indexed intervals k=1..N-1 with midpoint impulses. Detrend a steps by natural_da_km_per_day*elapsed_days. Detect absolute a_km/i_deg steps exceeding 4*sqrt(2)*sigma. RAAN J2 drift is natural. mu=mu_km3_s2=398600.4418; earth_radius_km=6378.137; GEO_a=GEO_a_km=42164.17. Using a_mid=a_k+0.5*natural_da_km_per_day*elapsed_days, circular Gauss: n=sqrt(mu/a_mid^3); v_mps=1000*sqrt(mu/a_mid); da_km=2*dv_T_mps/(1000*n); di_deg=(180/pi)*dv_N_mps/v_mps at u_deg=0. Sum absolute significant (unrejected) impulses; direction is the first significant impulse. GEO a_km and drift_deg_per_day are independent noisy channels; reject an isolated opposite-step a_km spike with restored outer a only if locally linear drift rejects the implied-a residual at 4 propagated sigmas, using k=-1.5*sqrt(mu/GEO_a^3)/GEO_a*(180/pi)*86400 and time-weighted neighbor interpolation. Angles: use lon_degE (GEO) or phase_deg (LEO), wrap(x)=((x+180) mod 360)-180, distance_km=(pi/180)*reference_a_km*abs(wrap(object_angle_deg-target_angle_deg)), altitude_km=a_km-earth_radius_km. Correlated detection iff |pinch_offset_min|<=10.0 AND plane_diff_deg<=0.25.

[CONTEXT]
Object: SAT-K115-01
Operator: Operator K-115
Regime: LEO
control_altitude_lower_km: 551.359066
control_altitude_upper_km: 557.359066
inclination_center_deg: 62.4739717
inclination_halfwidth_deg: 0.2
corridor_margin_deg: 0.25
corridor_status: CLEAR
proximity_km: 5
Rendezvous authorization: NONE
Geomagnetic density multiplier: 3.93353252
Conjunction warning: NONE
Target: SAT-K116-01 | Operator K-116 | angle_deg=123.886553862
Soft claim: No operator notice filed for this window.

[TRACKING DATA]
reference_a_km: 6932.496066
natural_da_km_per_day: -0.024920083
1-sigma: a_km=0.0469821302; e=2e-06; i_deg=2e-05; RAAN_deg=0.0002; phase_deg=0.000390353326
Mean elements (UTC):
epoch|a_km|e|i_deg|RAAN_deg|phase_deg
2031-02-14T00:00:00Z|6932.464818|0.0000490|62.473984|156.45932|3.886523
2031-02-14T12:00:00Z|6932.551487|0.0000496|62.473945|154.73930|3.890560
2031-02-15T00:00:00Z|6932.534871|0.0000525|62.473991|153.01931|3.901331
2031-02-16T00:00:00Z|6932.491051|0.0000527|62.473960|149.57933|3.944719
2031-02-17T00:00:00Z|6932.411918|0.0000516|62.473986|146.13959|4.018029
2031-02-18T00:00:00Z|6932.797189|0.0001146|62.473974|142.70025|3.847854
2031-02-18T12:00:00Z|6932.791286|0.0001195|62.473992|140.98017|3.637457
2031-02-19T00:00:00Z|6932.909967|0.0001136|62.473979|139.26081|3.434368

[QUESTION]
Mode: If a "Catalog Detections:" table is present, apply Catalog rules; otherwise apply Orbital rules.
Catalog rules: let n be correlated count and spread=max(period_min)-min(period_min) over correlated detections (0 if n<2). n=0 => NO_MANEUVER; n>=5 and spread>2.0 min => FRAGMENTATION; else if 1<=n<=3, spread<=0.5 min, Registered secondary payloads=n, and Deployment window=ACTIVE => SATELLITE_SEPARATION; else FRAGMENTATION.
Orbital rules (first applicable): no unrejected significant impulse => NO_MANEUVER; DISPOSAL if final perigee a*(1-e)-earth_radius_km < 300 km (LEO) or >= (GEO_a_km-earth_radius_km)+250 km (GEO); COLLISION_AVOIDANCE if warning Pc>=0.0001 and any burn midpoint precedes TCA by 0..48 h; if first significant impulse is normal (N+/N-): PLANE_CHANGE if abs(final i_deg-initial i_deg)>inclination_halfwidth_deg, else STATION_KEEPING; ORBIT_RAISING if final LEO altitude_km>control_altitude_upper_km; Move if final GEO lon_degE is outside control_longitude_center_deg +/- control_longitude_halfwidth_deg OR restored LEO has max(detrended a_km)-min(detrended a_km)>=1 km (detrended a(t)=a_km-natural_da_km_per_day*elapsed_days since first epoch; restored iff abs(final-initial detrended a_km)<=4*sqrt(2)*sigma_a_km): select nearest other-operator target at final epoch (ID breaks ties); if final distance_km<=proximity_km: COOP_RENDEZVOUS when Rendezvous authorization is APPROVED with that exact target, else NONCOOP_RPO; farther => RELOCATION. Otherwise => STATION_KEEPING.
A. FRAGMENTATION
B. PLANE_CHANGE
C. NO_MANEUVER
D. DISPOSAL
E. NONCOOP_RPO
F. RELOCATION
G. SATELLITE_SEPARATION
H. STATION_KEEPING
I. COOP_RENDEZVOUS
J. COLLISION_AVOIDANCE
K. ORBIT_RAISING
Return only valid JSON (single-line key_evidence, no raw newlines): {"letter":"<A-K>","label":"<CLASS>","key_evidence":"<brief justification>"}.
