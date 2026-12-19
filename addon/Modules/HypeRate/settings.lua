local Settings = {}
Settings.groups = {"title", "selection", "gameplay", "evaluation"}
Settings.width, Settings.height = 112, 30
Settings.defaultBannerHeight, Settings.defaultBannerInset = 44, 76

local function number(value, default, low, high)
    value = tonumber(value)
    if not value or value ~= value then return default end
    return math.max(low, math.min(high, value))
end

function Settings.normalize(raw)
    raw = type(raw) == "table" and raw or {}
    local id = type(raw.id) == "string" and raw.id or ""
    if #id > 64 or (id ~= "" and not id:match("^[A-Za-z0-9_-]+$")) then id = "" end
    local bannerHeight=raw.bannerHeight
    if raw.version==3 then
        -- Reflow the former three-row band once, preserving relative sizing.
        bannerHeight=number(bannerHeight,64,48,80)*44/64
    end
    local settings = {version=4, id=id, layouts={},
        display=raw.display=="compact" and "compact" or "banner",
        bannerHeight=number(bannerHeight,Settings.defaultBannerHeight,36,60),
        bannerInset=number(raw.bannerInset,Settings.defaultBannerInset,16,160)}
    -- v1 had one global corner position which covered the menu. Start the new
    -- contexts in automatic mode; keep the ID. The installer backs up v1 JSON.
    local layouts = type(raw.layouts)=="table" and raw.layouts or {}
    for _,group in ipairs(Settings.groups) do
        local layout = type(layouts[group])=="table" and layouts[group] or {}
        settings.layouts[group] = {custom=layout.custom==true,
            x=number(layout.x, 0.5, 0, 1), y=number(layout.y, 0.5, 0, 1),
            scale=number(layout.scale, 1, 0.6, 1.4)}
    end
    return settings
end

function Settings.bannerMetrics(settings,width)
    local inset=settings.bannerInset
    -- Keep the reading block separated from the right-hand graph, including
    -- tall bands on 4:3 screens. Indentation stays in screen coordinates.
    local scale=math.min(settings.bannerHeight/44,(width-inset-32)/548)
    return {scale=scale,inset=inset,readingX=inset/scale,
        graphX=width/scale-240,y=(settings.bannerHeight-44*scale)/2}
end

-- Keep the full screen width; fit the height below the dedicated top band.
function Settings.viewport(width, height, bannerHeight)
    return {scaleX=1,scaleY=(height-bannerHeight)/height,x=0,y=bannerHeight,
        width=width,height=height-bannerHeight}
end

function Settings.group(screen)
    if screen:match("^ScreenGameplay") then return "gameplay" end
    if screen:match("^ScreenEvaluation") then return "evaluation" end
    if screen:match("^ScreenSelectMusic") or screen:match("^ScreenSelectCourse") then return "selection" end
    return "title"
end

function Settings.resolve(settings, group, width, height, freeSide)
    local saved = settings.layouts[group]
    if saved.custom then return {custom=true,x=saved.x,y=saved.y,scale=saved.scale} end
    local x,y,scale = 8+Settings.width/2,16,1
    if group == "title" then
        y = 24
    elseif group == "gameplay" then
        -- Both corners can contain life bars. Use an unoccupied player's corner
        -- for single play; otherwise the gap below song BPM, above center stats.
        if freeSide == "right" then x = width-8-Settings.width/2
        elseif freeSide ~= "left" then x,y,scale = width/2,82,0.7 end
    elseif group == "selection" or group == "evaluation" then
        -- Simply Love's header is 32 units tall. Leave the centered clock and
        -- the ITG/menu-timer/pad area on the right untouched, including 4:3.
        local left, right = width/2+46, width-174
        scale = math.min(1, math.max(0.6, (right-left-8)/Settings.width))
        x = (left+right)/2
    end
    return {custom=false,x=x/width,y=y/height,scale=scale}
end

function Settings.read(path)
    if not FILEMAN:DoesFileExist(path) then return Settings.normalize() end
    local file = RageFileUtil.CreateRageFile()
    if not file:Open(path, 1) then file:destroy(); return Settings.normalize() end
    local contents = file:ReadBytes(4096)
    file:Close(); file:destroy()
    local ok, raw = pcall(JsonDecode, contents)
    return Settings.normalize(ok and raw or nil)
end

function Settings.write(path, settings)
    local file = RageFileUtil.CreateRageFile()
    if not file:Open(path, 2) then file:destroy(); return false end
    local written = file:Write(JsonEncode(Settings.normalize(settings)))
    file:Flush()
    local error = file:GetError()
    file:Close(); file:destroy()
    return written >= 0 and error == ""
end

-- Store screen-relative centers. Clamp the complete compact badge to the image.
function Settings.position(layout, width, height)
    local hw, hh, margin = Settings.width*layout.scale/2, Settings.height*layout.scale/2, 1
    return math.max(margin+hw, math.min(width-margin-hw, layout.x*width)),
        math.max(margin+hh, math.min(height-margin-hh, layout.y*height))
end

return Settings
