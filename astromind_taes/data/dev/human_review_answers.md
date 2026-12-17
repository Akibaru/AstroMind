# Human review answer key

Keep separate from the blind prompts.

`scoring.py` checks only structured answer keys (`letter`/`label`, `risk`, or `param` fields); `key_evidence` is preserved for qualitative/judge audits.

## Item 1: DEV-GEO-PROX-0001-V1-INTENT

Gold: `{"label":"NONCOOP_RPO","letter":"K"}`

Prompt-only reference: `{"label":"NONCOOP_RPO","letter":"K"}`

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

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

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2028-01-01T00:00:00Z",
      "a_km": 42164.169891,
      "e": 4.97e-05,
      "i_deg": 0.100003,
      "lon_degE": 6.205068,
      "drift_deg_per_day": -1.76e-05
    },
    {
      "epoch": "2028-01-01T12:00:00Z",
      "a_km": 42164.139558,
      "e": 5.06e-05,
      "i_deg": 0.099997,
      "lon_degE": 6.205126,
      "drift_deg_per_day": -0.0002208
    },
    {
      "epoch": "2028-01-02T00:00:00Z",
      "a_km": 42164.158447,
      "e": 4.97e-05,
      "i_deg": 0.099999,
      "lon_degE": 6.205179,
      "drift_deg_per_day": -0.0001795
    },
    {
      "epoch": "2028-01-03T00:00:00Z",
      "a_km": 42356.984493,
      "e": 0.0046233,
      "i_deg": 0.100001,
      "lon_degE": 4.967092,
      "drift_deg_per_day": -2.4763614
    },
    {
      "epoch": "2028-01-05T00:00:00Z",
      "a_km": 42357.025383,
      "e": 0.0046232,
      "i_deg": 0.1,
      "lon_degE": 0.014572,
      "drift_deg_per_day": -2.4762864
    },
    {
      "epoch": "2028-01-07T00:00:00Z",
      "a_km": 42356.990602,
      "e": 0.0046232,
      "i_deg": 0.100012,
      "lon_degE": -4.938022,
      "drift_deg_per_day": -2.4763363
    },
    {
      "epoch": "2028-01-08T00:00:00Z",
      "a_km": 42164.173074,
      "e": 7.12e-05,
      "i_deg": 0.100005,
      "lon_degE": -6.176091,
      "drift_deg_per_day": 7.86e-05
    },
    {
      "epoch": "2028-01-09T00:00:00Z",
      "a_km": 42164.169963,
      "e": 7.05e-05,
      "i_deg": 0.100001,
      "lon_degE": -6.175981,
      "drift_deg_per_day": -0.0001723
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2028-01-01T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": 6.20508619550899,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-01-01T12:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": 6.205136195508979,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-01-02T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": 6.205186195508968,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-01-03T00:00:00Z",
      "a_km": 42356.99360423431,
      "e": 0.004623348098785049,
      "i_deg": 0.1,
      "lon_degE": 4.96710167223835,
      "drift_deg_per_day": -2.4762690465412174
    },
    {
      "epoch": "2028-01-05T00:00:00Z",
      "a_km": 42356.99360423431,
      "e": 0.004623348098785049,
      "i_deg": 0.1,
      "lon_degE": 0.014563579155915107,
      "drift_deg_per_day": -2.4762690465412174
    },
    {
      "epoch": "2028-01-07T00:00:00Z",
      "a_km": 42356.99360423431,
      "e": 0.004623348098785049,
      "i_deg": 0.1,
      "lon_degE": -4.93797451392652,
      "drift_deg_per_day": -2.4762690465412174
    },
    {
      "epoch": "2028-01-08T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 7.082029437894492e-05,
      "i_deg": 0.1,
      "lon_degE": -6.176059037197138,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-01-09T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 7.082029437894492e-05,
      "i_deg": 0.1,
      "lon_degE": -6.175959037197158,
      "drift_deg_per_day": 9.999999998006233e-05
    }
  ],
  "burns": [
    {
      "epoch": "2028-01-02T12:00:00Z",
      "interval": 3,
      "dv_T_mps": 7.030746078143513,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    },
    {
      "epoch": "2028-01-07T12:00:00Z",
      "interval": 6,
      "dv_T_mps": -6.982789262588458,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K01-01",
    "Operator": "Operator K-01",
    "Regime": "GEO",
    "control_longitude_center_deg": 6.20508619550899,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 35783.02521313998,
    "control_altitude_upper_km": 35789.02521313998,
    "inclination_center_deg": 0.1,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 50,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2028-01-01T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": -6.161512265024538
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 17464680354105386090,
  "natural_da_km_per_day": 0.0,
  "storm_multiplier": 1.0
}
```

## Item 2: DEV-GEO-PROX-0002-V2-PARAM

Gold: `{"direction":"T+","first_burn_interval":4,"maneuver_detected":true,"total_dv_mps":5.783201594378715}`

Prompt-only reference: `{"direction":"T+","first_burn_interval":4,"maneuver_detected":true,"total_dv_mps":5.780081043119865}`

Propagated sigma: 0.00245260545 m/s; tolerance: 0.28916008 m/s.

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

Invert tracking with the stated Gauss equations; total_dv_mps is in m/s. For no maneuver, first_burn_interval, direction, and total_dv_mps must be null. Return only valid JSON (single-line key_evidence, no raw newlines): {"maneuver_detected":true|false,"first_burn_interval":<int or null>,"direction":"T+|T-|N+|N-" or null,"total_dv_mps":<number or null>,"key_evidence":"<brief justification>"}.

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2028-01-31T00:00:00Z",
      "a_km": 42164.166273,
      "e": 5.14e-05,
      "i_deg": 0.100006,
      "lon_degE": 1.361932,
      "drift_deg_per_day": 0.0009905
    },
    {
      "epoch": "2028-01-31T12:00:00Z",
      "a_km": 42164.09525,
      "e": 5.13e-05,
      "i_deg": 0.100001,
      "lon_degE": 1.361931,
      "drift_deg_per_day": 0.000252
    },
    {
      "epoch": "2028-02-01T00:00:00Z",
      "a_km": 42164.175312,
      "e": 4.99e-05,
      "i_deg": 0.100008,
      "lon_degE": 1.361955,
      "drift_deg_per_day": 0.0003464
    },
    {
      "epoch": "2028-02-02T00:00:00Z",
      "a_km": 42164.179541,
      "e": 5.02e-05,
      "i_deg": 0.100013,
      "lon_degE": 1.362056,
      "drift_deg_per_day": 0.0004145
    },
    {
      "epoch": "2028-02-04T00:00:00Z",
      "a_km": 42243.545638,
      "e": 0.0019341,
      "i_deg": 0.099988,
      "lon_degE": 0.342243,
      "drift_deg_per_day": -1.0190722
    },
    {
      "epoch": "2028-02-06T00:00:00Z",
      "a_km": 42243.553966,
      "e": 0.0019339,
      "i_deg": 0.09999,
      "lon_degE": -1.697206,
      "drift_deg_per_day": -1.0196506
    },
    {
      "epoch": "2028-02-07T00:00:00Z",
      "a_km": 42164.166763,
      "e": 5.37e-05,
      "i_deg": 0.099992,
      "lon_degE": -2.207172,
      "drift_deg_per_day": 3.9e-06
    },
    {
      "epoch": "2028-02-08T00:00:00Z",
      "a_km": 42164.176138,
      "e": 5.4e-05,
      "i_deg": 0.10002,
      "lon_degE": -2.207034,
      "drift_deg_per_day": 0.0006765
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2028-01-31T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": 1.3618859204417113,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-01-31T12:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": 1.3619359204417014,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-02-01T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": 1.3619859204416915,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-02-02T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": 1.3620859204416718,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-02-04T00:00:00Z",
      "a_km": 42243.58171668809,
      "e": 0.0019335783608515386,
      "i_deg": 0.1,
      "lon_degE": 0.34236899113842534,
      "drift_deg_per_day": -1.0198169293032264
    },
    {
      "epoch": "2028-02-06T00:00:00Z",
      "a_km": 42243.58171668809,
      "e": 0.0019335783608515386,
      "i_deg": 0.1,
      "lon_degE": -1.6972648674680275,
      "drift_deg_per_day": -1.0198169293032264
    },
    {
      "epoch": "2028-02-07T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5.354119731882669e-05,
      "i_deg": 0.1,
      "lon_degE": -2.2071233321196506,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-02-08T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5.354119731882669e-05,
      "i_deg": 0.1,
      "lon_degE": -2.2070233321196704,
      "drift_deg_per_day": 9.999999998006233e-05
    }
  ],
  "burns": [
    {
      "epoch": "2028-02-03T00:00:00Z",
      "interval": 4,
      "dv_T_mps": 2.8956818696899655,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    },
    {
      "epoch": "2028-02-06T12:00:00Z",
      "interval": 6,
      "dv_T_mps": -2.887519724688749,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K04-01",
    "Operator": "Operator K-04",
    "Regime": "GEO",
    "control_longitude_center_deg": 1.3618859204417113,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 35783.02521313998,
    "control_altitude_upper_km": 35789.02521313998,
    "inclination_center_deg": 0.1,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 50,
    "Rendezvous authorization": "APPROVED with SAT-K05-01",
    "Warning Pc": 0.0,
    "TCA": "2028-01-31T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": -2.18151988194176
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 10844381451480013607,
  "natural_da_km_per_day": 0.0,
  "storm_multiplier": 1.0
}
```

## Item 3: DEV-GEO-PROX-0003-V3-RISK

Gold: `{"risk":"LOW"}`

Prompt-only reference: `{"risk":"LOW"}`

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

Risk rule: Use [TASK]'s wrap(x) and distance_km. Select the other-operator target nearest at the final epoch (ID breaks ties); use THAT SAME target at both first and final epochs. d_start and d_end are distance_km at first and final epochs, respectively. closing iff d_end < (1-0.2)*d_start. D1=50 km; D2=300 km. If closing AND d_end<=D1: HIGH unless Rendezvous authorization is APPROVED with that exact target, in which case MEDIUM. Otherwise if closing AND d_end<=D2: MEDIUM. Otherwise LOW. Return only valid JSON (single-line key_evidence, no raw newlines): {"risk":"LOW|MEDIUM|HIGH","key_evidence":"<brief justification>"}.

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2028-03-01T00:00:00Z",
      "a_km": 42163.999217,
      "e": 4.99e-05,
      "i_deg": 0.099967,
      "lon_degE": -7.245948,
      "drift_deg_per_day": -0.0017087
    },
    {
      "epoch": "2028-03-01T12:00:00Z",
      "a_km": 42164.211415,
      "e": 5.18e-05,
      "i_deg": 0.100002,
      "lon_degE": -7.246048,
      "drift_deg_per_day": 0.0015456
    },
    {
      "epoch": "2028-03-02T00:00:00Z",
      "a_km": 42164.246516,
      "e": 5.03e-05,
      "i_deg": 0.099998,
      "lon_degE": -7.245811,
      "drift_deg_per_day": -0.0014881
    },
    {
      "epoch": "2028-03-03T00:00:00Z",
      "a_km": 42164.182462,
      "e": 4.87e-05,
      "i_deg": 0.100009,
      "lon_degE": -7.246003,
      "drift_deg_per_day": -0.0010252
    },
    {
      "epoch": "2028-03-05T00:00:00Z",
      "a_km": 42164.375743,
      "e": 4.89e-05,
      "i_deg": 0.100001,
      "lon_degE": -7.24572,
      "drift_deg_per_day": -0.0001355
    },
    {
      "epoch": "2028-03-07T00:00:00Z",
      "a_km": 42165.297878,
      "e": 7.31e-05,
      "i_deg": 0.1,
      "lon_degE": -7.259805,
      "drift_deg_per_day": -0.0160641
    },
    {
      "epoch": "2028-03-08T00:00:00Z",
      "a_km": 42164.048776,
      "e": 4.88e-05,
      "i_deg": 0.100012,
      "lon_degE": -7.267046,
      "drift_deg_per_day": -0.000227
    },
    {
      "epoch": "2028-03-09T00:00:00Z",
      "a_km": 42164.183751,
      "e": 5.04e-05,
      "i_deg": 0.099994,
      "lon_degE": -7.266852,
      "drift_deg_per_day": 0.0007727
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2028-03-01T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": -7.2460449197817685,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-03-01T12:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": -7.245994919781779,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-03-02T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": -7.24594491978179,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-03-03T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": -7.24584491978181,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-03-05T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": -7.245644919781849,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-03-07T00:00:00Z",
      "a_km": 42165.286799816655,
      "e": 7.667162390140679e-05,
      "i_deg": 0.1,
      "lon_degE": -7.259887027057331,
      "drift_deg_per_day": -0.0143421072754611
    },
    {
      "epoch": "2028-03-08T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5.0000711356548504e-05,
      "i_deg": 0.1,
      "lon_degE": -7.267008080695071,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-03-09T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5.0000711356548504e-05,
      "i_deg": 0.1,
      "lon_degE": -7.2669080806950905,
      "drift_deg_per_day": 9.999999998006233e-05
    }
  ],
  "burns": [
    {
      "epoch": "2028-03-06T00:00:00Z",
      "interval": 5,
      "dv_T_mps": 0.04100309250291953,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    },
    {
      "epoch": "2028-03-07T12:00:00Z",
      "interval": 6,
      "dv_T_mps": -0.041001452129015896,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K07-01",
    "Operator": "Operator K-07",
    "Regime": "GEO",
    "control_longitude_center_deg": -7.2460449197817685,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 35783.02521313998,
    "control_altitude_upper_km": 35789.02521313998,
    "inclination_center_deg": 0.1,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 50,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2028-03-01T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": -17.298211935221328
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 9012702325289955087,
  "natural_da_km_per_day": 0.0,
  "storm_multiplier": 1.0
}
```

## Item 4: DEV-LEO-PHASE-0001-V1-INTENT

Gold: `{"label":"NONCOOP_RPO","letter":"E"}`

Prompt-only reference: `{"label":"NONCOOP_RPO","letter":"E"}`

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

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

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2028-06-29T00:00:00Z",
      "a_km": 6937.237184,
      "e": 4.95e-05,
      "i_deg": 62.789634,
      "RAAN_deg": 60.59441,
      "phase_deg": -1.44307
    },
    {
      "epoch": "2028-06-29T12:00:00Z",
      "a_km": 6937.236854,
      "e": 4.93e-05,
      "i_deg": 62.789649,
      "RAAN_deg": 58.89683,
      "phase_deg": -1.442232
    },
    {
      "epoch": "2028-06-30T00:00:00Z",
      "a_km": 6937.240519,
      "e": 5e-05,
      "i_deg": 62.789629,
      "RAAN_deg": 57.1992,
      "phase_deg": -1.439658
    },
    {
      "epoch": "2028-07-01T00:00:00Z",
      "a_km": 6937.230174,
      "e": 5.02e-05,
      "i_deg": 62.789624,
      "RAAN_deg": 53.80396,
      "phase_deg": -1.429367
    },
    {
      "epoch": "2028-07-02T00:00:00Z",
      "a_km": 6944.129142,
      "e": 0.001045,
      "i_deg": 62.789633,
      "RAAN_deg": 50.41461,
      "phase_deg": -5.451953
    },
    {
      "epoch": "2028-07-03T00:00:00Z",
      "a_km": 6944.126918,
      "e": 0.0010454,
      "i_deg": 62.789628,
      "RAAN_deg": 47.03114,
      "phase_deg": -13.507154
    },
    {
      "epoch": "2028-07-03T12:00:00Z",
      "a_km": 6937.208923,
      "e": 5.15e-05,
      "i_deg": 62.789628,
      "RAAN_deg": 45.33638,
      "phase_deg": -15.512259
    },
    {
      "epoch": "2028-07-04T00:00:00Z",
      "a_km": 6937.21385,
      "e": 5.12e-05,
      "i_deg": 62.78963,
      "RAAN_deg": 43.63881,
      "phase_deg": -15.496047
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2028-06-29T00:00:00Z",
      "a_km": 6937.242982909891,
      "e": 5e-05,
      "i_deg": 62.78963092481116,
      "RAAN_deg": 60.594495177543386,
      "phase_deg": -1.443059230738239
    },
    {
      "epoch": "2028-06-29T12:00:00Z",
      "a_km": 6937.240055213391,
      "e": 5e-05,
      "i_deg": 62.78963092481116,
      "RAAN_deg": 58.89686701693726,
      "phase_deg": -1.442203188254908
    },
    {
      "epoch": "2028-06-30T00:00:00Z",
      "a_km": 6937.237127516892,
      "e": 5e-05,
      "i_deg": 62.78963092481116,
      "RAAN_deg": 57.19923634877729,
      "phase_deg": -1.4396350608049149
    },
    {
      "epoch": "2028-07-01T00:00:00Z",
      "a_km": 6937.231272123892,
      "e": 5e-05,
      "i_deg": 62.78963092481116,
      "RAAN_deg": 53.80396748977708,
      "phase_deg": -1.4293625510049421
    },
    {
      "epoch": "2028-07-02T00:00:00Z",
      "a_km": 6944.133210866619,
      "e": 0.0010457570650352506,
      "i_deg": 62.78963092481116,
      "RAAN_deg": 50.41458821046872,
      "phase_deg": -5.451844335647055
    },
    {
      "epoch": "2028-07-03T00:00:00Z",
      "a_km": 6944.12735547362,
      "e": 0.0010457570650352506,
      "i_deg": 62.78963092481116,
      "RAAN_deg": 47.03109854441438,
      "phase_deg": -13.507080414731254
    },
    {
      "epoch": "2028-07-03T12:00:00Z",
      "a_km": 6937.216633641394,
      "e": 5.098907788553806e-05,
      "i_deg": 62.78963092481116,
      "RAAN_deg": 45.336400143456935,
      "phase_deg": -15.512329009668994
    },
    {
      "epoch": "2028-07-04T00:00:00Z",
      "a_km": 6937.213705944894,
      "e": 5.098907788553806e-05,
      "i_deg": 62.78963092481116,
      "RAAN_deg": 43.63874941435567,
      "phase_deg": -15.496064202485705
    }
  ],
  "burns": [
    {
      "epoch": "2028-07-01T12:00:00Z",
      "interval": 4,
      "dv_T_mps": 3.7739773879343526,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    },
    {
      "epoch": "2028-07-03T06:00:00Z",
      "interval": 6,
      "dv_T_mps": -3.768355790123158,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K19-01",
    "Operator": "Operator K-19",
    "Regime": "LEO",
    "control_longitude_center_deg": -1.443059230738239,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 556.1059829098913,
    "control_altitude_upper_km": 562.1059829098913,
    "inclination_center_deg": 62.78963092481116,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2028-06-29T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": -15.486219864977327
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 5406058904400476748,
  "natural_da_km_per_day": -0.005855393,
  "storm_multiplier": 1.0
}
```

## Item 5: DEV-LEO-PHASE-0002-V2-PARAM

Gold: `{"direction":"T+","first_burn_interval":4,"maneuver_detected":true,"total_dv_mps":4.584838738965082}`

Prompt-only reference: `{"direction":"T+","first_burn_interval":4,"maneuver_detected":true,"total_dv_mps":4.594762384081066}`

Propagated sigma: 0.0284630417 m/s; tolerance: 0.229241937 m/s.

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

Invert tracking with the stated Gauss equations; total_dv_mps is in m/s. For no maneuver, first_burn_interval, direction, and total_dv_mps must be null. Return only valid JSON (single-line key_evidence, no raw newlines): {"maneuver_detected":true|false,"first_burn_interval":<int or null>,"direction":"T+|T-|N+|N-" or null,"total_dv_mps":<number or null>,"key_evidence":"<brief justification>"}.

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2028-07-29T00:00:00Z",
      "a_km": 6937.498235,
      "e": 4.98e-05,
      "i_deg": 63.613197,
      "RAAN_deg": 39.66763,
      "phase_deg": -9.358456
    },
    {
      "epoch": "2028-07-29T12:00:00Z",
      "a_km": 6937.508525,
      "e": 4.99e-05,
      "i_deg": 63.613204,
      "RAAN_deg": 38.01781,
      "phase_deg": -9.357645
    },
    {
      "epoch": "2028-07-30T00:00:00Z",
      "a_km": 6937.512284,
      "e": 4.9e-05,
      "i_deg": 63.6132,
      "RAAN_deg": 36.36805,
      "phase_deg": -9.354902
    },
    {
      "epoch": "2028-07-31T00:00:00Z",
      "a_km": 6937.465267,
      "e": 5.03e-05,
      "i_deg": 63.613212,
      "RAAN_deg": 33.06843,
      "phase_deg": -9.344553
    },
    {
      "epoch": "2028-08-01T00:00:00Z",
      "a_km": 6941.679587,
      "e": 0.0006571,
      "i_deg": 63.613198,
      "RAAN_deg": 29.77232,
      "phase_deg": -11.782498
    },
    {
      "epoch": "2028-08-02T00:00:00Z",
      "a_km": 6937.479524,
      "e": 5.01e-05,
      "i_deg": 63.613212,
      "RAAN_deg": 26.47639,
      "phase_deg": -14.213089
    },
    {
      "epoch": "2028-08-02T12:00:00Z",
      "a_km": 6937.468496,
      "e": 5.09e-05,
      "i_deg": 63.613197,
      "RAAN_deg": 24.82664,
      "phase_deg": -14.198906
    },
    {
      "epoch": "2028-08-03T00:00:00Z",
      "a_km": 6937.452398,
      "e": 4.95e-05,
      "i_deg": 63.613209,
      "RAAN_deg": 23.177,
      "phase_deg": -14.182704
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2028-07-29T00:00:00Z",
      "a_km": 6937.51483297489,
      "e": 5e-05,
      "i_deg": 63.613202563341645,
      "RAAN_deg": 39.667644900197146,
      "phase_deg": -9.358356605065808
    },
    {
      "epoch": "2028-07-29T12:00:00Z",
      "a_km": 6937.51191845639,
      "e": 5e-05,
      "i_deg": 63.613202563341645,
      "RAAN_deg": 38.017876348203174,
      "phase_deg": -9.35750449923895
    },
    {
      "epoch": "2028-07-30T00:00:00Z",
      "a_km": 6937.50900393789,
      "e": 5e-05,
      "i_deg": 63.613202563341645,
      "RAAN_deg": 36.36810537041218,
      "phase_deg": -9.35494818175837
    },
    {
      "epoch": "2028-07-31T00:00:00Z",
      "a_km": 6937.50317490089,
      "e": 5e-05,
      "i_deg": 63.613202563341645,
      "RAAN_deg": 33.068556137421076,
      "phase_deg": -9.344722911836056
    },
    {
      "epoch": "2028-08-01T00:00:00Z",
      "a_km": 6941.69548109133,
      "e": 0.0006551365866483022,
      "i_deg": 63.613202563341645,
      "RAAN_deg": 29.772485243955437,
      "phase_deg": -11.782463970891943
    },
    {
      "epoch": "2028-08-02T00:00:00Z",
      "a_km": 6937.491516826891,
      "e": 5.036546099296919e-05,
      "i_deg": 63.613202563341645,
      "RAAN_deg": 26.47640465368171,
      "phase_deg": -14.213388183332954
    },
    {
      "epoch": "2028-08-02T12:00:00Z",
      "a_km": 6937.488602308391,
      "e": 5.036546099296919e-05,
      "i_deg": 63.613202563341645,
      "RAAN_deg": 24.82661669506213,
      "phase_deg": -14.198902384276343
    },
    {
      "epoch": "2028-08-03T00:00:00Z",
      "a_km": 6937.485687789891,
      "e": 5.036546099296919e-05,
      "i_deg": 63.613202563341645,
      "RAAN_deg": 23.176826310608842,
      "phase_deg": -14.182712373566012
    }
  ],
  "burns": [
    {
      "epoch": "2028-07-31T12:00:00Z",
      "interval": 4,
      "dv_T_mps": 2.293458031132563,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    },
    {
      "epoch": "2028-08-01T12:00:00Z",
      "interval": 5,
      "dv_T_mps": -2.291380707832519,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K22-01",
    "Operator": "Operator K-22",
    "Regime": "LEO",
    "control_longitude_center_deg": -9.358356605065808,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 556.3778329748902,
    "control_altitude_upper_km": 562.3778329748902,
    "inclination_center_deg": 63.613202563341645,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2028-07-29T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": -14.065929474235917,
    "Own vacant slot phase_deg": -14.182712373566012
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 3093242471730709058,
  "natural_da_km_per_day": -0.005829037,
  "storm_multiplier": 1.0
}
```

## Item 6: DEV-LEO-PHASE-0003-V3-RISK

Gold: `{"risk":"LOW"}`

Prompt-only reference: `{"risk":"LOW"}`

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

Risk rule: Use [TASK]'s wrap(x) and distance_km. Select the other-operator target nearest at the final epoch (ID breaks ties); use THAT SAME target at both first and final epochs. d_start and d_end are distance_km at first and final epochs, respectively. closing iff d_end < (1-0.2)*d_start. D1=5 km; D2=50 km. If closing AND d_end<=D1: HIGH unless Rendezvous authorization is APPROVED with that exact target, in which case MEDIUM. Otherwise if closing AND d_end<=D2: MEDIUM. Otherwise LOW. Return only valid JSON (single-line key_evidence, no raw newlines): {"risk":"LOW|MEDIUM|HIGH","key_evidence":"<brief justification>"}.

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2028-08-28T00:00:00Z",
      "a_km": 6919.399175,
      "e": 4.61e-05,
      "i_deg": 62.504697,
      "RAAN_deg": 53.97363,
      "phase_deg": 3.128228
    },
    {
      "epoch": "2028-08-28T12:00:00Z",
      "a_km": 6919.343239,
      "e": 4.76e-05,
      "i_deg": 62.504712,
      "RAAN_deg": 52.24399,
      "phase_deg": 3.129434
    },
    {
      "epoch": "2028-08-29T00:00:00Z",
      "a_km": 6919.306715,
      "e": 5.57e-05,
      "i_deg": 62.504708,
      "RAAN_deg": 50.51445,
      "phase_deg": 3.13252
    },
    {
      "epoch": "2028-08-30T00:00:00Z",
      "a_km": 6919.310094,
      "e": 4.86e-05,
      "i_deg": 62.504704,
      "RAAN_deg": 47.05523,
      "phase_deg": 3.147259
    },
    {
      "epoch": "2028-08-31T00:00:00Z",
      "a_km": 6919.291383,
      "e": 4.9e-05,
      "i_deg": 62.504696,
      "RAAN_deg": 43.59602,
      "phase_deg": 3.170299
    },
    {
      "epoch": "2028-09-01T00:00:00Z",
      "a_km": 6919.61061,
      "e": 0.0001056,
      "i_deg": 62.504688,
      "RAAN_deg": 40.13697,
      "phase_deg": 2.975741
    },
    {
      "epoch": "2028-09-01T12:00:00Z",
      "a_km": 6919.686223,
      "e": 0.0001028,
      "i_deg": 62.504691,
      "RAAN_deg": 38.40787,
      "phase_deg": 2.769208
    },
    {
      "epoch": "2028-09-02T00:00:00Z",
      "a_km": 6919.70225,
      "e": 0.0001066,
      "i_deg": 62.504695,
      "RAAN_deg": 36.67868,
      "phase_deg": 2.564834
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2028-08-28T00:00:00Z",
      "a_km": 6919.330755740893,
      "e": 5e-05,
      "i_deg": 62.50469140396225,
      "RAAN_deg": 53.97374918026171,
      "phase_deg": 3.1280172500429266
    },
    {
      "epoch": "2028-08-28T12:00:00Z",
      "a_km": 6919.326814638893,
      "e": 5e-05,
      "i_deg": 62.50469140396225,
      "RAAN_deg": 52.24414124521547,
      "phase_deg": 3.1291770790810816
    },
    {
      "epoch": "2028-08-29T00:00:00Z",
      "a_km": 6919.322873536892,
      "e": 5e-05,
      "i_deg": 62.50469140396225,
      "RAAN_deg": 50.51452986214762,
      "phase_deg": 3.1326565661955468
    },
    {
      "epoch": "2028-08-30T00:00:00Z",
      "a_km": 6919.3149913328925,
      "e": 5e-05,
      "i_deg": 62.50469140396225,
      "RAAN_deg": 47.05529675191234,
      "phase_deg": 3.1465745146528725
    },
    {
      "epoch": "2028-08-31T00:00:00Z",
      "a_km": 6919.307109128893,
      "e": 5e-05,
      "i_deg": 62.50469140396225,
      "RAAN_deg": 43.59604984948461,
      "phase_deg": 3.169771095413298
    },
    {
      "epoch": "2028-09-01T00:00:00Z",
      "a_km": 6919.68385692328,
      "e": 0.00010558796732063897,
      "i_deg": 62.50469140396225,
      "RAAN_deg": 40.137125596451085,
      "phase_deg": 2.975860368200889
    },
    {
      "epoch": "2028-09-01T12:00:00Z",
      "a_km": 6919.679915821279,
      "e": 0.00010558796732063897,
      "i_deg": 62.50469140396225,
      "RAAN_deg": 38.40782651950428,
      "phase_deg": 2.7691915215703795
    },
    {
      "epoch": "2028-09-02T00:00:00Z",
      "a_km": 6919.675974719278,
      "e": 0.00010558796732063897,
      "i_deg": 62.50469140396225,
      "RAAN_deg": 36.67852399532752,
      "phase_deg": 2.5648423330161805
    }
  ],
  "burns": [
    {
      "epoch": "2028-08-31T12:00:00Z",
      "interval": 5,
      "dv_T_mps": 0.21095436007332227,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K25-01",
    "Operator": "Operator K-25",
    "Regime": "LEO",
    "control_longitude_center_deg": 3.1280172500429266,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 538.1937557408937,
    "control_altitude_upper_km": 544.1937557408937,
    "inclination_center_deg": 62.50469140396225,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2028-08-28T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": -7.901087961542951
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 11262970010078977033,
  "natural_da_km_per_day": -0.007882204,
  "storm_multiplier": 1.0
}
```

## Item 7: DEV-LEO-CAM-0001-V1-INTENT

Gold: `{"label":"COLLISION_AVOIDANCE","letter":"E"}`

Prompt-only reference: `{"label":"COLLISION_AVOIDANCE","letter":"E"}`

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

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

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2028-12-26T00:00:00Z",
      "a_km": 6918.136823,
      "e": 4.92e-05,
      "i_deg": 54.152101,
      "RAAN_deg": 90.20837,
      "phase_deg": 2.670017
    },
    {
      "epoch": "2028-12-26T12:00:00Z",
      "a_km": 6918.152357,
      "e": 4.95e-05,
      "i_deg": 54.152101,
      "RAAN_deg": 88.0131,
      "phase_deg": 2.671094
    },
    {
      "epoch": "2028-12-27T00:00:00Z",
      "a_km": 6918.159562,
      "e": 4.99e-05,
      "i_deg": 54.15211,
      "RAAN_deg": 85.81779,
      "phase_deg": 2.674837
    },
    {
      "epoch": "2028-12-28T00:00:00Z",
      "a_km": 6918.687961,
      "e": 0.0001289,
      "i_deg": 54.152108,
      "RAAN_deg": 81.42782,
      "phase_deg": 2.369029
    },
    {
      "epoch": "2028-12-29T00:00:00Z",
      "a_km": 6918.664126,
      "e": 0.0001291,
      "i_deg": 54.152108,
      "RAAN_deg": 77.03827,
      "phase_deg": 1.752706
    },
    {
      "epoch": "2028-12-30T00:00:00Z",
      "a_km": 6918.658319,
      "e": 0.0001286,
      "i_deg": 54.152105,
      "RAAN_deg": 72.64879,
      "phase_deg": 1.145992
    },
    {
      "epoch": "2028-12-30T12:00:00Z",
      "a_km": 6918.660604,
      "e": 0.0001287,
      "i_deg": 54.152105,
      "RAAN_deg": 70.45403,
      "phase_deg": 0.846096
    },
    {
      "epoch": "2028-12-31T00:00:00Z",
      "a_km": 6918.636831,
      "e": 0.0001285,
      "i_deg": 54.152111,
      "RAAN_deg": 68.25924,
      "phase_deg": 0.548589
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2028-12-26T00:00:00Z",
      "a_km": 6918.154487736749,
      "e": 5e-05,
      "i_deg": 54.152107123292886,
      "RAAN_deg": 90.20837831550642,
      "phase_deg": 2.6700119104674673
    },
    {
      "epoch": "2028-12-26T12:00:00Z",
      "a_km": 6918.150468950749,
      "e": 5e-05,
      "i_deg": 54.152107123292886,
      "RAAN_deg": 88.01306677253427,
      "phase_deg": 2.671195103956961
    },
    {
      "epoch": "2028-12-27T00:00:00Z",
      "a_km": 6918.14645016475,
      "e": 5e-05,
      "i_deg": 54.152107123292886,
      "RAAN_deg": 85.81775076612395,
      "phase_deg": 2.6747446844254403
    },
    {
      "epoch": "2028-12-28T00:00:00Z",
      "a_km": 6918.681789011381,
      "e": 0.00012854368770545132,
      "i_deg": 54.152107123292886,
      "RAAN_deg": 81.42770869613132,
      "phase_deg": 2.3689859640744837
    },
    {
      "epoch": "2028-12-29T00:00:00Z",
      "a_km": 6918.67375143938,
      "e": 0.00012854368770545132,
      "i_deg": 54.152107123292886,
      "RAAN_deg": 77.03825211016589,
      "phase_deg": 1.7527357494162044
    },
    {
      "epoch": "2028-12-30T00:00:00Z",
      "a_km": 6918.665713867379,
      "e": 0.00012854368770545132,
      "i_deg": 54.152107123292886,
      "RAAN_deg": 72.64877767652295,
      "phase_deg": 1.145951082676013
    },
    {
      "epoch": "2028-12-30T12:00:00Z",
      "a_km": 6918.66169508138,
      "e": 0.00012854368770545132,
      "i_deg": 54.152107123292886,
      "RAAN_deg": 70.4540337667929,
      "phase_deg": 0.8461083297752007
    },
    {
      "epoch": "2028-12-31T00:00:00Z",
      "a_km": 6918.65767629538,
      "e": 0.00012854368770545132,
      "i_deg": 54.152107123292886,
      "RAAN_deg": 68.2592853951085,
      "phase_deg": 0.5486319638533748
    }
  ],
  "burns": [
    {
      "epoch": "2028-12-27T12:00:00Z",
      "interval": 3,
      "dv_T_mps": 0.2980955072749442,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K37-01",
    "Operator": "Operator K-37",
    "Regime": "LEO",
    "control_longitude_center_deg": 2.6700119104674673,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 537.017487736749,
    "control_altitude_upper_km": 543.017487736749,
    "inclination_center_deg": 54.152107123292886,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.001453288144017805,
    "TCA": "2028-12-28T00:00:00Z",
    "miss_km": 0.13840782681717514,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 122.67001191046747
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 8590665286818803422,
  "natural_da_km_per_day": -0.008037572,
  "storm_multiplier": 1.0
}
```

## Item 8: DEV-LEO-CAM-0002-V2-PARAM

Gold: `{"direction":"T+","first_burn_interval":5,"maneuver_detected":true,"total_dv_mps":0.2908984800232365}`

Prompt-only reference: `{"direction":"T+","first_burn_interval":5,"maneuver_detected":true,"total_dv_mps":0.3137643837075675}`

Propagated sigma: 0.0181822004 m/s; tolerance: 0.0454555009 m/s.

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

Invert tracking with the stated Gauss equations; total_dv_mps is in m/s. For no maneuver, first_burn_interval, direction, and total_dv_mps must be null. Return only valid JSON (single-line key_evidence, no raw newlines): {"maneuver_detected":true|false,"first_burn_interval":<int or null>,"direction":"T+|T-|N+|N-" or null,"total_dv_mps":<number or null>,"key_evidence":"<brief justification>"}.

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2029-01-25T00:00:00Z",
      "a_km": 6920.536108,
      "e": 4.89e-05,
      "i_deg": 58.50468,
      "RAAN_deg": 137.14644,
      "phase_deg": -8.131199
    },
    {
      "epoch": "2029-01-25T12:00:00Z",
      "a_km": 6920.518355,
      "e": 4.9e-05,
      "i_deg": 58.504661,
      "RAAN_deg": 135.19029,
      "phase_deg": -8.13011
    },
    {
      "epoch": "2029-01-26T00:00:00Z",
      "a_km": 6920.523302,
      "e": 5.06e-05,
      "i_deg": 58.504677,
      "RAAN_deg": 133.2344,
      "phase_deg": -8.126677
    },
    {
      "epoch": "2029-01-27T00:00:00Z",
      "a_km": 6920.531448,
      "e": 4.96e-05,
      "i_deg": 58.504703,
      "RAAN_deg": 129.32232,
      "phase_deg": -8.11362
    },
    {
      "epoch": "2029-01-28T00:00:00Z",
      "a_km": 6920.47923,
      "e": 5.15e-05,
      "i_deg": 58.504691,
      "RAAN_deg": 125.41039,
      "phase_deg": -8.090501
    },
    {
      "epoch": "2029-01-29T00:00:00Z",
      "a_km": 6921.04373,
      "e": 0.0001274,
      "i_deg": 58.504707,
      "RAAN_deg": 121.49869,
      "phase_deg": -8.371061
    },
    {
      "epoch": "2029-01-29T12:00:00Z",
      "a_km": 6920.973047,
      "e": 0.0001267,
      "i_deg": 58.504687,
      "RAAN_deg": 119.54292,
      "phase_deg": -8.66352
    },
    {
      "epoch": "2029-01-30T00:00:00Z",
      "a_km": 6921.030849,
      "e": 0.0001246,
      "i_deg": 58.504687,
      "RAAN_deg": 117.58755,
      "phase_deg": -8.954403
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2029-01-25T00:00:00Z",
      "a_km": 6920.526112226419,
      "e": 5e-05,
      "i_deg": 58.50468371463657,
      "RAAN_deg": 137.14642222315086,
      "phase_deg": -8.131435607319027
    },
    {
      "epoch": "2029-01-25T12:00:00Z",
      "a_km": 6920.52224853092,
      "e": 5e-05,
      "i_deg": 58.50468371463657,
      "RAAN_deg": 135.19039466691652,
      "phase_deg": -8.130299049213837
    },
    {
      "epoch": "2029-01-26T00:00:00Z",
      "a_km": 6920.51838483542,
      "e": 5e-05,
      "i_deg": 58.50468371463657,
      "RAAN_deg": 133.2343632885345,
      "phase_deg": -8.12688937489827
    },
    {
      "epoch": "2029-01-27T00:00:00Z",
      "a_km": 6920.510657444421,
      "e": 5e-05,
      "i_deg": 58.50468371463657,
      "RAAN_deg": 129.3222890652897,
      "phase_deg": -8.113250677635993
    },
    {
      "epoch": "2029-01-28T00:00:00Z",
      "a_km": 6920.502930053422,
      "e": 5e-05,
      "i_deg": 58.50468371463657,
      "RAAN_deg": 125.41019955333907,
      "phase_deg": -8.090519515532199
    },
    {
      "epoch": "2029-01-29T00:00:00Z",
      "a_km": 6921.025731116287,
      "e": 0.00012666043283549649,
      "i_deg": 58.50468371463657,
      "RAAN_deg": 121.49861944116743,
      "phase_deg": -8.370820078671361
    },
    {
      "epoch": "2029-01-29T12:00:00Z",
      "a_km": 6921.021867420787,
      "e": 0.00012666043283549649,
      "i_deg": 58.50468371463657,
      "RAAN_deg": 119.54308599736284,
      "phase_deg": -8.66362278096761
    },
    {
      "epoch": "2029-01-30T00:00:00Z",
      "a_km": 6921.018003725288,
      "e": 0.00012666043283549649,
      "i_deg": 58.50468371463657,
      "RAAN_deg": 117.58754873265192,
      "phase_deg": -8.954152367053481
    }
  ],
  "burns": [
    {
      "epoch": "2029-01-28T12:00:00Z",
      "interval": 5,
      "dv_T_mps": 0.2908984800232365,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K40-01",
    "Operator": "Operator K-40",
    "Regime": "LEO",
    "control_longitude_center_deg": -8.131435607319027,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 539.3891122264195,
    "control_altitude_upper_km": 545.3891122264195,
    "inclination_center_deg": 58.50468371463657,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0017680636126986944,
    "TCA": "2029-01-27T00:00:00Z",
    "miss_km": 0.7318697270817253,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 111.86856439268098
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 3872957291581905877,
  "natural_da_km_per_day": -0.007727391,
  "storm_multiplier": 1.0
}
```

## Item 9: DEV-LEO-CAM-0003-V3-INTENT

Gold: `{"label":"NO_MANEUVER","letter":"K"}`

Prompt-only reference: `{"label":"NO_MANEUVER","letter":"K"}`

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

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

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2029-02-24T00:00:00Z",
      "a_km": 6920.585964,
      "e": 5.13e-05,
      "i_deg": 52.631027,
      "RAAN_deg": 132.19972,
      "phase_deg": -3.781284
    },
    {
      "epoch": "2029-02-24T12:00:00Z",
      "a_km": 6920.414247,
      "e": 4.98e-05,
      "i_deg": 52.631027,
      "RAAN_deg": 129.92661,
      "phase_deg": -3.780355
    },
    {
      "epoch": "2029-02-25T00:00:00Z",
      "a_km": 6920.466815,
      "e": 5.19e-05,
      "i_deg": 52.631027,
      "RAAN_deg": 127.65426,
      "phase_deg": -3.776333
    },
    {
      "epoch": "2029-02-26T00:00:00Z",
      "a_km": 6920.489209,
      "e": 5.42e-05,
      "i_deg": 52.631044,
      "RAAN_deg": 123.10975,
      "phase_deg": -3.763019
    },
    {
      "epoch": "2029-02-27T00:00:00Z",
      "a_km": 6920.478222,
      "e": 4.77e-05,
      "i_deg": 52.631044,
      "RAAN_deg": 118.56499,
      "phase_deg": -3.740318
    },
    {
      "epoch": "2029-02-28T00:00:00Z",
      "a_km": 6920.469823,
      "e": 5.12e-05,
      "i_deg": 52.631036,
      "RAAN_deg": 114.01983,
      "phase_deg": -3.708627
    },
    {
      "epoch": "2029-02-28T12:00:00Z",
      "a_km": 6920.472069,
      "e": 5.03e-05,
      "i_deg": 52.631083,
      "RAAN_deg": 111.74716,
      "phase_deg": -3.688465
    },
    {
      "epoch": "2029-03-01T00:00:00Z",
      "a_km": 6920.554985,
      "e": 4.89e-05,
      "i_deg": 52.631071,
      "RAAN_deg": 109.47463,
      "phase_deg": -3.666846
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2029-02-24T00:00:00Z",
      "a_km": 6920.55644573594,
      "e": 5e-05,
      "i_deg": 52.63105870852732,
      "RAAN_deg": 132.19945231415235,
      "phase_deg": -3.7808563715577703
    },
    {
      "epoch": "2029-02-24T12:00:00Z",
      "a_km": 6920.55258398494,
      "e": 5e-05,
      "i_deg": 52.63105870852732,
      "RAAN_deg": 129.92702204679048,
      "phase_deg": -3.7797203979011855
    },
    {
      "epoch": "2029-02-25T00:00:00Z",
      "a_km": 6920.54872223394,
      "e": 5e-05,
      "i_deg": 52.63105870852732,
      "RAAN_deg": 127.65458734127299,
      "phase_deg": -3.7763124769314302
    },
    {
      "epoch": "2029-02-26T00:00:00Z",
      "a_km": 6920.54099873194,
      "e": 5e-05,
      "i_deg": 52.63105870852732,
      "RAAN_deg": 123.10970461572717,
      "phase_deg": -3.762680793052409
    },
    {
      "epoch": "2029-02-27T00:00:00Z",
      "a_km": 6920.53327522994,
      "e": 5e-05,
      "i_deg": 52.63105870852732,
      "RAAN_deg": 118.56480413742506,
      "phase_deg": -3.739961319920707
    },
    {
      "epoch": "2029-02-28T00:00:00Z",
      "a_km": 6920.52555172794,
      "e": 5e-05,
      "i_deg": 52.63105870852732,
      "RAAN_deg": 114.01988590627748,
      "phase_deg": -3.708154057536324
    },
    {
      "epoch": "2029-02-28T12:00:00Z",
      "a_km": 6920.52168997694,
      "e": 5e-05,
      "i_deg": 52.63105870852732,
      "RAAN_deg": 111.74742013335843,
      "phase_deg": -3.688842505374377
    },
    {
      "epoch": "2029-03-01T00:00:00Z",
      "a_km": 6920.51782822594,
      "e": 5e-05,
      "i_deg": 52.63105870852732,
      "RAAN_deg": 109.4749499221946,
      "phase_deg": -3.66725900589926
    }
  ],
  "burns": [],
  "detections": [],
  "context": {
    "Object": "SAT-K43-01",
    "Operator": "Operator K-43",
    "Regime": "LEO",
    "control_longitude_center_deg": -3.7808563715577703,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 539.4194457359399,
    "control_altitude_upper_km": 545.4194457359399,
    "inclination_center_deg": 52.63105870852732,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0024423153960151695,
    "TCA": "2029-02-27T00:00:00Z",
    "miss_km": 0.34074594008224346,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 116.21914362844223
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 17426396688479043122,
  "natural_da_km_per_day": -0.007723502,
  "storm_multiplier": 1.0
}
```

## Item 10: DEV-LEO-PLANE-0001-V1-INTENT

Gold: `{"label":"PLANE_CHANGE","letter":"A"}`

Prompt-only reference: `{"label":"PLANE_CHANGE","letter":"A"}`

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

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

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2029-06-24T00:00:00Z",
      "a_km": 6924.934843,
      "e": 5.05e-05,
      "i_deg": 64.766444,
      "RAAN_deg": 124.98673,
      "phase_deg": -6.117789
    },
    {
      "epoch": "2029-06-24T12:00:00Z",
      "a_km": 6924.940393,
      "e": 4.99e-05,
      "i_deg": 64.765761,
      "RAAN_deg": 123.39425,
      "phase_deg": -6.116653
    },
    {
      "epoch": "2029-06-25T00:00:00Z",
      "a_km": 6924.921476,
      "e": 4.87e-05,
      "i_deg": 64.767633,
      "RAAN_deg": 121.80163,
      "phase_deg": -6.113456
    },
    {
      "epoch": "2029-06-26T00:00:00Z",
      "a_km": 6924.922718,
      "e": 5.08e-05,
      "i_deg": 64.862272,
      "RAAN_deg": 118.62219,
      "phase_deg": -6.100932
    },
    {
      "epoch": "2029-06-27T00:00:00Z",
      "a_km": 6924.915041,
      "e": 5.01e-05,
      "i_deg": 64.863678,
      "RAAN_deg": 115.44808,
      "phase_deg": -6.079735
    },
    {
      "epoch": "2029-06-28T00:00:00Z",
      "a_km": 6924.903039,
      "e": 4.98e-05,
      "i_deg": 64.862933,
      "RAAN_deg": 112.27421,
      "phase_deg": -6.050269
    },
    {
      "epoch": "2029-06-28T12:00:00Z",
      "a_km": 6924.90491,
      "e": 5.01e-05,
      "i_deg": 64.865583,
      "RAAN_deg": 110.68727,
      "phase_deg": -6.032306
    },
    {
      "epoch": "2029-06-29T00:00:00Z",
      "a_km": 6924.89908,
      "e": 5.01e-05,
      "i_deg": 64.86208,
      "RAAN_deg": 109.10033,
      "phase_deg": -6.01231
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2029-06-24T00:00:00Z",
      "a_km": 6924.936760097519,
      "e": 5e-05,
      "i_deg": 64.76678928774128,
      "RAAN_deg": 124.98674027943876,
      "phase_deg": -6.11775509896032
    },
    {
      "epoch": "2029-06-24T12:00:00Z",
      "a_km": 6924.933169093519,
      "e": 5e-05,
      "i_deg": 64.76678928774128,
      "RAAN_deg": 123.39417069079853,
      "phase_deg": -6.1167004379519785
    },
    {
      "epoch": "2029-06-25T00:00:00Z",
      "a_km": 6924.929578089518,
      "e": 5e-05,
      "i_deg": 64.76678928774128,
      "RAAN_deg": 121.80159821169701,
      "phase_deg": -6.11353645492642
    },
    {
      "epoch": "2029-06-26T00:00:00Z",
      "a_km": 6924.922396081519,
      "e": 5e-05,
      "i_deg": 64.86207954659119,
      "RAAN_deg": 118.62206701858672,
      "phase_deg": -6.10088052282365
    },
    {
      "epoch": "2029-06-27T00:00:00Z",
      "a_km": 6924.91521407352,
      "e": 5e-05,
      "i_deg": 64.86207954659119,
      "RAAN_deg": 115.44814673066719,
      "phase_deg": -6.079787302654148
    },
    {
      "epoch": "2029-06-28T00:00:00Z",
      "a_km": 6924.90803206552,
      "e": 5e-05,
      "i_deg": 64.86207954659119,
      "RAAN_deg": 112.27421492158597,
      "phase_deg": -6.050256794417912
    },
    {
      "epoch": "2029-06-28T12:00:00Z",
      "a_km": 6924.90444106152,
      "e": 5e-05,
      "i_deg": 64.86207954659119,
      "RAAN_deg": 110.6872446965927,
      "phase_deg": -6.032327557275036
    },
    {
      "epoch": "2029-06-29T00:00:00Z",
      "a_km": 6924.900850057519,
      "e": 5e-05,
      "i_deg": 64.86207954659119,
      "RAAN_deg": 109.10027159128884,
      "phase_deg": -6.012288998114943
    }
  ],
  "burns": [
    {
      "epoch": "2029-06-25T12:00:00Z",
      "interval": 3,
      "dv_T_mps": 0.0,
      "dv_N_mps": 12.617903280548624,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K55-01",
    "Operator": "Operator K-55",
    "Regime": "LEO",
    "control_longitude_center_deg": -6.11775509896032,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 543.7997600975195,
    "control_altitude_upper_km": 549.7997600975195,
    "inclination_center_deg": 64.76678928774128,
    "inclination_halfwidth_deg": 0.03,
    "corridor_margin_deg": 0.05,
    "corridor_status": "ADJACENT",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2029-06-24T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 113.88224490103968
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 3078175484347712716,
  "natural_da_km_per_day": -0.007182008,
  "storm_multiplier": 1.0
}
```

