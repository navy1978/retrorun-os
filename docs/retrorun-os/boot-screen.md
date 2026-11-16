# Boot screen

RetroRun OS uses the supplied transparent RetroRun OS PNG, unchanged, in the
upper-left corner. On the RG351MP's 640×480 display the logo is 360×120 pixels,
with a 12-pixel top/left margin. Its aspect ratio is preserved. Alpha controls
the coverage of the white logo on black, so invisible RGB residue in the PNG
does not become coloured pixels on a framebuffer that ignores alpha.

The lower-left corner shows the same four diagnostics as the AmberELEC boot
screen: device, image target, version/revision and build date. These values come
from the running image. No boot delay is added.

On the first boot, while storage/setup is pending, only the preparation screen
is shown: no brief logo or diagnostic flash. Subsequent boots show the normal
logo and diagnostics. First-start titles/progress are white and details are
gray. The RG351MP kernel command line disables the initial VT cursor before
userspace starts; emergency/debug shells can still explicitly show a cursor.

The RG351MP uses its existing 20-pixel Terminus console font. Information starts
on row 21 and has no trailing newline, preventing the console from scrolling the
logo off the screen. Long metadata is bounded to the 64-column display.

The renderer change is selected only by the RetroRun OS distribution. Other
distributions retain their existing splash and diagnostic presentation. The
logo, renderer and early-boot script are included in the kernel's initramfs;
updating only the launcher does not change the boot screen.
