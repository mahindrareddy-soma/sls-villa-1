# R52 east chajja moved onto ground-floor roof slab

R52 east chajja change: owner asked for the continuous P04–P10 chajja to sit on top of the ground-floor roof slab (first-floor level +3.870 m), over the existing 3 in (76.2 mm) DPC, and to be anchored to columns P04, P08 and P10. Underside now +3.9462 m at the wall (previously +3.5225 m; rise 423.7 mm); top +4.0212 m. Length 7.217 m, 600 mm projection, 75 mm thickness, 1:50 outward fall, 30 mm root embed all retained. Nine indicative anchor objects added (kind `chajja-anchor`): per column one 200×150 plate with packing bridging the 23.2 mm root-to-column gap and two 16 mm studs 150 mm into the column. All sizes are visual assumptions, not designed. The DPC is not modelled; it only sets the level.

Vastu: same east shading already approved, only its height changes; no new exception identified. Traditional guidance is not scientific evidence.

Effects to review: the shade now sits about 1.06 m above ground-floor window heads (+2.886 m) and the pooja vent, so it shades them far less; the R54 east deck roof clearance below it grows to about 496 mm; it now reads as a ledge at the base of the first-floor east wall, below first-floor sills (+4.770 m). Engineering pending: 600 mm cantilever with only three discrete anchors over 7.2 m, slab-edge/DPC bearing and slip plane, flashing, drip, joints.

Validation: `python3 -m scripts.check_revision52`, `output/chajja-r52-on-slab-validation.json`. Backup `revisions/before-r52-chajja-on-slab`.

Model overlap check: only the intended root embed into first-floor east masonry/finish, the north-east corner wall at the P10 end, and anchor studs inside the columns; no window, glazing or slab overlap.
