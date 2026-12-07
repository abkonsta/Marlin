import re, sys, pathlib
root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
adv = root/"Marlin/Configuration_adv.h"; fans = root/"Marlin/src/module/fans.h"
a = adv.read_text(); f = fans.read_text()
if "FAN_FLOOR_PWM" in a or "FAN_FLOOR_PWM" in f: sys.exit("Already patched - nothing done.")
a, n1 = re.subn(r'^\s*/*\s*#define\s+FAN_KICKSTART_TIME\b.*$', '#define FAN_KICKSTART_TIME  500  // (ms)', a, count=1, flags=re.M)
a, n2 = re.subn(r'^\s*/*\s*#define\s+FAN_KICKSTART_POWER\b.*$', '#define FAN_KICKSTART_POWER 180  // 64-255\n#define FAN_CUTOFF_PWM       26  // custom: below ~10% = off\n#define FAN_FLOOR_PWM        51  // custom: 10-20% -> 20%', a, count=1, flags=re.M)
f, n3 = re.subn(r'if \(target > FAN_OFF_PWM\) \{', 'if (pwm(target) > FAN_OFF_PWM) {', f, count=1)
f, n4 = re.subn(r'^(\s*)return target \?: FAN_OFF_PWM;$',
  lambda m: (f"{m[1]}#ifdef FAN_FLOOR_PWM\n{m[1]}  if (target < FAN_CUTOFF_PWM) return FAN_OFF_PWM;\n"
             f"{m[1]}  return _MAX(target, uint8_t(FAN_FLOOR_PWM));\n{m[1]}#else\n{m[1]}  return target ?: FAN_OFF_PWM;\n{m[1]}#endif"),
  f, count=1, flags=re.M)
if (n1, n2, n3, n4) != (1, 1, 1, 1): sys.exit(f"Pattern not found {n1,n2,n3,n4} - nothing written.")
adv.with_suffix(".h.bak").write_text(adv.read_text()); fans.with_suffix(".h.bak").write_text(fans.read_text())
adv.write_text(a); fans.write_text(f); print("Patched OK (backups: *.h.bak)")
