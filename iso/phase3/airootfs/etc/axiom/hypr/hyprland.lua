-- Axiom lean session compositor config: Hyprland (ADR-029, ADR-042).
--
-- Zero animations, zero blur, zero shadows, rounding=0, VFR enabled,
-- cursor.sync_gsettings_theme=false (prevents gvfsd/dconf D-Bus activation),
-- and Xwayland opt-in (set AXIOM_XWAYLAND=1 to enable).
-- Desktop shell: waybar + fuzzel + mako + swaybg via /usr/local/bin/axiom-shell.
-- Keybinds mirror /etc/axiom/labwc/rc.xml (fallback compositor).

local launcher = "fuzzel --config /etc/axiom/fuzzel/fuzzel.ini"
local screenshot = [[sh -c 'mkdir -p "$HOME/Pictures" && f="$HOME/Pictures/screenshot-$(date +%Y%m%d-%H%M%S).png" && grim -g "$(slurp)" "$f" && wl-copy < "$f" && notify-send "Screenshot saved" "$f"']]

hl.monitor({ output = "", mode = "preferred", position = "auto", scale = 1 })

-- Started once the compositor is up (labwc equivalent: /etc/axiom/labwc/autostart).
hl.on("hyprland.start", function()
    hl.exec_cmd("exec /usr/local/bin/axiom-shell >/dev/null 2>&1")
    -- Idle lock and lock before suspend (swaylock via hypridle).
    hl.exec_cmd("exec hypridle -c /etc/axiom/hypridle.conf >/dev/null 2>&1")
    -- Removable media automount is opt-in (enable with ~/.config/axiom/automount or AXIOM_AUTOMOUNT=1).
    hl.exec_cmd([[sh -c 'if [ "${AXIOM_AUTOMOUNT:-0}" = 1 ] || [ -f "$HOME/.config/axiom/automount" ]; then exec udiskie --no-tray >/dev/null 2>&1; fi']])
end)

hl.config({
    general = {
        gaps_in = 2,
        gaps_out = 4,
        border_size = 1,
        col = {
            active_border = "rgba(ffb348ff)",
            inactive_border = "rgba(2a3a40ff)",
        },
        resize_on_border = true,
        allow_tearing = false,
        layout = "dwindle",
    },
    decoration = {
        rounding = 0,
        shadow = { enabled = false },
        blur = { enabled = false },
        dim_inactive = false,
    },
    animations = {
        enabled = false,
    },
    misc = {
        -- Variable Frame Rate: only render when screen contents change.
        vfr = true,
        -- Avoid fullscreen VRR blanking on Intel/AMD iGPUs.
        vrr = 0,
        force_default_wallpaper = 0,
        disable_hyprland_logo = true,
        disable_splash_rendering = true,
        background_color = "rgb(111518)",
        focus_on_activate = true,
        initial_workspace_tracking = 0,
    },
    cursor = {
        hide_on_key_press = true,
        -- Skip GSettings cursor sync, which otherwise D-Bus-activates gvfsd,
        -- gvfsd-fuse and dconf-service at Hyprland startup (harvested from Omarchy).
        sync_gsettings_theme = false,
    },
    xwayland = {
        -- Disabled by default (~83 MB PSS saved); opt in with AXIOM_XWAYLAND=1.
        enabled = os.getenv("AXIOM_XWAYLAND") == "1",
    },
    input = {
        -- Empty layout and options: xkbcommon falls back to XKB_DEFAULT_LAYOUT
        -- and XKB_DEFAULT_OPTIONS, which axiom-session exports from Settings.
        kb_layout = "",
        kb_options = "",
        repeat_rate = 35,
        repeat_delay = 250,
        follow_mouse = 2, -- click to focus, as under labwc
    },
})

-- Four fixed workspaces, as under labwc.
for i = 1, 4 do
    hl.workspace_rule({ workspace = tostring(i), persistent = true })
end

-- applications
hl.bind("SUPER + Return", hl.dsp.exec_cmd("axiom-terminal"))
hl.bind("SUPER + SHIFT + Return", hl.dsp.exec_cmd("firefox"))

