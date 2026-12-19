local Client = dofile("addon/Modules/HypeRate/client.lua")
local Settings = dofile("addon/Modules/HypeRate/settings.lua")
local passed = 0
local function test(name, fn)
    local ok, err = pcall(fn)
    if not ok then error(name .. ": " .. tostring(err), 0) end
    passed = passed + 1
    print("ok - " .. name)
end
local function equal(a,b) assert(a==b, tostring(a).." ~= "..tostring(b)) end

local function fixture()
    local f = {time=0, sockets={}, sent={}, allowed=true}
    f.client = Client.new{
        now=function() return f.time end,
        encode=function(data) return data end,
        decode=function(data) if type(data) ~= "table" then error("invalid JSON") end; return data end,
        encodeURL=function(data) return data end,
        apiKey="test-token", host="app.hyperate.io", staleAfter=15,
        allowed=function() return f.allowed end,
        connect=function(args)
            local socket = {args=args}
            function socket:Close() self.closed=true; self.args.onMessage{type="WebSocketMessageType_Close"} end
            function socket:Send(data) f.sent[#f.sent+1]=data; return f.sendSuccess ~= false end
            f.sockets[#f.sockets+1] = socket
            return socket
        end,
    }
    function f:event(kind,data,index)
        self.sockets[index or #self.sockets].args.onMessage{type="WebSocketMessageType_"..kind,data=data}
    end
    function f:open()
        self.client:setID("Example01")
        self.client:tick(); self:event("Open"); self.client:tick()
    end
    function f:reading(value,topic)
        self:event("Message",{topic=topic or "hr:Example01",event="hr_update",payload={hr=value}})
    end
    return f
end

test("ID validation preserves case and rejects URLs", function()
    assert(Client.validID("ExampleHR")); assert(Client.validID("0012")); assert(Client.validID(""))
    assert(not Client.validID("https://example.com")); assert(not Client.validID("a&token=x"))
    assert(not Client.validID(string.rep("a",65)))
end)
test("no ID makes no network requests", function()
    local f=fixture();f.client:tick();equal(#f.sockets,0);equal(f.client.status,"setup")
end)
test("host denial is checked before invoking NETWORK", function()
    local f=fixture();f.allowed=false;f.client:setID("Example01");f.client:tick()
    equal(#f.sockets,0);equal(f.client.status,"blocked");f.time=100;f.client:tick();equal(#f.sockets,0)
end)
test("open sends the correct channel join once", function()
    local f=fixture();f:open();f.client:tick()
    equal(#f.sent,1);equal(f.sent[1].event,"phx_join");equal(f.sent[1].topic,"hr:Example01")
    assert(f.sockets[1].args.url:find("/ws/Example01?token=test-token",1,true))
    equal(f.sockets[1].args.automaticReconnect,false)
end)
test("join confirmation distinguishes connected from live", function()
    local f=fixture();f:open()
    f:event("Message",{topic="hr:Example01",event="phx_reply",ref="1",payload={status="ok"}})
    equal(f.client.status,"waiting");equal(f.client.bpm,nil)
    f:reading("79");equal(f.client.status,"live");equal(f.client.bpm,79)
end)
test("late join reply does not replace live status", function()
    local f=fixture();f:open();f:reading(79)
    f:event("Message",{topic="hr:Example01",event="phx_reply",ref="1",payload={status="ok"}})
    equal(f.client.status,"live")
end)
test("heartbeat replies cannot reject a channel", function()
    local f=fixture();f:open();f:reading(79)
    f:event("Message",{topic="phoenix",event="phx_reply",ref="2",payload={status="error"}})
    equal(f.client.status,"live")
end)
test("rejects malformed, other-topic and invalid BPM data", function()
    local f=fixture();f:open()
    f:event("Message","bad json"); f:event("Message",{})
    f:reading(99,"hr:someone-else");equal(f.client.bpm,nil)
    for _,value in ipairs({0,-1,301,71.5,"bad",math.huge,0/0,{}}) do f:reading(value);equal(f.client.bpm,nil) end
    f:reading(80);equal(f.client.bpm,80)
end)
test("stale data expires even while pongs arrive", function()
    local f=fixture();f:open();f:reading(79);f.time=15
    f:event("Message",{event="pong"});f.client:tick()
    equal(f.client.bpm,nil);equal(f.client.status,"stale")
    f:reading(81);equal(f.client.status,"live");equal(f.client.bpm,81)
end)
test("application ping sent every 15 seconds", function()
    local f=fixture();f:open();f:reading(79);f.time=14;f.client:tick();equal(#f.sent,1)
    f.time=15;f.client:tick();equal(f.sent[2].event,"ping");equal(f.sent[2].payload.timestamp,15000)
end)
test("disconnect clears the reading and backs off", function()
    local f=fixture();f:open();f:reading(79);f:event("Error")
    equal(f.client.bpm,nil);equal(f.client.status,"offline");equal(f.client.nextAttempt,2)
    f.time=1;f.client:tick();equal(#f.sockets,1)
    f.time=2;f.client:tick();equal(#f.sockets,2)
    f:event("Error");equal(f.client.nextAttempt,6)
end)
test("reconnection rejoins and recovers", function()
    local f=fixture();f:open();f:reading(79);f:event("Close");f.time=2;f.client:tick()
    f:event("Open");f.client:tick();equal(f.sent[2].event,"phx_join")
    f:reading(82);equal(f.client.bpm,82);equal(f.client.attempts,0)
end)
test("switching ID ignores callbacks from the old socket", function()
    local f=fixture();f:open();f:reading(79)
    f.client:setID("NewID");f.client:tick()
    f:event("Message",{topic="hr:NewID",event="hr_update",payload={hr=200}},1)
    f:event("Error",nil,1);equal(f.client.status,"connecting");equal(f.client.bpm,nil)
end)
test("stop closes the socket and never reconnects", function()
    local f=fixture();f:open();f.client:stop();f.time=100;f.client:tick()
    equal(#f.sockets,1);assert(f.sockets[1].closed);equal(f.client.status,"offline")
end)
test("rejected join retries so a newly activated API key recovers", function()
    local f=fixture();f:open()
    f:event("Message",{topic="hr:Example01",event="phx_reply",ref="1",payload={status="error"}})
    equal(f.client.status,"rejected");assert(f.sockets[1].closed)
    f.time=2;f.client:tick();equal(#f.sockets,2)
end)
test("failed Send enters reconnect instead of leaving a false live state", function()
    local f=fixture();f.sendSuccess=false;f:open()
    equal(f.client.status,"offline");equal(f.client.socket,nil)
end)
test("join timeout and idle timeout recover half-open connections", function()
    local f=fixture();f:open();f.time=12;f.client:tick();equal(f.client.status,"offline")
    local g=fixture();g:open();g:reading(70);g.time=45;g.client:tick();equal(g.client.status,"offline")
end)
test("backoff caps at 30 seconds", function()
    local f=fixture();f:open()
    for i=1,10 do f:event("Error");assert(f.client.nextAttempt-f.time<=30);f.time=f.client.nextAttempt;f.client:tick() end
    equal(f.client.attempts,5)
end)
test("settings keep numeric-looking IDs as strings", function()
    equal(Settings.normalize{id="0012"}.id,"0012")
    equal(Settings.normalize{id="bad/ID"}.id,"")
    equal(Settings.normalize(false).layouts.title.scale,1)
    equal(Settings.normalize{layouts={title={x=0/0}}}.layouts.title.x,0.5)
end)
test("layout stays in bounds across aspect ratios and sizes", function()
    for _,width in ipairs({640,720,854,1120}) do
        for _,scale in ipairs({0.6,1,1.4}) do
            for _,edge in ipairs({0,1}) do
                local s=Settings.normalize{layouts={title={custom=true,x=edge,y=edge,scale=scale}}}
                local layout=Settings.resolve(s,"title",width,480)
                local x,y=Settings.position(layout,width,480)
                assert(x-56*scale>=0.99 and x+56*scale<=width-0.99)
                assert(y-15*scale>=0.99 and y+15*scale<=479.01)
            end
        end
    end
end)
test("v1 migration keeps the ID and replaces the obstructing global corner", function()
    local s=Settings.normalize{version=1,id="ExampleHR",x=1,y=0,scale=0.95}
    equal(s.version,4);equal(s.id,"ExampleHR")
    for _,group in ipairs(Settings.groups) do equal(s.layouts[group].custom,false) end
end)
test("automatic menu badge fits between clock and right header elements", function()
    local s=Settings.normalize()
    for _,width in ipairs({640,720,854,1120}) do
        for _,group in ipairs({"selection","evaluation"}) do
            local layout=Settings.resolve(s,group,width,480)
            local x,y=Settings.position(layout,width,480)
            assert(x-56*layout.scale>=width/2+46)
            assert(x+56*layout.scale<=width-174)
            assert(y-15*layout.scale>=0.99 and y+15*layout.scale<=31.01)
        end
    end
end)
test("gameplay avoids life bars and the song-title progress bar", function()
    for _,width in ipairs({640,720,854}) do
        for _,side in ipairs({"left","right"}) do
            local layout=Settings.resolve(Settings.normalize(),"gameplay",width,480,side)
            local x,y=Settings.position(layout,width,480)
            local songHalf=(width==640 and 310 or 417)/2
            if side=="left" then assert(x+56*layout.scale<width/2-songHalf)
            else assert(x-56*layout.scale>width/2+songHalf) end
            assert(y+15*layout.scale<32)
        end
        local layout=Settings.resolve(Settings.normalize(),"gameplay",width,480)
        local x,y=Settings.position(layout,width,480)
        equal(x,width/2)
        assert(y-15*layout.scale>71 and y+15*layout.scale<96)
    end
end)
test("screen families have independent layouts", function()
    equal(Settings.group("ScreenSelectCourseNonstop"),"selection")
    equal(Settings.group("ScreenGameplayShared"),"gameplay")
    equal(Settings.group("ScreenEvaluationSummarySet"),"evaluation")
    local s=Settings.normalize{layouts={selection={custom=true,x=0.3,y=0.2,scale=0.8}}}
    equal(Settings.resolve(s,"selection",854,480).x,0.3)
    equal(Settings.resolve(s,"gameplay",854,480).custom,false)
end)
print(passed .. " client/layout checks passed")
