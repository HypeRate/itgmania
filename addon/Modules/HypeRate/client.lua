-- Pure Lua 5.1 state machine; the engine adapter is supplied by HypeRate.lua.
local Client = {}
Client.__index = Client

function Client.validID(id)
    return type(id) == "string" and #id <= 64
        and (id == "" or id:match("^[A-Za-z0-9_-]+$") ~= nil)
end

function Client.new(options)
    return setmetatable({options=options, id="", status="setup", generation=0,
        attempts=0, nextAttempt=0, ref=0, stopped=false}, Client)
end

function Client:clearReading()
    self.bpm, self.lastReading = nil, nil
end

function Client:close()
    -- Invalidate callbacks before closing: Close can dispatch synchronously.
    self.generation = self.generation + 1
    local socket = self.socket
    self.socket, self.open = nil, false
    self:clearReading()
    if socket then pcall(function() socket:Close() end) end
end

function Client:setID(id)
    assert(Client.validID(id), "Invalid HypeRate ID")
    self:close()
    self.id, self.attempts, self.nextAttempt = id, 0, 0
    self.stopped = false
    self.status = id == "" and "setup" or "connecting"
end

function Client:stop()
    self.stopped = true
    self:close()
    self.status = "offline"
end

function Client:retry(status)
    self:close()
    self.attempts = math.min(self.attempts + 1, 5)
    self.nextAttempt = self.options.now() + math.min(2 ^ self.attempts, 30)
    self.status = status or "offline"
end

function Client:send(message)
    if not self.socket or not self.open then return false end
    self.ref = self.ref + 1
    message.ref = tostring(self.ref)
    local ok, result = pcall(function()
        return self.socket:Send(self.options.encode(message))
    end)
    -- ITGmania 1.3 returns a boolean. Keep table results compatible with adapters.
    if not ok or result == false or (type(result) == "table" and result.success == false) then
        self:retry("offline")
        return false
    end
    return true
end

function Client:message(message)
    local ok, data = pcall(self.options.decode, message)
    if not ok or type(data) ~= "table" then return end
    local topic, payload = "hr:" .. self.id, data.payload
    self.lastMessage = self.options.now()
    if data.event == "phx_reply" and data.topic == topic and tostring(data.ref) == self.joinRef then
        if type(payload) ~= "table" or payload.status ~= "ok" then
            self:retry("rejected")
        else
            self.joined, self.attempts = true, 0
            self.status = self.lastReading and "live" or "waiting"
        end
    elseif (data.event == "phx_error" or data.event == "phx_close") and data.topic == topic then
        self:retry("offline")
    elseif data.event == "hr_update" and data.topic == topic and type(payload) == "table" then
        local bpm = tonumber(payload.hr)
        -- Reject NaN, infinity, missing, fractional and out-of-range values.
        if bpm and bpm == bpm and bpm >= 1 and bpm <= 300 and bpm == math.floor(bpm) then
            self.bpm, self.lastReading = bpm, self.options.now()
            self.joined, self.attempts, self.status = true, 0, "live"
        end
    end
end

function Client:connect()
    local o = self.options
    local url = "wss://" .. o.host .. "/ws/" .. self.id .. "?token=" .. o.encodeURL(o.apiKey)
    -- Check before calling NETWORK:WebSocket: the engine logs blocked URLs.
    if not o.allowed(url) then self.status = "blocked"; return end
    self:close()
    self.status, self.startedAt, self.joined = "connecting", o.now(), false
    local generation = self.generation
    local ok, socket = pcall(o.connect, {
        url=url, automaticReconnect=false, handshakeTimeout=8, pingInterval=15,
        onMessage=function(message)
            if self.stopped or generation ~= self.generation then return end
            local kind = tostring(message.type):gsub("^WebSocketMessageType_", "")
            if kind == "Open" then
                self.open = true
                self.status, self.lastMessage, self.lastPing = "joining", o.now(), o.now()
                -- Send on tick, once NETWORK has returned the socket handle.
                self.needsJoin = true
            elseif kind == "Message" then
                self:message(message.data)
            elseif kind == "Close" or kind == "Error" then
                self:retry("offline")
            end
        end,
    })
    if generation ~= self.generation then
        if ok and socket then pcall(function() socket:Close() end) end
        return
    end
    if not ok or not socket then self:retry("offline"); return end
    self.socket = socket
end

function Client:tick()
    if self.stopped or self.id == "" then return end
    local now = self.options.now()
    if self.status == "blocked" then return end
    if not self.socket then
        if now >= self.nextAttempt then self:connect() end
        return
    end
    if self.open and self.needsJoin then
        self.needsJoin = false
        self.joinRef = tostring(self.ref + 1)
        self:send({topic="hr:"..self.id, event="phx_join", payload={}})
    end
    if not self.socket then return end
    if not self.joined and now - self.startedAt >= 12 then
        self:retry("offline"); return
    end
    if self.open and now - self.lastPing >= 15 then
        self.lastPing = now
        self:send({event="ping", payload={timestamp=math.floor(now*1000)}})
    end
    if not self.socket then return end
    if self.open and now - self.lastMessage >= 45 then
        self:retry("offline"); return
    end
    if self.lastReading and now - self.lastReading >= self.options.staleAfter then
        self:clearReading()
        self.status = "stale"
    end
end

return Client
