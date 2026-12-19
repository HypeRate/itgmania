-- Exercise the module against the relevant ITGmania actor/input lifecycle.
-- Especially command-name collisions, absent On on persistent overlays, and
-- native input dispatch BEFORE top-screen Lua callbacks.
local Definitions = {}
local function define(kind, definition)
    local names = {}
    for key in pairs(definition) do
        local command = type(key)=="string" and (key:match("^(.-)MessageCommand$") or key:match("^(.-)Command$"))
        if command then
            assert(not names[command], "Duplicate engine command: " .. command)
            names[command] = true
        end
    end
    definition.kind = kind
    Definitions[#Definitions+1] = definition
    return definition
end
Def = {}
for _,kind in ipairs({"ActorFrame","Quad","ActorMultiVertex"}) do
    Def[kind] = function(t) return define(kind,t) end
end
function LoadFont()
    return setmetatable({}, {__concat=function(_,t) return define("BitmapText",t) end})
end
THEME = {
    GetCurrentThemeDirectory=function() return "addon/" end,
    GetCurLanguage=function() return "de" end,
}
FILEMAN = {DoesFileExist=function() return false end}
SCREEN_WIDTH,SCREEN_HEIGHT,SCREEN_CENTER_X,SCREEN_CENTER_Y = 854,480,427,240
PlayerNumber = {"PlayerNumber_P1","PlayerNumber_P2"}
local clock = 0
function GetTimeSinceStart() return clock end
function JsonEncode(t) return t end
function JsonDecode(t) return t end
local files = {}
RageFileUtil = {CreateRageFile=function()
    local file = {}
    function file:Open(path) self.path=path;return true end
    function file:Write(data) files[self.path]=data;return 1 end
    function file:Flush() return self end
    function file:GetError() return "" end
    function file:Close() end
    function file:destroy() end
    return file
end}
local top, callbacks, redirected, nativeInputs = "ScreenTitleMenu",{}, {}, 0
local entry
local topScreen = {
    GetName=function() return top end,
    IsTransitioning=function() return false end,
    AddInputCallback=function(_,f) callbacks[f]=f end,
    Load=function(_,t) entry=t end,
}
SCREENMAN = {
    GetTopScreen=function() return topScreen end,
    SystemMessage=function(_,message) error(message) end,
    AddNewScreenToTop=function(_,name) top=name end,
    get_input_redirected=function(_,pn) return redirected[pn] or false end,
    set_input_redirected=function(_,pn,value) redirected[pn]=value end,
}
local connection
NETWORK = {
    UrlEncode=function(_,value) return value end,
    IsUrlAllowed=function() return true end,
    WebSocket=function(_,args)
        connection={args=args,Send=function() return true end,Close=function() end}
        return connection
    end,
}

local methods = {}
local chain = {"xy","zoom","zoomx","zoomy","visible","settext","diffuse","x","y","setsize","halign","name",
    "shadowlength","SetDrawState","SetVertices","SetNumVertices","maxwidth","strokecolor"}
for _,name in ipairs(chain) do
    methods[name]=function(self,...)
        self.values[name]={...}
        return self
    end
end
function methods:GetName() return self.values.name and self.values.name[1] or self.definition.Name end
function methods:GetParent() return self.parent end
function methods:GetChildren() return self.children end
function methods:GetZoomedWidth() return #(tostring((self.values.settext or {})[1] or "--"))*22 end
topScreen.wrappers={}
function topScreen:GetNumWrapperStates() return #self.wrappers end
function topScreen:GetWrapperState(i) return self.wrappers[i] end
function topScreen:AddWrapperState()
    local wrapper=setmetatable({definition={},values={}}, {__index=methods})
    self.wrappers[#self.wrappers+1]=wrapper
    return wrapper
end
function topScreen:RemoveWrapperState(i) table.remove(self.wrappers,i) end
methods.GetNumWrapperStates=topScreen.GetNumWrapperStates
methods.GetWrapperState=topScreen.GetWrapperState
methods.AddWrapperState=topScreen.AddWrapperState
methods.RemoveWrapperState=topScreen.RemoveWrapperState
function methods:GetChild(name)
    for _,child in ipairs(self.children) do if child.definition.Name==name then return child end end
    error("Missing child "..name)
end
function methods:SetUpdateFunction(fn) self.update=fn;return self end
local depth=0
function methods:playcommand(name)
    depth=depth+1;assert(depth<20,"Command recursion: "..name)
    local def=self.definition
    local command=def[name.."Command"] or def[name.."MessageCommand"]
    if command then command(self) end
    depth=depth-1
    return self
end
local queued={}
function methods:queuecommand(name) queued[#queued+1]={self,name};return self end
local actors={}
local function create(def)
    local actor=setmetatable({definition=def,children={},values={},wrappers={}}, {__index=methods})
    actors[#actors+1]=actor
    for _,child in ipairs(def) do
        local item=create(child);item.parent=actor;actor.children[#actor.children+1]=item
    end
    return actor
end
local definitions=dofile("addon/Modules/HypeRate.lua")
local roots={}
for name,def in pairs(definitions) do roots[name]=create(def) end
local systemLayer=create{Name="SystemLayer"}
local footer=create{Name="NativeFooter"};footer.parent=systemLayer
systemLayer.children[1]=footer
for _,root in pairs(roots) do
    local wrapper=create{Name="ModuleWrapper"};wrapper.parent=systemLayer
    wrapper.children[1]=root;root.parent=wrapper
    systemLayer.children[#systemLayer.children+1]=wrapper
end
for _,actor in ipairs(actors) do actor:playcommand("Init") end
local function changed(name)
    top=name
    for _,actor in ipairs(actors) do
        if actor.definition.ScreenChangedMessageCommand then actor:playcommand("ScreenChanged") end
    end
end
local function tick()
    for _,item in ipairs(queued) do item[1]:playcommand(item[2]) end
    queued={};clock=clock+0.2
    for _,actor in ipairs(actors) do if actor.update then actor.update(actor,0.2) end end
end
local function press(key)
    -- This order matches ScreenManager.cpp: native handler, then Lua.
    if not redirected.PlayerNumber_P1 and (key=="enter" or key=="left" or key=="down") then nativeInputs=nativeInputs+1 end
    for _,callback in pairs(callbacks) do
        if callback{DeviceInput={button="DeviceButton_"..key}, type="InputEventType_FirstPress"} then break end
    end
    tick()
end

-- No OnCommand: persistent modules must work through Init + screen messages.
changed("ScreenTitleMenu");tick()
assert(topScreen:GetNumWrapperStates()==1,"Banner must reserve a viewport")
assert(topScreen:GetWrapperState(1).values.zoomy[1]==(480-44)/480)
assert(topScreen:GetWrapperState(1).values.zoomx[1]==1,"Banner must retain full screen width")
assert(roots.ScreenTitleMenu:GetChild("Banner").values.visible[1])
assert(footer:GetNumWrapperStates()==1,"Native footer must fit below the band too")
tick();assert(topScreen:GetNumWrapperStates()==1,"Repeated render stacked viewport wrappers")
press("F8")
assert(top=="ScreenTextEntry" and entry.InitialAnswer=="")
assert(entry.Validate("ExampleHR"));assert(not entry.Validate("bad/id"))
entry.OnOK("ExampleHR");changed("ScreenTitleMenu");tick()
assert(files["/Save/HypeRate.json"].id=="ExampleHR")
connection.args.onMessage{type="WebSocketMessageType_Open"};tick()
connection.args.onMessage{type="WebSocketMessageType_Message",data={
    topic="hr:ExampleHR",event="hr_update",payload={hr=79}}};tick()
assert(roots.ScreenTitleMenu:GetChild("Banner"):GetChild("Content"):GetChild("Readings"):GetChild("Value").values.settext[1]=="79")
press("F9");press("b");press("enter")
assert(topScreen:GetNumWrapperStates()==0,"Compact mode must release the reserved viewport")
assert(footer:GetNumWrapperStates()==0,"Compact mode must restore the native footer")
assert(roots.ScreenTitleMenu:GetChild("Compact"):GetChild("Value").values.settext[1]=="79")

-- Retain another module's original redirection state on exit.
redirected.PlayerNumber_P2=true
press("F9");press("left");press("down");press("-");press("enter")
assert(nativeInputs==0,"Layout input leaked into the native menu")
assert(not redirected.PlayerNumber_P1 and redirected.PlayerNumber_P2)
assert(files["/Save/HypeRate.json"].layouts.title.custom)
assert(files["/Save/HypeRate.json"].layouts.title.scale<1)
assert(not files["/Save/HypeRate.json"].layouts.selection.custom)

local committed=files["/Save/HypeRate.json"]
press("F9");press("left");press("escape")
assert(files["/Save/HypeRate.json"]==committed,"Cancel unexpectedly wrote settings")
local titleX=committed.layouts.title.x
press("F9");press("tab");press("tab");press("right");press("enter")
assert(files["/Save/HypeRate.json"].layouts.gameplay.custom,"Tab did not select gameplay")
assert(files["/Save/HypeRate.json"].layouts.title.x==titleX,"Editing gameplay moved the title badge")
assert(not files["/Save/HypeRate.json"].layouts.selection.custom)
press("F9");press("r");press("enter")
assert(not files["/Save/HypeRate.json"].layouts.title.custom,"R did not restore automatic layout")
changed("ScreenSelectMusic");press("F8")
assert(entry.InitialAnswer=="ExampleHR","ID did not survive a screen change")
changed("ScreenGameplay");tick()
assert(roots.ScreenGameplay:GetChild("Compact"):GetChild("Value").values.settext[1]=="79")
assert(not roots.ScreenGameplay:GetChild("Compact"):GetChild("Hint").values.visible[1])
assert(roots.ScreenSelectMusic:GetChild("Compact"):GetChild("Hint").values.visible[1]==false)
PLAYER_1, PLAYER_2 = "PlayerNumber_P1", "PlayerNumber_P2"
local humans, styleType = {PLAYER_1}, "StyleType_OnePlayerOneSide"
GAMESTATE = {
    GetHumanPlayers=function() return humans end,
    GetCurrentStyle=function() return {GetStyleType=function() return styleType end} end,
}
-- Reset the earlier custom gameplay position before checking automatic sides.
changed("ScreenTitleMenu");press("F9");press("tab");press("tab");press("r");press("enter")
changed("ScreenGameplay");tick()
assert(roots.ScreenGameplay:GetChild("Compact").values.xy[1]>SCREEN_CENTER_X,"Single P1 should use the free right corner")
humans={PLAYER_2};tick()
assert(roots.ScreenGameplay:GetChild("Compact").values.xy[1]<SCREEN_CENTER_X,"Single P2 should use the free left corner")
humans={PLAYER_1,PLAYER_2};tick()
assert(roots.ScreenGameplay:GetChild("Compact").values.xy[1]==SCREEN_CENTER_X,"Versus must avoid both life meters")
humans={PLAYER_1};styleType="StyleType_OnePlayerTwoSides";tick()
assert(roots.ScreenGameplay:GetChild("Compact").values.xy[1]==SCREEN_CENTER_X,"Double must avoid both life meters")
changed("ScreenTitleMenu")
local foreign=topScreen:AddWrapperState():name("AnotherAddon")
press("F9");press("b");press("+");press("right");press("enter")
assert(files["/Save/HypeRate.json"].bannerHeight==46)
assert(files["/Save/HypeRate.json"].bannerInset==80)
assert(files["/Save/HypeRate.json"].display=="banner")
assert(topScreen:GetNumWrapperStates()==2 and topScreen:GetWrapperState(1)==foreign)
local saved=files["/Save/HypeRate.json"]
press("F9");press("-");press("left");press("b");press("escape")
assert(files["/Save/HypeRate.json"]==saved)
assert(topScreen:GetNumWrapperStates()==2,"Cancel did not restore the band viewport")
assert(files["/Save/HypeRate.json"].bannerInset==80,"Cancel changed the saved indentation")
press("F9");press("r");press("enter")
assert(files["/Save/HypeRate.json"].bannerHeight==44 and files["/Save/HypeRate.json"].bannerInset==76)
for _,actor in ipairs(actors) do actor:playcommand("Off") end
assert(topScreen:GetNumWrapperStates()==1 and topScreen:GetWrapperState(1)==foreign,"Unload changed another addon's wrapper")
assert(footer:GetNumWrapperStates()==0,"Unload did not restore native system overlays")
print("Module lifecycle, HUD, ID dialog, layout save/cancel and input isolation passed")
