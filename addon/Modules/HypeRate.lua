-- HypeRate for Simply Love / ITGmania 1.3+. No globals or theme patches.
local root = THEME:GetCurrentThemeDirectory() .. "Modules/HypeRate/"
local Client = assert(loadfile(root .. "client.lua"))()
local Settings = assert(loadfile(root .. "settings.lua"))()
local History = assert(loadfile(root .. "history.lua"))()
local Viewport = assert(loadfile(root .. "viewport.lua"))()
local config = assert(loadfile(root .. "config.lua"))()
local path = "/Save/HypeRate.json"
local settings = Settings.read(path)
local german = THEME:GetCurLanguage() == "de"
local function text(de, en) return german and de or en end
local pink, white = {1, 0.24, 0.49, 1}, {0.94, 0.96, 1, 1}
local green, amber, gray = {0.35, 0.92, 0.68, 1}, {1, 0.74, 0.3, 1}, {0.64, 0.7, 0.78, 1}
local labels = {
    setup=text("ID eingeben · F8", "Enter ID · F8"),
    connecting=text("Verbinde...", "Connecting..."),
    joining=text("Anmeldung...", "Joining..."),
    waiting=text("Warte auf Puls", "Waiting for pulse"),
    live="Live", stale=text("Kein aktueller Puls", "No recent pulse"),
    offline=text("Offline · Verbinde neu", "Offline · Retrying"),
    rejected=text("Zugriff abgelehnt", "Access rejected"),
    blocked=text("Host nicht freigegeben", "Host not allowed"),
}
local menus = {ScreenTitleMenu=true, ScreenTitleJoin=true, ScreenSelectMusic=true,
    ScreenSelectMusicCasual=true, ScreenSelectCourse=true, ScreenSelectCourseNonstop=true,
    ScreenEvaluationStage=true, ScreenEvaluationNonstop=true, ScreenEvaluationSummary=true,
    ScreenEvaluationSummarySet=true}
local screens = {}
for name in pairs(menus) do screens[name] = true end
screens.ScreenGameplay, screens.ScreenGameplayShared = true, true

local client = Client.new{
    apiKey=config.apiKey, host=config.host, staleAfter=config.staleAfter,
    now=GetTimeSinceStart, encode=JsonEncode, decode=JsonDecode,
    encodeURL=function(value) return NETWORK:UrlEncode(value) end,
    allowed=function(url) return NETWORK and NETWORK:IsUrlAllowed(url) end,
    connect=function(args) return NETWORK:WebSocket(args) end,
}
client:setID(settings.id)
local editing, original, stopped = false, nil, false
local redirected, editingScreen, editingGroup
local controller, currentName
local views = {}
local history, historyID, lastReading = History.new(), settings.id, nil

local function copy(t)
    local result = {}; for k,v in pairs(t) do result[k]=type(v)=="table" and copy(v) or v end; return result
end

local groupNames = {title=text("Hauptmenü", "Main menu"), selection=text("Song-/Kursauswahl", "Song/course selection"),
    gameplay="Gameplay", evaluation=text("Ergebnis", "Evaluation")}

local function gameplayFreeSide()
    if not GAMESTATE then return nil end
    local players, style = GAMESTATE:GetHumanPlayers(), GAMESTATE:GetCurrentStyle()
    if #players == 1 and style and style:GetStyleType() == "StyleType_OnePlayerOneSide" then
        return players[1] == PLAYER_1 and "right" or "left"
    end
    return nil
end

local function save()
    if Settings.write(path, settings) then return true end
    SCREENMAN:SystemMessage(text("HypeRate: Einstellungen konnten nicht gespeichert werden.",
        "HypeRate: Could not save settings."))
    return false
end

local function systemViewport(geometry)
    -- Credits/avatars live in ScreenSystemLayer, outside the active screen.
    -- Fit those native siblings too; exclude every wrapper containing our HUD.
    local host=controller and controller:GetParent()
    local wrapper=host and host:GetParent()
    local layer=wrapper and wrapper:GetParent()
    if not layer then return end
    local function fit(child)
        for _,view in pairs(views) do if view:GetParent()==child then return end end
        Viewport.apply(child,geometry)
    end
    for _,entry in pairs(layer:GetChildren()) do
        -- ITGmania groups actors with duplicate names into an array.
        if type(entry)=="table" and #entry>0 then
            for _,child in ipairs(entry) do fit(child) end
        else fit(entry) end
    end
