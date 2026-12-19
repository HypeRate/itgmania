local History=dofile("addon/Modules/HypeRate/history.lua")
local Settings=dofile("addon/Modules/HypeRate/settings.lua")
local h=History.new()
for i=0,29 do h:add(100+i,i) end
assert(select(2,h:view(29.9))==nil)
h:add(130,30);assert(select(2,h:view(30))==30)
h:add(70,31);assert(select(2,h:view(31))==-31)
assert(select(1,h:view(46))==nil and select(2,h:view(46))==nil)
h:clear();h:add(100,0);h:add(110,4);h:add(140,33)
assert(select(2,h:view(33))==33,"Irregular cadence needs an interpolated reference")
h:add(150,40);assert(select(2,h:view(40))==nil,"Do not bridge an outage")
local vertices,low,high=h:vertices(40,224,26,{1,0,0,1})
assert(#vertices==18,"Only two short intervals and endpoint should be drawn")
assert(low<=100 and high>=150)
for _,v in ipairs(vertices) do assert(v[1][1]>=0 and v[1][1]<=224 and v[1][2]>=0 and v[1][2]<=26) end
for i=40001,140000 do h:add(90,i/1000) end
assert(#h.samples<=61,"History must remain bounded")
h:view(300);assert(#h.samples==0)
local s=Settings.normalize{version=2,id="ExampleHR",layouts={title={custom=true,x=.3,scale=.8}}}
assert(s.display=="banner" and s.version==4 and s.id=="ExampleHR")
assert(s.layouts.title.custom and s.layouts.title.x==.3,"Preserve compact positions for fallback")
local upgraded=Settings.normalize{version=3,id="ExampleHR",bannerHeight=64}
assert(upgraded.bannerHeight==44 and upgraded.bannerInset==76,"Old three-line band must migrate to two lines")
assert(Settings.normalize(upgraded).bannerHeight==44,"Migration must run only once")
assert(Settings.normalize{version=4,bannerHeight=50,bannerInset=90}.bannerHeight==50)
for _,width in ipairs({640,720,854,1120}) do
    for _,height in ipairs({36,44,60}) do
        local g=Settings.viewport(width,480,height)
        assert(math.abs(g.y+g.height-480)<.00001)
        assert(g.width==width and g.scaleX==1,"No side borders")
        assert(g.x==0 and g.y==height)
        for _,inset in ipairs({16,76,160}) do
            local m=Settings.bannerMetrics(Settings.normalize{version=4,bannerHeight=height,bannerInset=inset},width)
            assert(math.abs(m.readingX*m.scale-inset)<.001,"Inset must remain in screen coordinates")
            assert(inset+300*m.scale<m.graphX*m.scale,"Reading block must not overlap graph")
            assert(m.y>=0 and m.y+44*m.scale<=height+.001,"Both rows must fit in the reserved band")
        end
    end
end
print("Banner history, 30-second change, gaps, migration and full-width viewport passed")
