# Human review answer key

Keep separate from the blind prompts.

`scoring.py` checks only structured answer keys (`letter`/`label`, `risk`, or `param` fields); `key_evidence` is preserved for qualitative/judge audits.

## Item 1: TEST-GEO-PROX-0001-V1-INTENT

Gold: `{"label":"NONCOOP_RPO","letter":"A"}`

Prompt-only reference: `{"label":"NONCOOP_RPO","letter":"A"}`

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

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

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2028-01-01T00:00:00Z",
      "a_km": 42164.151801,
      "e": 5e-05,
      "i_deg": 0.099998,
      "lon_degE": 6.176017,
      "drift_deg_per_day": 0.0002346
    },
    {
      "epoch": "2028-01-01T12:00:00Z",
      "a_km": 42164.132546,
      "e": 4.98e-05,
      "i_deg": 0.1,
      "lon_degE": 6.176039,
      "drift_deg_per_day": -5.74e-05
    },
    {
      "epoch": "2028-01-02T00:00:00Z",
      "a_km": 42327.641754,
      "e": 0.0039272,
      "i_deg": 0.100006,
      "lon_degE": 5.651267,
      "drift_deg_per_day": -2.099453
    },
    {
      "epoch": "2028-01-03T00:00:00Z",
      "a_km": 42327.65354,
      "e": 0.0039277,
      "i_deg": 0.100002,
      "lon_degE": 3.551901,
      "drift_deg_per_day": -2.0992379
    },
    {
      "epoch": "2028-01-05T00:00:00Z",
      "a_km": 42327.605694,
      "e": 0.0039272,
      "i_deg": 0.100006,
      "lon_degE": -0.646746,
      "drift_deg_per_day": -2.0993259
    },
    {
      "epoch": "2028-01-07T00:00:00Z",
      "a_km": 42164.188403,
      "e": 6.56e-05,
      "i_deg": 0.100005,
      "lon_degE": -2.746037,
      "drift_deg_per_day": 6.73e-05
    },
    {
      "epoch": "2028-01-08T00:00:00Z",
      "a_km": 42164.143035,
      "e": 6.51e-05,
      "i_deg": 0.100012,
      "lon_degE": -2.745914,
      "drift_deg_per_day": 0.0002627
    },
    {
      "epoch": "2028-01-09T00:00:00Z",
      "a_km": 42164.144608,
      "e": 6.47e-05,
      "i_deg": 0.100003,
      "lon_degE": -2.745778,
      "drift_deg_per_day": 0.0002679
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2028-01-01T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": 6.176008953060855,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-01-01T12:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": 6.176058953060844,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-01-02T00:00:00Z",
      "a_km": 42327.64258213727,
      "e": 0.003927235083455196,
      "i_deg": 0.1,
      "lon_degE": 5.651249225600828,
      "drift_deg_per_day": -2.0993389098400437
    },
    {
      "epoch": "2028-01-03T00:00:00Z",
      "a_km": 42327.64258213727,
      "e": 0.003927235083455196,
      "i_deg": 0.1,
      "lon_degE": 3.5519103157607836,
      "drift_deg_per_day": -2.0993389098400437
    },
    {
      "epoch": "2028-01-05T00:00:00Z",
      "a_km": 42327.64258213727,
      "e": 0.003927235083455196,
      "i_deg": 0.1,
      "lon_degE": -0.6467675039193037,
      "drift_deg_per_day": -2.0993389098400437
    },
    {
      "epoch": "2028-01-07T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 6.497489072070269e-05,
      "i_deg": 0.1,
      "lon_degE": -2.746006413759367,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-01-08T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 6.497489072070269e-05,
      "i_deg": 0.1,
      "lon_degE": -2.745906413759387,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-01-09T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 6.497489072070269e-05,
      "i_deg": 0.1,
      "lon_degE": -2.7458064137594067,
      "drift_deg_per_day": 9.999999998006233e-05
    }
  ],
  "burns": [
    {
      "epoch": "2028-01-01T18:00:00Z",
      "interval": 2,
      "dv_T_mps": 5.960590527601623,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    },
    {
      "epoch": "2028-01-06T00:00:00Z",
      "interval": 5,
      "dv_T_mps": -5.926091864734605,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K01-01",
    "Operator": "Operator K-01",
    "Regime": "GEO",
    "control_longitude_center_deg": 6.176008953060855,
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
    "target_angle_deg": -2.713165886382991
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 7173372274374253845,
  "natural_da_km_per_day": 0.0,
  "storm_multiplier": 1.0
}
```

## Item 2: TEST-GEO-PROX-0002-V2-PARAM

Gold: `{"direction":"T+","first_burn_interval":2,"maneuver_detected":true,"total_dv_mps":3.229044133679624}`

Prompt-only reference: `{"direction":"T+","first_burn_interval":2,"maneuver_detected":true,"total_dv_mps":3.2302791419053722}`

Propagated sigma: 0.00302725934 m/s; tolerance: 0.161452207 m/s.

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

Invert tracking with the stated Gauss equations; total_dv_mps is in m/s. For no maneuver, first_burn_interval, direction, and total_dv_mps must be null. Return only valid JSON (single-line key_evidence, no raw newlines): {"maneuver_detected":true|false,"first_burn_interval":<int or null>,"direction":"T+|T-|N+|N-" or null,"total_dv_mps":<number or null>,"key_evidence":"<brief justification>"}.

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2028-01-31T00:00:00Z",
      "a_km": 42164.136946,
      "e": 4.99e-05,
      "i_deg": 0.100005,
      "lon_degE": -8.167665,
      "drift_deg_per_day": 0.0006986
    },
    {
      "epoch": "2028-01-31T12:00:00Z",
      "a_km": 42164.132165,
      "e": 4.86e-05,
      "i_deg": 0.100002,
      "lon_degE": -8.167508,
      "drift_deg_per_day": -0.0004964
    },
    {
      "epoch": "2028-02-01T00:00:00Z",
      "a_km": 42208.455362,
      "e": 0.0011004,
      "i_deg": 0.100008,
      "lon_degE": -8.309779,
      "drift_deg_per_day": -0.5704802
    },
    {
      "epoch": "2028-02-02T00:00:00Z",
      "a_km": 42208.47175,
      "e": 0.0011013,
      "i_deg": 0.099989,
      "lon_degE": -8.878832,
      "drift_deg_per_day": -0.5695401
    },
    {
      "epoch": "2028-02-04T00:00:00Z",
      "a_km": 42208.49251,
      "e": 0.0011024,
      "i_deg": 0.099993,
      "lon_degE": -10.016979,
      "drift_deg_per_day": -0.5697024
    },
    {
      "epoch": "2028-02-06T00:00:00Z",
      "a_km": 42208.491559,
      "e": 0.001101,
      "i_deg": 0.100016,
      "lon_degE": -11.154824,
      "drift_deg_per_day": -0.5692584
    },
    {
      "epoch": "2028-02-07T00:00:00Z",
      "a_km": 42164.148504,
      "e": 5.05e-05,
      "i_deg": 0.100006,
      "lon_degE": -11.439351,
      "drift_deg_per_day": -0.0001171
    },
    {
      "epoch": "2028-02-08T00:00:00Z",
      "a_km": 42164.148344,
      "e": 5.1e-05,
      "i_deg": 0.100004,
      "lon_degE": -11.439137,
      "drift_deg_per_day": 0.0008131
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2028-01-31T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": -8.167613399889087,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-01-31T12:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": -8.167563399889096,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-02-01T00:00:00Z",
      "a_km": 42208.47839511067,
      "e": 0.0011010390731036545,
      "i_deg": 0.1,
      "lon_degE": -8.309792129340648,
      "drift_deg_per_day": -0.5690149178061963
    },
    {
      "epoch": "2028-02-02T00:00:00Z",
      "a_km": 42208.47839511067,
      "e": 0.0011010390731036545,
      "i_deg": 0.1,
      "lon_degE": -8.878807047146845,
      "drift_deg_per_day": -0.5690149178061963
    },
    {
      "epoch": "2028-02-04T00:00:00Z",
      "a_km": 42208.47839511067,
      "e": 0.0011010390731036545,
      "i_deg": 0.1,
      "lon_degE": -10.016836882759238,
      "drift_deg_per_day": -0.5690149178061963
    },
    {
      "epoch": "2028-02-06T00:00:00Z",
      "a_km": 42208.47839511067,
      "e": 0.0011010390731036545,
      "i_deg": 0.1,
      "lon_degE": -11.15486671837163,
      "drift_deg_per_day": -0.5690149178061963
    },
    {
      "epoch": "2028-02-07T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5.1103523287097724e-05,
      "i_deg": 0.1,
      "lon_degE": -11.43932417727474,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-02-08T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5.1103523287097724e-05,
      "i_deg": 0.1,
      "lon_degE": -11.439224177274761,
      "drift_deg_per_day": 9.999999998006233e-05
    }
  ],
  "burns": [
    {
      "epoch": "2028-01-31T18:00:00Z",
      "interval": 2,
      "dv_T_mps": 1.61579409255163,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    },
    {
      "epoch": "2028-02-06T12:00:00Z",
      "interval": 6,
      "dv_T_mps": -1.6132500411279935,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K04-01",
    "Operator": "Operator K-04",
    "Regime": "GEO",
    "control_longitude_center_deg": -8.167613399889087,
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
    "target_angle_deg": -11.42245370529172
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 10777648650443162762,
  "natural_da_km_per_day": 0.0,
  "storm_multiplier": 1.0
}
```

## Item 3: TEST-GEO-PROX-0003-V3-RISK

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
      "a_km": 42164.153854,
      "e": 5.08e-05,
      "i_deg": 0.100017,
      "lon_degE": -5.400347,
      "drift_deg_per_day": 0.0011351
    },
    {
      "epoch": "2028-03-01T12:00:00Z",
      "a_km": 42164.067674,
      "e": 5.42e-05,
      "i_deg": 0.100033,
      "lon_degE": -5.400432,
      "drift_deg_per_day": -0.0020343
    },
    {
      "epoch": "2028-03-02T00:00:00Z",
      "a_km": 42164.226961,
      "e": 4.81e-05,
      "i_deg": 0.100014,
      "lon_degE": -5.400498,
      "drift_deg_per_day": 0.0004944
    },
    {
      "epoch": "2028-03-03T00:00:00Z",
      "a_km": 42165.334105,
      "e": 7.54e-05,
      "i_deg": 0.100014,
      "lon_degE": -5.407339,
      "drift_deg_per_day": -0.0134956
    },
    {
      "epoch": "2028-03-05T00:00:00Z",
      "a_km": 42164.294142,
      "e": 5.1e-05,
      "i_deg": 0.100021,
      "lon_degE": -5.421226,
      "drift_deg_per_day": 0.0010699
    },
    {
      "epoch": "2028-03-07T00:00:00Z",
      "a_km": 42164.428402,
      "e": 4.84e-05,
      "i_deg": 0.100008,
      "lon_degE": -5.420928,
      "drift_deg_per_day": 0.0012981
    },
    {
      "epoch": "2028-03-08T00:00:00Z",
      "a_km": 42164.118897,
      "e": 4.64e-05,
      "i_deg": 0.100004,
      "lon_degE": -5.420464,
      "drift_deg_per_day": 0.0001949
    },
    {
      "epoch": "2028-03-09T00:00:00Z",
      "a_km": 42164.189956,
      "e": 4.94e-05,
      "i_deg": 0.099983,
      "lon_degE": -5.42098,
      "drift_deg_per_day": -0.0022615
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2028-03-01T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": -5.400597072896412,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-03-01T12:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": -5.400547072896423,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-03-02T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": -5.400497072896433,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-03-03T00:00:00Z",
      "a_km": 42165.24684006476,
      "e": 7.572390551228848e-05,
      "i_deg": 0.1,
      "lon_degE": -5.407361542032733,
      "drift_deg_per_day": -0.013828938272579515
    },
    {
      "epoch": "2028-03-05T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5.000066170229324e-05,
      "i_deg": 0.1,
      "lon_degE": -5.421090480305333,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-03-07T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5.000066170229324e-05,
      "i_deg": 0.1,
      "lon_degE": -5.420890480305372,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-03-08T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5.000066170229324e-05,
      "i_deg": 0.1,
      "lon_degE": -5.420790480305392,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2028-03-09T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5.000066170229324e-05,
      "i_deg": 0.1,
      "lon_degE": -5.420690480305412,
      "drift_deg_per_day": 9.999999998006233e-05
    }
  ],
  "burns": [
    {
      "epoch": "2028-03-02T12:00:00Z",
      "interval": 3,
      "dv_T_mps": 0.03954613641657915,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    },
    {
      "epoch": "2028-03-04T00:00:00Z",
      "interval": 4,
      "dv_T_mps": -0.03954461054402866,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K07-01",
    "Operator": "Operator K-07",
    "Regime": "GEO",
    "control_longitude_center_deg": -5.400597072896412,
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
    "target_angle_deg": -17.339113389534578
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 9820689236302902296,
  "natural_da_km_per_day": 0.0,
  "storm_multiplier": 1.0
}
```

## Item 4: TEST-LEO-PHASE-0001-V1-INTENT

Gold: `{"label":"NONCOOP_RPO","letter":"I"}`

Prompt-only reference: `{"label":"NONCOOP_RPO","letter":"I"}`

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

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

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2029-08-23T00:00:00Z",
      "a_km": 6927.282205,
      "e": 4.93e-05,
      "i_deg": 46.882971,
      "RAAN_deg": 35.79363,
      "phase_deg": -6.186417
    },
    {
      "epoch": "2029-08-23T12:00:00Z",
      "a_km": 6927.280449,
      "e": 4.98e-05,
      "i_deg": 46.882969,
      "RAAN_deg": 33.24332,
      "phase_deg": -6.185441
    },
    {
      "epoch": "2029-08-24T00:00:00Z",
      "a_km": 6927.276969,
      "e": 5.03e-05,
      "i_deg": 46.88296,
      "RAAN_deg": 30.69287,
      "phase_deg": -6.18243
    },
    {
      "epoch": "2029-08-25T00:00:00Z",
      "a_km": 6930.847236,
      "e": 0.0005666,
      "i_deg": 46.882966,
      "RAAN_deg": 25.59677,
      "phase_deg": -8.268333
    },
    {
      "epoch": "2029-08-26T00:00:00Z",
      "a_km": 6930.8363,
      "e": 0.000566,
      "i_deg": 46.882964,
      "RAAN_deg": 20.50536,
      "phase_deg": -12.444179
    },
    {
      "epoch": "2029-08-27T00:00:00Z",
      "a_km": 6930.840745,
      "e": 0.0005655,
      "i_deg": 46.882972,
      "RAAN_deg": 15.41383,
      "phase_deg": -16.612074
    },
    {
      "epoch": "2029-08-27T12:00:00Z",
      "a_km": 6927.253312,
      "e": 5.06e-05,
      "i_deg": 46.882969,
      "RAAN_deg": 12.8658,
      "phase_deg": -17.643848
    },
    {
      "epoch": "2029-08-28T00:00:00Z",
      "a_km": 6927.244669,
      "e": 5e-05,
      "i_deg": 46.882974,
      "RAAN_deg": 10.31539,
      "phase_deg": -17.624663
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2029-08-23T00:00:00Z",
      "a_km": 6927.284870322869,
      "e": 5e-05,
      "i_deg": 46.88296817190096,
      "RAAN_deg": 35.79359637334465,
      "phase_deg": -6.186458526724563
    },
    {
      "epoch": "2029-08-23T12:00:00Z",
      "a_km": 6927.28141655337,
      "e": 5e-05,
      "i_deg": 46.88296817190096,
      "RAAN_deg": 33.243264762448014,
      "phase_deg": -6.185445030204919
    },
    {
      "epoch": "2029-08-24T00:00:00Z",
      "a_km": 6927.277962783871,
      "e": 5e-05,
      "i_deg": 46.88296817190096,
      "RAAN_deg": 30.692928701186744,
      "phase_deg": -6.1824045406459875
    },
    {
      "epoch": "2029-08-25T00:00:00Z",
      "a_km": 6930.845969773835,
      "e": 0.0005660636444119897,
      "i_deg": 46.88296817190096,
      "RAAN_deg": 25.596842757314302,
      "phase_deg": -8.268334788039859
    },
    {
      "epoch": "2029-08-26T00:00:00Z",
      "a_km": 6930.839062234835,
      "e": 0.0005660636444119897,
      "i_deg": 46.88296817190096,
      "RAAN_deg": 20.505338572599697,
      "phase_deg": -12.444249268904576
    },
    {
      "epoch": "2029-08-27T00:00:00Z",
      "a_km": 6930.832154695835,
      "e": 0.0005660636444119897,
      "i_deg": 46.88296817190096,
      "RAAN_deg": 15.413816627497553,
      "phase_deg": -16.612055777610006
    },
    {
      "epoch": "2029-08-27T12:00:00Z",
      "a_km": 6927.253786397371,
      "e": 5.0264770640773694e-05,
      "i_deg": 46.88296817190096,
      "RAAN_deg": 12.865749202732669,
      "phase_deg": -17.643872439587923
    },
    {
      "epoch": "2029-08-28T00:00:00Z",
      "a_km": 6927.250332627872,
      "e": 5.0264770640773694e-05,
      "i_deg": 46.88296817190096,
      "RAAN_deg": 10.315377538059423,
      "phase_deg": -17.624616005711488
    }
  ],
  "burns": [
    {
      "epoch": "2029-08-24T12:00:00Z",
      "interval": 3,
      "dv_T_mps": 1.9573160542692092,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    },
    {
      "epoch": "2029-08-27T06:00:00Z",
      "interval": 6,
      "dv_T_mps": -1.9558099221650849,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K61-01",
    "Operator": "Operator K-61",
    "Regime": "LEO",
    "control_longitude_center_deg": -6.186458526724563,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 546.1478703228695,
    "control_altitude_upper_km": 552.1478703228695,
    "inclination_center_deg": 46.88296817190096,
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
    "target_angle_deg": -17.612788229393356
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 8015102146054342386,
  "natural_da_km_per_day": -0.006907539,
  "storm_multiplier": 1.0
}
```

## Item 5: TEST-LEO-PHASE-0002-V2-PARAM

Gold: `{"direction":"T+","first_burn_interval":4,"maneuver_detected":true,"total_dv_mps":8.148399222797188}`

Prompt-only reference: `{"direction":"T+","first_burn_interval":4,"maneuver_detected":true,"total_dv_mps":8.11876939842614}`

Propagated sigma: 0.0243325849 m/s; tolerance: 0.407419961 m/s.

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

Invert tracking with the stated Gauss equations; total_dv_mps is in m/s. For no maneuver, first_burn_interval, direction, and total_dv_mps must be null. Return only valid JSON (single-line key_evidence, no raw newlines): {"maneuver_detected":true|false,"first_burn_interval":<int or null>,"direction":"T+|T-|N+|N-" or null,"total_dv_mps":<number or null>,"key_evidence":"<brief justification>"}.

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2029-09-22T00:00:00Z",
      "a_km": 6938.111807,
      "e": 4.93e-05,
      "i_deg": 50.675425,
      "RAAN_deg": 73.09669,
      "phase_deg": -5.017728
    },
    {
      "epoch": "2029-09-22T12:00:00Z",
      "a_km": 6938.106822,
      "e": 4.75e-05,
      "i_deg": 50.675398,
      "RAAN_deg": 70.74513,
      "phase_deg": -5.016911
    },
    {
      "epoch": "2029-09-23T00:00:00Z",
      "a_km": 6938.069022,
      "e": 5.1e-05,
      "i_deg": 50.675417,
      "RAAN_deg": 68.39344,
      "phase_deg": -5.014616
    },
    {
      "epoch": "2029-09-24T00:00:00Z",
      "a_km": 6938.094124,
      "e": 4.94e-05,
      "i_deg": 50.675395,
      "RAAN_deg": 63.68999,
      "phase_deg": -5.004674
    },
    {
      "epoch": "2029-09-25T00:00:00Z",
      "a_km": 6945.511957,
      "e": 0.0011277,
      "i_deg": 50.675422,
      "RAAN_deg": 58.99528,
      "phase_deg": -9.35129
    },
    {
      "epoch": "2029-09-26T00:00:00Z",
      "a_km": 6938.05469,
      "e": 5.04e-05,
      "i_deg": 50.67541,
      "RAAN_deg": 54.30068,
      "phase_deg": -13.691958
    },
    {
      "epoch": "2029-09-26T12:00:00Z",
      "a_km": 6938.069072,
      "e": 5.24e-05,
      "i_deg": 50.675397,
      "RAAN_deg": 51.94864,
      "phase_deg": -13.677714
    },
    {
      "epoch": "2029-09-27T00:00:00Z",
      "a_km": 6938.069927,
      "e": 5.19e-05,
      "i_deg": 50.675404,
      "RAAN_deg": 49.59709,
      "phase_deg": -13.661376
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2029-09-22T00:00:00Z",
      "a_km": 6938.094776014181,
      "e": 5e-05,
      "i_deg": 50.675412857635784,
      "RAAN_deg": 73.0968608234973,
      "phase_deg": -5.017972660838561
    },
    {
      "epoch": "2029-09-22T12:00:00Z",
      "a_km": 6938.0918894101815,
      "e": 5e-05,
      "i_deg": 50.675412857635784,
      "RAAN_deg": 70.74513693216825,
      "phase_deg": -5.017128892608074
    },
    {
      "epoch": "2029-09-23T00:00:00Z",
      "a_km": 6938.089002806182,
      "e": 5e-05,
      "i_deg": 50.675412857635784,
      "RAAN_deg": 68.39340961630228,
      "phase_deg": -5.014597587917145
    },
    {
      "epoch": "2029-09-24T00:00:00Z",
      "a_km": 6938.083229598182,
      "e": 5e-05,
      "i_deg": 50.675412857635784,
      "RAAN_deg": 63.68994471093434,
      "phase_deg": -5.0044723691539605
    },
    {
      "epoch": "2029-09-25T00:00:00Z",
      "a_km": 6945.542154380424,
      "e": 0.0011259025005786664,
      "i_deg": 50.675412857635784,
      "RAAN_deg": 58.995294639141804,
      "phase_deg": -9.35153124278621
    },
    {
      "epoch": "2029-09-26T00:00:00Z",
      "a_km": 6938.071683182181,
      "e": 5.115542876016495e-05,
      "i_deg": 50.675412857635784,
      "RAAN_deg": 54.300630885046296,
      "phase_deg": -13.691839970574565
    },
    {
      "epoch": "2029-09-26T12:00:00Z",
      "a_km": 6938.068796578182,
      "e": 5.115542876016495e-05,
      "i_deg": 50.675412857635784,
      "RAAN_deg": 51.94887959669259,
      "phase_deg": -13.677495910657349
    },
    {
      "epoch": "2029-09-27T00:00:00Z",
      "a_km": 6938.065909974182,
      "e": 5.115542876016495e-05,
      "i_deg": 50.675412857635784,
      "RAAN_deg": 49.59712488375067,
      "phase_deg": -13.661464314279693
    }
  ],
  "burns": [
    {
      "epoch": "2029-09-24T12:00:00Z",
      "interval": 4,
      "dv_T_mps": 4.077482884670966,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    },
    {
      "epoch": "2029-09-25T12:00:00Z",
      "interval": 5,
      "dv_T_mps": -4.0709163381262226,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K64-01",
    "Operator": "Operator K-64",
    "Regime": "LEO",
    "control_longitude_center_deg": -5.017972660838561,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 556.957776014181,
    "control_altitude_upper_km": 562.957776014181,
    "inclination_center_deg": 50.675412857635784,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2029-09-22T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": -13.444086688602306,
    "Own vacant slot phase_deg": -13.661464314279693
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 5461588216637111786,
  "natural_da_km_per_day": -0.005773208,
  "storm_multiplier": 1.0
}
```

## Item 6: TEST-LEO-PHASE-0003-V3-RISK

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
      "epoch": "2029-10-22T00:00:00Z",
      "a_km": 6933.708726,
      "e": 5.31e-05,
      "i_deg": 51.991687,
      "RAAN_deg": 38.10844,
      "phase_deg": 3.913035
    },
    {
      "epoch": "2029-10-22T12:00:00Z",
      "a_km": 6933.749217,
      "e": 4.97e-05,
      "i_deg": 51.991677,
      "RAAN_deg": 35.81856,
      "phase_deg": 3.913057
    },
    {
      "epoch": "2029-10-23T00:00:00Z",
      "a_km": 6933.717401,
      "e": 5.27e-05,
      "i_deg": 51.991669,
      "RAAN_deg": 33.52859,
      "phase_deg": 3.916766
    },
    {
      "epoch": "2029-10-24T00:00:00Z",
      "a_km": 6933.742822,
      "e": 4.93e-05,
      "i_deg": 51.991657,
      "RAAN_deg": 28.94745,
      "phase_deg": 3.927191
    },
    {
      "epoch": "2029-10-25T00:00:00Z",
      "a_km": 6933.747008,
      "e": 4.77e-05,
      "i_deg": 51.991735,
      "RAAN_deg": 24.36747,
      "phase_deg": 3.945658
    },
    {
      "epoch": "2029-10-26T00:00:00Z",
      "a_km": 6933.966172,
      "e": 9.41e-05,
      "i_deg": 51.991694,
      "RAAN_deg": 19.78709,
      "phase_deg": 3.787714
    },
    {
      "epoch": "2029-10-26T12:00:00Z",
      "a_km": 6933.972705,
      "e": 9.77e-05,
      "i_deg": 51.991653,
      "RAAN_deg": 17.4974,
      "phase_deg": 3.62005
    },
    {
      "epoch": "2029-10-27T00:00:00Z",
      "a_km": 6934.029844,
      "e": 9.82e-05,
      "i_deg": 51.991684,
      "RAAN_deg": 15.20747,
      "phase_deg": 3.45387
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2029-10-22T00:00:00Z",
      "a_km": 6933.70298057655,
      "e": 5e-05,
      "i_deg": 51.99167856861943,
      "RAAN_deg": 38.10871294687253,
      "phase_deg": 3.912907068009188
    },
    {
      "epoch": "2029-10-22T12:00:00Z",
      "a_km": 6933.69987574105,
      "e": 5e-05,
      "i_deg": 51.99167856861943,
      "RAAN_deg": 35.81848350190519,
      "phase_deg": 3.913816064154098
    },
    {
      "epoch": "2029-10-23T00:00:00Z",
      "a_km": 6933.696770905551,
      "e": 5e-05,
      "i_deg": 51.99167856861943,
      "RAAN_deg": 33.52825046754549,
      "phase_deg": 3.9165430525882963
    },
    {
      "epoch": "2029-10-24T00:00:00Z",
      "a_km": 6933.69056123455,
      "e": 5e-05,
      "i_deg": 51.99167856861943,
      "RAAN_deg": 28.947773630620514,
      "phase_deg": 3.9274510063245573
    },
    {
      "epoch": "2029-10-25T00:00:00Z",
      "a_km": 6933.684351563549,
      "e": 5e-05,
      "i_deg": 51.99167856861943,
      "RAAN_deg": 24.36728243603928,
      "phase_deg": 3.945630929220101
    },
    {
      "epoch": "2029-10-26T00:00:00Z",
      "a_km": 6933.991120874181,
      "e": 9.513893421058134e-05,
      "i_deg": 51.99167856861943,
      "RAAN_deg": 19.787138645852004,
      "phase_deg": 3.787822427796743
    },
    {
      "epoch": "2029-10-26T12:00:00Z",
      "a_km": 6933.988016038682,
      "e": 9.513893421058134e-05,
      "i_deg": 51.99167856861943,
      "RAAN_deg": 17.49724224838027,
      "phase_deg": 3.62001496878097
    },
    {
      "epoch": "2029-10-27T00:00:00Z",
      "a_km": 6933.9849112031825,
      "e": 9.513893421058134e-05,
      "i_deg": 51.99167856861943,
      "RAAN_deg": 15.207342262187282,
      "phase_deg": 3.4540255020544848
    }
  ],
  "burns": [
    {
      "epoch": "2029-10-25T12:00:00Z",
      "interval": 5,
      "dv_T_mps": 0.17112294924494906,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K67-01",
    "Operator": "Operator K-67",
    "Regime": "LEO",
    "control_longitude_center_deg": 3.912907068009188,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 552.5659805765499,
    "control_altitude_upper_km": 558.5659805765499,
    "inclination_center_deg": 51.99167856861943,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2029-10-22T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": -14.87220537919718
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 8047432821886588944,
  "natural_da_km_per_day": -0.006209671,
  "storm_multiplier": 1.0
}
```

## Item 7: TEST-LEO-CAM-0001-V1-INTENT

Gold: `{"label":"COLLISION_AVOIDANCE","letter":"G"}`

Prompt-only reference: `{"label":"COLLISION_AVOIDANCE","letter":"G"}`

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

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

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2031-04-15T00:00:00Z",
      "a_km": 6920.667319,
      "e": 5.03e-05,
      "i_deg": 47.673036,
      "RAAN_deg": 144.54605,
      "phase_deg": 8.580437
    },
    {
      "epoch": "2031-04-15T12:00:00Z",
      "a_km": 6920.668066,
      "e": 4.98e-05,
      "i_deg": 47.673031,
      "RAAN_deg": 142.02508,
      "phase_deg": 8.58164
    },
    {
      "epoch": "2031-04-16T00:00:00Z",
      "a_km": 6921.015706,
      "e": 0.0001006,
      "i_deg": 47.673036,
      "RAAN_deg": 139.50427,
      "phase_deg": 8.482901
    },
    {
      "epoch": "2031-04-17T00:00:00Z",
      "a_km": 6921.005169,
      "e": 0.0001009,
      "i_deg": 47.673034,
      "RAAN_deg": 134.46339,
      "phase_deg": 8.088037
    },
    {
      "epoch": "2031-04-18T00:00:00Z",
      "a_km": 6921.005913,
      "e": 0.0001006,
      "i_deg": 47.673031,
      "RAAN_deg": 129.42224,
      "phase_deg": 7.70234
    },
    {
      "epoch": "2031-04-19T00:00:00Z",
      "a_km": 6920.997783,
      "e": 9.99e-05,
      "i_deg": 47.673025,
      "RAAN_deg": 124.38118,
      "phase_deg": 7.325638
    },
    {
      "epoch": "2031-04-19T12:00:00Z",
      "a_km": 6920.988478,
      "e": 9.97e-05,
      "i_deg": 47.673032,
      "RAAN_deg": 121.86068,
      "phase_deg": 7.140716
    },
    {
      "epoch": "2031-04-20T00:00:00Z",
      "a_km": 6920.981376,
      "e": 0.0001001,
      "i_deg": 47.673037,
      "RAAN_deg": 119.34008,
      "phase_deg": 6.958112
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2031-04-15T00:00:00Z",
      "a_km": 6920.673019093802,
      "e": 5e-05,
      "i_deg": 47.67303162468428,
      "RAAN_deg": 144.54601147769677,
      "phase_deg": 8.580432300075426
    },
    {
      "epoch": "2031-04-15T12:00:00Z",
      "a_km": 6920.669164805803,
      "e": 5e-05,
      "i_deg": 47.67303162468428,
      "RAAN_deg": 142.02506733560182,
      "phase_deg": 8.581566030670405
    },
    {
      "epoch": "2031-04-16T00:00:00Z",
      "a_km": 6921.012411321944,
      "e": 0.00010015423978927717,
      "i_deg": 47.67303162468428,
      "RAAN_deg": 139.50433949927682,
      "phase_deg": 8.482868261176591
    },
    {
      "epoch": "2031-04-17T00:00:00Z",
      "a_km": 6921.004702745943,
      "e": 0.00010015423978927717,
      "i_deg": 47.67303162468428,
      "RAAN_deg": 134.463311526974,
      "phase_deg": 8.08807718320187
    },
    {
      "epoch": "2031-04-18T00:00:00Z",
      "a_km": 6920.996994169943,
      "e": 0.00010015423978927717,
      "i_deg": 47.67303162468428,
      "RAAN_deg": 129.42226390329301,
      "phase_deg": 7.702355949989123
    },
    {
      "epoch": "2031-04-19T00:00:00Z",
      "a_km": 6920.989285593942,
      "e": 0.00010015423978927717,
      "i_deg": 47.67303162468428,
      "RAAN_deg": 124.38119662813541,
      "phase_deg": 7.32570456153835
    },
    {
      "epoch": "2031-04-19T12:00:00Z",
      "a_km": 6920.985431305943,
      "e": 0.00010015423978927717,
      "i_deg": 47.67303162468428,
      "RAAN_deg": 121.86065562122171,
      "phase_deg": 7.140780059098704
    },
    {
      "epoch": "2031-04-20T00:00:00Z",
      "a_km": 6920.981577017944,
      "e": 0.00010015423978927717,
      "i_deg": 47.67303162468428,
      "RAAN_deg": 119.34010970140191,
      "phase_deg": 6.958123017849017
    }
  ],
  "burns": [
    {
      "epoch": "2031-04-15T18:00:00Z",
      "interval": 2,
      "dv_T_mps": 0.1903147988563689,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K121-01",
    "Operator": "Operator K-121",
    "Regime": "LEO",
    "control_longitude_center_deg": 8.580432300075426,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 539.5360190938027,
    "control_altitude_upper_km": 545.5360190938027,
    "inclination_center_deg": 47.67303162468428,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0004926465409739793,
    "TCA": "2031-04-16T06:00:00Z",
    "miss_km": 0.1248287464816317,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 128.58043230007542
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 4591331728565993281,
  "natural_da_km_per_day": -0.007708576,
  "storm_multiplier": 1.0
}
```

## Item 8: TEST-LEO-CAM-0002-V2-PARAM

Gold: `{"direction":"T+","first_burn_interval":5,"maneuver_detected":true,"total_dv_mps":0.25360651489258296}`

Prompt-only reference: `{"direction":"T+","first_burn_interval":5,"maneuver_detected":true,"total_dv_mps":0.23708049407090634}`

Propagated sigma: 0.0158512018 m/s; tolerance: 0.0396280045 m/s.

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

Invert tracking with the stated Gauss equations; total_dv_mps is in m/s. For no maneuver, first_burn_interval, direction, and total_dv_mps must be null. Return only valid JSON (single-line key_evidence, no raw newlines): {"maneuver_detected":true|false,"first_burn_interval":<int or null>,"direction":"T+|T-|N+|N-" or null,"total_dv_mps":<number or null>,"key_evidence":"<brief justification>"}.

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2031-05-15T00:00:00Z",
      "a_km": 6921.859717,
      "e": 5.04e-05,
      "i_deg": 55.929635,
      "RAAN_deg": 41.88721,
      "phase_deg": -0.402267
    },
    {
      "epoch": "2031-05-15T12:00:00Z",
      "a_km": 6921.893592,
      "e": 5.12e-05,
      "i_deg": 55.929628,
      "RAAN_deg": 39.79133,
      "phase_deg": -0.401433
    },
    {
      "epoch": "2031-05-16T00:00:00Z",
      "a_km": 6921.868732,
      "e": 5.01e-05,
      "i_deg": 55.929625,
      "RAAN_deg": 37.69511,
      "phase_deg": -0.398126
    },
    {
      "epoch": "2031-05-17T00:00:00Z",
      "a_km": 6921.858754,
      "e": 5.13e-05,
      "i_deg": 55.929651,
      "RAAN_deg": 33.50322,
      "phase_deg": -0.384997
    },
    {
      "epoch": "2031-05-18T00:00:00Z",
      "a_km": 6921.901285,
      "e": 4.98e-05,
      "i_deg": 55.929638,
      "RAAN_deg": 29.31095,
      "phase_deg": -0.362485
    },
    {
      "epoch": "2031-05-19T00:00:00Z",
      "a_km": 6922.32624,
      "e": 0.0001162,
      "i_deg": 55.929631,
      "RAAN_deg": 25.11945,
      "phase_deg": -0.603274
    },
    {
      "epoch": "2031-05-19T12:00:00Z",
      "a_km": 6922.326813,
      "e": 0.000116,
      "i_deg": 55.929624,
      "RAAN_deg": 23.02378,
      "phase_deg": -0.856699
    },
    {
      "epoch": "2031-05-20T00:00:00Z",
      "a_km": 6922.314694,
      "e": 0.0001184,
      "i_deg": 55.929617,
      "RAAN_deg": 20.92828,
      "phase_deg": -1.107698
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2031-05-15T00:00:00Z",
      "a_km": 6921.897423105086,
      "e": 5e-05,
      "i_deg": 55.92962823421648,
      "RAAN_deg": 41.88732980652312,
      "phase_deg": -0.4024047995654296
    },
    {
      "epoch": "2031-05-15T12:00:00Z",
      "a_km": 6921.893646339587,
      "e": 5e-05,
      "i_deg": 55.92962823421648,
      "RAAN_deg": 39.79129714201371,
      "phase_deg": -0.40129436325874723
    },
    {
      "epoch": "2031-05-16T00:00:00Z",
      "a_km": 6921.889869574087,
      "e": 5e-05,
      "i_deg": 55.92962823421648,
      "RAAN_deg": 37.69526047472539,
      "phase_deg": -0.39796305433923496
    },
    {
      "epoch": "2031-05-17T00:00:00Z",
      "a_km": 6921.882316043087,
      "e": 5e-05,
      "i_deg": 55.92962823421648,
      "RAAN_deg": 33.5031751317733,
      "phase_deg": -0.38463781866172075
    },
    {
      "epoch": "2031-05-18T00:00:00Z",
      "a_km": 6921.874762512086,
      "e": 5e-05,
      "i_deg": 55.92962823421648,
      "RAAN_deg": 29.311073777587605,
      "phase_deg": -0.36242909253074773
    },
    {
      "epoch": "2031-05-19T00:00:00Z",
      "a_km": 6922.32986345298,
      "e": 0.00011683951100039373,
      "i_deg": 55.92962823421648,
      "RAAN_deg": 25.11944664060109,
      "phase_deg": -0.6033941815935245
    },
    {
      "epoch": "2031-05-19T12:00:00Z",
      "a_km": 6922.326086687481,
      "e": 0.00011683951100039373,
      "i_deg": 55.92962823421648,
      "RAAN_deg": 23.02387218330023,
      "phase_deg": -0.8565740700282027
    },
    {
      "epoch": "2031-05-20T00:00:00Z",
      "a_km": 6922.322309921981,
      "e": 0.00011683951100039373,
      "i_deg": 55.92962823421648,
      "RAAN_deg": 20.92829372434549,
      "phase_deg": -1.1075330858500512
    }
  ],
  "burns": [
    {
      "epoch": "2031-05-18T12:00:00Z",
      "interval": 5,
      "dv_T_mps": 0.25360651489258296,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K124-01",
    "Operator": "Operator K-124",
    "Regime": "LEO",
    "control_longitude_center_deg": -0.4024047995654296,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 540.7604231050864,
    "control_altitude_upper_km": 546.7604231050864,
    "inclination_center_deg": 55.92962823421648,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.004105743450673734,
    "TCA": "2031-05-17T00:00:00Z",
    "miss_km": 0.25491540947320135,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 119.59759520043457
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 17068643822820631257,
  "natural_da_km_per_day": -0.007553531,
  "storm_multiplier": 1.0
}
```

## Item 9: TEST-LEO-CAM-0003-V3-INTENT

Gold: `{"label":"NO_MANEUVER","letter":"K"}`

Prompt-only reference: `{"label":"NO_MANEUVER","letter":"K"}`

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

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

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2031-06-14T00:00:00Z",
      "a_km": 6919.208684,
      "e": 4.81e-05,
      "i_deg": 45.893902,
      "RAAN_deg": 30.99477,
      "phase_deg": 8.827126
    },
    {
      "epoch": "2031-06-14T12:00:00Z",
      "a_km": 6919.30399,
      "e": 5.17e-05,
      "i_deg": 45.893888,
      "RAAN_deg": 28.387,
      "phase_deg": 8.828036
    },
    {
      "epoch": "2031-06-15T00:00:00Z",
      "a_km": 6919.292143,
      "e": 4.94e-05,
      "i_deg": 45.893915,
      "RAAN_deg": 25.77945,
      "phase_deg": 8.831949
    },
    {
      "epoch": "2031-06-16T00:00:00Z",
      "a_km": 6919.224574,
      "e": 5.08e-05,
      "i_deg": 45.893901,
      "RAAN_deg": 20.56445,
      "phase_deg": 8.845902
    },
    {
      "epoch": "2031-06-17T00:00:00Z",
      "a_km": 6919.262281,
      "e": 4.82e-05,
      "i_deg": 45.893924,
      "RAAN_deg": 15.34927,
      "phase_deg": 8.868582
    },
    {
      "epoch": "2031-06-18T00:00:00Z",
      "a_km": 6919.219887,
      "e": 5.42e-05,
      "i_deg": 45.893933,
      "RAAN_deg": 10.13482,
      "phase_deg": 8.902125
    },
    {
      "epoch": "2031-06-18T12:00:00Z",
      "a_km": 6919.25489,
      "e": 5.1e-05,
      "i_deg": 45.893925,
      "RAAN_deg": 7.52745,
      "phase_deg": 8.921089
    },
    {
      "epoch": "2031-06-19T00:00:00Z",
      "a_km": 6919.206714,
      "e": 5.14e-05,
      "i_deg": 45.893895,
      "RAAN_deg": 4.91957,
      "phase_deg": 8.943098
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2031-06-14T00:00:00Z",
      "a_km": 6919.282946533702,
      "e": 5e-05,
      "i_deg": 45.8939106233999,
      "RAAN_deg": 30.994672535342513,
      "phase_deg": 8.827293811037237
    },
    {
      "epoch": "2031-06-14T12:00:00Z",
      "a_km": 6919.279002303701,
      "e": 5e-05,
      "i_deg": 45.8939106233999,
      "RAAN_deg": 28.387178419271695,
      "phase_deg": 8.82845458066688
    },
    {
      "epoch": "2031-06-15T00:00:00Z",
      "a_km": 6919.275058073701,
      "e": 5e-05,
      "i_deg": 45.8939106233999,
      "RAAN_deg": 25.7796791009271,
      "phase_deg": 8.831936889555816
    },
    {
      "epoch": "2031-06-16T00:00:00Z",
      "a_km": 6919.2671696137,
      "e": 5e-05,
      "i_deg": 45.8939106233999,
      "RAAN_deg": 20.56466485736403,
      "phase_deg": 8.84586612511156
    },
    {
      "epoch": "2031-06-17T00:00:00Z",
      "a_km": 6919.2592811537,
      "e": 5e-05,
      "i_deg": 45.8939106233999,
      "RAAN_deg": 15.349629804545703,
      "phase_deg": 8.869081517704464
    },
    {
      "epoch": "2031-06-18T00:00:00Z",
      "a_km": 6919.251392693699,
      "e": 5e-05,
      "i_deg": 45.8939106233999,
      "RAAN_deg": 10.134573942365366,
      "phase_deg": 8.901583067334531
    },
    {
      "epoch": "2031-06-18T12:00:00Z",
      "a_km": 6919.247448463699,
      "e": 5e-05,
      "i_deg": 45.8939106233999,
      "RAAN_deg": 7.527038207730663,
      "phase_deg": 8.921316151038502
    },
    {
      "epoch": "2031-06-19T00:00:00Z",
      "a_km": 6919.243504233698,
      "e": 5e-05,
      "i_deg": 45.8939106233999,
      "RAAN_deg": 4.919497270715424,
      "phase_deg": 8.94337077400176
    }
  ],
  "burns": [],
  "detections": [],
  "context": {
    "Object": "SAT-K127-01",
    "Operator": "Operator K-127",
    "Regime": "LEO",
    "control_longitude_center_deg": 8.827293811037237,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 538.145946533702,
    "control_altitude_upper_km": 544.145946533702,
    "inclination_center_deg": 45.8939106233999,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.004701266264574851,
    "TCA": "2031-06-16T00:00:00Z",
    "miss_km": 0.28350404331817003,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 128.82729381103724
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 6846468872585424971,
  "natural_da_km_per_day": -0.00788846,
  "storm_multiplier": 1.0
}
```

## Item 10: TEST-LEO-PLANE-0001-V1-INTENT

Gold: `{"label":"PLANE_CHANGE","letter":"G"}`

Prompt-only reference: `{"label":"PLANE_CHANGE","letter":"G"}`

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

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

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2032-12-05T00:00:00Z",
      "a_km": 6924.373579,
      "e": 4.95e-05,
      "i_deg": 64.915236,
      "RAAN_deg": 81.81869,
      "phase_deg": 8.51037
    },
    {
      "epoch": "2032-12-05T12:00:00Z",
      "a_km": 6924.367143,
      "e": 4.95e-05,
      "i_deg": 64.912477,
      "RAAN_deg": 80.23451,
      "phase_deg": 8.511468
    },
    {
      "epoch": "2032-12-06T00:00:00Z",
      "a_km": 6924.372913,
      "e": 4.98e-05,
      "i_deg": 64.915757,
      "RAAN_deg": 78.65017,
      "phase_deg": 8.514642
    },
    {
      "epoch": "2032-12-07T00:00:00Z",
      "a_km": 6924.35081,
      "e": 5.09e-05,
      "i_deg": 64.914289,
      "RAAN_deg": 75.4817,
      "phase_deg": 8.527428
    },
    {
      "epoch": "2032-12-08T00:00:00Z",
      "a_km": 6924.35382,
      "e": 4.99e-05,
      "i_deg": 64.917378,
      "RAAN_deg": 72.31324,
      "phase_deg": 8.548729
    },
    {
      "epoch": "2032-12-09T00:00:00Z",
      "a_km": 6924.348595,
      "e": 4.96e-05,
      "i_deg": 64.813145,
      "RAAN_deg": 69.13868,
      "phase_deg": 8.578509
    },
    {
      "epoch": "2032-12-09T12:00:00Z",
      "a_km": 6924.336321,
      "e": 5.03e-05,
      "i_deg": 64.81636,
      "RAAN_deg": 67.5485,
      "phase_deg": 8.596628
    },
    {
      "epoch": "2032-12-10T00:00:00Z",
      "a_km": 6924.340401,
      "e": 5.03e-05,
      "i_deg": 64.814586,
      "RAAN_deg": 65.95828,
      "phase_deg": 8.61687
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2032-12-05T00:00:00Z",
      "a_km": 6924.375988924476,
      "e": 5e-05,
      "i_deg": 64.91548299947203,
      "RAAN_deg": 81.81869457093302,
      "phase_deg": 8.510372426961247
    },
    {
      "epoch": "2032-12-05T12:00:00Z",
      "a_km": 6924.372364347475,
      "e": 5e-05,
      "i_deg": 64.91548299947203,
      "RAAN_deg": 80.23445128748502,
      "phase_deg": 8.51143716374098
    },
    {
      "epoch": "2032-12-06T00:00:00Z",
      "a_km": 6924.368739770474,
      "e": 5e-05,
      "i_deg": 64.91548299947203,
      "RAAN_deg": 78.65020510157039,
      "phase_deg": 8.514631374080716
    },
    {
      "epoch": "2032-12-07T00:00:00Z",
      "a_km": 6924.361490616475,
      "e": 5e-05,
      "i_deg": 64.91548299947203,
      "RAAN_deg": 75.48170402231439,
      "phase_deg": 8.527408215440195
    },
    {
      "epoch": "2032-12-08T00:00:00Z",
      "a_km": 6924.354241462475,
      "e": 5e-05,
      "i_deg": 64.91548299947203,
      "RAAN_deg": 72.3131913331099,
      "phase_deg": 8.548702951037546
    },
    {
      "epoch": "2032-12-09T00:00:00Z",
      "a_km": 6924.346992308476,
      "e": 5e-05,
      "i_deg": 64.81447499370088,
      "RAAN_deg": 69.1387030274327,
      "phase_deg": 8.578515580872768
    },
    {
      "epoch": "2032-12-09T12:00:00Z",
      "a_km": 6924.343367731475,
      "e": 5e-05,
      "i_deg": 64.81447499370088,
      "RAAN_deg": 67.54847250666423,
      "phase_deg": 8.596616106129314
    },
    {
      "epoch": "2032-12-10T00:00:00Z",
      "a_km": 6924.3397431544745,
      "e": 5e-05,
      "i_deg": 64.81447499370088,
      "RAAN_deg": 65.95823907244782,
      "phase_deg": 8.61684610494586
    }
  ],
  "burns": [
    {
      "epoch": "2032-12-08T12:00:00Z",
      "interval": 5,
      "dv_T_mps": 0.0,
      "dv_N_mps": -13.37557703731096,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K181-01",
    "Operator": "Operator K-181",
    "Regime": "LEO",
    "control_longitude_center_deg": 8.510372426961247,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 543.238988924476,
    "control_altitude_upper_km": 549.238988924476,
    "inclination_center_deg": 64.91548299947203,
    "inclination_halfwidth_deg": 0.03,
    "corridor_margin_deg": 0.05,
    "corridor_status": "ADJACENT",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2032-12-05T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 128.51037242696125
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 10363763052581796793,
  "natural_da_km_per_day": -0.007249154,
  "storm_multiplier": 1.0
}
```

