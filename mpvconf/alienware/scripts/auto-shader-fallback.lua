local mp = require 'mp'

-- Configuration
local drop_threshold = 3       -- Accumulated frame drops required to trigger downgrade
local startup_grace_sec = 2.5  -- Grace period after loading a video or seeking
local check_interval = 0.5     -- Monitoring interval (seconds)

-- Internal state
local fallback_enabled = true
local current_tier = "full"    -- "full", "c4f16", "sgsr", "light", or "high_fps"
local last_reset_time = mp.get_time()
local baseline_drops = 0

-- Captured baseline settings from mpv.conf
local shaders_full = {}
-- NOTE: a Lua table constructor with "= nil" values creates no keys, so the
-- original base_props was empty and pairs() never iterated it. Use a name list.
local base_prop_names = { "fbo-format", "dither", "scale", "dscale", "cscale" }
local base_props = {}

-- Shader chains for fallback tiers
local shaders_c4f16 = {
    "~~/shaders/01_CfL_Prediction.glsl",
    "~~/shaders/02_ArtCNN_C4F16.glsl",
    "~~/shaders/03_SSimDownscaler.glsl"
}

local shaders_sgsr = {
    "~~/shaders/01_CfL_Prediction.glsl",
    "~~/shaders/02_SGSR.glsl"
}

local shaders_light = {
    "~~/shaders/01_CfL_Prediction.glsl"
}

local function is_high_fps()
    local container_fps = mp.get_property_number("container-fps", 24)
    local estimated_fps = mp.get_property_native("estimated-vf-fps")
    if type(estimated_fps) ~= "number" then
        estimated_fps = 24
    end
    local fps = math.max(container_fps or 24, estimated_fps)
    -- Hysteresis: enter high_fps at >=48, exit only below 46 to avoid tier flapping
    -- when the estimated FPS hovers around the threshold.
    if current_tier == "high_fps" then
        return fps >= 46
    end
    return fps >= 48
end

local function reset_drop_counter()
    last_reset_time = mp.get_time()
    baseline_drops = mp.get_property_number("frame-drop-count", 0)
end

local function capture_baseline_settings()
    local configured = mp.get_property_native("glsl-shaders")
    if type(configured) == "table" then
        shaders_full = configured
    else
        shaders_full = {
            "~~/shaders/01_CfL_Prediction.glsl",
            "~~/shaders/02_FSRCNNX_x2_16-0-4-1.glsl",
            "~~/shaders/03_SSimDownscaler.glsl"
        }
    end

    for _, prop in ipairs(base_prop_names) do
        base_props[prop] = mp.get_property(prop)
    end
end

local function restore_base_props()
    for prop, val in pairs(base_props) do
        if val ~= nil then
            mp.set_property(prop, val)
        end
    end
end

-- fbo-format only takes effect on the vo=gpu fallback; gpu-next ignores it.
local function apply_light_props()
    mp.set_property("fbo-format", "rgba16f")
    mp.set_property("dither", "fruit")
    mp.set_property("scale", "spline36")
    mp.set_property("dscale", "spline36")
    mp.set_property("cscale", "spline36")
end

local function apply_tier(tier, notify)
    if current_tier == tier then return end
    current_tier = tier

    if tier == "high_fps" or tier == "light" then
        mp.set_property_native("glsl-shaders", shaders_light)
        apply_light_props()
    elseif tier == "sgsr" then
        mp.set_property_native("glsl-shaders", shaders_sgsr)
        apply_light_props()
    elseif tier == "c4f16" then
        mp.set_property_native("glsl-shaders", shaders_c4f16)
        restore_base_props()
    else
        mp.set_property_native("glsl-shaders", shaders_full)
        restore_base_props()
    end

    reset_drop_counter()

    if notify then
        local labels = {
            full     = "Full Quality (mpv.conf)",
            c4f16    = "Tier 1: ArtCNN C4F16 (Frame drops)",
            sgsr     = "Tier 2: SGSR + Light Scaling (Frame drops)",
            light    = "Tier 3: CfL Only + Light Scaling (Heavy load)",
            high_fps = "High FPS Mode (≥48fps)"
        }
        mp.osd_message("Auto-Fallback: " .. (labels[tier] or tier), 3)
    end
end

