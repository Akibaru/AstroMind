# AstroMind-TAES Real-World Public TLE Validation Set
- Cases: **10** independent real historical orbital/catalog events (100% anonymized in prompts to prevent memorization)
- Total items: **20** (`intent`: 10, `param`: 8, `risk`: 2)
- Prompt-only Physics Oracle match: **100%** across all items

| Case ID | Real Source (Masked in Prompt) | Regime / Type | Expected Intent | Oracle Param Reference |
|---|---|---|---|---|
| `REAL-01-GEO-RELOC` | Fengyun-2E (NORAD 33463) | GEO | `RELOCATION` | det=True, int=2, dir=T+, dv=3.70 m/s |
| `REAL-02-GEO-PLANE` | Fengyun-2F (NORAD 38049) | GEO | `PLANE_CHANGE` | det=True, int=5, dir=N-, dv=105.70 m/s |
| `REAL-03-GEO-SK` | Fengyun-2F (NORAD 38049) | GEO | `STATION_KEEPING` | det=True, int=5, dir=T-, dv=0.32 m/s |
| `REAL-04-GEO-QUIET` | Fengyun-2F (NORAD 38049) | GEO | `NO_MANEUVER` | det=False |
| `REAL-05-LEO-RAISE` | Sentinel-6A (NORAD 46984) | LEO | `ORBIT_RAISING` | det=True, int=3, dir=T+, dv=10.54 m/s |
| `REAL-06-LEO-PLANE` | Sentinel-3A (NORAD 41335) | LEO | `PLANE_CHANGE` | det=True, int=4, dir=N+, dv=2.05 m/s |
| `REAL-07-LEO-QUIET` | Jason-2 (NORAD 33105) | LEO | `NO_MANEUVER` | det=False |
| `REAL-08-LEO-RAISE2` | CryoSat-2 (NORAD 36508) | LEO | `ORBIT_RAISING` | det=True, int=4, dir=T+, dv=0.58 m/s |
| `REAL-09-FRAG-IR33` | Iridium 33 collision fragmentation cloud (CelesTrak GP catalog) | LEO / SSN Catalog | `FRAGMENTATION` | spread=5.9295 min |
| `REAL-10-FRAG-C2251` | Cosmos 2251 collision fragmentation cloud (CelesTrak GP catalog) | LEO / SSN Catalog | `FRAGMENTATION` | spread=10.0631 min |
