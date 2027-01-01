#define COLOR(hex) { ((hex >> 24) & 0xFF) / 255.0f, ((hex >> 16) & 0xFF) / 255.0f, \
	((hex >> 8) & 0xFF) / 255.0f, (hex & 0xFF) / 255.0f }

static const int sloppyfocus = 1;
static const int bypass_surface_visibility = 0;
static const unsigned int borderpx = 1;
static const unsigned int snap = 30;
static const float rootcolor[] = COLOR(0x000000ff);
static const float bordercolor[] = COLOR(0x333333ff);
static const float focuscolor[] = COLOR(0xffffffff);
static const float urgentcolor[] = COLOR(0xffffffff);
static const float fullscreen_bg[] = {0.0f, 0.0f, 0.0f, 1.0f};

#define TAGCOUNT (9)

static int log_level = WLR_ERROR;

/* app_id, title, tags, isfloating, monitor */
static const Rule rules[] = {
	{ NULL, "Picture-in-Picture", 0, 1, -1 },
	{ NULL, "Picture in picture", 0, 1, -1 },
	{ "Signal", NULL, 0, 1, -1 },
	{ "com.github.rafostar.Clapper", NULL, 0, 1, -1 },
	{ "app.drey.Warp", NULL, 0, 1, -1 },
	{ "net.davidotek.pupgui2", NULL, 0, 1, -1 },
	{ "yad", NULL, 0, 1, -1 },
	{ "eog", NULL, 0, 1, -1 },
	{ "io.github.alainm23.planify", NULL, 0, 1, -1 },
	{ "io.gitlab.theevilskeleton.Upscaler", NULL, 0, 1, -1 },
	{ "com.github.unrud.VideoDownloader", NULL, 0, 1, -1 },
	{ "io.gitlab.adhami3310.Impression", NULL, 0, 1, -1 },
	{ "io.missioncenter.MissionCenter", NULL, 0, 1, -1 },
	{ "org.pulseaudio.pavucontrol", NULL, 0, 1, -1 },
};

static const Layout layouts[] = {
	{ "[]=", tile },
	{ "[M]", monocle },
};

static const MonitorRule monrules[] = {
	{ "HDMI-A-1", 0.55f, 1, 2, &layouts[0], WL_OUTPUT_TRANSFORM_NORMAL, -1, -1 },
	{ NULL, 0.55f, 1, 1, &layouts[0], WL_OUTPUT_TRANSFORM_NORMAL, -1, -1 },
};

static const struct xkb_rule_names xkb_rules = {
	.layout = "us",
	.options = "caps:none",
};

static const int repeat_rate = 25;
static const int repeat_delay = 600;

static const int tap_to_click = 1;
static const int tap_and_drag = 1;
static const int drag_lock = 1;
static const int natural_scrolling = 0;
static const int disable_while_typing = 1;
static const int left_handed = 0;
static const int middle_button_emulation = 0;
static const enum libinput_config_scroll_method scroll_method = LIBINPUT_CONFIG_SCROLL_2FG;
static const enum libinput_config_click_method click_method = LIBINPUT_CONFIG_CLICK_METHOD_BUTTON_AREAS;
static const uint32_t send_events_mode = LIBINPUT_CONFIG_SEND_EVENTS_ENABLED;
/* adaptive on touchpads, flat on mice. uses `device` from createpointer() */
#define accel_profile (libinput_device_config_tap_get_finger_count(device) \
	? LIBINPUT_CONFIG_ACCEL_PROFILE_ADAPTIVE : LIBINPUT_CONFIG_ACCEL_PROFILE_FLAT)
static const double accel_speed = 0.0;
static const enum libinput_config_tap_button_map button_map = LIBINPUT_CONFIG_TAP_MAP_LRM;

#define MODKEY WLR_MODIFIER_LOGO
#define ALT WLR_MODIFIER_ALT
#define CTRL WLR_MODIFIER_CTRL
#define SHIFT WLR_MODIFIER_SHIFT

/* move window to tag and follow it */
static void
tagview(const Arg *arg)
{
	Client *sel = focustop(selmon);
	if (!sel || (arg->ui & TAGMASK) == 0)
		return;

	sel->tags = arg->ui & TAGMASK;
	wl_list_remove(&sel->flink);
	wl_list_insert(&fstack, &sel->flink);
	if ((arg->ui & TAGMASK) == selmon->tagset[selmon->seltags])
		printstatus();
	else
		view(arg);
}

#define TAGKEYS(KEY,TAG) \
	{ MODKEY, KEY, view, {.ui = 1 << TAG} }, \
	{ MODKEY|SHIFT, KEY, tagview, {.ui = 1 << TAG} }, \
	{ MODKEY|ALT, KEY, tag, {.ui = 1 << TAG} }

#define SHCMD(cmd) { .v = (const char*[]){ "/bin/sh", "-c", cmd, NULL } }
#define SCRIPT(cmd) SHCMD("exec ~/.config/dwl/scripts/" cmd)