## Item 11: TEST-LEO-PLANE-0002-V2-PARAM

Gold: `{"direction":"N+","first_burn_interval":4,"maneuver_detected":true,"total_dv_mps":14.783511024697114}`

Prompt-only reference: `{"direction":"N+","first_burn_interval":4,"maneuver_detected":true,"total_dv_mps":15.536525963507108}`

Propagated sigma: 0.923969438 m/s; tolerance: 2.3099236 m/s.

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

Invert tracking with the stated Gauss equations; total_dv_mps is in m/s. For no maneuver, first_burn_interval, direction, and total_dv_mps must be null. Return only valid JSON (single-line key_evidence, no raw newlines): {"maneuver_detected":true|false,"first_burn_interval":<int or null>,"direction":"T+|T-|N+|N-" or null,"total_dv_mps":<number or null>,"key_evidence":"<brief justification>"}.

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2033-01-04T00:00:00Z",
      "a_km": 6923.668276,
      "e": 5.08e-05,
      "i_deg": 56.721412,
      "RAAN_deg": 64.89761,
      "phase_deg": 3.330151
    },
    {
      "epoch": "2033-01-04T12:00:00Z",
      "a_km": 6923.690233,
      "e": 5.05e-05,
      "i_deg": 56.718059,
      "RAAN_deg": 62.84633,
      "phase_deg": 3.331142
    },
    {
      "epoch": "2033-01-05T00:00:00Z",
      "a_km": 6923.66175,
      "e": 4.97e-05,
      "i_deg": 56.723055,
      "RAAN_deg": 60.79515,
      "phase_deg": 3.334346
    },
    {
      "epoch": "2033-01-06T00:00:00Z",
      "a_km": 6923.671,
      "e": 4.99e-05,
      "i_deg": 56.712546,
      "RAAN_deg": 56.69252,
      "phase_deg": 3.347434
    },
    {
      "epoch": "2033-01-07T00:00:00Z",
      "a_km": 6923.675868,
      "e": 5e-05,
      "i_deg": 56.829867,
      "RAAN_deg": 52.59586,
      "phase_deg": 3.368987
    },
    {
      "epoch": "2033-01-08T00:00:00Z",
      "a_km": 6923.665478,
      "e": 5.15e-05,
      "i_deg": 56.823884,
      "RAAN_deg": 48.5055,
      "phase_deg": 3.399142
    },
    {
      "epoch": "2033-01-08T12:00:00Z",
      "a_km": 6923.657482,
      "e": 4.87e-05,
      "i_deg": 56.835358,
      "RAAN_deg": 46.46029,
      "phase_deg": 3.417536
    },
    {
      "epoch": "2033-01-09T00:00:00Z",
      "a_km": 6923.655936,
      "e": 5.02e-05,
      "i_deg": 56.825129,
      "RAAN_deg": 44.41504,
      "phase_deg": 3.437949
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2033-01-04T00:00:00Z",
      "a_km": 6923.674352378258,
      "e": 5e-05,
      "i_deg": 56.719357542670004,
      "RAAN_deg": 64.89758543867184,
      "phase_deg": 3.330173599852518
    },
    {
      "epoch": "2033-01-04T12:00:00Z",
      "a_km": 6923.6706853527585,
      "e": 5e-05,
      "i_deg": 56.719357542670004,
      "RAAN_deg": 62.846312738475575,
      "phase_deg": 3.3312510790090712
    },
    {
      "epoch": "2033-01-05T00:00:00Z",
      "a_km": 6923.667018327259,
      "e": 5e-05,
      "i_deg": 56.719357542670004,
      "RAAN_deg": 60.79503623577799,
      "phase_deg": 3.3344835164787305
    },
    {
      "epoch": "2033-01-06T00:00:00Z",
      "a_km": 6923.659684276258,
      "e": 5e-05,
      "i_deg": 56.719357542670004,
      "RAAN_deg": 56.692471822843174,
      "phase_deg": 3.347413266357901
    },
    {
      "epoch": "2033-01-07T00:00:00Z",
      "a_km": 6923.652350225258,
      "e": 5e-05,
      "i_deg": 56.830992208210844,
      "RAAN_deg": 52.59598499828931,
      "phase_deg": 3.3689628494916333
    },
    {
      "epoch": "2033-01-08T00:00:00Z",
      "a_km": 6923.645016174257,
      "e": 5e-05,
      "i_deg": 56.830992208210844,
      "RAAN_deg": 48.505575795927186,
      "phase_deg": 3.3991322658799272
    },
    {
      "epoch": "2033-01-08T12:00:00Z",
      "a_km": 6923.641349148757,
      "e": 5e-05,
      "i_deg": 56.830992208210844,
      "RAAN_deg": 46.46036550784493,
      "phase_deg": 3.4174494115445353
    },
    {
      "epoch": "2033-01-09T00:00:00Z",
      "a_km": 6923.637682123258,
      "e": 5e-05,
      "i_deg": 56.830992208210844,
      "RAAN_deg": 44.41515142848334,
      "phase_deg": 3.437921515522249
    }
  ],
  "burns": [
    {
      "epoch": "2033-01-06T12:00:00Z",
      "interval": 4,
      "dv_T_mps": 0.0,
      "dv_N_mps": 14.783511024697114,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K184-01",
    "Operator": "Operator K-184",
    "Regime": "LEO",
    "control_longitude_center_deg": 3.330173599852518,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 542.5373523782582,
    "control_altitude_upper_km": 548.5373523782582,
    "inclination_center_deg": 56.719357542670004,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2033-01-04T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 123.33017359985251
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 11054099021985729511,
  "natural_da_km_per_day": -0.007334051,
  "storm_multiplier": 1.0
}
```

## Item 12: TEST-LEO-PLANE-0003-V3-RISK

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
      "epoch": "2033-02-03T00:00:00Z",
      "a_km": 6920.414753,
      "e": 5.43e-05,
      "i_deg": 48.090141,
      "RAAN_deg": 131.87262,
      "phase_deg": 9.493365
    },
    {
      "epoch": "2033-02-03T12:00:00Z",
      "a_km": 6920.431056,
      "e": 5.03e-05,
      "i_deg": 48.098487,
      "RAAN_deg": 129.3724,
      "phase_deg": 9.494667
    },
    {
      "epoch": "2033-02-04T00:00:00Z",
      "a_km": 6920.469599,
      "e": 4.79e-05,
      "i_deg": 47.640157,
      "RAAN_deg": 126.86026,
      "phase_deg": 9.498043
    },
    {
      "epoch": "2033-02-05T00:00:00Z",
      "a_km": 6920.415052,
      "e": 4.95e-05,
      "i_deg": 47.640439,
      "RAAN_deg": 121.81442,
      "phase_deg": 9.511423
    },
    {
      "epoch": "2033-02-06T00:00:00Z",
      "a_km": 6920.397494,
      "e": 5.13e-05,
      "i_deg": 47.633673,
      "RAAN_deg": 116.7687,
      "phase_deg": 9.534117
    },
    {
      "epoch": "2033-02-07T00:00:00Z",
      "a_km": 6920.391791,
      "e": 4.89e-05,
      "i_deg": 47.649777,
      "RAAN_deg": 111.72253,
      "phase_deg": 9.566139
    },
    {
      "epoch": "2033-02-07T12:00:00Z",
      "a_km": 6920.380271,
      "e": 5.28e-05,
      "i_deg": 47.640118,
      "RAAN_deg": 109.19932,
      "phase_deg": 9.585349
    },
    {
      "epoch": "2033-02-08T00:00:00Z",
      "a_km": 6920.384864,
      "e": 5.37e-05,
      "i_deg": 47.643819,
      "RAAN_deg": 106.67657,
      "phase_deg": 9.606808
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2033-02-03T00:00:00Z",
      "a_km": 6920.440899374316,
      "e": 5e-05,
      "i_deg": 48.101955206505195,
      "RAAN_deg": 131.87253376049358,
      "phase_deg": 9.493248725697924
    },
    {
      "epoch": "2033-02-03T12:00:00Z",
      "a_km": 6920.437030211317,
      "e": 5e-05,
      "i_deg": 48.101955206505195,
      "RAAN_deg": 129.37208711857394,
      "phase_deg": 9.49438692717851
    },
    {
      "epoch": "2033-02-04T00:00:00Z",
      "a_km": 6920.433161048317,
      "e": 5e-05,
      "i_deg": 47.6371232134165,
      "RAAN_deg": 126.86037163130062,
      "phase_deg": 9.497801531620265
    },
    {
      "epoch": "2033-02-05T00:00:00Z",
      "a_km": 6920.425422722317,
      "e": 5e-05,
      "i_deg": 47.6371232134165,
      "RAAN_deg": 121.8143979628537,
      "phase_deg": 9.511459949387286
    },
    {
      "epoch": "2033-02-06T00:00:00Z",
      "a_km": 6920.417684396318,
      "e": 5e-05,
      "i_deg": 47.6371232134165,
      "RAAN_deg": 116.76840454618014,
      "phase_deg": 9.534223978998986
    },
    {
      "epoch": "2033-02-07T00:00:00Z",
      "a_km": 6920.409946070318,
      "e": 5e-05,
      "i_deg": 47.6371232134165,
      "RAAN_deg": 111.72239138118056,
      "phase_deg": 9.566093620455366
    },
    {
      "epoch": "2033-02-07T12:00:00Z",
      "a_km": 6920.4060769073185,
      "e": 5e-05,
      "i_deg": 47.6371232134165,
      "RAAN_deg": 109.19937739302706,
      "phase_deg": 9.585443045625311
    },
    {
      "epoch": "2033-02-08T00:00:00Z",
      "a_km": 6920.402207744319,
      "e": 5e-05,
      "i_deg": 47.6371232134165,
      "RAAN_deg": 106.6763584677548,
      "phase_deg": 9.607068873756425
    }
  ],
  "burns": [
    {
      "epoch": "2033-02-03T18:00:00Z",
      "interval": 2,
      "dv_T_mps": 0.0,
      "dv_N_mps": -61.57090926373509,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K187-01",
    "Operator": "Operator K-187",
    "Regime": "LEO",
    "control_longitude_center_deg": 9.493248725697924,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 539.3038993743166,
    "control_altitude_upper_km": 545.3038993743166,
    "inclination_center_deg": 48.101955206505195,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2033-02-03T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 129.49324872569792
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 9201836432483567531,
  "natural_da_km_per_day": -0.007738326,
  "storm_multiplier": 1.0
}
```

## Item 13: TEST-FRAG-CAT-0001-V1-INTENT

Gold: `{"label":"SATELLITE_SEPARATION","letter":"F"}`

Prompt-only reference: `{"label":"SATELLITE_SEPARATION","letter":"F"}`

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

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

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2034-07-28T00:00:00Z",
      "a_km": 6926.106398,
      "e": 5.08e-05,
      "i_deg": 61.197081,
      "RAAN_deg": 113.82024
    },
    {
      "epoch": "2034-07-28T12:00:00Z",
      "a_km": 6926.105509,
      "e": 5.06e-05,
      "i_deg": 61.197102,
      "RAAN_deg": 112.02142
    },
    {
      "epoch": "2034-07-29T00:00:00Z",
      "a_km": 6926.105081,
      "e": 5.13e-05,
      "i_deg": 61.197092,
      "RAAN_deg": 110.22262
    },
    {
      "epoch": "2034-07-30T00:00:00Z",
      "a_km": 6926.101744,
      "e": 4.95e-05,
      "i_deg": 61.197087,
      "RAAN_deg": 106.62494
    },
    {
      "epoch": "2034-07-31T00:00:00Z",
      "a_km": 6926.102816,
      "e": 5.01e-05,
      "i_deg": 61.197086,
      "RAAN_deg": 103.02734
    },
    {
      "epoch": "2034-08-01T00:00:00Z",
      "a_km": 6926.085223,
      "e": 4.9e-05,
      "i_deg": 61.19709,
      "RAAN_deg": 99.42966
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2034-07-28T00:00:00Z",
      "a_km": 6926.114085297189,
      "e": 5e-05,
      "i_deg": 61.19708912077097,
      "RAAN_deg": 113.82024391177727
    },
    {
      "epoch": "2034-07-28T12:00:00Z",
      "a_km": 6926.110563769689,
      "e": 5e-05,
      "i_deg": 61.19708912077097,
      "RAAN_deg": 112.02143063848511
    },
    {
      "epoch": "2034-07-29T00:00:00Z",
      "a_km": 6926.107042242189,
      "e": 5e-05,
      "i_deg": 61.19708912077097,
      "RAAN_deg": 110.22261416411554
    },
    {
      "epoch": "2034-07-30T00:00:00Z",
      "a_km": 6926.099999187189,
      "e": 5e-05,
      "i_deg": 61.19708912077097,
      "RAAN_deg": 106.62497161211527
    },
    {
      "epoch": "2034-07-31T00:00:00Z",
      "a_km": 6926.092956132188,
      "e": 5e-05,
      "i_deg": 61.19708912077097,
      "RAAN_deg": 103.02731625571742
    },
    {
      "epoch": "2034-08-01T00:00:00Z",
      "a_km": 6926.085913077188,
      "e": 5e-05,
      "i_deg": 61.19708912077097,
      "RAAN_deg": 99.4296480948634
    }
  ],
  "burns": [],
  "detections": [
    {
      "det_id": "SAT-K243-01",
      "epoch": "2034-07-29T12:00:00Z",
      "a_km": 6921.216324,
      "e": 0.0017081,
      "period_min": 95.50716,
      "pinch_offset_min": -0.294,
      "plane_diff_deg": 0.03922
    },
    {
      "det_id": "SAT-K243-02",
      "epoch": "2034-07-29T12:00:00Z",
      "a_km": 6931.026569,
      "e": 0.0017098,
      "period_min": 95.70977,
      "pinch_offset_min": -0.643,
      "plane_diff_deg": 0.04723
    }
  ],
  "context": {
    "Object": "SAT-K241-01",
    "Operator": "Operator K-241",
    "Regime": "LEO",
    "control_longitude_center_deg": 4.027501908927745,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 544.9770852971897,
    "control_altitude_upper_km": 550.9770852971897,
    "inclination_center_deg": 61.19708912077097,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2034-07-28T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 2,
    "Deployment window": "ACTIVE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 124.02750190892775
  },
  "noiseless_detections": [
    {
      "det_id": "SAT-K243-01",
      "epoch": "2034-07-29T12:00:00Z",
      "a_km": 6921.207581897299,
      "e": 0.0017073821669785299,
      "period_min": 95.5064147874649,
      "pinch_offset_min": -0.2392219419258157,
      "plane_diff_deg": 0.04032324713062393
    },
    {
      "det_id": "SAT-K243-02",
      "epoch": "2034-07-29T12:00:00Z",
      "a_km": 6931.018851412999,
      "e": 0.001709178665313667,
      "period_min": 95.70956672992637,
      "pinch_offset_min": -0.7584734541947102,
      "plane_diff_deg": 0.04685015067703914
    }
  ],
  "catalog_pinch_radius_km": 6926.10352071469,
  "generation_seed": 5500911705258447459,
  "natural_da_km_per_day": -0.007043055,
  "storm_multiplier": 1.0
}
```

## Item 14: TEST-FRAG-CAT-0002-V2-RISK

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
      "epoch": "2034-08-27T00:00:00Z",
      "a_km": 6925.539151,
      "e": 4.79e-05,
      "i_deg": 64.203638,
      "RAAN_deg": 150.76575
    },
    {
      "epoch": "2034-08-27T12:00:00Z",
      "a_km": 6925.524868,
      "e": 5.09e-05,
      "i_deg": 64.203658,
      "RAAN_deg": 149.14057
    },
    {
      "epoch": "2034-08-28T00:00:00Z",
      "a_km": 6925.516605,
      "e": 5.11e-05,
      "i_deg": 64.203649,
      "RAAN_deg": 147.51533
    },
    {
      "epoch": "2034-08-29T00:00:00Z",
      "a_km": 6925.541545,
      "e": 5.07e-05,
      "i_deg": 64.203641,
      "RAAN_deg": 144.26509
    },
    {
      "epoch": "2034-08-30T00:00:00Z",
      "a_km": 6925.509375,
      "e": 4.92e-05,
      "i_deg": 64.203649,
      "RAAN_deg": 141.01449
    },
    {
      "epoch": "2034-08-31T00:00:00Z",
      "a_km": 6925.509285,
      "e": 4.86e-05,
      "i_deg": 64.203667,
      "RAAN_deg": 137.76382
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2034-08-27T00:00:00Z",
      "a_km": 6925.533836621531,
      "e": 5e-05,
      "i_deg": 64.20365285876045,
      "RAAN_deg": 150.76586539425296
    },
    {
      "epoch": "2034-08-27T12:00:00Z",
      "a_km": 6925.530281022031,
      "e": 5e-05,
      "i_deg": 64.20365285876045,
      "RAAN_deg": 149.14065007067515
    },
    {
      "epoch": "2034-08-28T00:00:00Z",
      "a_km": 6925.526725422531,
      "e": 5e-05,
      "i_deg": 64.20365285876045,
      "RAAN_deg": 147.51543182671884
    },
    {
      "epoch": "2034-08-29T00:00:00Z",
      "a_km": 6925.519614223531,
      "e": 5e-05,
      "i_deg": 64.20365285876045,
      "RAAN_deg": 144.26498657764404
    },
    {
      "epoch": "2034-08-30T00:00:00Z",
      "a_km": 6925.512503024531,
      "e": 5e-05,
      "i_deg": 64.20365285876045,
      "RAAN_deg": 141.01452964697413
    },
    {
      "epoch": "2034-08-31T00:00:00Z",
      "a_km": 6925.505391825531,
      "e": 5e-05,
      "i_deg": 64.20365285876045,
      "RAAN_deg": 137.76406103465516
    }
  ],
  "burns": [],
  "detections": [
    {
      "det_id": "SAT-K246-01",
      "epoch": "2034-08-28T12:00:00Z",
      "a_km": 6920.865817,
      "e": 0.0016708,
      "period_min": 95.50079,
      "pinch_offset_min": 0.036,
      "plane_diff_deg": 0.02318
    },
    {
      "det_id": "SAT-K246-02",
      "epoch": "2034-08-28T12:00:00Z",
      "a_km": 6930.184369,
      "e": 0.0016725,
      "period_min": 95.69133,
      "pinch_offset_min": -0.661,
      "plane_diff_deg": 0.05416
    }
  ],
  "context": {
    "Object": "SAT-K244-01",
    "Operator": "Operator K-244",
    "Regime": "LEO",
    "control_longitude_center_deg": 8.19084178400475,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 544.3968366215313,
    "control_altitude_upper_km": 550.3968366215313,
    "inclination_center_deg": 64.20365285876045,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2034-08-27T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "CONGESTED",
    "target_angle_deg": 128.19084178400476
  },
  "noiseless_detections": [
    {
      "det_id": "SAT-K246-01",
      "epoch": "2034-08-28T12:00:00Z",
      "a_km": 6920.879587104377,
      "e": 0.0016709526816947617,
      "period_min": 95.49962581995337,
      "pinch_offset_min": 0.36891212610601,
      "plane_diff_deg": 0.02286467642914177
    },
    {
      "det_id": "SAT-K246-02",
      "epoch": "2034-08-28T12:00:00Z",
      "a_km": 6930.186522738247,
      "e": 0.001672904387192934,
      "period_min": 95.69232696469842,
      "pinch_offset_min": -0.4020510627118945,
      "plane_diff_deg": 0.05218185324646897
    }
  ],
  "catalog_pinch_radius_km": 6925.523169823031,
  "generation_seed": 6839693539390597763,
  "natural_da_km_per_day": -0.007111199,
  "storm_multiplier": 1.0
}
```