-- lean desktop surfaces (fuzzel launcher, mako notifications, fuzzel power menu)
hl.bind("SUPER + D", hl.dsp.exec_cmd(launcher))
hl.bind("SUPER + SPACE", hl.dsp.exec_cmd(launcher))
hl.bind("SUPER + N", hl.dsp.exec_cmd("makoctl restore"))
hl.bind("SUPER + SHIFT + N", hl.dsp.exec_cmd("makoctl dismiss -a"))
hl.bind("SUPER + SHIFT + E", hl.dsp.exec_cmd("axiom-power-menu"))

-- media keys (native WirePlumber + brightnessctl, no shell IPC)
hl.bind("XF86AudioRaiseVolume", hl.dsp.exec_cmd("sh -c 'wpctl set-volume -l 1.0 @DEFAULT_AUDIO_SINK@ 5%+; pkill -RTMIN+8 waybar'"), { repeating = true, locked = true })
hl.bind("XF86AudioLowerVolume", hl.dsp.exec_cmd("sh -c 'wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%-; pkill -RTMIN+8 waybar'"), { repeating = true, locked = true })
hl.bind("XF86AudioMute", hl.dsp.exec_cmd("sh -c 'wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle; pkill -RTMIN+8 waybar'"), { locked = true })
hl.bind("XF86MonBrightnessUp", hl.dsp.exec_cmd("brightnessctl set 10%+"), { repeating = true, locked = true })
hl.bind("XF86MonBrightnessDown", hl.dsp.exec_cmd("brightnessctl set 10%-"), { repeating = true, locked = true })

-- screenshot (region to file + clipboard via grim/slurp/wl-copy)
hl.bind("Print", hl.dsp.exec_cmd(screenshot))
hl.bind("SUPER + SHIFT + S", hl.dsp.exec_cmd(screenshot))

-- windows
hl.bind("SUPER + Q", hl.dsp.window.close())
hl.bind("SUPER + W", hl.dsp.window.close())
hl.bind("ALT + F4", hl.dsp.window.close())
hl.bind("SUPER + M", hl.dsp.window.fullscreen({ mode = "maximized" }))
hl.bind("SUPER + ALT + Up", hl.dsp.window.fullscreen({ mode = "maximized" }))
hl.bind("SUPER + F", hl.dsp.window.fullscreen({ mode = "fullscreen" }))
-- Hyprland has no minimize. SUPER+H parks the window on a hidden workspace;
-- SUPER+SHIFT+H shows that workspace.
hl.bind("SUPER + H", hl.dsp.window.move({ workspace = "special:minimized", follow = false }))
hl.bind("SUPER + SHIFT + H", hl.dsp.workspace.toggle_special("minimized"))
-- Alt+Tab cycles windows natively without a QML overlay.
hl.bind("ALT + Tab", hl.dsp.focus({ direction = "next" }))
hl.bind("ALT + SHIFT + Tab", hl.dsp.focus({ direction = "prev" }))
-- Move/resize by mouse with SUPER key.
hl.bind("SUPER + mouse:272", hl.dsp.window.drag(), { mouse = true })
hl.bind("SUPER + mouse:273", hl.dsp.window.resize(), { mouse = true })

-- Snap a floating window to a screen half, below the 28 px waybar.
local function snap(right)
    return function()
        local m = hl.get_active_monitor()
        if not m then return end
        local w = math.floor(m.width / 2)
        hl.dispatch(hl.dsp.window.resize({ x = w, y = math.floor(m.height - 32) }))
        hl.dispatch(hl.dsp.window.move({ x = m.x + (right and w or 0), y = m.y + 30 }))
    end
end
hl.bind("SUPER + ALT + Left", snap(false))
hl.bind("SUPER + ALT + Right", snap(true))
hl.bind("SUPER + ALT + Down", hl.dsp.window.center())

-- Focus and workspace keys.
hl.bind("SUPER + Left", hl.dsp.focus({ direction = "l" }))
hl.bind("SUPER + Right", hl.dsp.focus({ direction = "r" }))
hl.bind("SUPER + Up", hl.dsp.focus({ direction = "u" }))
hl.bind("SUPER + Down", hl.dsp.focus({ direction = "d" }))
hl.bind("SUPER + TAB", hl.dsp.focus({ workspace = "e+1" }))
hl.bind("SUPER + SHIFT + TAB", hl.dsp.focus({ workspace = "e-1" }))

-- workspaces
for i = 1, 4 do
    hl.bind("SUPER + " .. i, hl.dsp.focus({ workspace = i }))
    hl.bind("SUPER + SHIFT + " .. i, hl.dsp.window.move({ workspace = i, follow = false }))
end