end

local function render()
    local now = GetTimeSinceStart()
    if historyID~=settings.id then history:clear();historyID=settings.id;lastReading=nil end
    if client.lastReading and client.lastReading~=lastReading then
        history:add(client.bpm,client.lastReading);lastReading=client.lastReading
    end
    local _,delta = history:view(now)
    local bannerMode=settings.display=="banner"
    local geometry=Settings.viewport(SCREEN_WIDTH,SCREEN_HEIGHT,settings.bannerHeight)
    local top=SCREENMAN:GetTopScreen()
    local fitted=top and bannerMode and screens[top:GetName()] and not stopped and geometry or nil
    if top then Viewport.apply(top,fitted) end
    systemViewport(fitted)
    local status = labels[client.status] or labels.offline
    local tint = client.status == "live" and green or
        ((client.status == "offline" or client.status == "blocked" or client.status == "rejected") and pink or amber)
    for name, view in pairs(views) do
      if name==currentName then
        local compact,banner=view:GetChild("Compact"),view:GetChild("Banner")
        compact:visible(not bannerMode);banner:visible(bannerMode)
        local group = editing and name == currentName and editingGroup or Settings.group(name)
        local layout = Settings.resolve(settings, group, SCREEN_WIDTH, SCREEN_HEIGHT, gameplayFreeSide())
        local x,y = Settings.position(layout, SCREEN_WIDTH, SCREEN_HEIGHT)
        compact:xy(x,y):zoom(layout.scale)
        compact:GetChild("Value"):settext(client.bpm and tostring(client.bpm) or "--")
        compact:GetChild("Status"):settext(status):diffuse(tint)
        compact:GetChild("Dot"):diffuse(tint)
        compact:GetChild("Accent"):diffuse(editing and green or pink)
        compact:GetChild("Hint"):visible(Settings.group(name)=="title" and not editing)
        -- Pulse is cosmetic; readings and freshness always use the wall clock.
        local pulse = client.bpm and (1 + 0.12 * math.max(0,
            math.sin(GetTimeSinceStart() * client.bpm / 60 * math.pi * 2)) ^ 8) or 1
        compact:GetChild("Heart"):zoom(pulse*0.55):diffuse(client.bpm and pink or gray)
        if bannerMode then
            local h=settings.bannerHeight
            local metrics=Settings.bannerMetrics(settings,SCREEN_WIDTH)
            local content=banner:GetChild("Content"):zoom(metrics.scale):y(metrics.y)
            local reading=content:GetChild("Readings"):x(metrics.readingX)
            banner:GetChild("Background"):xy(SCREEN_CENTER_X,h/2):setsize(SCREEN_WIDTH,h)
            banner:GetChild("Accent"):xy(SCREEN_CENTER_X,h-1):setsize(SCREEN_WIDTH,2):diffuse(editing and green or pink)
            local value=reading:GetChild("Value"):settext(client.bpm and tostring(client.bpm) or "--")
            reading:GetChild("Unit"):x(28+value:GetZoomedWidth()+6)
            reading:GetChild("Heart"):zoom(pulse*0.8):diffuse(client.bpm and pink or gray)
            reading:GetChild("Status"):settext(status):diffuse(tint)
            reading:GetChild("Dot"):diffuse(tint)
            reading:GetChild("Delta"):settext(client.status=="live" and delta and string.format("%+d BPM / 30 S",delta)
                or client.status=="live" and text("SAMMELT 30 S","COLLECTING 30 S") or "-- / 30 S")
            -- Keep the graph at the right edge even when band height changes.
            local graph=content:GetChild("Graph"):x(metrics.graphX)
            local vertices,low,high=history:vertices(now,224,16,pink)
            graph:GetChild("Line"):SetNumVertices(#vertices):SetVertices(vertices)
            graph:GetChild("Range"):settext(low and (low.." - "..high.." BPM") or "--")
            graph:GetChild("Hint"):visible(Settings.group(name)=="title" and not editing)
            graph:GetChild("Range"):visible(Settings.group(name)~="title" or editing)
        end
        view:GetChild("LayoutHelp"):visible(editing):xy(SCREEN_CENTER_X,SCREEN_CENTER_Y)
        if editing then
            local help=bannerMode and text("Links/Rechts: Einzug   +/-: Höhe   B: Kompaktanzeige\nR: Standard   Enter/F9: Speichern   Esc: Abbrechen",
                "Left/Right: Indent   +/-: Height   B: Compact display\nR: Default   Enter/F9: Save   Esc: Cancel") or
                text("Pfeile: Bewegen   +/-: Größe   R: Automatisch\nTab: Bereich wechseln   Enter/F9: Speichern   Esc: Abbrechen",
                    "Arrows: Move   +/-: Size   R: Automatic\nTab: Change area   Enter/F9: Save   Esc: Cancel") .. "\n" .. text("B: Banderole", "B: Banner")
            view:GetChild("LayoutHelp"):GetChild("Text"):settext("HypeRate · " .. (bannerMode and text("Banderole", "Banner") or groupNames[editingGroup]) .. "\n" ..help)
        end
      end
    end
end

local function endEditing(commit)
    if not editing then return end
    if not commit or not save() then settings = original end
    local top = SCREENMAN:GetTopScreen()
    if top and top:GetName() == editingScreen then
        for player, value in pairs(redirected) do SCREENMAN:set_input_redirected(player, value) end
    end
    redirected, editingScreen, editingGroup = nil, nil, nil
    editing, original = false, nil
    render()
end

local function openID()
    endEditing(true)
    SCREENMAN:AddNewScreenToTop("ScreenTextEntry")
    SCREENMAN:GetTopScreen():Load{
        Question=text("Deine HypeRate-ID\nLeer lassen zum Deaktivieren.",
            "Your HypeRate ID\nLeave empty to disable."),
        InitialAnswer=settings.id, MaxInputLength=64,
        Validate=function(answer)
            local id = answer:match("^%s*(.-)%s*$")
            return Client.validID(id), text("Nur Buchstaben, Zahlen, - und _ verwenden.",
                "Use letters, numbers, - and _ only.")
        end,
        OnOK=function(answer)
            local previous = settings.id
            settings.id = answer:match("^%s*(.-)%s*$")
            if save() then client:setID(settings.id) else settings.id = previous end
            render()
        end,
    }
end

local function input(event)
    if stopped then return false end
    local top = SCREENMAN:GetTopScreen()
    if not top or not menus[top:GetName()] then return false end
    if top:IsTransitioning() then return false end
    local button = event.DeviceInput and tostring(event.DeviceInput.button):gsub("^DeviceButton_", "")
    if not button then return false end
    local first = event.type == "InputEventType_FirstPress"
    if editing then
        if event.type == "InputEventType_Release" then return true end
        if first and (button == "enter" or button == "F9") then endEditing(true)
        elseif first and button == "escape" then endEditing(false)
        elseif first and button=="b" then
            settings.display=settings.display=="banner" and "compact" or "banner";render()
        elseif settings.display=="banner" then
            if button=="=" or button=="+" or button=="KP +" then settings.bannerHeight=settings.bannerHeight+2
            elseif button=="-" or button=="KP -" then settings.bannerHeight=settings.bannerHeight-2
            elseif button=="left" then settings.bannerInset=settings.bannerInset-4
            elseif button=="right" then settings.bannerInset=settings.bannerInset+4
            elseif first and button=="r" then
                settings.bannerHeight=Settings.defaultBannerHeight
                settings.bannerInset=Settings.defaultBannerInset
            end
            settings=Settings.normalize(settings);render()
        else
            local layout = Settings.resolve(settings, editingGroup, SCREEN_WIDTH, SCREEN_HEIGHT, gameplayFreeSide())
            local changed = true
            if button == "left" then layout.x = layout.x - 4/SCREEN_WIDTH
            elseif button == "right" then layout.x = layout.x + 4/SCREEN_WIDTH
            elseif button == "up" then layout.y = layout.y - 4/SCREEN_HEIGHT
            elseif button == "down" then layout.y = layout.y + 4/SCREEN_HEIGHT
            elseif button == "=" or button == "+" or button == "KP +" then layout.scale = layout.scale + 0.05
            elseif button == "-" or button == "KP -" then layout.scale = layout.scale - 0.05
            else changed = false end
            if changed then layout.custom=true; settings.layouts[editingGroup]=layout end
            if first and button == "r" then
                settings.layouts[editingGroup] = {custom=false}
            elseif first and button == "tab" then
                for i,group in ipairs(Settings.groups) do
                    if group==editingGroup then editingGroup=Settings.groups[i % #Settings.groups + 1]; break end
                end
            end
            settings = Settings.normalize(settings)
            render()
        end
        return true
    end
    if first and button == "F8" then
        -- Defer screen stack changes until input dispatch has finished.
        controller:queuecommand("EditID")
        return true
    elseif first and button == "F9" then
        editing, original = true, copy(settings)
        editingGroup = Settings.group(top:GetName())
        redirected, editingScreen = {}, top:GetName()
        for _,player in ipairs(PlayerNumber) do
            redirected[player] = SCREENMAN:get_input_redirected(player)
            SCREENMAN:set_input_redirected(player, true)
        end
        render()
        return true
    end
    return false
end

local function heartVertices()
    local points, vertices = {}, {}
    for i=0,32 do
        local t = i/32 * math.pi*2
        points[#points+1] = {16*math.sin(t)^3*0.68,
            -(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))*0.68,0}
    end
    for i=1,#points-1 do
        vertices[#vertices+1] = {{0,0,0},white}
        vertices[#vertices+1] = {points[i],white}
        vertices[#vertices+1] = {points[i+1],white}
    end
    return vertices
end

local result = {}
for name in pairs(screens) do
    local screenName = name
    result[name] = Def.ActorFrame{
        Name="HypeRateHUD",
        InitCommand=function(self) views[screenName] = self end,
        ModuleCommand=function(self) render() end,
        Def.ActorFrame{
        Name="Compact",
        Def.Quad{
            InitCommand=function(self) self:setsize(Settings.width,Settings.height):diffuse({0.025,0.04,0.07,0.9}) end,
        },
        Def.Quad{
            Name="Accent",
            InitCommand=function(self) self:x(-55):setsize(2,30):diffuse(pink) end,
        },
        Def.ActorMultiVertex{
            Name="Heart",
            InitCommand=function(self)
                self:xy(-41,-4):SetDrawState{Mode="DrawMode_Triangles"}:SetVertices(heartVertices()):diffuse(pink)
            end,
        },
        LoadFont("Common Normal") .. {
            Name="Value", Text="--",
            InitCommand=function(self) self:xy(3,-4):halign(1):zoom(0.85):diffuse(white):shadowlength(0) end,
        },
        LoadFont("Common Normal") .. {
            Text="bpm",
            InitCommand=function(self) self:xy(10,-2):halign(0):zoom(0.35):diffuse(gray):shadowlength(0) end,
        },
        Def.Quad{
            Name="Dot",
            InitCommand=function(self) self:xy(45,-4):setsize(3,3):diffuse(amber) end,
        },
        LoadFont("Common Normal") .. {
            Name="Status",
            InitCommand=function(self) self:xy(0,10):zoom(0.34):maxwidth(295):shadowlength(0) end,
        },
        LoadFont("Common Normal") .. {
            Name="Hint", Text=text("F8 · ID     F9 · Position", "F8 · ID     F9 · Position"),
            InitCommand=function(self) self:y(25):zoom(0.34):diffuse(gray):strokecolor({0,0,0,1}):shadowlength(1) end,
        },
        }, -- Compact
        Def.ActorFrame{
            Name="Banner",
            Def.Quad{Name="Background",InitCommand=function(self) self:diffuse({0.025,0.035,0.055,1}) end},
            Def.Quad{Name="Accent"},
            Def.ActorFrame{
                Name="Content",
                Def.ActorFrame{
                Name="Readings",
                Def.ActorMultiVertex{Name="Heart",InitCommand=function(self)
                    self:xy(8,30):SetDrawState{Mode="DrawMode_Triangles"}:SetVertices(heartVertices())
                end},
                LoadFont("Common Header") .. {Name="Label",Text=text("HERZRATE","HEART RATE"),
                    InitCommand=function(self) self:xy(0,10):halign(0):zoom(0.25):diffuse(gray):shadowlength(0) end},
                LoadFont("Common Header") .. {Name="Value",Text="--",
                    InitCommand=function(self) self:xy(28,29):halign(0):zoom(0.65):diffuse(white):shadowlength(0) end},
                LoadFont("Common Header") .. {Name="Unit",Text="BPM",
                    InitCommand=function(self) self:y(35):halign(0):zoom(0.23):diffuse(gray):shadowlength(0) end},
                Def.Quad{Name="Dot",InitCommand=function(self) self:xy(142,10):setsize(3,3) end},
                LoadFont("Common Header") .. {Name="Status",
                    InitCommand=function(self) self:xy(150,10):halign(0):zoom(0.23):maxwidth(600):shadowlength(0) end},
                LoadFont("Common Header") .. {Name="Delta",Text="-- BPM",
                    InitCommand=function(self) self:xy(142,30):halign(0):zoom(0.34):maxwidth(430):diffuse(white):shadowlength(0) end},
                }, -- Readings
                Def.ActorFrame{
                    Name="Graph",
                    LoadFont("Common Header") .. {Text=text("VERLAUF / 60 S","HISTORY / 60 S"),
                        InitCommand=function(self) self:xy(0,10):halign(0):zoom(0.22):diffuse(gray):shadowlength(0) end},
                    Def.Quad{InitCommand=function(self) self:xy(112,30):setsize(224,1):diffuse({0.12,0.16,0.21,1}) end},
                    Def.ActorMultiVertex{Name="Line",InitCommand=function(self) self:y(22):SetDrawState{Mode="DrawMode_Triangles"} end},
                    LoadFont("Common Header") .. {Name="Range",
                        InitCommand=function(self) self:xy(224,10):halign(1):zoom(0.18):diffuse(gray):shadowlength(0) end},
                    LoadFont("Common Header") .. {Name="Hint",Text="F8: ID   F9: "..text("ANZEIGE","DISPLAY"),
                        InitCommand=function(self) self:xy(224,10):halign(1):zoom(0.18):diffuse(gray):shadowlength(0) end},
                },
            },
        },
        Def.ActorFrame{
            Name="LayoutHelp",
            InitCommand=function(self) self:visible(false) end,
            Def.Quad{
                InitCommand=function(self) self:setsize(500,126):diffuse({0.025,0.04,0.07,0.96}) end,
            },
            LoadFont("Common Normal") .. {
                Name="Text",
                InitCommand=function(self) self:zoom(0.5):diffuse(white):shadowlength(0) end,
            },
        },
    }
end

-- Simply Love keeps all module actors in ScreenSystemLayer across screen changes.
-- This one controller continues ticking even while its parent wrapper is hidden.
local host = result.ScreenTitleMenu
host[#host+1] = Def.ActorFrame{
    InitCommand=function(self)
        controller = self
        self:SetUpdateFunction(function(_, delta)
            if stopped then return end
            self.elapsed = (self.elapsed or 0) + delta
            if self.elapsed < 0.1 then return end
            self.elapsed = 0
            client:tick()
            render()
        end)
    end,
    OnCommand=function(self) self:playcommand("RefreshScreen") end,
    OffCommand=function(self)
        stopped = true
        client:stop()
        endEditing(false)
        Viewport.apply(SCREENMAN:GetTopScreen(),nil)
        systemViewport(nil)
        self:SetUpdateFunction(nil)
    end,
    EditIDCommand=function(self) openID() end,
    ScreenChangedMessageCommand=function(self) self:playcommand("RefreshScreen") end,
    RefreshScreenCommand=function(self)
        local top = SCREENMAN:GetTopScreen()
        local name = top and top:GetName()
        if name ~= currentName then endEditing(false) end
        currentName = name
        if top and menus[name] then
            -- Top-screen callbacks run after native input. Layout mode redirects
            -- both players so navigation and Enter reach only our callback.
            top:AddInputCallback(input)
        end
        render()
    end,
}

return result