## Item 15: TEST-FRAG-CAT-0003-V3-INTENT

Gold: `{"label":"FRAGMENTATION","letter":"J"}`

Prompt-only reference: `{"label":"FRAGMENTATION","letter":"J"}`

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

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

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2034-09-26T00:00:00Z",
      "a_km": 6923.046362,
      "e": 4.95e-05,
      "i_deg": 48.689969,
      "RAAN_deg": 156.31795
    },
    {
      "epoch": "2034-09-26T12:00:00Z",
      "a_km": 6923.056853,
      "e": 4.9e-05,
      "i_deg": 48.689954,
      "RAAN_deg": 153.84973
    },
    {
      "epoch": "2034-09-27T00:00:00Z",
      "a_km": 6923.087858,
      "e": 4.79e-05,
      "i_deg": 48.689989,
      "RAAN_deg": 151.3817
    },
    {
      "epoch": "2034-09-28T00:00:00Z",
      "a_km": 6923.060156,
      "e": 5.36e-05,
      "i_deg": 48.689953,
      "RAAN_deg": 146.4446
    },
    {
      "epoch": "2034-09-29T00:00:00Z",
      "a_km": 6923.053872,
      "e": 4.96e-05,
      "i_deg": 48.689999,
      "RAAN_deg": 141.50745
    },
    {
      "epoch": "2034-09-30T00:00:00Z",
      "a_km": 6923.033318,
      "e": 4.92e-05,
      "i_deg": 48.689938,
      "RAAN_deg": 136.57049
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2034-09-26T00:00:00Z",
      "a_km": 6923.052611930333,
      "e": 5e-05,
      "i_deg": 48.68997760448656,
      "RAAN_deg": 156.31822467186777
    },
    {
      "epoch": "2034-09-26T12:00:00Z",
      "a_km": 6923.048906874833,
      "e": 5e-05,
      "i_deg": 48.68997760448656,
      "RAAN_deg": 153.84977397072097
    },
    {
      "epoch": "2034-09-27T00:00:00Z",
      "a_km": 6923.045201819333,
      "e": 5e-05,
      "i_deg": 48.68997760448656,
      "RAAN_deg": 151.38131864586802
    },
    {
      "epoch": "2034-09-28T00:00:00Z",
      "a_km": 6923.037791708332,
      "e": 5e-05,
      "i_deg": 48.68997760448656,
      "RAAN_deg": 146.44439412499975
    },
    {
      "epoch": "2034-09-29T00:00:00Z",
      "a_km": 6923.030381597332,
      "e": 5e-05,
      "i_deg": 48.68997760448656,
      "RAAN_deg": 141.50745110917316
    },
    {
      "epoch": "2034-09-30T00:00:00Z",
      "a_km": 6923.022971486332,
      "e": 5e-05,
      "i_deg": 48.68997760448656,
      "RAAN_deg": 136.57048959829922
    }
  ],
  "burns": [],
  "detections": [
    {
      "det_id": "SAT-K249-01",
      "epoch": "2034-09-27T12:00:00Z",
      "a_km": 6798.324977,
      "e": 0.0193477,
      "period_min": 92.97028,
      "pinch_offset_min": 1.814,
      "plane_diff_deg": 0.02272
    },
    {
      "det_id": "SAT-K249-02",
      "epoch": "2034-09-27T12:00:00Z",
      "a_km": 6840.034867,
      "e": 0.0131405,
      "period_min": 93.83298,
      "pinch_offset_min": -1.866,
      "plane_diff_deg": 0.0413
    },
    {
      "det_id": "SAT-K249-03",
      "epoch": "2034-09-27T12:00:00Z",
      "a_km": 6881.567069,
      "e": 0.0070242,
      "period_min": 94.68673,
      "pinch_offset_min": -0.448,
      "plane_diff_deg": 0.04468
    },
    {
      "det_id": "SAT-K249-04",
      "epoch": "2034-09-27T12:00:00Z",
      "a_km": 6923.061183,
      "e": 0.0010029,
      "period_min": 95.54654,
      "pinch_offset_min": 0.577,
      "plane_diff_deg": 0.07404
    },
    {
      "det_id": "SAT-K249-05",
      "epoch": "2034-09-27T12:00:00Z",
      "a_km": 6964.37318,
      "e": 0.0069392,
      "period_min": 96.39395,
      "pinch_offset_min": 0.423,
      "plane_diff_deg": 0.02951
    },
    {
      "det_id": "SAT-K249-06",
      "epoch": "2034-09-27T12:00:00Z",
      "a_km": 7005.556357,
      "e": 0.0127873,
      "period_min": 97.25744,
      "pinch_offset_min": 0.572,
      "plane_diff_deg": 0.00843
    },
    {
      "det_id": "SAT-K249-07",
      "epoch": "2034-09-27T12:00:00Z",
      "a_km": 7046.693386,
      "e": 0.0185464,
      "period_min": 98.11751,
      "pinch_offset_min": -1.686,
      "plane_diff_deg": 0.03463
    }
  ],
  "context": {
    "Object": "SAT-K247-01",
    "Operator": "Operator K-247",
    "Regime": "LEO",
    "control_longitude_center_deg": 8.158454991059628,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 541.9156119303334,
    "control_altitude_upper_km": 547.9156119303334,
    "inclination_center_deg": 48.68997760448656,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2034-09-26T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 2,
    "Deployment window": "ACTIVE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 128.1584549910596
  },
  "noiseless_detections": [
    {
      "det_id": "SAT-K249-01",
      "epoch": "2034-09-27T12:00:00Z",
      "a_km": 6798.302888462087,
      "e": 0.019348492314670132,
      "period_min": 92.97378147668402,
      "pinch_offset_min": 1.4299173041767301,
      "plane_diff_deg": 0.024376202442177905
    },
    {
      "det_id": "SAT-K249-02",
      "epoch": "2034-09-27T12:00:00Z",
      "a_km": 6840.012404952203,
      "e": 0.01313873409813076,
      "period_min": 93.8307233028086,
      "pinch_offset_min": -1.0360614218984097,
      "plane_diff_deg": 0.04269225434716029
    },
    {
      "det_id": "SAT-K249-03",
      "epoch": "2034-09-27T12:00:00Z",
      "a_km": 6881.595136896181,
      "e": 0.007022783823104376,
      "period_min": 94.68766512893316,
      "pinch_offset_min": -0.5972918526083992,
      "plane_diff_deg": 0.04390858607018079
    },
    {
      "det_id": "SAT-K249-04",
      "epoch": "2034-09-27T12:00:00Z",
      "a_km": 6923.05261193033,
      "e": 0.0010016055296875454,
      "period_min": 95.54460695505773,
      "pinch_offset_min": 0.6747393801207218,
      "plane_diff_deg": 0.07721185501291279
    },
    {
      "det_id": "SAT-K249-05",
      "epoch": "2034-09-27T12:00:00Z",
      "a_km": 6964.386325767532,
      "e": 0.006936607630557031,
      "period_min": 96.4015487811823,
      "pinch_offset_min": 0.8765179900599196,
      "plane_diff_deg": 0.028877612476172133
    },
    {
      "det_id": "SAT-K249-06",
      "epoch": "2034-09-27T12:00:00Z",
      "a_km": 7005.597743141811,
      "e": 0.012784325821275856,
      "period_min": 97.25849060730687,
      "pinch_offset_min": 0.7778456988780627,
      "plane_diff_deg": 0.010578146009829006
    },
    {
      "det_id": "SAT-K249-07",
      "epoch": "2034-09-27T12:00:00Z",
      "a_km": 7046.6882987168865,
      "e": 0.018546795985792012,
      "period_min": 98.11543243343144,
      "pinch_offset_min": -1.1307233194031072,
      "plane_diff_deg": 0.03585077808832741
    }
  ],
  "catalog_pinch_radius_km": 6923.0414967638335,
  "generation_seed": 11074410837363809242,
  "natural_da_km_per_day": -0.007410111,
  "storm_multiplier": 1.0
}
```

## Item 16: TEST-GEO-DISP-0001-V1-INTENT

Gold: `{"label":"DISPOSAL","letter":"D"}`

Prompt-only reference: `{"label":"DISPOSAL","letter":"D"}`

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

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

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2036-03-19T00:00:00Z",
      "a_km": 42164.168201,
      "e": 4.97e-05,
      "i_deg": 0.099998,
      "lon_degE": -5.667596,
      "drift_deg_per_day": 0.0003633
    },
    {
      "epoch": "2036-03-19T12:00:00Z",
      "a_km": 42164.166686,
      "e": 4.99e-05,
      "i_deg": 0.100007,
      "lon_degE": -5.667539,
      "drift_deg_per_day": 0.0003126
    },
    {
      "epoch": "2036-03-20T00:00:00Z",
      "a_km": 42164.188086,
      "e": 5.01e-05,
      "i_deg": 0.099992,
      "lon_degE": -5.667533,
      "drift_deg_per_day": 0.000334
    },
    {
      "epoch": "2036-03-21T00:00:00Z",
      "a_km": 42339.116303,
      "e": 0.0042,
      "i_deg": 0.100002,
      "lon_degE": -6.790801,
      "drift_deg_per_day": -2.2464182
    },
    {
      "epoch": "2036-03-23T00:00:00Z",
      "a_km": 42339.127835,
      "e": 0.0041994,
      "i_deg": 0.100004,
      "lon_degE": -11.283994,
      "drift_deg_per_day": -2.2460304
    },
    {
      "epoch": "2036-03-25T00:00:00Z",
      "a_km": 42339.095549,
      "e": 0.0041993,
      "i_deg": 0.099997,
      "lon_degE": -15.777304,
      "drift_deg_per_day": -2.2472052
    },
    {
      "epoch": "2036-03-26T00:00:00Z",
      "a_km": 42514.025817,
      "e": 6.75e-05,
      "i_deg": 0.100006,
      "lon_degE": -19.147302,
      "drift_deg_per_day": -4.4930391
    },
    {
      "epoch": "2036-03-27T00:00:00Z",
      "a_km": 42514.039152,
      "e": 6.78e-05,
      "i_deg": 0.100009,
      "lon_degE": -23.640622,
      "drift_deg_per_day": -4.4933865
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2036-03-19T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": -5.667629551054654,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2036-03-19T12:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": -5.667579551054665,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2036-03-20T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": -5.667529551054676,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2036-03-21T00:00:00Z",
      "a_km": 42339.11157444714,
      "e": 0.004199243151631538,
      "i_deg": 0.1,
      "lon_degE": -6.790792247850428,
      "drift_deg_per_day": -2.246625393591484
    },
    {
      "epoch": "2036-03-23T00:00:00Z",
      "a_km": 42339.11157444714,
      "e": 0.004199243151631538,
      "i_deg": 0.1,
      "lon_degE": -11.284043035033397,
      "drift_deg_per_day": -2.246625393591484
    },
    {
      "epoch": "2036-03-25T00:00:00Z",
      "a_km": 42339.11157444714,
      "e": 0.004199243151631538,
      "i_deg": 0.1,
      "lon_degE": -15.777293822216366,
      "drift_deg_per_day": -2.246625393591484
    },
    {
      "epoch": "2036-03-26T00:00:00Z",
      "a_km": 42514.06093575429,
      "e": 6.71450796271341e-05,
      "i_deg": 0.1,
      "lon_degE": -19.14728191260358,
      "drift_deg_per_day": -4.493350787182949
    },
    {
      "epoch": "2036-03-27T00:00:00Z",
      "a_km": 42514.06093575429,
      "e": 6.71450796271341e-05,
      "i_deg": 0.1,
      "lon_degE": -23.64063269978653,
      "drift_deg_per_day": -4.493350787182949
    }
  ],
  "burns": [
    {
      "epoch": "2036-03-20T12:00:00Z",
      "interval": 3,
      "dv_T_mps": 6.378756741335115,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    },
    {
      "epoch": "2036-03-25T12:00:00Z",
      "interval": 6,
      "dv_T_mps": 6.3392611390027,
      "dv_N_mps": 0.0,
      "u_deg": 180.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K301-01",
    "Operator": "Operator K-301",
    "Regime": "GEO",
    "control_longitude_center_deg": -5.667629551054654,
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
    "TCA": "2036-03-19T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 114.33237044894534
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 2511975648610081898,
  "natural_da_km_per_day": 0.0,
  "storm_multiplier": 1.0
}
```