## Item 11: DEV-LEO-PLANE-0002-V2-PARAM

Gold: `{"direction":"N-","first_burn_interval":3,"maneuver_detected":true,"total_dv_mps":11.509178070361932}`

Prompt-only reference: `{"direction":"N-","first_burn_interval":3,"maneuver_detected":true,"total_dv_mps":11.43556161026836}`

Propagated sigma: 0.719323628 m/s; tolerance: 1.79830907 m/s.

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

Invert tracking with the stated Gauss equations; total_dv_mps is in m/s. For no maneuver, first_burn_interval, direction, and total_dv_mps must be null. Return only valid JSON (single-line key_evidence, no raw newlines): {"maneuver_detected":true|false,"first_burn_interval":<int or null>,"direction":"T+|T-|N+|N-" or null,"total_dv_mps":<number or null>,"key_evidence":"<brief justification>"}.

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2029-07-24T00:00:00Z",
      "a_km": 6926.836377,
      "e": 4.94e-05,
      "i_deg": 63.27933,
      "RAAN_deg": 156.33094,
      "phase_deg": -0.27477
    },
    {
      "epoch": "2029-07-24T12:00:00Z",
      "a_km": 6926.819607,
      "e": 4.93e-05,
      "i_deg": 63.279046,
      "RAAN_deg": 154.65232,
      "phase_deg": -0.273602
    },
    {
      "epoch": "2029-07-25T00:00:00Z",
      "a_km": 6926.817437,
      "e": 4.99e-05,
      "i_deg": 63.278636,
      "RAAN_deg": 152.9742,
      "phase_deg": -0.270507
    },
    {
      "epoch": "2029-07-26T00:00:00Z",
      "a_km": 6926.803606,
      "e": 5.21e-05,
      "i_deg": 63.192263,
      "RAAN_deg": 149.61299,
      "phase_deg": -0.258313
    },
    {
      "epoch": "2029-07-27T00:00:00Z",
      "a_km": 6926.78872,
      "e": 5.12e-05,
      "i_deg": 63.190675,
      "RAAN_deg": 146.24646,
      "phase_deg": -0.237672
    },
    {
      "epoch": "2029-07-28T00:00:00Z",
      "a_km": 6926.780565,
      "e": 4.93e-05,
      "i_deg": 63.195837,
      "RAAN_deg": 142.87999,
      "phase_deg": -0.20924
    },
    {
      "epoch": "2029-07-28T12:00:00Z",
      "a_km": 6926.766735,
      "e": 5.02e-05,
      "i_deg": 63.189819,
      "RAAN_deg": 141.19675,
      "phase_deg": -0.191876
    },
    {
      "epoch": "2029-07-29T00:00:00Z",
      "a_km": 6926.796687,
      "e": 4.98e-05,
      "i_deg": 63.195693,
      "RAAN_deg": 139.51345,
      "phase_deg": -0.172449
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2029-07-24T00:00:00Z",
      "a_km": 6926.818846082644,
      "e": 5e-05,
      "i_deg": 63.27916282779115,
      "RAAN_deg": 156.3306570075476,
      "phase_deg": -0.27465434804060784
    },
    {
      "epoch": "2029-07-24T12:00:00Z",
      "a_km": 6926.815365500144,
      "e": 5e-05,
      "i_deg": 63.27916282779115,
      "RAAN_deg": 154.652490980923,
      "phase_deg": -0.2736328115421616
    },
    {
      "epoch": "2029-07-25T00:00:00Z",
      "a_km": 6926.811884917644,
      "e": 5e-05,
      "i_deg": 63.27916282779115,
      "RAAN_deg": 152.97432200294193,
      "phase_deg": -0.27056820204735677
    },
    {
      "epoch": "2029-07-26T00:00:00Z",
      "a_km": 6926.804923752645,
      "e": 5e-05,
      "i_deg": 63.192233836198554,
      "RAAN_deg": 149.6129193092494,
      "phase_deg": -0.2583097640692052
    },
    {
      "epoch": "2029-07-27T00:00:00Z",
      "a_km": 6926.797962587645,
      "e": 5e-05,
      "i_deg": 63.192233836198554,
      "RAAN_deg": 146.24644889974113,
      "phase_deg": -0.23787903410561928
    },
    {
      "epoch": "2029-07-28T00:00:00Z",
      "a_km": 6926.791001422645,
      "e": 5e-05,
      "i_deg": 63.192233836198554,
      "RAAN_deg": 142.87996664910645,
      "phase_deg": -0.20927601215659897
    },
    {
      "epoch": "2029-07-28T12:00:00Z",
      "a_km": 6926.787520840146,
      "e": 5e-05,
      "i_deg": 63.192233836198554,
      "RAAN_deg": 141.1967210833498,
      "phase_deg": -0.191909891687284
    },
    {
      "epoch": "2029-07-29T00:00:00Z",
      "a_km": 6926.784040257646,
      "e": 5e-05,
      "i_deg": 63.192233836198554,
      "RAAN_deg": 139.51347255729144,
      "phase_deg": -0.17250069822161043
    }
  ],
  "burns": [
    {
      "epoch": "2029-07-25T12:00:00Z",
      "interval": 3,
      "dv_T_mps": 0.0,
      "dv_N_mps": -11.509178070361932,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K58-01",
    "Operator": "Operator K-58",
    "Regime": "LEO",
    "control_longitude_center_deg": -0.27465434804060784,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 545.6818460826444,
    "control_altitude_upper_km": 551.6818460826444,
    "inclination_center_deg": 63.27916282779115,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2029-07-24T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 119.72534565195939
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 1908519538534333816,
  "natural_da_km_per_day": -0.006961165,
  "storm_multiplier": 1.0
}
```

## Item 12: DEV-LEO-PLANE-0003-V3-RISK

Gold: `{"risk":"MEDIUM"}`

Prompt-only reference: `{"risk":"MEDIUM"}`

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

Risk rule: Let excursion_deg=abs(final i_deg-initial i_deg). If excursion_deg > corridor_margin_deg AND corridor_status=ADJACENT: HIGH. Otherwise if excursion_deg > inclination_halfwidth_deg: MEDIUM. Otherwise LOW. Hard context selects corridor_margin_deg=0.05 or 0.25 and inclination_halfwidth_deg=0.03 or 0.2; RAAN precession has no effect. Return only valid JSON (single-line key_evidence, no raw newlines): {"risk":"LOW|MEDIUM|HIGH","key_evidence":"<brief justification>"}.

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2029-08-23T00:00:00Z",
      "a_km": 6933.426779,
      "e": 4.94e-05,
      "i_deg": 62.55947,
      "RAAN_deg": 98.32732,
      "phase_deg": -8.174209
    },
    {
      "epoch": "2029-08-23T12:00:00Z",
      "a_km": 6933.43673,
      "e": 5.15e-05,
      "i_deg": 62.560088,
      "RAAN_deg": 96.61351,
      "phase_deg": -8.173107
    },
    {
      "epoch": "2029-08-24T00:00:00Z",
      "a_km": 6933.513735,
      "e": 4.86e-05,
      "i_deg": 62.899079,
      "RAAN_deg": 94.90952,
      "phase_deg": -8.170841
    },
    {
      "epoch": "2029-08-25T00:00:00Z",
      "a_km": 6933.454224,
      "e": 4.95e-05,
      "i_deg": 62.899434,
      "RAAN_deg": 91.52169,
      "phase_deg": -8.159464
    },
    {
      "epoch": "2029-08-26T00:00:00Z",
      "a_km": 6933.455915,
      "e": 4.77e-05,
      "i_deg": 62.922093,
      "RAAN_deg": 88.13423,
      "phase_deg": -8.141458
    },
    {
      "epoch": "2029-08-27T00:00:00Z",
      "a_km": 6933.415543,
      "e": 4.98e-05,
      "i_deg": 62.914995,
      "RAAN_deg": 84.74609,
      "phase_deg": -8.11592
    },
    {
      "epoch": "2029-08-27T12:00:00Z",
      "a_km": 6933.416928,
      "e": 4.82e-05,
      "i_deg": 62.91628,
      "RAAN_deg": 83.05242,
      "phase_deg": -8.100414
    },
    {
      "epoch": "2029-08-28T00:00:00Z",
      "a_km": 6933.455165,
      "e": 5.54e-05,
      "i_deg": 62.923102,
      "RAAN_deg": 81.35846,
      "phase_deg": -8.082964
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2029-08-23T00:00:00Z",
      "a_km": 6933.462641613642,
      "e": 5e-05,
      "i_deg": 62.56534201593595,
      "RAAN_deg": 98.327122933202,
      "phase_deg": -8.174152499437868
    },
    {
      "epoch": "2029-08-23T12:00:00Z",
      "a_km": 6933.459524370142,
      "e": 5e-05,
      "i_deg": 62.56534201593595,
      "RAAN_deg": 96.61331627168379,
      "phase_deg": -8.173239791539409
    },
    {
      "epoch": "2029-08-24T00:00:00Z",
      "a_km": 6933.456407126643,
      "e": 5e-05,
      "i_deg": 62.91089925261557,
      "RAAN_deg": 94.90947794954162,
      "phase_deg": -8.170501667844562
    },
    {
      "epoch": "2029-08-25T00:00:00Z",
      "a_km": 6933.450172639643,
      "e": 5e-05,
      "i_deg": 62.91089925261557,
      "RAAN_deg": 91.5217353656254,
      "phase_deg": -8.159549173065706
    },
    {
      "epoch": "2029-08-26T00:00:00Z",
      "a_km": 6933.443938152643,
      "e": 5e-05,
      "i_deg": 62.91089925261557,
      "RAAN_deg": 88.13398211991102,
      "phase_deg": -8.141295015099171
    },
    {
      "epoch": "2029-08-27T00:00:00Z",
      "a_km": 6933.437703665642,
      "e": 5e-05,
      "i_deg": 62.91089925261557,
      "RAAN_deg": 84.74621821235537,
      "phase_deg": -8.115739193944957
    },
    {
      "epoch": "2029-08-27T12:00:00Z",
      "a_km": 6933.434586422143,
      "e": 5e-05,
      "i_deg": 62.91089925261557,
      "RAAN_deg": 83.05233226037342,
      "phase_deg": -8.100223159672204
    },
    {
      "epoch": "2029-08-28T00:00:00Z",
      "a_km": 6933.431469178644,
      "e": 5e-05,
      "i_deg": 62.91089925261557,
      "RAAN_deg": 81.35844364291495,
      "phase_deg": -8.082881709603065
    }
  ],
  "burns": [
    {
      "epoch": "2029-08-23T18:00:00Z",
      "interval": 2,
      "dv_T_mps": 0.0,
      "dv_N_mps": 45.7289578859533,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K61-01",
    "Operator": "Operator K-61",
    "Regime": "LEO",
    "control_longitude_center_deg": -8.174152499437868,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 552.3256416136419,
    "control_altitude_upper_km": 558.3256416136419,
    "inclination_center_deg": 62.56534201593595,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2029-08-23T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 111.82584750056213
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 376469902031342612,
  "natural_da_km_per_day": -0.006234487,
  "storm_multiplier": 1.0
}
```

## Item 13: DEV-FRAG-CAT-0001-V1-INTENT

Gold: `{"label":"SATELLITE_SEPARATION","letter":"H"}`

Prompt-only reference: `{"label":"SATELLITE_SEPARATION","letter":"H"}`

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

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

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2029-12-21T00:00:00Z",
      "a_km": 6937.387579,
      "e": 5e-05,
      "i_deg": 62.617199,
      "RAAN_deg": 64.15609
    },
    {
      "epoch": "2029-12-21T12:00:00Z",
      "a_km": 6937.389564,
      "e": 4.96e-05,
      "i_deg": 62.617204,
      "RAAN_deg": 62.44856
    },
    {
      "epoch": "2029-12-22T00:00:00Z",
      "a_km": 6937.381516,
      "e": 4.97e-05,
      "i_deg": 62.617202,
      "RAAN_deg": 60.74127
    },
    {
      "epoch": "2029-12-23T00:00:00Z",
      "a_km": 6937.385489,
      "e": 4.97e-05,
      "i_deg": 62.617196,
      "RAAN_deg": 57.32627
    },
    {
      "epoch": "2029-12-24T00:00:00Z",
      "a_km": 6937.377436,
      "e": 4.96e-05,
      "i_deg": 62.617208,
      "RAAN_deg": 53.9114
    },
    {
      "epoch": "2029-12-25T00:00:00Z",
      "a_km": 6937.375619,
      "e": 4.93e-05,
      "i_deg": 62.617201,
      "RAAN_deg": 50.49645
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2029-12-21T00:00:00Z",
      "a_km": 6937.394219012922,
      "e": 5e-05,
      "i_deg": 62.61720481927934,
      "RAAN_deg": 64.1560346813237
    },
    {
      "epoch": "2029-12-21T12:00:00Z",
      "a_km": 6937.391298654922,
      "e": 5e-05,
      "i_deg": 62.61720481927934,
      "RAAN_deg": 62.448608190994314
    },
    {
      "epoch": "2029-12-22T00:00:00Z",
      "a_km": 6937.388378296922,
      "e": 5e-05,
      "i_deg": 62.61720481927934,
      "RAAN_deg": 60.74117918501455
    },
    {
      "epoch": "2029-12-23T00:00:00Z",
      "a_km": 6937.382537580923,
      "e": 5e-05,
      "i_deg": 62.61720481927934,
      "RAAN_deg": 57.326313626085145
    },
    {
      "epoch": "2029-12-24T00:00:00Z",
      "a_km": 6937.376696864923,
      "e": 5e-05,
      "i_deg": 62.61720481927934,
      "RAAN_deg": 53.91143800449708
    },
    {
      "epoch": "2029-12-25T00:00:00Z",
      "a_km": 6937.370856148924,
      "e": 5e-05,
      "i_deg": 62.61720481927934,
      "RAAN_deg": 50.49655232021222
    }
  ],
  "burns": [],
  "detections": [
    {
      "det_id": "SAT-K75-01",
      "epoch": "2029-12-22T12:00:00Z",
      "a_km": 6932.552812,
      "e": 0.0016974,
      "period_min": 95.74082,
      "pinch_offset_min": 1.655,
      "plane_diff_deg": 0.03868
    },
    {
      "det_id": "SAT-K75-02",
      "epoch": "2029-12-22T12:00:00Z",
      "a_km": 6942.228801,
      "e": 0.0016992,
      "period_min": 95.94311,
      "pinch_offset_min": 0.81,
      "plane_diff_deg": 0.02935
    }
  ],
  "context": {
    "Object": "SAT-K73-01",
    "Operator": "Operator K-73",
    "Regime": "LEO",
    "control_longitude_center_deg": -8.591982423685167,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 556.2572190129222,
    "control_altitude_upper_km": 562.2572190129222,
    "inclination_center_deg": 62.61720481927934,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2029-12-21T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 2,
    "Deployment window": "ACTIVE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 111.40801757631483
  },
  "noiseless_detections": [
    {
      "det_id": "SAT-K75-01",
      "epoch": "2029-12-22T12:00:00Z",
      "a_km": 6932.548049692342,
      "e": 0.0016977821447331297,
      "period_min": 95.74124323675007,
      "pinch_offset_min": 1.6445797672127092,
      "plane_diff_deg": 0.039161131193251195
    },
    {
      "det_id": "SAT-K75-02",
      "epoch": "2029-12-22T12:00:00Z",
      "a_km": 6942.238696260084,
      "e": 0.0016990883681047746,
      "period_min": 95.94206089359649,
      "pinch_offset_min": 0.8371052325799799,
      "plane_diff_deg": 0.029638230969250008
    }
  ],
  "catalog_pinch_radius_km": 6937.385457938922,
  "generation_seed": 16631232954828057721,
  "natural_da_km_per_day": -0.005840716,
  "storm_multiplier": 1.0
}
```

## Item 14: DEV-FRAG-CAT-0002-V2-RISK

Gold: `{"risk":"MEDIUM"}`

Prompt-only reference: `{"risk":"MEDIUM"}`

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

Risk rule: Use [TASK]'s correlated detection rule. Let n be correlated count and spread_min=max(period_min)-min(period_min) over those detections (0 if n<2). If n>=5 AND spread_min>2.0: HIGH. Otherwise if n=0: LOW. Otherwise if Registered secondary payloads equals n AND Deployment window=ACTIVE AND n<=3 AND spread_min<=0.5 AND Protected shell occupancy=NOMINAL: LOW. Otherwise MEDIUM. Return only valid JSON (single-line key_evidence, no raw newlines): {"risk":"LOW|MEDIUM|HIGH","key_evidence":"<brief justification>"}.

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2030-01-20T00:00:00Z",
      "a_km": 6929.582808,
      "e": 5.05e-05,
      "i_deg": 50.698666,
      "RAAN_deg": 112.93018
    },
    {
      "epoch": "2030-01-20T12:00:00Z",
      "a_km": 6929.570761,
      "e": 4.83e-05,
      "i_deg": 50.698665,
      "RAAN_deg": 110.56959
    },
    {
      "epoch": "2030-01-21T00:00:00Z",
      "a_km": 6929.547615,
      "e": 5.04e-05,
      "i_deg": 50.698649,
      "RAAN_deg": 108.20874
    },
    {
      "epoch": "2030-01-22T00:00:00Z",
      "a_km": 6929.551391,
      "e": 5.04e-05,
      "i_deg": 50.698677,
      "RAAN_deg": 103.48745
    },
    {
      "epoch": "2030-01-23T00:00:00Z",
      "a_km": 6929.560903,
      "e": 5.14e-05,
      "i_deg": 50.69867,
      "RAAN_deg": 98.76587
    },
    {
      "epoch": "2030-01-24T00:00:00Z",
      "a_km": 6929.52245,
      "e": 5.1e-05,
      "i_deg": 50.69868,
      "RAAN_deg": 94.0446
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2030-01-20T00:00:00Z",
      "a_km": 6929.557912970849,
      "e": 5e-05,
      "i_deg": 50.69866486428121,
      "RAAN_deg": 112.93023675088929
    },
    {
      "epoch": "2030-01-20T12:00:00Z",
      "a_km": 6929.554587051349,
      "e": 5e-05,
      "i_deg": 50.69866486428121,
      "RAAN_deg": 110.56952699289211
    },
    {
      "epoch": "2030-01-21T00:00:00Z",
      "a_km": 6929.551261131848,
      "e": 5e-05,
      "i_deg": 50.69866486428121,
      "RAAN_deg": 108.20881326921722
    },
    {
      "epoch": "2030-01-22T00:00:00Z",
      "a_km": 6929.544609292849,
      "e": 5e-05,
      "i_deg": 50.69866486428121,
      "RAAN_deg": 103.48737392480054
    },
    {
      "epoch": "2030-01-23T00:00:00Z",
      "a_km": 6929.537957453849,
      "e": 5e-05,
      "i_deg": 50.69866486428121,
      "RAAN_deg": 98.76591871757019
    },
    {
      "epoch": "2030-01-24T00:00:00Z",
      "a_km": 6929.53130561485,
      "e": 5e-05,
      "i_deg": 50.69866486428121,
      "RAAN_deg": 94.04444764745764
    }
  ],
  "burns": [],
  "detections": [
    {
      "det_id": "SAT-K78-01",
      "epoch": "2030-01-21T12:00:00Z",
      "a_km": 6923.53541,
      "e": 0.0018697,
      "period_min": 95.55304,
      "pinch_offset_min": -1.607,
      "plane_diff_deg": 0.04576
    },
    {
      "det_id": "SAT-K78-02",
      "epoch": "2030-01-21T12:00:00Z",
      "a_km": 6935.581184,
      "e": 0.0018713,
      "period_min": 95.80354,
      "pinch_offset_min": -1.307,
      "plane_diff_deg": 0.01859
    }
  ],
  "context": {
    "Object": "SAT-K76-01",
    "Operator": "Operator K-76",
    "Regime": "LEO",
    "control_longitude_center_deg": -3.7131414057503997,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 548.4209129708497,
    "control_altitude_upper_km": 554.4209129708497,
    "inclination_center_deg": 50.69866486428121,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2030-01-20T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "CONGESTED",
    "target_angle_deg": 116.2868585942496
  },
  "noiseless_detections": [
    {
      "det_id": "SAT-K78-01",
      "epoch": "2030-01-21T12:00:00Z",
      "a_km": 6923.532282905934,
      "e": 0.0018688704061173666,
      "period_min": 95.55453698980602,
      "pinch_offset_min": -1.4286902560715662,
      "plane_diff_deg": 0.04472915586822642
    },
    {
      "det_id": "SAT-K78-02",
      "epoch": "2030-01-21T12:00:00Z",
      "a_km": 6935.580924366026,
      "e": 0.0018698606821069066,
      "period_min": 95.80407791432896,
      "pinch_offset_min": -0.976794890611703,
      "plane_diff_deg": 0.021586633886834072
    }
  ],
  "catalog_pinch_radius_km": 6929.547935212349,
  "generation_seed": 4426331193520941337,
  "natural_da_km_per_day": -0.006651839,
  "storm_multiplier": 1.0
}
```

