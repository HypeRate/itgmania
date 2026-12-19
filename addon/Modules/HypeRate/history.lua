-- Pure Lua 5.1, monotonic seconds, at most 61 samples, never persisted.
local History = {}
History.__index = History
function History.new() return setmetatable({samples={}},History) end
function History:clear() self.samples,self.latest={},nil end
function History:prune(now)
    while self.samples[1] and now-self.samples[1].time>60 do table.remove(self.samples,1) end
end
function History:add(bpm,time)
    if type(bpm)~="number" or bpm~=bpm or bpm<1 or bpm>300 or bpm~=math.floor(bpm) then return end
    if self.latest and time<self.latest.time then return end
    local sample={bpm=bpm,time=time}
    self.latest=sample
    local last=self.samples[#self.samples]
    if last and math.floor(last.time)==math.floor(time) then self.samples[#self.samples]=sample
    else self.samples[#self.samples+1]=sample end
    self:prune(time)
end
function History:view(now)
    self:prune(now)
    local current=self.latest and now-self.latest.time<15 and self.latest or nil
    local before,after,delta
    if current then
        local target=current.time-30
        for _,sample in ipairs(self.samples) do
            if sample.time<=target then before=sample end
            if not after and sample.time>=target then after=sample end
        end
        if before and after and after.time-before.time<=15 then
            local ratio=after.time==before.time and 0 or (target-before.time)/(after.time-before.time)
            delta=math.floor(current.bpm-(before.bpm+ratio*(after.bpm-before.bpm))+0.5)
        end
    end
    return current and current.bpm or nil,delta
end
function History:vertices(now,width,height,tint)
    self:prune(now)
    if #self.samples==0 then return {},nil,nil end
    local low,high=300,0
    for _,sample in ipairs(self.samples) do low=math.min(low,sample.bpm);high=math.max(high,sample.bpm) end
    low=math.max(0,math.floor((low-5)/10)*10)
    high=math.max(low+30,math.ceil((high+5)/10)*10)
    local vertices,previous={},nil
    local function vertex(x,y) return {{x,y,0},tint} end
    local function line(a,b)
        local dx,dy=b.x-a.x,b.y-a.y
        local length=math.sqrt(dx*dx+dy*dy)
        if length==0 then return end
        local nx,ny=-dy/length*0.65,dx/length*0.65
        local quad={vertex(a.x+nx,a.y+ny),vertex(a.x-nx,a.y-ny),
            vertex(b.x+nx,b.y+ny),vertex(b.x-nx,b.y-ny)}
        for _,i in ipairs({1,2,3,2,4,3}) do vertices[#vertices+1]=quad[i] end
    end
    for _,sample in ipairs(self.samples) do
        local p={x=2+(1-(now-sample.time)/60)*(width-4),y=height-2-(sample.bpm-low)/(high-low)*(height-4),time=sample.time}
        if previous and p.time-previous.time<=15 then line(previous,p) end
        previous=p
    end
    -- Visible endpoint, including the first observation during warm-up.
    if previous then line({x=previous.x-0.8,y=previous.y,time=previous.time},
        {x=previous.x+0.8,y=previous.y,time=previous.time}) end
    return vertices,low,high
end
return History