static const Key keys[] = {
	{ MODKEY, XKB_KEY_space, spawn, SHCMD("exec fuzzel") },
	{ MODKEY, XKB_KEY_a, spawn, SHCMD("exec fuzzel") },
	{ MODKEY, XKB_KEY_t, spawn, SHCMD("exec foot") },
	{ MODKEY, XKB_KEY_e, spawn, SHCMD("exec dolphin") },
	{ MODKEY, XKB_KEY_c, spawn, SHCMD("exec foot -e nvim") },
	{ MODKEY, XKB_KEY_f, spawn, SHCMD("exec zen-browser") },
	{ MODKEY|SHIFT, XKB_KEY_w, spawn, SHCMD("exec matuwall") },

	{ MODKEY, XKB_KEY_q, killclient, {0} },
	{ ALT, XKB_KEY_F4, killclient, {0} },
	{ MODKEY, XKB_KEY_Return, togglefullscreen, {0} },
	{ MODKEY, XKB_KEY_w, togglefloating, {0} },
	{ MODKEY, XKB_KEY_n, setlayout, {0} },
	{ MODKEY, XKB_KEY_Tab, view, {0} },

	/* no directional focus in dwl, arrows walk the stack */
	{ MODKEY, XKB_KEY_Left, focusstack, {.i = -1} },
	{ MODKEY, XKB_KEY_Up, focusstack, {.i = -1} },
	{ MODKEY, XKB_KEY_Right, focusstack, {.i = +1} },
	{ MODKEY, XKB_KEY_Down, focusstack, {.i = +1} },
	{ MODKEY|SHIFT, XKB_KEY_Return, zoom, {0} },
	{ CTRL|ALT, XKB_KEY_Left, setmfact, {.f = -0.05f} },
	{ CTRL|ALT, XKB_KEY_Right, setmfact, {.f = +0.05f} },

	{ ALT|SHIFT, XKB_KEY_Left, focusmon, {.i = WLR_DIRECTION_LEFT} },
	{ ALT|SHIFT, XKB_KEY_Right, focusmon, {.i = WLR_DIRECTION_RIGHT} },
	{ MODKEY|ALT, XKB_KEY_Left, tagmon, {.i = WLR_DIRECTION_LEFT} },
	{ MODKEY|ALT, XKB_KEY_Right, tagmon, {.i = WLR_DIRECTION_RIGHT} },

	{ MODKEY, XKB_KEY_v, spawn, SCRIPT("clipboard-notify.sh") },
	{ MODKEY, XKB_KEY_period, spawn, SCRIPT("emoji-picker.sh") },
	{ MODKEY, XKB_KEY_i, spawn, SHCMD("exec networkmanager_dmenu") },
	{ MODKEY, XKB_KEY_l, spawn, SCRIPT("power-menu.sh") },
	{ MODKEY, XKB_KEY_r, spawn, SCRIPT("rotate-monitor.sh") },
	{ 0, XKB_KEY_F11, spawn, SCRIPT("volume-notify.sh down") },
	{ 0, XKB_KEY_F12, spawn, SCRIPT("volume-notify.sh up") },
	{ 0, XKB_KEY_XF86AudioMute, spawn, SCRIPT("volume-notify.sh mute") },
	{ 0, XKB_KEY_XF86AudioLowerVolume, spawn, SCRIPT("volume-notify.sh down") },
	{ 0, XKB_KEY_XF86AudioRaiseVolume, spawn, SCRIPT("volume-notify.sh up") },
	{ 0, XKB_KEY_XF86AudioMicMute, spawn, SCRIPT("mic-notify.sh") },
	{ 0, XKB_KEY_XF86MonBrightnessUp, spawn, SCRIPT("brightness-notify.sh up") },
	{ 0, XKB_KEY_XF86MonBrightnessDown, spawn, SCRIPT("brightness-notify.sh down") },

	{ MODKEY|SHIFT, XKB_KEY_p, spawn, SHCMD("exec hyprpicker -an") },
	{ MODKEY, XKB_KEY_p, spawn, SHCMD("g=$(slurp -d) && [ -n \"$g\" ] && grim -g \"$g\" -t ppm - | satty --filename -") },
	{ MODKEY|ALT, XKB_KEY_p, spawn, SHCMD("grim -c -t ppm - | satty --filename -") },
	{ 0, XKB_KEY_Print, spawn, SHCMD("grim -t ppm - | satty --filename -") },

	TAGKEYS(XKB_KEY_1, 0),
	TAGKEYS(XKB_KEY_2, 1),
	TAGKEYS(XKB_KEY_3, 2),
	TAGKEYS(XKB_KEY_4, 3),
	TAGKEYS(XKB_KEY_5, 4),
	TAGKEYS(XKB_KEY_6, 5),
	TAGKEYS(XKB_KEY_7, 6),
	TAGKEYS(XKB_KEY_8, 7),
	TAGKEYS(XKB_KEY_9, 8),

	{ CTRL|ALT, XKB_KEY_BackSpace, quit, {0} },
#define CHVT(n) { CTRL|ALT, XKB_KEY_F##n, chvt, {.ui = (n)} }
	CHVT(1), CHVT(2), CHVT(3), CHVT(4), CHVT(5), CHVT(6),
	CHVT(7), CHVT(8), CHVT(9), CHVT(10), CHVT(11), CHVT(12),
};

static const Button buttons[] = {
	{ MODKEY, BTN_LEFT, moveresize, {.ui = CurMove} },
	{ MODKEY, BTN_RIGHT, moveresize, {.ui = CurResize} },
};

static const Axis axes[] = {
	{ MODKEY, AxisUp, focusstack, {.i = -1} },
	{ MODKEY, AxisDown, focusstack, {.i = +1} },
};