## Item 17: TEST-GEO-DISP-0002-V2-PARAM

Gold: `{"direction":"T+","first_burn_interval":2,"maneuver_detected":true,"total_dv_mps":5.858530996130671}`

Prompt-only reference: `{"direction":"T+","first_burn_interval":2,"maneuver_detected":true,"total_dv_mps":5.857961409129086}`

Propagated sigma: 0.00290115659 m/s; tolerance: 0.29292655 m/s.

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

Invert tracking with the stated Gauss equations; total_dv_mps is in m/s. For no maneuver, first_burn_interval, direction, and total_dv_mps must be null. Return only valid JSON (single-line key_evidence, no raw newlines): {"maneuver_detected":true|false,"first_burn_interval":<int or null>,"direction":"T+|T-|N+|N-" or null,"total_dv_mps":<number or null>,"key_evidence":"<brief justification>"}.

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2036-04-18T00:00:00Z",
      "a_km": 42164.12431,
      "e": 5.05e-05,
      "i_deg": 0.099989,
      "lon_degE": -6.594029,
      "drift_deg_per_day": -0.0001114
    },
    {
      "epoch": "2036-04-18T12:00:00Z",
      "a_km": 42164.181509,
      "e": 4.97e-05,
      "i_deg": 0.099997,
      "lon_degE": -6.593886,
      "drift_deg_per_day": 4.33e-05
    },
    {
      "epoch": "2036-04-19T00:00:00Z",
      "a_km": 42244.659405,
      "e": 0.0019598,
      "i_deg": 0.100006,
      "lon_degE": -6.852128,
      "drift_deg_per_day": -1.0327609
    },
    {
      "epoch": "2036-04-20T00:00:00Z",
      "a_km": 42244.635135,
      "e": 0.0019573,
      "i_deg": 0.100001,
      "lon_degE": -7.885315,
      "drift_deg_per_day": -1.0340105
    },
    {
      "epoch": "2036-04-22T00:00:00Z",
      "a_km": 42244.554349,
      "e": 0.0019589,
      "i_deg": 0.099985,
      "lon_degE": -9.951518,
      "drift_deg_per_day": -1.0338846
    },
    {
      "epoch": "2036-04-24T00:00:00Z",
      "a_km": 42164.137173,
      "e": 5.44e-05,
      "i_deg": 0.1,
      "lon_degE": -10.984593,
      "drift_deg_per_day": 0.0009689
    },
    {
      "epoch": "2036-04-25T00:00:00Z",
      "a_km": 42164.166724,
      "e": 5.35e-05,
      "i_deg": 0.100002,
      "lon_degE": -10.984518,
      "drift_deg_per_day": 0.00105
    },
    {
      "epoch": "2036-04-26T00:00:00Z",
      "a_km": 42164.153238,
      "e": 5.34e-05,
      "i_deg": 0.099998,
      "lon_degE": -10.984317,
      "drift_deg_per_day": -1.07e-05
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2036-04-18T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": -6.593944210801892,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2036-04-18T12:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": -6.593894210801903,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2036-04-19T00:00:00Z",
      "a_km": 42244.61767733389,
      "e": 0.0019581480568071703,
      "i_deg": 0.1,
      "lon_degE": -6.852149432820234,
      "drift_deg_per_day": -1.0331208880733023
    },
    {
      "epoch": "2036-04-20T00:00:00Z",
      "a_km": 42244.61767733389,
      "e": 0.0019581480568071703,
      "i_deg": 0.1,
      "lon_degE": -7.885270320893536,
      "drift_deg_per_day": -1.0331208880733023
    },
    {
      "epoch": "2036-04-22T00:00:00Z",
      "a_km": 42244.61767733389,
      "e": 0.0019581480568071703,
      "i_deg": 0.1,
      "lon_degE": -9.95151209704014,
      "drift_deg_per_day": -1.0331208880733023
    },
    {
      "epoch": "2036-04-24T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5.363409461611648e-05,
      "i_deg": 0.1,
      "lon_degE": -10.984532985113463,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2036-04-25T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5.363409461611648e-05,
      "i_deg": 0.1,
      "lon_degE": -10.984432985113484,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2036-04-26T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5.363409461611648e-05,
      "i_deg": 0.1,
      "lon_degE": -10.984332985113506,
      "drift_deg_per_day": 9.999999998006233e-05
    }
  ],
  "burns": [
    {
      "epoch": "2036-04-18T18:00:00Z",
      "interval": 2,
      "dv_T_mps": 2.93345360491544,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    },
    {
      "epoch": "2036-04-23T00:00:00Z",
      "interval": 5,
      "dv_T_mps": -2.925077391215231,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K304-01",
    "Operator": "Operator K-304",
    "Regime": "GEO",
    "control_longitude_center_deg": -6.593944210801892,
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
    "TCA": "2036-04-18T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 113.4060557891981
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 16658691354748035865,
  "natural_da_km_per_day": 0.0,
  "storm_multiplier": 1.0
}
```

## Item 18: TEST-GEO-DISP-0003-V3-INTENT

Gold: `{"label":"STATION_KEEPING","letter":"B"}`

Prompt-only reference: `{"label":"STATION_KEEPING","letter":"B"}`

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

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

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2036-05-18T00:00:00Z",
      "a_km": 42164.167546,
      "e": 4.92e-05,
      "i_deg": 0.100005,
      "lon_degE": -1.772269,
      "drift_deg_per_day": 0.0016372
    },
    {
      "epoch": "2036-05-18T12:00:00Z",
      "a_km": 42164.266111,
      "e": 5.17e-05,
      "i_deg": 0.100007,
      "lon_degE": -1.772181,
      "drift_deg_per_day": 0.002184
    },
    {
      "epoch": "2036-05-19T00:00:00Z",
      "a_km": 42165.174271,
      "e": 7.36e-05,
      "i_deg": 0.100032,
      "lon_degE": -1.775035,
      "drift_deg_per_day": -0.0139726
    },
    {
      "epoch": "2036-05-20T00:00:00Z",
      "a_km": 42164.080663,
      "e": 5e-05,
      "i_deg": 0.100026,
      "lon_degE": -1.781641,
      "drift_deg_per_day": -0.0018822
    },
    {
      "epoch": "2036-05-22T00:00:00Z",
      "a_km": 42164.228348,
      "e": 5.02e-05,
      "i_deg": 0.099988,
      "lon_degE": -1.781222,
      "drift_deg_per_day": -0.0012693
    },
    {
      "epoch": "2036-05-24T00:00:00Z",
      "a_km": 42164.050353,
      "e": 5.23e-05,
      "i_deg": 0.09997,
      "lon_degE": -1.78127,
      "drift_deg_per_day": 0.0012531
    },
    {
      "epoch": "2036-05-25T00:00:00Z",
      "a_km": 42163.964466,
      "e": 5.06e-05,
      "i_deg": 0.099988,
      "lon_degE": -1.781201,
      "drift_deg_per_day": -0.000759
    },
    {
      "epoch": "2036-05-26T00:00:00Z",
      "a_km": 42164.182284,
      "e": 5.11e-05,
      "i_deg": 0.099957,
      "lon_degE": -1.781017,
      "drift_deg_per_day": -0.0016354
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2036-05-18T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": -1.7720989638999072,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2036-05-18T12:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5e-05,
      "i_deg": 0.1,
      "lon_degE": -1.772048963899917,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2036-05-19T00:00:00Z",
      "a_km": 42165.16885783957,
      "e": 7.387441482876874e-05,
      "i_deg": 0.1,
      "lon_degE": -1.775230833670674,
      "drift_deg_per_day": -0.012827479083007519
    },
    {
      "epoch": "2036-05-20T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5.000056997407562e-05,
      "i_deg": 0.1,
      "lon_degE": -1.7815945732121876,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2036-05-22T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5.000056997407562e-05,
      "i_deg": 0.1,
      "lon_degE": -1.7813945732122276,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2036-05-24T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5.000056997407562e-05,
      "i_deg": 0.1,
      "lon_degE": -1.7811945732122676,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2036-05-25T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5.000056997407562e-05,
      "i_deg": 0.1,
      "lon_degE": -1.7810945732122874,
      "drift_deg_per_day": 9.999999998006233e-05
    },
    {
      "epoch": "2036-05-26T00:00:00Z",
      "a_km": 42164.162213139985,
      "e": 5.000056997407562e-05,
      "i_deg": 0.1,
      "lon_degE": -1.7809945732123071,
      "drift_deg_per_day": 9.999999998006233e-05
    }
  ],
  "burns": [
    {
      "epoch": "2036-05-18T18:00:00Z",
      "interval": 2,
      "dv_T_mps": 0.036702858562183194,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    },
    {
      "epoch": "2036-05-19T12:00:00Z",
      "interval": 3,
      "dv_T_mps": -0.036701544212501366,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K307-01",
    "Operator": "Operator K-307",
    "Regime": "GEO",
    "control_longitude_center_deg": -1.7720989638999072,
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
    "TCA": "2036-05-18T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 1.0,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 118.22790103610009
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 16931237568892144094,
  "natural_da_km_per_day": 0.0,
  "storm_multiplier": 1.0
}
```

## Item 19: TEST-LEO-ALT-0001-V1-INTENT

Gold: `{"label":"ORBIT_RAISING","letter":"B"}`

Prompt-only reference: `{"label":"ORBIT_RAISING","letter":"B"}`

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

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

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2037-11-09T00:00:00Z",
      "a_km": 6936.569836,
      "e": 5.03e-05,
      "i_deg": 64.462324,
      "RAAN_deg": 120.59839,
      "phase_deg": -8.323136
    },
    {
      "epoch": "2037-11-09T12:00:00Z",
      "a_km": 6936.554724,
      "e": 4.92e-05,
      "i_deg": 64.462318,
      "RAAN_deg": 118.99734,
      "phase_deg": -8.320114
    },
    {
      "epoch": "2037-11-10T00:00:00Z",
      "a_km": 6952.945235,
      "e": 0.0024148,
      "i_deg": 64.462321,
      "RAAN_deg": 117.40279,
      "phase_deg": -13.108296
    },
    {
      "epoch": "2037-11-11T00:00:00Z",
      "a_km": 6952.928721,
      "e": 0.0024142,
      "i_deg": 64.462318,
      "RAAN_deg": 114.22695,
      "phase_deg": -32.260976
    },
    {
      "epoch": "2037-11-12T00:00:00Z",
      "a_km": 6969.312298,
      "e": 5.57e-05,
      "i_deg": 64.462316,
      "RAAN_deg": 111.06405,
      "phase_deg": -60.984237
    },
    {
      "epoch": "2037-11-13T00:00:00Z",
      "a_km": 6969.30162,
      "e": 5.54e-05,
      "i_deg": 64.462317,
      "RAAN_deg": 107.91425,
      "phase_deg": -99.27799
    },
    {
      "epoch": "2037-11-13T12:00:00Z",
      "a_km": 6985.690747,
      "e": 0.00241,
      "i_deg": 64.46232,
      "RAAN_deg": 106.34577,
      "phase_deg": -123.212891
    },
    {
      "epoch": "2037-11-14T00:00:00Z",
      "a_km": 6985.673896,
      "e": 0.0024084,
      "i_deg": 64.46232,
      "RAAN_deg": 104.78377,
      "phase_deg": -151.939024
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2037-11-09T00:00:00Z",
      "a_km": 6936.566730983226,
      "e": 5e-05,
      "i_deg": 64.46232007646718,
      "RAAN_deg": 120.59838708541336,
      "phase_deg": -8.323089437616183
    },
    {
      "epoch": "2037-11-09T12:00:00Z",
      "a_km": 6936.556820291726,
      "e": 5e-05,
      "i_deg": 64.46232007646718,
      "RAAN_deg": 118.99731087790462,
      "phase_deg": -8.320190899160977
    },
    {
      "epoch": "2037-11-10T00:00:00Z",
      "a_km": 6952.948345222693,
      "e": 0.002414494051483034,
      "i_deg": 64.46232007646718,
      "RAAN_deg": 117.40280739701532,
      "phase_deg": -13.108354500968499
    },
    {
      "epoch": "2037-11-11T00:00:00Z",
      "a_km": 6952.928523839692,
      "e": 0.002414494051483034,
      "i_deg": 64.46232007646718,
      "RAAN_deg": 114.22693809317204,
      "phase_deg": -32.26100890819859
    },
    {
      "epoch": "2037-11-12T00:00:00Z",
      "a_km": 6969.3101380791595,
      "e": 5.556587541425892e-05,
      "i_deg": 64.46232007646718,
      "RAAN_deg": 111.06409672447907,
      "phase_deg": -60.98419344213331
    },
    {
      "epoch": "2037-11-13T00:00:00Z",
      "a_km": 6969.290316696159,
      "e": 5.556587541425892e-05,
      "i_deg": 64.46232007646718,
      "RAAN_deg": 107.91428354146265,
      "phase_deg": -99.27790810277267
    },
    {
      "epoch": "2037-11-13T12:00:00Z",
      "a_km": 6985.681841627126,
      "e": 0.0024089543179977415,
      "i_deg": 64.46232007646718,
      "RAAN_deg": 106.34580813566279,
      "phase_deg": -123.21292903489987
    },
    {
      "epoch": "2037-11-14T00:00:00Z",
      "a_km": 6985.671930935626,
      "e": 0.0024089543179977415,
      "i_deg": 64.46232007646718,
      "RAAN_deg": 104.78376789660676,
      "phase_deg": -151.93901210728978
    }
  ],
  "burns": [
    {
      "epoch": "2037-11-09T18:00:00Z",
      "interval": 2,
      "dv_T_mps": 8.962007417707452,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    },
    {
      "epoch": "2037-11-11T12:00:00Z",
      "interval": 4,
      "dv_T_mps": 8.930382015181545,
      "dv_N_mps": 0.0,
      "u_deg": 180.0
    },
    {
      "epoch": "2037-11-13T06:00:00Z",
      "interval": 6,
      "dv_T_mps": 8.898942177188902,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K361-01",
    "Operator": "Operator K-361",
    "Regime": "LEO",
    "control_longitude_center_deg": -8.323089437616183,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 555.4297309832264,
    "control_altitude_upper_km": 561.4297309832264,
    "inclination_center_deg": 64.46232007646718,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2037-11-09T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 3.3473736948045403,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 111.67691056238382
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 12772844504901903920,
  "natural_da_km_per_day": -0.019821383,
  "storm_multiplier": 3.3473736948045403
}
```

## Item 20: TEST-LEO-ALT-0002-V2-PARAM

Gold: `{"direction":"T-","first_burn_interval":2,"maneuver_detected":true,"total_dv_mps":81.13476656318805}`

Prompt-only reference: `{"direction":"T-","first_burn_interval":2,"maneuver_detected":true,"total_dv_mps":81.12739083413217}`

Propagated sigma: 0.0159173194 m/s; tolerance: 4.05673833 m/s.

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

Invert tracking with the stated Gauss equations; total_dv_mps is in m/s. For no maneuver, first_burn_interval, direction, and total_dv_mps must be null. Return only valid JSON (single-line key_evidence, no raw newlines): {"maneuver_detected":true|false,"first_burn_interval":<int or null>,"direction":"T+|T-|N+|N-" or null,"total_dv_mps":<number or null>,"key_evidence":"<brief justification>"}.

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2037-12-09T00:00:00Z",
      "a_km": 6935.184616,
      "e": 4.99e-05,
      "i_deg": 53.979366,
      "RAAN_deg": 46.27881,
      "phase_deg": -5.050909
    },
    {
      "epoch": "2037-12-09T12:00:00Z",
      "a_km": 6935.162782,
      "e": 5.05e-05,
      "i_deg": 53.979345,
      "RAAN_deg": 44.09305,
      "phase_deg": -5.04813
    },
    {
      "epoch": "2037-12-10T00:00:00Z",
      "a_km": 6786.725755,
      "e": 0.0213526,
      "i_deg": 53.97938,
      "RAAN_deg": 41.82039,
      "phase_deg": 38.396358
    },
    {
      "epoch": "2037-12-11T00:00:00Z",
      "a_km": 6786.660743,
      "e": 0.0213549,
      "i_deg": 53.979359,
      "RAAN_deg": 37.10085,
      "phase_deg": 212.174661
    },
    {
      "epoch": "2037-12-12T00:00:00Z",
      "a_km": 6786.64306,
      "e": 0.0213533,
      "i_deg": 53.979372,
      "RAAN_deg": 32.38125,
      "phase_deg": 385.975759
    },
    {
      "epoch": "2037-12-13T00:00:00Z",
      "a_km": 6786.633653,
      "e": 0.0213542,
      "i_deg": 53.979368,
      "RAAN_deg": 27.66204,
      "phase_deg": 559.800293
    },
    {
      "epoch": "2037-12-13T12:00:00Z",
      "a_km": 6786.678613,
      "e": 0.0213534,
      "i_deg": 53.979386,
      "RAAN_deg": 25.30216,
      "phase_deg": 646.721685
    },
    {
      "epoch": "2037-12-14T00:00:00Z",
      "a_km": 6786.606161,
      "e": 0.0213536,
      "i_deg": 53.979354,
      "RAAN_deg": 22.94217,
      "phase_deg": 733.648551
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2037-12-09T00:00:00Z",
      "a_km": 6935.145396507675,
      "e": 5e-05,
      "i_deg": 53.97936369881819,
      "RAAN_deg": 46.278766615605164,
      "phase_deg": -5.05105786905861
    },
    {
      "epoch": "2037-12-09T12:00:00Z",
      "a_km": 6935.135447623675,
      "e": 5e-05,
      "i_deg": 53.97936369881819,
      "RAAN_deg": 44.09314607254376,
      "phase_deg": -5.048146669536727
    },
    {
      "epoch": "2037-12-10T00:00:00Z",
      "a_km": 6786.68580391605,
      "e": 0.021354023384656563,
      "i_deg": 53.97936369881819,
      "RAAN_deg": 41.82046843261212,
      "phase_deg": 38.396370139950285
    },
    {
      "epoch": "2037-12-11T00:00:00Z",
      "a_km": 6786.66590614805,
      "e": 0.021354023384656563,
      "i_deg": 53.97936369881819,
      "RAAN_deg": 37.10098515161216,
      "phase_deg": 212.17443737789887
    },
    {
      "epoch": "2037-12-12T00:00:00Z",
      "a_km": 6786.646008380051,
      "e": 0.021354023384656563,
      "i_deg": 53.97936369881819,
      "RAAN_deg": 32.38145344081872,
      "phase_deg": 385.97579421202255
    },
    {
      "epoch": "2037-12-13T00:00:00Z",
      "a_km": 6786.626110612052,
      "e": 0.021354023384656563,
      "i_deg": 53.97936369881819,
      "RAAN_deg": 27.661873299592823,
      "phase_deg": 559.8004406423213
    },
    {
      "epoch": "2037-12-13T12:00:00Z",
      "a_km": 6786.616161728051,
      "e": 0.021354023384656563,
      "i_deg": 53.97936369881819,
      "RAAN_deg": 25.302065067365533,
      "phase_deg": 646.7214974560361
    },
    {
      "epoch": "2037-12-14T00:00:00Z",
      "a_km": 6786.606212844051,
      "e": 0.021354023384656563,
      "i_deg": 53.97936369881819,
      "RAAN_deg": 22.942244727290515,
      "phase_deg": 733.6483766687951
    }
  ],
  "burns": [
    {
      "epoch": "2037-12-09T18:00:00Z",
      "interval": 2,
      "dv_T_mps": -81.13476656318805,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K364-01",
    "Operator": "Operator K-364",
    "Regime": "LEO",
    "control_longitude_center_deg": -5.05105786905861,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 554.0083965076756,
    "control_altitude_upper_km": 560.0083965076756,
    "inclination_center_deg": 53.97936369881819,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2037-12-09T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 3.281943868709737,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 114.94894213094139
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 16432905964448175832,
  "natural_da_km_per_day": -0.019897768,
  "storm_multiplier": 3.281943868709737
}
```

## Item 21: TEST-LEO-ALT-0003-V3-INTENT

Gold: `{"label":"STATION_KEEPING","letter":"K"}`

Prompt-only reference: `{"label":"STATION_KEEPING","letter":"K"}`

Formulas: da=2*dv_T/(1000*n), n=sqrt(mu/a^3); di=(180/pi)*dv_N/v; dv_sigma=||gradient of sum(abs(dv))||*channel_sigma (shared-epoch covariance retained); tol=max(0.05*abs(dv),2.5*dv_sigma,quantization_floor); perigee=a*(1-e)-R. Correlated catalog ellipse: e=abs(a_fragment-parent_pinch_radius)/a_fragment+catalog_e_margin.

Displayed decision rule:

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

Simulation truth:

```json
{
  "tracking_rows": [
    {
      "epoch": "2038-01-08T00:00:00Z",
      "a_km": 6920.140561,
      "e": 5.25e-05,
      "i_deg": 47.518938,
      "RAAN_deg": 30.95295,
      "phase_deg": 9.552943
    },
    {
      "epoch": "2038-01-08T12:00:00Z",
      "a_km": 6920.041369,
      "e": 4.93e-05,
      "i_deg": 47.518989,
      "RAAN_deg": 28.42411,
      "phase_deg": 9.557147
    },
    {
      "epoch": "2038-01-09T00:00:00Z",
      "a_km": 6920.061729,
      "e": 5.14e-05,
      "i_deg": 47.518977,
      "RAAN_deg": 25.89459,
      "phase_deg": 9.569219
    },
    {
      "epoch": "2038-01-10T00:00:00Z",
      "a_km": 6919.975943,
      "e": 5.45e-05,
      "i_deg": 47.518977,
      "RAAN_deg": 20.83628,
      "phase_deg": 9.619736
    },
    {
      "epoch": "2038-01-11T00:00:00Z",
      "a_km": 6920.44326,
      "e": 0.0001168,
      "i_deg": 47.518919,
      "RAAN_deg": 15.77824,
      "phase_deg": 9.421338
    },
    {
      "epoch": "2038-01-12T00:00:00Z",
      "a_km": 6920.490316,
      "e": 0.0001183,
      "i_deg": 47.518978,
      "RAAN_deg": 10.72102,
      "phase_deg": 8.973873
    },
    {
      "epoch": "2038-01-12T12:00:00Z",
      "a_km": 6920.400891,
      "e": 0.0001187,
      "i_deg": 47.518981,
      "RAAN_deg": 8.19251,
      "phase_deg": 8.763749
    },
    {
      "epoch": "2038-01-13T00:00:00Z",
      "a_km": 6920.463544,
      "e": 0.0001172,
      "i_deg": 47.518978,
      "RAAN_deg": 5.66355,
      "phase_deg": 8.561805
    }
  ],
  "noiseless_rows": [
    {
      "epoch": "2038-01-08T00:00:00Z",
      "a_km": 6920.074802513938,
      "e": 5e-05,
      "i_deg": 47.51896910763468,
      "RAAN_deg": 30.95303258043619,
      "phase_deg": 9.553172488776159
    },
    {
      "epoch": "2038-01-08T12:00:00Z",
      "a_km": 6920.060776440938,
      "e": 5e-05,
      "i_deg": 47.51896910763468,
      "RAAN_deg": 28.423883476738844,
      "phase_deg": 9.557299119933594
    },
    {
      "epoch": "2038-01-09T00:00:00Z",
      "a_km": 6920.046750367937,
      "e": 5e-05,
      "i_deg": 47.51896910763468,
      "RAAN_deg": 25.89471643106826,
      "phase_deg": 9.5696790134059
    },
    {
      "epoch": "2038-01-10T00:00:00Z",
      "a_km": 6920.018698221937,
      "e": 5e-05,
      "i_deg": 47.51896910763468,
      "RAAN_deg": 20.836328513163014,
      "phase_deg": 9.619198587295124
    },
    {
      "epoch": "2038-01-11T00:00:00Z",
      "a_km": 6920.467989460654,
      "e": 0.00011898021133425443,
      "i_deg": 47.51896910763468,
      "RAAN_deg": 15.778479308306707,
      "phase_deg": 9.4208514397317
    },
    {
      "epoch": "2038-01-12T00:00:00Z",
      "a_km": 6920.439937314653,
      "e": 0.00011898021133425443,
      "i_deg": 47.51896910763468,
      "RAAN_deg": 10.72116883189469,
      "phase_deg": 8.97463757071563
    },
    {
      "epoch": "2038-01-12T12:00:00Z",
      "a_km": 6920.425911241653,
      "e": 0.00011898021133425443,
      "i_deg": 47.51896910763468,
      "RAAN_deg": 8.1924866874396,
      "phase_deg": 8.763910529679903
    },
    {
      "epoch": "2038-01-13T00:00:00Z",
      "a_km": 6920.411885168653,
      "e": 0.00011898021133425443,
      "i_deg": 47.51896910763468,
      "RAAN_deg": 5.663786605270395,
      "phase_deg": 8.561436750959045
    }
  ],
  "burns": [
    {
      "epoch": "2038-01-10T12:00:00Z",
      "interval": 4,
      "dv_T_mps": 0.2617641811033604,
      "dv_N_mps": 0.0,
      "u_deg": 0.0
    }
  ],
  "detections": [],
  "context": {
    "Object": "SAT-K367-01",
    "Operator": "Operator K-367",
    "Regime": "LEO",
    "control_longitude_center_deg": 9.553172488776159,
    "control_longitude_halfwidth_deg": 0.05,
    "control_altitude_lower_km": 538.9378025139385,
    "control_altitude_upper_km": 544.9378025139385,
    "inclination_center_deg": 47.51896910763468,
    "inclination_halfwidth_deg": 0.2,
    "corridor_margin_deg": 0.25,
    "corridor_status": "CLEAR",
    "proximity_km": 5,
    "Rendezvous authorization": "NONE",
    "Warning Pc": 0.0,
    "TCA": "2038-01-08T00:00:00Z",
    "miss_km": 0.0,
    "Geomagnetic density multiplier": 3.6031362087084915,
    "Registered secondary payloads": 0,
    "Deployment window": "NONE",
    "Protected shell occupancy": "NOMINAL",
    "target_angle_deg": 129.55317248877617
  },
  "noiseless_detections": [],
  "catalog_pinch_radius_km": null,
  "generation_seed": 16372129954876326866,
  "natural_da_km_per_day": -0.028052146,
  "storm_multiplier": 3.6031362087084915
}
```
