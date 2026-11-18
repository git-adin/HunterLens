local _, ns = ...
local read, number = ns.Read, ns.Number
local pending
local function now() return number(read(GetTime)) or 0 end
local function petGUID()
    local guid = read(UnitGUID, 'pet')
    if type(guid) == 'string' and read(UnitExists, 'pet') then return guid end
end

-- Personal observations override the snapshot only at the exact tamed level.
-- Tameability itself applies to the NPC; it is never inferred from a pet GUID.
function ns.ObservedBeast(id, level, base)
    local saved = ns.db and ns.db.observations and ns.db.observations[id]
    if type(saved) ~= 'table' or not saved.tamed then return base end
    local result = {}
    for k, v in pairs(base or {}) do result[k] = v end
    result.tamed, result.localTame = true, true
    result.family = result.family or saved.family
    local sample = level and saved.levels and saved.levels[level]
    if type(sample) == 'table' then
        if sample.skills and #sample.skills > 0 then result.skills = sample.skills end
        result.observedSpeed = sample.speed
    end
    return result
end

local function petSkills()
    local SB = C_SpellBook
    local modern = SB and SB.HasPetSpells and SB.GetSpellBookItemInfo
    local count = number(read(modern and SB.HasPetSpells or HasPetSpells))
    if not count or count < 1 then return nil end -- spellbook is often delayed
    local bank = Enum and Enum.SpellBookSpellBank and Enum.SpellBookSpellBank.Pet
    local skills, seen, raw = {}, {}, {}
    for i = 1, math.min(count, 100) do
        local id
        if modern then
            local info = read(SB.GetSpellBookItemInfo, i, bank)
            id = type(info) == 'table' and number(info.spellID)
        elseif GetSpellBookItemInfo then
            local ok, _, spell = pcall(GetSpellBookItemInfo, i, 'pet')
            id = ok and number(spell)
        end
        if id and not seen[id] then
            seen[id], raw[#raw + 1] = true, id
            if ns.Data.spells[id] then skills[#skills + 1] = {id = id, confidence = 1} end
        end
    end
    -- No readable IDs is not an empty teaching list.
    if #raw == 0 then return nil end
    table.sort(skills, function(a, b) return a.id < b.id end)
    return skills, raw
end

local function attempt(p)
    if pending ~= p or not p.stopped then return end
    if now() - p.stopped > 10 or now() - p.started > 35 then pending = nil; return end
    local guid = petGUID()
    if not guid or guid == p.before then return end
    if p.pet and guid ~= p.pet then pending = nil; return end
    local level = number(read(UnitLevel, 'pet'))
    local family = read(UnitCreatureFamily, 'pet')
    if not level or level ~= p.level or type(family) ~= 'string' or family ~= p.family then return end
    local name = read(UnitName, 'pet')
    if type(name) == 'string' and name ~= p.name and name ~= family then return end
    p.pet = guid
    local db = ns.db
    db.observations = db.observations or {}
    local saved = db.observations[p.id]
    if type(saved) ~= 'table' then saved = {levels = {}}; db.observations[p.id] = saved end
    saved.tamed, saved.family, saved.name = true, family, p.name
    saved.levels = saved.levels or {}
    local sample = saved.levels[level] or {}
    saved.levels[level] = sample
    sample.at = number(read(time))
    local speed = number(read(UnitAttackSpeed, 'pet'))
    if speed and speed >= .5 and speed <= 5 then sample.speed = speed end
    local skills, raw = petSkills()
    if skills then
        sample.skills, sample.spells = skills, raw
        pending = nil -- freeze the first readable book before training changes it
    end
    ns.lastGUID, ns.lastCount = nil, nil
end

local function retry(p)
    if not C_Timer or not C_Timer.After then return end
    C_Timer.After(.5, function()
        if pending ~= p then return end
        local ok, err = pcall(attempt, p)
        if not ok then ns.lastError = tostring(err); pending = nil end
        if pending == p then retry(p) end
    end)
end

local function event(_, kind, unit, castGUID, spellID)
    if not ns.db then return end
    if kind == 'PLAYER_ENTERING_WORLD' or kind == 'TRAINER_SHOW' then
        pending = nil; return -- never collect skills learned in Beast Training
    end
    if kind == 'UNIT_SPELLCAST_CHANNEL_START' then
        if unit ~= 'player' or spellID ~= 1515 then return end
        pending = nil
        local _, class = UnitClass('player')
        if issecretvalue and issecretvalue(class) then return end
        if class ~= 'HUNTER' then return end
        local id = ns.NpcID(read(UnitGUID, 'target'))
        local family = read(UnitCreatureFamily, 'target')
        local level = number(read(UnitLevel, 'target'))
        if not id or type(family) ~= 'string' or not level or level < 1 then return end
        if read(UnitPlayerControlled, 'target') or read(UnitIsDeadOrGhost, 'target') then return end
        pending = {id = id, name = read(UnitName, 'target'), family = family,
            level = level, before = petGUID(), started = now(), cast = read(function() return castGUID end)}
        return
    end
    local p = pending
    if not p then return end
    if now() - p.started > 35 then pending = nil; return end
    if kind == 'UNIT_PET' then
        if unit == 'player' then attempt(p) end
    elseif kind == 'SPELLS_CHANGED' or kind == 'PET_BAR_UPDATE' then attempt(p)
    elseif unit == 'player' then
        if spellID ~= 1515 then
            if kind == 'UNIT_SPELLCAST_SUCCEEDED' then pending = nil end
            return
        end
        if p.cast and castGUID ~= p.cast then return end
        if kind == 'UNIT_SPELLCAST_FAILED' or kind == 'UNIT_SPELLCAST_INTERRUPTED' then pending = nil
        elseif kind == 'UNIT_SPELLCAST_CHANNEL_STOP' and not p.stopped then
            p.stopped = now()
            attempt(p)
            if pending == p then retry(p) end
        end
    end
end
local frame = CreateFrame('Frame')
for _, name in ipairs({'UNIT_SPELLCAST_CHANNEL_START', 'UNIT_SPELLCAST_CHANNEL_STOP',
    'UNIT_SPELLCAST_FAILED', 'UNIT_SPELLCAST_INTERRUPTED', 'UNIT_SPELLCAST_SUCCEEDED',
    'UNIT_PET', 'SPELLS_CHANGED', 'PET_BAR_UPDATE', 'TRAINER_SHOW', 'PLAYER_ENTERING_WORLD'}) do
    frame:RegisterEvent(name)
end
frame:SetScript('OnEvent', function(...)
    local ok, err = pcall(event, ...)
    if not ok then ns.lastError = tostring(err); pending = nil end
end)
