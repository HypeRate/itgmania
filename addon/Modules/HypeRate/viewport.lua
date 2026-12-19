-- Own wrapper only: never replace a theme's coordinates, tweens or wrappers.
-- Do not keep references to screens after the engine may have destroyed them.
local Viewport = {}
local name = "HypeRateReservedViewport"

function Viewport.apply(screen, geometry)
    if not screen then return end
    local own, index
    for i=1,screen:GetNumWrapperStates() do
        local wrapper = screen:GetWrapperState(i)
        if wrapper:GetName()==name then own,index=wrapper,i;break end
    end
    if not geometry then
        if own then screen:RemoveWrapperState(index) end
        return
    end
    own = own or screen:AddWrapperState():name(name)
    own:xy(geometry.x,geometry.y):zoomx(geometry.scaleX):zoomy(geometry.scaleY)
end

return Viewport
