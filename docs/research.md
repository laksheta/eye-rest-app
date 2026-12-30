# Research & Clinical References

[Project overview](../README.md)

Eye Rest App uses a **two-tier break schedule** — short **microbreaks** (20 seconds every 20 minutes) paired with periodic **long breaks** (default 5 minutes every 3 cycles, or configurable to 15 minutes every 6 cycles) — based on optometry guidelines, workplace ergonomics standards, and clinical studies on **Digital Eye Strain (DES)** / **Computer Vision Syndrome (CVS)**.

## Why 20-20-20 alone isn't the whole picture

| Break layer | Recommended schedule | Primary source | Purpose |
| --- | --- | --- | --- |
| **Microbreak** (20-20-20 rule) | Every **20 min**, look **20 ft (~6 m) away** for **20 sec** | AOA, AAO | Relaxes the eye's **ciliary muscle** (the focusing muscle that stays contracted during close-up screen work) and prompts conscious blinking. |
| **Hourly reset** (default long break) | **5 min** every **60 min** (every 3 cycles) | OSHA, NIOSH | Lets you stand up, stretch, and recover from static posture and sustained near-focus without reducing productivity. |
| **Extended break** (optional preset) | **15 min** after every **2 hours** (every 6 cycles) | AOA | Gives the visual system and tear film a full reset during multi-hour computer sessions. |

### Key physiological takeaways

- **Blink-rate suppression:** Normal blink rate is ~15 blinks/minute, but staring at screens drops it by more than half (to ~5–7 blinks/minute), accelerating tear evaporation and causing dryness, burning, and blurred vision (AAO, AOA). Looking far away *and* blinking consciously during each 20-second pause helps re-lubricate the eye.
- **Clinical evidence & limits:** Clinical studies using software-based 20-20-20 reminders (such as the Aston University trial by Talens-Estarelles et al., 2023) found significant reductions in subjective digital eye strain and dry-eye symptoms plus improved **accommodative facility** (how quickly the eye shifts focus between near and far) while reminders were active. However, benefits fade quickly when the habit stops, and controlled lab studies show brief 20-second glances alone do not always eliminate fatigue during intense multi-hour sessions — which is why ergonomics guidelines pair microbreaks with longer macrobreaks.
- **Productivity impact:** NIOSH studies of computer operators showed that adding short 5-minute rest breaks throughout the day significantly reduced eye soreness, blurred vision, and upper-body discomfort *without* decreasing overall work output.

## Mapping to Eye Rest App settings

You can adjust the schedule in **Settings** (`%APPDATA%\EyeRestApp\config.json`):

- **Default (OSHA/NIOSH + 20-20-20):** `20 min` work, `20 sec` short break, `5 min` long break every `3` cycles (hourly).
- **AOA 2-hour preset:** `20 min` work, `20 sec` short break, `15 min` long break every `6` cycles (every 2 hours).
- **Pure 20-20-20:** Uncheck **Enable long breaks** to run only the repeating 20 min → 20 sec loop.

## References

1. **American Optometric Association (AOA)** — *Computer Vision Syndrome (Digital Eye Strain)*: 20-20-20 rule, blink guidance, and 15-minute rest after 2 hours of continuous screen use.  
   https://www.aoa.org/healthy-eyes/eye-and-vision-conditions/computer-vision-syndrome
2. **American Academy of Ophthalmology (AAO)** — *Computers, Digital Devices and Eye Strain*: 20-20-20 rule, blink-rate reduction during screen use, screen distance, and glare reduction.  
   https://www.aao.org/eye-health/tips-prevention/computer-usage
3. **OSHA (Occupational Safety and Health Administration)** — *Computer Workstations eTool*: 5-minute hourly breaks, micro-pauses, monitor height/distance, and glare control.  
   https://www.osha.gov/etools/computer-workstations
4. **NIOSH / CDC (National Institute for Occupational Safety and Health)** — *Ergonomics & Musculoskeletal Disorders* (Galinsky et al. VDT rest-break research showing reduced eye soreness and discomfort without loss of productivity).  
   https://www.cdc.gov/niosh/ergonomics/
5. **Talens-Estarelles, C., Cerviño, A., García-Lázaro, S., Fogelton, A., Sheppard, A., & Wolffsohn, J. S. (2023)** — *The effects of breaks on digital eye strain, dry eye and binocular vision: Testing the 20-20-20 rule*, *Contact Lens and Anterior Eye* (Aston University clinical study).  
   https://doi.org/10.1016/j.clae.2022.101744
