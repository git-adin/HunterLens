local _, ns = ...
local read, number = ns.Read, ns.Number
local trainingOpen, castAt, generation = false, nil, 0
local function now() return number(read(GetTime)) or 0 end
local function plain(value)
    if issecretvalue and issecretvalue(value) then return nil end
    if type(value) == 'string' then return value end
end
local function nameOf(id, spell)
    local info = C_Spell and read(C_Spell.GetSpellInfo, id)
    return (type(info) == 'table' and plain(info.name)) or read(GetSpellInfo, id) or spell.name
end
function ns.IsLearned(id)
    return ns.char and ns.char.known[id] == true or false
end
local function mark(id)
    if ns.char and ns.Data.spells[id] and not ns.IsLearned(id) then
        ns.char.known[id] = true
        ns.lastGUID, ns.lastCount = nil, nil
    end
end
local function byName(name, rank)
    if not name or not rank then return nil end
    for id, spell in pairs(ns.Data.spells) do
        if spell.rank == rank and (nameOf(id, spell) == name or spell.name == name) then return id end
    end
end
local function hunter()
    local ok, _, class = pcall(UnitClass, 'player')
    return ok and plain(class) == 'HUNTER'
end

-- Only positive entries in the hunter's own Beast Training window are used.
-- A trainer's offer and a newly tamed pet's spellbook are not learned evidence.
local function scanTraining()
    if not trainingOpen or not hunter() or read(IsTradeskillTrainer) then return end
    if read(UnitExists, 'npc') and not (castAt and now() - castAt <= 3) then return end
    local count = number(read(GetNumTrainerServices))
    if not count then return end
    for i = 1, math.min(count, 300) do
        local ok, name, status, _, _, rankText = pcall(GetTrainerServiceInfo, i)
        name, status, rankText = plain(name), plain(status), plain(rankText)
        if ok and (status == 'available' or status == 'unavailable' or status == 'used') then
            local rank = rankText and tonumber(rankText:match('%d+'))
            local id = byName(name, rank)
            if id then mark(id) end
        end
    end
end
local function schedule()
    local current = generation
    if C_Timer and C_Timer.After then
        C_Timer.After(1.5, function()
            if trainingOpen and current == generation then
                local ok, err = pcall(scanTraining)
                if not ok then ns.lastError = tostring(err) end
            end
        end)
    end
end

local function isLearnMessage(message)
    for _, template in ipairs({ERR_LEARN_ABILITY_S or 'You have learned a new ability: %s.',
        ERR_LEARN_SPELL_S or 'You have learned a new spell: %s.',
        ERR_LEARN_PASSIVE_S or 'You have learned a new passive effect: %s.'}) do
        local at = template:find('%%s')
        if at then
            local prefix, suffix = template:sub(1, at - 1), template:sub(at + 2)
            if message:sub(1, #prefix) == prefix and (#suffix == 0 or message:sub(-#suffix) == suffix) then return true end
        end
    end
    return false
end
local function learnedMessage(message)
    message = plain(message)
    if not message or not hunter() or not isLearnMessage(message) then return end
    for id, label in message:gmatch('|Hspell:(%d+)[^|]*|h%[(.-)%]|h') do
        id = tonumber(id)
        if ns.Data.spells[id] then mark(id)
        else
            -- Forever can link a hunter learning spell instead of the pet rank.
            local name, rank = label:match('^(.-)%s+%(%D*(%d+)%)$')
            local named = byName(name, tonumber(rank))
            if named then mark(named)
            else
                -- A rank-less learning message can be resolved from exactly one
                -- matching skill on the current pet; the message is the proof.
                local SB = C_SpellBook
                local count = SB and number(read(SB.HasPetSpells))
                local bank = Enum and Enum.SpellBookSpellBank and Enum.SpellBookSpellBank.Pet
                local found, ambiguous
                for i = 1, math.min(count or 0, 100) do
                    local info = read(SB.GetSpellBookItemInfo, i, bank)
                    local sid = type(info) == 'table' and number(info.spellID)
                    local spell = sid and ns.Data.spells[sid]
                    if spell and (nameOf(sid, spell) == label or spell.name == label) then
                        if found and found ~= sid then ambiguous = true end
                        found = sid
                    end
                end
                if found and not ambiguous then mark(found) end
            end
        end
    end
end
local frame = CreateFrame('Frame')
for _, event in ipairs({'TRAINER_SHOW','TRAINER_UPDATE','TRAINER_CLOSED',
    'UNIT_SPELLCAST_SUCCEEDED','CHAT_MSG_SYSTEM'}) do frame:RegisterEvent(event) end
frame:SetScript('OnEvent', function(_, event, unit, _, spellID)
    local ok, err = pcall(function()
        if event == 'CHAT_MSG_SYSTEM' then learnedMessage(unit)
        elseif event == 'TRAINER_SHOW' then
            trainingOpen, generation = true, generation + 1
            schedule()
        elseif event == 'TRAINER_CLOSED' then trainingOpen, generation = false, generation + 1
        elseif event == 'TRAINER_UPDATE' and trainingOpen then schedule()
        elseif event == 'UNIT_SPELLCAST_SUCCEEDED' and unit == 'player' and spellID == 5149 then
            castAt = now()
            if trainingOpen then schedule() end
        end
    end)
    if not ok then ns.lastError = tostring(err) end
end)