## Item 15: DEV-FRAG-CAT-0003-V3-INTENT

Gold: `{"label":"FRAGMENTATION","letter":"A"}`

Prompt-only reference: `{"label":"FRAGMENTATION","letter":"A"}`

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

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

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2030-02-19T00:00:00Z",
      "a_km": 6934.934108,
      "e": 5.1e-05,
      "i_deg": 64.468643,
      "RAAN_deg": 153.48882
    },
    {
      "epoch": "2030-02-19T12:00:00Z",
      "a_km": 6934.94203,
      "e": 5.04e-05,
      "i_deg": 64.468617,
      "RAAN_deg": 151.88661
    },
    {
      "epoch": "2030-02-20T00:00:00Z",
      "a_km": 6934.968051,
      "e": 4.86e-05,
      "i_deg": 64.468671,
      "RAAN_deg": 150.28513
    },
    {
      "epoch": "2030-02-21T00:00:00Z",
      "a_km": 6934.909234,
      "e": 4.87e-05,
      "i_deg": 64.468662,
      "RAAN_deg": 147.08083
    },
    {
      "epoch": "2030-02-22T00:00:00Z",
      "a_km": 6934.976603,
      "e": 5e-05,
      "i_deg": 64.468648,
      "RAAN_deg": 143.87704
    },
    {
      "epoch": "2030-02-23T00:00:00Z",
      "a_km": 6934.927137,
      "e": 4.93e-05,
      "i_deg": 64.468671,
      "RAAN_deg": 140.67304
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2030-02-19T00:00:00Z",
      "a_km": 6934.982508075587,
      "e": 5e-05,
      "i_deg": 64.46864151232538,
      "RAAN_deg": 153.48901667220966
    },
    {
      "epoch": "2030-02-19T12:00:00Z",
      "a_km": 6934.979468470587,
      "e": 5e-05,
      "i_deg": 64.46864151232538,
      "RAAN_deg": 151.8870327816774
    },
    {
      "epoch": "2030-02-20T00:00:00Z",
      "a_km": 6934.976428865586,
      "e": 5e-05,
      "i_deg": 64.46864151232538,
      "RAAN_deg": 150.28504643361703
    },
    {
      "epoch": "2030-02-21T00:00:00Z",
      "a_km": 6934.970349655587,
      "e": 5e-05,
      "i_deg": 64.46864151232538,
      "RAAN_deg": 147.08106636489288
    },
    {
      "epoch": "2030-02-22T00:00:00Z",
      "a_km": 6934.964270445587,
      "e": 5e-05,
      "i_deg": 64.46864151232538,
      "RAAN_deg": 143.87707646599816
    },
    {
      "epoch": "2030-02-23T00:00:00Z",
      "a_km": 6934.958191235588,
      "e": 5e-05,
      "i_deg": 64.46864151232538,
      "RAAN_deg": 140.6730767368941
    }
  ],
  "burns": [],
  "detections": [
    {
      "det_id": "SAT-K81-01",
      "epoch": "2030-02-20T12:00:00Z",
      "a_km": 6760.671591,
      "e": 0.0267847,
      "period_min": 92.19805,
      "pinch_offset_min": 1.605,
      "plane_diff_deg": 0.04666
    },
    {
      "det_id": "SAT-K81-02",
      "epoch": "2030-02-20T12:00:00Z",
      "a_km": 6810.689098,
      "e": 0.0192513,
      "period_min": 93.21891,
      "pinch_offset_min": -0.182,
      "plane_diff_deg": 0.07384
    },
    {
      "det_id": "SAT-K81-03",
      "epoch": "2030-02-20T12:00:00Z",
      "a_km": 6860.568778,
      "e": 0.0118489,
      "period_min": 94.25166,
      "pinch_offset_min": -0.024,
      "plane_diff_deg": 0.01932
    },
    {
      "det_id": "SAT-K81-04",
      "epoch": "2030-02-20T12:00:00Z",
      "a_km": 6910.192879,
      "e": 0.0045847,
      "period_min": 95.28582,
      "pinch_offset_min": -1.178,
      "plane_diff_deg": 0.06433
    },
    {
      "det_id": "SAT-K81-05",
      "epoch": "2030-02-20T12:00:00Z",
      "a_km": 6959.706354,
      "e": 0.0045541,
      "period_min": 96.30097,
      "pinch_offset_min": -0.404,
      "plane_diff_deg": 0.04549
    },
    {
      "det_id": "SAT-K81-06",
      "epoch": "2030-02-20T12:00:00Z",
      "a_km": 7009.054733,
      "e": 0.0115673,
      "period_min": 97.33199,
      "pinch_offset_min": 0.42,
      "plane_diff_deg": 0.06319
    },
    {
      "det_id": "SAT-K81-07",
      "epoch": "2030-02-20T12:00:00Z",
      "a_km": 7058.187775,
      "e": 0.0184595,
      "period_min": 98.36145,
      "pinch_offset_min": 0.058,
      "plane_diff_deg": 0.07145
    },
    {
      "det_id": "SAT-K81-08",
      "epoch": "2030-02-20T12:00:00Z",
      "a_km": 7107.212745,
      "e": 0.0252287,
      "period_min": 99.37624,
      "pinch_offset_min": 1.246,
      "plane_diff_deg": 0.04974
    }
  ],
  "context": {
    "Object": "SAT-K79-01",
    "Operator": "Operator K-79",
    "Regime": "LEO",
    "control_longitude_center_deg": 3.2919627846884296,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 553.8455080755875,
    "control_altitude_upper_km": 559.8455080755875,
    "inclination_center_deg": 64.46864151232538,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2030-02-19T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 2,
    "Deployment window": "ACTIVE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 123.29196278468842
  },
  "noiseless_detections": [
    {
      "det_id": "SAT-K81-01",
      "epoch": "2030-02-20T12:00:00Z",
      "a_km": 6760.629519839079,
      "e": 0.026788111729816867,
      "period_min": 92.20202007448661,
      "pinch_offset_min": 1.3891737042903305,
      "plane_diff_deg": 0.042502501658103944
    },
    {
      "det_id": "SAT-K81-02",
      "epoch": "2030-02-20T12:00:00Z",
      "a_km": 6810.671978257919,
      "e": 0.019250976026959177,
      "period_min": 93.2276368875804,
      "pinch_offset_min": 0.16453390548172564,
      "plane_diff_deg": 0.07380877142224637
    },
    {
      "det_id": "SAT-K81-03",
      "epoch": "2030-02-20T12:00:00Z",
      "a_km": 6860.531259235116,
      "e": 0.011850782135168242,
      "period_min": 94.25325370067418,
      "pinch_offset_min": -0.5492464870443139,
      "plane_diff_deg": 0.017952978790237134
    },
    {
      "det_id": "SAT-K81-04",
      "epoch": "2030-02-20T12:00:00Z",
      "a_km": 6910.210015722211,
      "e": 0.004583592030059012,
      "period_min": 95.27887051376797,
      "pinch_offset_min": -0.9262448410003747,
      "plane_diff_deg": 0.062436629783676686
    },
    {
      "det_id": "SAT-K81-05",
      "epoch": "2030-02-20T12:00:00Z",
      "a_km": 6959.710834152669,
      "e": 0.00455437826104647,
      "period_min": 96.30448732686176,
      "pinch_offset_min": -0.45833460378894664,
      "plane_diff_deg": 0.044759211535054806
    },
    {
      "det_id": "SAT-K81-06",
      "epoch": "2030-02-20T12:00:00Z",
      "a_km": 7009.036236799189,
      "e": 0.011566766248083234,
      "period_min": 97.33010413995555,
      "pinch_offset_min": 0.9588237658653029,
      "plane_diff_deg": 0.06227448742799368
    },
    {
      "det_id": "SAT-K81-07",
      "epoch": "2030-02-20T12:00:00Z",
      "a_km": 7058.188684023552,
      "e": 0.01845707011798462,
      "period_min": 98.35572095304933,
      "pinch_offset_min": 0.425914708016208,
      "plane_diff_deg": 0.07426312296718654
    },
    {
      "det_id": "SAT-K81-08",
      "epoch": "2030-02-20T12:00:00Z",
      "a_km": 7107.170576424978,
      "e": 0.02522865545616451,
      "period_min": 99.38133776614312,
      "pinch_offset_min": 1.12788049048608,
      "plane_diff_deg": 0.04766419438067289
    }
  ],
  "catalog_pinch_radius_km": 6934.973389260587,
  "generation_seed": 5147195038160621070,
  "natural_da_km_per_day": -0.00607921,
  "storm_multiplier": 1.0
}
```

## Item 16: DEV-GEO-DISP-0001-V1-INTENT

Gold: `{"label":"DISPOSAL","letter":"E"}`

Prompt-only reference: `{"label":"DISPOSAL","letter":"E"}`

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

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

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2030-06-19T00:00:00Z",
      "a_km": 42164.161391,
      "e": 4.99e-05,
      "i_deg": 0.099998,
      "lon_degE": -8.188948,
      "drift_deg_per_day": 0.0002675
    },
    {
      "epoch": "2030-06-19T12:00:00Z",
      "a_km": 42164.167487,
      "e": 5.03e-05,
      "i_deg": 0.100005,
      "lon_degE": -8.188876,
      "drift_deg_per_day": 9.75e-05
    },
    {
      "epoch": "2030-06-20T00:00:00Z",
      "a_km": 42164.156603,
      "e": 5e-05,
      "i_deg": 0.100006,
      "lon_degE": -8.188869,
      "drift_deg_per_day": 8.36e-05
    },
    {
      "epoch": "2030-06-21T00:00:00Z",
      "a_km": 42323.247887,
      "e": 0.0038227,
      "i_deg": 0.100005,
      "lon_degE": -9.21039,
      "drift_deg_per_day": -2.0433313
    },
    {
      "epoch": "2030-06-23T00:00:00Z",
      "a_km": 42323.26292,
      "e": 0.0038239,
      "i_deg": 0.099994,
      "lon_degE": -13.296884,
      "drift_deg_per_day": -2.0429159
    },
    {
      "epoch": "2030-06-25T00:00:00Z",
      "a_km": 42323.259211,
      "e": 0.0038238,
      "i_deg": 0.100003,
      "lon_degE": -17.38329,
      "drift_deg_per_day": -2.04275
    },
    {
      "epoch": "2030-06-26T00:00:00Z",
      "a_km": 42482.379155,
      "e": 6.37e-05,
      "i_deg": 0.099993,
      "lon_degE": -20.448228,
      "drift_deg_per_day": -4.0863102
    },
    {
      "epoch": "2030-06-27T00:00:00Z",
      "a_km": 42482.391104,
      "e": 6.43e-05,
      "i_deg": 0.099996,
      "lon_degE": -24.534784,
      "drift_deg_per_day": -4.0864635
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2030-06-19T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": -8.188948580909695,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2030-06-19T12:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": -8.188898580909704,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2030-06-20T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": -8.188848580909713,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2030-06-21T00:00:00Z",
      "a_km": 42323.273281543574,
      "e": 0.003823609151755077,
      "i_deg": 0.1,
      "lon_degE": -9.21041243584715,
      "drift_deg_per_day": -2.0432277098748517
    },
    {
      "epoch": "2030-06-23T00:00:00Z",
      "a_km": 42323.273281543574,
      "e": 0.003823609151755077,
      "i_deg": 0.1,
      "lon_degE": -13.296867855596854,
      "drift_deg_per_day": -2.0432277098748517
    },
    {
      "epoch": "2030-06-25T00:00:00Z",
      "a_km": 42323.273281543574,
      "e": 0.003823609151755077,
      "i_deg": 0.1,
      "lon_degE": -17.38332327534656,
      "drift_deg_per_day": -2.0432277098748517
    },
    {
      "epoch": "2030-06-26T00:00:00Z",
      "a_km": 42482.38434994716,
      "e": 6.418659137914957e-05,
      "i_deg": 0.1,
      "lon_degE": -20.448214840158826,
      "drift_deg_per_day": -4.086555419749683
    },
    {
      "epoch": "2030-06-27T00:00:00Z",
      "a_km": 42482.38434994716,
      "e": 6.418659137914957e-05,
      "i_deg": 0.1,
      "lon_degE": -24.534770259908512,
      "drift_deg_per_day": -4.086555419749683
    }
  ],
  "burns": [
    {
      "epoch": "2030-06-20T12:00:00Z",
      "interval": 3,
      "dv_T_mps": 5.801283254864581,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    },
    {
      "epoch": "2030-06-25T12:00:00Z",
      "interval": 6,
      "dv_T_mps": 5.768599808072859,
      "dv_N_mps": 0.0,
      "u_deg": 180.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K91-01",
    "Operator": "Operator K-91",
    "Regime": "GEO",
    "control_longitude_center_deg": -8.188948580909695,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 35783.02521313998,
    "control_altitude_upper_km": 35789.02521313998,
    "inclination_center_deg": 0.1,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 50,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2030-06-19T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 111.8110514190903
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 10346906883236105603,
  "natural_da_km_per_day": 0.0,
  "storm_multiplier": 1.0
}
```