local function restore_optimal_tier(notify)
    current_tier = nil
    if is_high_fps() then
        apply_tier("high_fps", notify)
    else
        apply_tier("full", notify)
    end
end

-- Capture active mpv.conf profile settings when a new file loads
mp.register_event("file-loaded", function()
    -- Only re-capture while no downgrade is active; otherwise the "baseline"
    -- would be a previous fallback tier (SGSR / CfL-only / light scaling).
    if current_tier == "full" or current_tier == nil then
        capture_baseline_settings()
    end
    restore_optimal_tier(false)
end)

-- React immediately if estimated FPS stabilizes at >= 48fps (or drops below it)
mp.observe_property("estimated-vf-fps", "number", function(_, fps)
    if type(fps) ~= "number" then return end
    if is_high_fps() then
        if current_tier ~= "high_fps" then
            apply_tier("high_fps", false)
        end
    elseif current_tier == "high_fps" then
        apply_tier("full", false)
    end
end)

-- Reset drop counter after seeking to prevent false positives
mp.register_event("seek", reset_drop_counter)

local function same_list(a, b)
    if #a ~= #b then return false end
    for i = 1, #a do
        if a[i] ~= b[i] then return false end
    end
    return true
end

-- Sync baseline when user manually switches shaders/profiles via input.conf
mp.register_script_message("shader-baseline-updated", function()
    if current_tier == "high_fps" then return end

    local live = mp.get_property_native("glsl-shaders")
    if type(live) ~= "table" then return end

    local tier_lists = { c4f16 = shaders_c4f16, sgsr = shaders_sgsr, light = shaders_light }
    local tier_list = tier_lists[current_tier]

    if tier_list then
        -- A fallback tier is active. The live state is the script's own downgrade,
        -- not the user's intent, so it must never become the new baseline.
        -- Purist toggles (empty list) and their restore (the tier's own list) are ignored.
        if #live == 0 or same_list(live, tier_list) then return end
        -- The user picked a chain manually: bring the real scalers/dither back first.
        restore_base_props()
    end

    current_tier = "full"
    capture_baseline_settings()
    reset_drop_counter()
end)

-- Manual keybind message to restore maximum quality (e.g., via input.conf)
mp.register_script_message("shader-fallback-reset", function()
    restore_optimal_tier(true)
end)

-- Manual keybind message to toggle monitoring on/off
mp.register_script_message("shader-fallback-toggle", function()
    fallback_enabled = not fallback_enabled
    reset_drop_counter()
    mp.osd_message("Auto-Fallback: " .. (fallback_enabled and "enabled" or "disabled"), 2)
end)

-- Periodic performance monitor
mp.add_periodic_timer(check_interval, function()
    if not fallback_enabled then return end

    -- Ignore frame drops during network buffering, pause, or minimum shader tiers
    if mp.get_property_bool("paused-for-cache", false) or mp.get_property_bool("pause", false) then
        reset_drop_counter()
        return
    end

    if current_tier == "high_fps" or current_tier == "light" then
        reset_drop_counter()
        return
    end

    if (mp.get_time() - last_reset_time) < startup_grace_sec then
        reset_drop_counter()
        return
    end

    local current_drops = mp.get_property_number("frame-drop-count", 0)
    if (current_drops - baseline_drops) >= drop_threshold then
        if current_tier == "full" then
            -- Re-read the live shader list so manual choices (Ctrl+Shift+1/2/3,
            -- profiles) are the baseline the fallback ladder starts from.
            capture_baseline_settings()

            -- Respect purist-reference (empty shader list) without injecting shaders
            if #shaders_full == 0 then
                reset_drop_counter()
                return
            end

            local has_fsrcnnx, has_c4f16, has_sgsr = false, false, false
            for _, s in ipairs(shaders_full) do
                if s:find("FSRCNNX", 1, true) then has_fsrcnnx = true end
                if s:find("C4F16", 1, true) then has_c4f16 = true end
                if s:find("SGSR", 1, true) then has_sgsr = true end
            end

            if has_sgsr then
                apply_tier("light", true)
            elseif has_fsrcnnx or has_c4f16 then
                apply_tier("sgsr", true)
            else
                apply_tier("c4f16", true)
            end
        elseif current_tier == "c4f16" then
            apply_tier("sgsr", true)
        elseif current_tier == "sgsr" then
            apply_tier("light", true)
        end
    end
end)