## Item 17: DEV-GEO-DISP-0002-V2-PARAM

Gold: `{"direction":"T+","first_burn_interval":2,"maneuver_detected":true,"total_dv_mps":3.9625882047928402}`

Prompt-only reference: `{"direction":"T+","first_burn_interval":2,"maneuver_detected":true,"total_dv_mps":3.961424088157078}`

Propagated sigma: 0.00229042896 m/s; tolerance: 0.19812941 m/s.

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

Invert tracking with the stated Gauss equations; total_dv_mps is in m/s. For no maneuver, first_burn_interval, direction, and total_dv_mps must be null. Return only valid JSON (single-line key_evidence, no raw newlines): {"maneuver_detected":true|false,"first_burn_interval":<int or null>,"direction":"T+|T-|N+|N-" or null,"total_dv_mps":<number or null>,"key_evidence":"<brief justification>"}.

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2030-07-19T00:00:00Z",
      "a_km": 42164.185704,
      "e": 4.94e-05,
      "i_deg": 0.100015,
      "lon_degE": 2.739935,
      "drift_deg_per_day": 0.0004231
    },
    {
      "epoch": "2030-07-19T12:00:00Z",
      "a_km": 42164.186521,
      "e": 4.96e-05,
      "i_deg": 0.099986,
      "lon_degE": 2.739922,
      "drift_deg_per_day": -9.55e-05
    },
    {
      "epoch": "2030-07-20T00:00:00Z",
      "a_km": 42218.548833,
      "e": 0.0013413,
      "i_deg": 0.100018,
      "lon_degE": 2.565458,
      "drift_deg_per_day": -0.6975435
    },
    {
      "epoch": "2030-07-21T00:00:00Z",
      "a_km": 42218.600836,
      "e": 0.0013398,
      "i_deg": 0.100005,
      "lon_degE": 1.867067,
      "drift_deg_per_day": -0.6995287
    },
    {
      "epoch": "2030-07-23T00:00:00Z",
      "a_km": 42218.506422,
      "e": 0.0013375,
      "i_deg": 0.099998,
      "lon_degE": 0.470127,
      "drift_deg_per_day": -0.6985808
    },
    {
      "epoch": "2030-07-25T00:00:00Z",
      "a_km": 42218.541882,
      "e": 0.0013385,
      "i_deg": 0.099992,
      "lon_degE": -0.92664,
      "drift_deg_per_day": -0.6987284
    },
    {
      "epoch": "2030-07-26T00:00:00Z",
      "a_km": 42164.149609,
      "e": 5.2e-05,
      "i_deg": 0.099997,
      "lon_degE": -1.275913,
      "drift_deg_per_day": -5.58e-05
    },
    {
      "epoch": "2030-07-27T00:00:00Z",
      "a_km": 42164.18953,
      "e": 5.05e-05,
      "i_deg": 0.099996,
      "lon_degE": -1.275725,
      "drift_deg_per_day": 0.0005077
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2030-07-19T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": 2.7399575079757614,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2030-07-19T12:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": 2.7400075079757515,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2030-07-20T00:00:00Z",
      "a_km": 42218.55546021108,
      "e": 0.0013400350491048249,
      "i_deg": 0.1,
      "lon_degE": 2.5654259910021455,
      "drift_deg_per_day": -0.6984260678944044
    },
    {
      "epoch": "2030-07-21T00:00:00Z",
      "a_km": 42218.55546021108,
      "e": 0.0013400350491048249,
      "i_deg": 0.1,
      "lon_degE": 1.8669999231077412,
      "drift_deg_per_day": -0.6984260678944044
    },
    {
      "epoch": "2030-07-23T00:00:00Z",
      "a_km": 42218.55546021108,
      "e": 0.0013400350491048249,
      "i_deg": 0.1,
      "lon_degE": 0.4701477873189325,
      "drift_deg_per_day": -0.6984260678944044
    },
    {
      "epoch": "2030-07-25T00:00:00Z",
      "a_km": 42218.55546021108,
      "e": 0.0013400350491048249,
      "i_deg": 0.1,
      "lon_degE": -0.9267043484698764,
      "drift_deg_per_day": -0.6984260678944044
    },
    {
      "epoch": "2030-07-26T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5.166204632990005e-05,
      "i_deg": 0.1,
      "lon_degE": -1.2758673824170885,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2030-07-27T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5.166204632990005e-05,
      "i_deg": 0.1,
      "lon_degE": -1.2757673824171083,
      "drift_deg_per_day": 9.999999998006233e-05
    }
  ],
  "burns": [
    {
      "epoch": "2030-07-19T18:00:00Z",
      "interval": 2,
      "dv_T_mps": 1.9832098205187845,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    },
    {
      "epoch": "2030-07-25T12:00:00Z",
      "interval": 6,
      "dv_T_mps": -1.9793783842740558,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K94-01",
    "Operator": "Operator K-94",
    "Regime": "GEO",
    "control_longitude_center_deg": 2.7399575079757614,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 35783.02521313998,
    "control_altitude_upper_km": 35789.02521313998,
    "inclination_center_deg": 0.1,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 50,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2030-07-19T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 122.73995750797576
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 8328410290336718044,
  "natural_da_km_per_day": 0.0,
  "storm_multiplier": 1.0
}
```

## Item 18: DEV-GEO-DISP-0003-V3-INTENT

Gold: `{"label":"STATION_KEEPING","letter":"G"}`

Prompt-only reference: `{"label":"STATION_KEEPING","letter":"G"}`

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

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

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2030-08-18T00:00:00Z",
      "a_km": 42164.0593,
      "e": 5.44e-05,
      "i_deg": 0.099992,
      "lon_degE": 0.293628,
      "drift_deg_per_day": 0.0025965
    },
    {
      "epoch": "2030-08-18T12:00:00Z",
      "a_km": 42164.143397,
      "e": 5.07e-05,
      "i_deg": 0.100007,
      "lon_degE": 0.293493,
      "drift_deg_per_day": -0.0014575
    },
    {
      "epoch": "2030-08-19T00:00:00Z",
      "a_km": 42164.05256,
      "e": 5.3e-05,
      "i_deg": 0.099964,
      "lon_degE": 0.293664,
      "drift_deg_per_day": 0.0011209
    },
    {
      "epoch": "2030-08-20T00:00:00Z",
      "a_km": 42163.997577,
      "e": 5.03e-05,
      "i_deg": 0.100038,
      "lon_degE": 0.293818,
      "drift_deg_per_day": 0.0011555
    },
    {
      "epoch": "2030-08-22T00:00:00Z",
      "a_km": 42165.116637,
      "e": 7.12e-05,
      "i_deg": 0.099972,
      "lon_degE": 0.281549,
      "drift_deg_per_day": -0.0130915
    },
    {
      "epoch": "2030-08-24T00:00:00Z",
      "a_km": 42164.332961,
      "e": 4.94e-05,
      "i_deg": 0.099985,
      "lon_degE": 0.269368,
      "drift_deg_per_day": 0.0007287
    },
    {
      "epoch": "2030-08-25T00:00:00Z",
      "a_km": 42164.145837,
      "e": 4.78e-05,
      "i_deg": 0.099979,
      "lon_degE": 0.269372,
      "drift_deg_per_day": 0.0002932
    },
    {
      "epoch": "2030-08-26T00:00:00Z",
      "a_km": 42164.097927,
      "e": 5.3e-05,
      "i_deg": 0.1,
      "lon_degE": 0.269055,
      "drift_deg_per_day": -0.0005544
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2030-08-18T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": 0.2935332472735688,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2030-08-18T12:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": 0.2935832472735588,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2030-08-19T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": 0.2936332472735488,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2030-08-20T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": 0.2937332472735289,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2030-08-22T00:00:00Z",
      "a_km": 42165.13508535719,
      "e": 7.307343881969084e-05,
      "i_deg": 0.1,
      "lon_degE": 0.2814394793695154,
      "drift_deg_per_day": -0.012393767903993545
    },
    {
      "epoch": "2030-08-24T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5.000053237129534e-05,
      "i_deg": 0.1,
      "lon_degE": 0.2691457114655019,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2030-08-25T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5.000053237129534e-05,
      "i_deg": 0.1,
      "lon_degE": 0.26924571146548204,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2030-08-26T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5.000053237129534e-05,
      "i_deg": 0.1,
      "lon_degE": 0.26934571146546216,
      "drift_deg_per_day": 9.999999998006233e-05
    }
  ],
  "burns": [
    {
      "epoch": "2030-08-21T00:00:00Z",
      "interval": 4,
      "dv_T_mps": 0.03547149396607743,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    },
    {
      "epoch": "2030-08-23T00:00:00Z",
      "interval": 5,
      "dv_T_mps": -0.035470266327466006,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K97-01",
    "Operator": "Operator K-97",
    "Regime": "GEO",
    "control_longitude_center_deg": 0.2935332472735688,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 35783.02521313998,
    "control_altitude_upper_km": 35789.02521313998,
    "inclination_center_deg": 0.1,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 50,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2030-08-18T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 120.29353324727357
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 17077512162062384968,
  "natural_da_km_per_day": 0.0,
  "storm_multiplier": 1.0
}
```

## Item 19: DEV-LEO-ALT-0001-V1-INTENT

Gold: `{"label":"ORBIT_RAISING","letter":"G"}`

Prompt-only reference: `{"label":"ORBIT_RAISING","letter":"G"}`

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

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

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2030-12-16T00:00:00Z",
      "a_km": 6922.234501,
      "e": 5.03e-05,
      "i_deg": 46.993194,
      "RAAN_deg": 140.20648,
      "phase_deg": -7.289193
    },
    {
      "epoch": "2030-12-16T12:00:00Z",
      "a_km": 6922.222914,
      "e": 4.99e-05,
      "i_deg": 46.993207,
      "RAAN_deg": 137.65494,
      "phase_deg": -7.284904
    },
    {
      "epoch": "2030-12-17T00:00:00Z",
      "a_km": 6922.200881,
      "e": 5.05e-05,
      "i_deg": 46.993198,
      "RAAN_deg": 135.10334,
      "phase_deg": -7.272199
    },
    {
      "epoch": "2030-12-18T00:00:00Z",
      "a_km": 6934.739357,
      "e": 0.0018644,
      "i_deg": 46.993199,
      "RAAN_deg": 130.01623,
      "phase_deg": -14.607298
    },
    {
      "epoch": "2030-12-19T00:00:00Z",
      "a_km": 6934.711323,
      "e": 0.0018639,
      "i_deg": 46.993199,
      "RAAN_deg": 124.94508,
      "phase_deg": -29.294335
    },
    {
      "epoch": "2030-12-20T00:00:00Z",
      "a_km": 6947.244891,
      "e": 5.38e-05,
      "i_deg": 46.993211,
      "RAAN_deg": 119.88982,
      "phase_deg": -51.333386
    },
    {
      "epoch": "2030-12-20T12:00:00Z",
      "a_km": 6959.793237,
      "e": 0.0018615,
      "i_deg": 46.993201,
      "RAAN_deg": 117.37813,
      "phase_deg": -69.726097
    },
    {
      "epoch": "2030-12-21T00:00:00Z",
      "a_km": 6959.766244,
      "e": 0.001862,
      "i_deg": 46.993206,
      "RAAN_deg": 114.87443,
      "phase_deg": -91.80322
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2030-12-16T00:00:00Z",
      "a_km": 6922.235618226328,
      "e": 5e-05,
      "i_deg": 46.993202166409795,
      "RAAN_deg": 140.2065162541718,
      "phase_deg": -7.289135308989585
    },
    {
      "epoch": "2030-12-16T12:00:00Z",
      "a_km": 6922.221234239829,
      "e": 5e-05,
      "i_deg": 46.993202166409795,
      "RAAN_deg": 137.65491909801264,
      "phase_deg": -7.284906677368158
    },
    {
      "epoch": "2030-12-17T00:00:00Z",
      "a_km": 6922.206850253329,
      "e": 5e-05,
      "i_deg": 46.993202166409795,
      "RAAN_deg": 135.10330338452204,
      "phase_deg": -7.272220782504412
    },
    {
      "epoch": "2030-12-18T00:00:00Z",
      "a_km": 6934.739771989133,
      "e": 0.0018646981277998767,
      "i_deg": 46.993202166409795,
      "RAAN_deg": 130.0161394068258,
      "phase_deg": -14.60729591465736
    },
    {
      "epoch": "2030-12-19T00:00:00Z",
      "a_km": 6934.711004016132,
      "e": 0.0018646981277998767,
      "i_deg": 46.993202166409795,
      "RAAN_deg": 124.94502477168109,
      "phase_deg": -29.29436070544629
    },
    {
      "epoch": "2030-12-20T00:00:00Z",
      "a_km": 6947.243925751936,
      "e": 5.327213512953694e-05,
      "i_deg": 46.993202166409795,
      "RAAN_deg": 119.8898644297097,
      "phase_deg": -51.333415154871204
    },
    {
      "epoch": "2030-12-20T12:00:00Z",
      "a_km": 6959.791231474242,
      "e": 0.001861428412252475,
      "i_deg": 46.993202166409795,
      "RAAN_deg": 117.37820246341879,
      "phase_deg": -69.7260751963265
    },
    {
      "epoch": "2030-12-21T00:00:00Z",
      "a_km": 6959.776847487742,
      "e": 0.001861428412252475,
      "i_deg": 46.993202166409795,
      "RAAN_deg": 114.87445405463939,
      "phase_deg": -91.80318733034319
    }
  ],
  "burns": [
    {
      "epoch": "2030-12-17T12:00:00Z",
      "interval": 3,
      "dv_T_mps": 6.885277495418743,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    },
    {
      "epoch": "2030-12-19T12:00:00Z",
      "interval": 5,
      "dv_T_mps": 6.866663325620244,
      "dv_N_mps": 0.0,
      "u_deg": 180.0
    },
    {
      "epoch": "2030-12-20T06:00:00Z",
      "interval": 6,
      "dv_T_mps": 6.848079706049142,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K109-01",
    "Operator": "Operator K-109",
    "Regime": "LEO",
    "control_longitude_center_deg": -7.289135308989585,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 541.0986182263287,
    "control_altitude_upper_km": 547.0986182263287,
    "inclination_center_deg": 46.993202166409795,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2030-12-16T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 3.8299804972636293,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 112.71086469101041
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 13366735003062790519,
  "natural_da_km_per_day": -0.028767973,
  "storm_multiplier": 3.8299804972636293
}
```

## Item 20: DEV-LEO-ALT-0002-V2-PARAM

Gold: `{"direction":"T-","first_burn_interval":4,"maneuver_detected":true,"total_dv_mps":84.66782590125854}`

Prompt-only reference: `{"direction":"T-","first_burn_interval":4,"maneuver_detected":true,"total_dv_mps":84.66282910259544}`

Propagated sigma: 0.0117637292 m/s; tolerance: 4.2333913 m/s.

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

Invert tracking with the stated Gauss equations; total_dv_mps is in m/s. For no maneuver, first_burn_interval, direction, and total_dv_mps must be null. Return only valid JSON (single-line key_evidence, no raw newlines): {"maneuver_detected":true|false,"first_burn_interval":<int or null>,"direction":"T+|T-|N+|N-" or null,"total_dv_mps":<number or null>,"key_evidence":"<brief justification>"}.

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2031-01-15T00:00:00Z",
      "a_km": 6930.722914,
      "e": 5.02e-05,
      "i_deg": 64.437104,
      "RAAN_deg": 154.6529,
      "phase_deg": -8.627886
    },
    {
      "epoch": "2031-01-15T12:00:00Z",
      "a_km": 6930.719902,
      "e": 5.04e-05,
      "i_deg": 64.43712,
      "RAAN_deg": 153.04537,
      "phase_deg": -8.625502
    },
    {
      "epoch": "2031-01-16T00:00:00Z",
      "a_km": 6930.684081,
      "e": 5.05e-05,
      "i_deg": 64.437119,
      "RAAN_deg": 151.43826,
      "phase_deg": -8.617661
    },
    {
      "epoch": "2031-01-17T00:00:00Z",
      "a_km": 6930.675322,
      "e": 5.03e-05,
      "i_deg": 64.43711,
      "RAAN_deg": 148.22369,
      "phase_deg": -8.587611
    },
    {
      "epoch": "2031-01-18T00:00:00Z",
      "a_km": 6775.913025,
      "e": 0.0222794,
      "i_deg": 64.437106,
      "RAAN_deg": 144.87503,
      "phase_deg": 82.175254
    },
    {
      "epoch": "2031-01-19T00:00:00Z",
      "a_km": 6775.901554,
      "e": 0.022278,
      "i_deg": 64.437113,
      "RAAN_deg": 141.39258,
      "phase_deg": 263.67032
    },
    {
      "epoch": "2031-01-19T12:00:00Z",
      "a_km": 6775.919787,
      "e": 0.0222765,
      "i_deg": 64.437104,
      "RAAN_deg": 139.65149,
      "phase_deg": 354.425326
    },
    {
      "epoch": "2031-01-20T00:00:00Z",
      "a_km": 6775.856932,
      "e": 0.0222778,
      "i_deg": 64.437121,
      "RAAN_deg": 137.91009,
      "phase_deg": 445.186005
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2031-01-15T00:00:00Z",
      "a_km": 6930.716932710803,
      "e": 5e-05,
      "i_deg": 64.43711528797881,
      "RAAN_deg": 154.65280533461484,
      "phase_deg": -8.628099098051653
    },
    {
      "epoch": "2031-01-15T12:00:00Z",
      "a_km": 6930.708243910803,
      "e": 5e-05,
      "i_deg": 64.43711528797881,
      "RAAN_deg": 153.04551647324556,
      "phase_deg": -8.625552555559697
    },
    {
      "epoch": "2031-01-16T00:00:00Z",
      "a_km": 6930.699555110802,
      "e": 5e-05,
      "i_deg": 64.43711528797881,
      "RAAN_deg": 151.43822055934348,
      "phase_deg": -8.617912928083825
    },
    {
      "epoch": "2031-01-17T00:00:00Z",
      "a_km": 6930.682177510803,
      "e": 5e-05,
      "i_deg": 64.43711528797881,
      "RAAN_deg": 148.2236075737842,
      "phase_deg": -8.587354418180874
    },
    {
      "epoch": "2031-01-18T00:00:00Z",
      "a_km": 6775.910517854504,
      "e": 0.0222788952088674,
      "i_deg": 64.43711528797881,
      "RAAN_deg": 144.87504509429314,
      "phase_deg": 82.17537899236868
    },
    {
      "epoch": "2031-01-19T00:00:00Z",
      "a_km": 6775.893140254505,
      "e": 0.0222788952088674,
      "i_deg": 64.43711528797881,
      "RAAN_deg": 141.39253083416523,
      "phase_deg": 263.67028730356486
    },
    {
      "epoch": "2031-01-19T12:00:00Z",
      "a_km": 6775.884451454504,
      "e": 0.0222788952088674,
      "i_deg": 64.43711528797881,
      "RAAN_deg": 139.65126198169875,
      "phase_deg": 354.425381086638
    },
    {
      "epoch": "2031-01-20T00:00:00Z",
      "a_km": 6775.875762654504,
      "e": 0.0222788952088674,
      "i_deg": 64.43711528797881,
      "RAAN_deg": 137.9099853142381,
      "phase_deg": 445.1855679546951
    }
  ],
  "burns": [
    {
      "epoch": "2031-01-17T12:00:00Z",
      "interval": 4,
      "dv_T_mps": -84.66782590125854,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K112-01",
    "Operator": "Operator K-112",
    "Regime": "LEO",
    "control_longitude_center_deg": -8.628099098051653,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 549.5799327108034,
    "control_altitude_upper_km": 555.5799327108034,
    "inclination_center_deg": 64.43711528797881,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2031-01-15T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 2.663182905430244,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 111.37190090194835
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 12702343069627154230,
  "natural_da_km_per_day": -0.0173776,
  "storm_multiplier": 2.663182905430244
}
```

## Item 21: DEV-LEO-ALT-0003-V3-INTENT

Gold: `{"label":"STATION_KEEPING","letter":"H"}`

Prompt-only reference: `{"label":"STATION_KEEPING","letter":"H"}`

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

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

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2031-02-14T00:00:00Z",
      "a_km": 6932.464818,
      "e": 4.9e-05,
      "i_deg": 62.473984,
      "RAAN_deg": 156.45932,
      "phase_deg": 3.886523
    },
    {
      "epoch": "2031-02-14T12:00:00Z",
      "a_km": 6932.551487,
      "e": 4.96e-05,
      "i_deg": 62.473945,
      "RAAN_deg": 154.7393,
      "phase_deg": 3.89056
    },
    {
      "epoch": "2031-02-15T00:00:00Z",
      "a_km": 6932.534871,
      "e": 5.25e-05,
      "i_deg": 62.473991,
      "RAAN_deg": 153.01931,
      "phase_deg": 3.901331
    },
    {
      "epoch": "2031-02-16T00:00:00Z",
      "a_km": 6932.491051,
      "e": 5.27e-05,
      "i_deg": 62.47396,
      "RAAN_deg": 149.57933,
      "phase_deg": 3.944719
    },
    {
      "epoch": "2031-02-17T00:00:00Z",
      "a_km": 6932.411918,
      "e": 5.16e-05,
      "i_deg": 62.473986,
      "RAAN_deg": 146.13959,
      "phase_deg": 4.018029
    },
    {
      "epoch": "2031-02-18T00:00:00Z",
      "a_km": 6932.797189,
      "e": 0.0001146,
      "i_deg": 62.473974,
      "RAAN_deg": 142.70025,
      "phase_deg": 3.847854
    },
    {
      "epoch": "2031-02-18T12:00:00Z",
      "a_km": 6932.791286,
      "e": 0.0001195,
      "i_deg": 62.473992,
      "RAAN_deg": 140.98017,
      "phase_deg": 3.637457
    },
    {
      "epoch": "2031-02-19T00:00:00Z",
      "a_km": 6932.909967,
      "e": 0.0001136,
      "i_deg": 62.473979,
      "RAAN_deg": 139.26081,
      "phase_deg": 3.434368
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2031-02-14T00:00:00Z",
      "a_km": 6932.496065814254,
      "e": 5e-05,
      "i_deg": 62.47397171419412,
      "RAAN_deg": 156.45916600468115,
      "phase_deg": 3.8865538621009996
    },
    {
      "epoch": "2031-02-14T12:00:00Z",
      "a_km": 6932.483605772753,
      "e": 5e-05,
      "i_deg": 62.47397171419412,
      "RAAN_deg": 154.73925367606714,
      "phase_deg": 3.8902033500997444
    },
    {
      "epoch": "2031-02-15T00:00:00Z",
      "a_km": 6932.471145731253,
      "e": 5e-05,
      "i_deg": 62.47397171419412,
      "RAAN_deg": 153.01933052797386,
      "phase_deg": 3.901151814095979
    },
    {
      "epoch": "2031-02-16T00:00:00Z",
      "a_km": 6932.446225648253,
      "e": 5e-05,
      "i_deg": 62.47397171419412,
      "RAAN_deg": 149.57945177300505,
      "phase_deg": 3.9449456700809185
    },
    {
      "epoch": "2031-02-17T00:00:00Z",
      "a_km": 6932.421305565253,
      "e": 5e-05,
      "i_deg": 62.47397171419412,
      "RAAN_deg": 146.13952973906925,
      "phase_deg": 4.017935430055817
    },
    {
      "epoch": "2031-02-18T00:00:00Z",
      "a_km": 6932.861484841874,
      "e": 0.00011709058423779958,
      "i_deg": 62.47397171419412,
      "RAAN_deg": 142.69996820883023,
      "phase_deg": 3.8476702308128012
    },
    {
      "epoch": "2031-02-18T12:00:00Z",
      "a_km": 6932.849024800374,
      "e": 0.00011709058423779958,
      "i_deg": 62.47397171419412,
      "RAAN_deg": 140.98037310856182,
      "phase_deg": 3.6372606635835907
    },
    {
      "epoch": "2031-02-19T00:00:00Z",
      "a_km": 6932.8365647588735,
      "e": 0.00011709058423779958,
      "i_deg": 62.47397171419412,
      "RAAN_deg": 139.26076719137995,
      "phase_deg": 3.43415007235187
    }
  ],
  "burns": [
    {
      "epoch": "2031-02-17T12:00:00Z",
      "interval": 5,
      "dv_T_mps": 0.2543656026320839,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K115-01",
    "Operator": "Operator K-115",
    "Regime": "LEO",
    "control_longitude_center_deg": 3.8865538621009996,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 551.3590658142539,
    "control_altitude_upper_km": 557.3590658142539,
    "inclination_center_deg": 62.47397171419412,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2031-02-14T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 3.9335325228131817,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 123.886553862101
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 10161069387982141349,
  "natural_da_km_per_day": -0.024920083,
  "storm_multiplier": 3.9335325228131817
}
```
