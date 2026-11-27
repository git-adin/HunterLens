local addonName, ns = ...
local D = ns.Data
local secret = issecretvalue or function() return false end

-- All unit data can be unavailable or protected in Forever combat.
local function read(fn, ...)
    if type(fn) ~= 'function' then return nil end
    local ok, value = pcall(fn, ...)
    if ok and not secret(value) then return value end
end
local function number(value)
    return not secret(value) and type(value) == 'number' and value == value and value or nil
end
ns.Read, ns.Number = read, number
function ns.NpcID(guid)
    if secret(guid) or type(guid) ~= 'string' then return nil end
    return tonumber(guid:match('^Creature%-%d+%-%d+%-%d+%-%d+%-(%d+)%-'))
end
local function cleanText(text)
    if secret(text) or type(text) ~= 'string' then return nil end
    return text:gsub('|c%x%x%x%x%x%x%x%x', ''):gsub('|r', ''):match('^%s*(.-)%s*$')
end
local function nativeTameability(tooltip, data)
    local yes = cleanText(_G.TAMEABLE or 'Tameable')
    local no = cleanText(_G.NOT_TAMEABLE or 'Not tameable')
    local function check(text)
        text = cleanText(text)
        if text == no then return false end
        if text == yes then return true end
        if text then
            local lower = text:lower()
            if lower == 'cannot be tamed' or lower == 'not tameable' or lower == 'not tamable' then return false end
            if lower == 'tameable' or lower == 'tamable' or lower == 'can be tamed' then return true end
        end
    end
    if data and not secret(data.lines) and type(data.lines) == 'table' then
        for _, line in ipairs(data.lines) do
            local value = check(line.leftText)
            if value ~= nil then return value end
            value = check(line.rightText)
            if value ~= nil then return value end
        end
    end
    -- Legacy tooltip path. Exact matches avoid treating descriptions as evidence.
    local name = read(tooltip.GetName, tooltip)
    local count = number(read(tooltip.NumLines, tooltip)) or 0
    if name then
        for i = 1, count do
            local font = _G[name .. 'TextLeft' .. i]
            local value = font and check(read(font.GetText, font))
            if value ~= nil then return value end
        end
    end
end
local function loreRecord(db, id, level, live)
    local map = C_Map and number(read(C_Map.GetBestMapForUnit, 'player'))
    if not map then return nil end
    if live ~= nil then
        db.beastLore = db.beastLore or {}
        db.beastLore[id] = db.beastLore[id] or {}
        db.beastLore[id][map] = db.beastLore[id][map] or {}
        db.beastLore[id][map].tameable = live
        if level and level > 0 then db.beastLore[id][map][level] = {tameable = live} end
    end
    local entry = db.beastLore and db.beastLore[id] and db.beastLore[id][map]
    if type(entry) ~= 'table' then return nil end
    if type(entry.tameable) == 'boolean' then return entry.tameable end
    -- Upgrade 0.1.5's per-level observations without discarding a saved negative.
    -- Conflicting older observations need a fresh Beast Lore result.
    local result, found
    for key, sample in pairs(entry) do
        if type(key) == 'number' and type(sample) == 'table' and type(sample.tameable) == 'boolean' then
            if found and result ~= sample.tameable then return nil end
            result, found = sample.tameable, true
        end
    end
    if found then entry.tameable = result; return result end
end
local function blocked(id, level)
    local map = C_Map and read(C_Map.GetBestMapForUnit, 'player')
    for _, b in ipairs(D.blocked) do
        if b.npc == id then
            local matchMap = b.karten == nil or #b.karten == 0
            for _, m in ipairs(b.karten or {}) do if m == map then matchMap = true end end
            local levels = b.stufen
            local matchLevel = not levels or (level and level >= levels[1] and level <= (levels[2] or levels[1]))
            if matchMap and matchLevel then return true end
        end
    end
end
local function spellName(id, fallback)
    local info = C_Spell and read(C_Spell.GetSpellInfo, id)
    local name = type(info) == 'table' and not secret(info.name) and info.name
    return name or read(GetSpellInfo, id) or fallback
end

-- Return plain lines separately from rendering so behavior can be checked offline.
function ns.Lines(unit, data, tooltip)
    local db = ns.db
    if not db or not db.enabled then return nil end
    local _, class = UnitClass('player')
    if db.huntersOnly and (secret(class) or class ~= 'HUNTER') then return nil end
    local guid = read(UnitGUID, unit)
    if data and not secret(data.guid) and data.guid and data.guid ~= guid then return nil end
    local id = ns.NpcID(guid)
    if not id or read(UnitIsPlayer, unit) or read(UnitPlayerControlled, unit) then return nil end
    local beast = D.beasts[id]
    local kind = read(UnitCreatureType, unit)
    -- Localized creature type is paired with a numeric type ID on Forever.
    local ok, _, typeID = pcall(UnitCreatureType, unit)
    typeID = ok and number(typeID)
    if typeID and typeID ~= 1 then return nil end
    if not typeID and kind ~= (_G.BEAST or 'Beast') then return nil end
    local level = number(read(UnitLevel, unit))
    if ns.ObservedBeast then beast = ns.ObservedBeast(id, level, beast) end
    local playerLevel = number(read(UnitLevel, 'player'))
    local tame = nativeTameability(tooltip, data)
    local native = tame ~= nil
    local evidence
    local ownerType = Enum and Enum.TooltipDataLineType and Enum.TooltipDataLineType.UnitOwner
    if ownerType and data and not secret(data.lines) and type(data.lines) == 'table' then
        for _, line in ipairs(data.lines) do
            if not secret(line.type) and line.type == ownerType then tame, evidence = false, 'owned' end
        end
    end
    if tame ~= nil then evidence = evidence or 'Beast Lore'
    elseif beast and beast.localTame then tame, evidence = true, 'your tame'
    elseif loreRecord(db, id, level) ~= nil then tame, evidence = loreRecord(db, id, level), 'saved Beast Lore'
    elseif blocked(id, level) or (beast and beast.untameable) then tame, evidence = false, 'reported'
    elseif beast and beast.tamed then tame, evidence = true, 'tame recorded' end
    if native and evidence ~= 'owned' then loreRecord(db, id, level, tame) end
    local status, color
    if tame == false then status, color = 'No (' .. evidence .. ')', 'bad'
    elseif tame == true then status, color = 'Yes (' .. evidence .. ')', 'good'
    elseif beast then status, color = 'Listed; not yet confirmed', 'muted'
    else status, color = 'Unknown - use Beast Lore', 'muted' end
    local lines = native and {} or {{'Tameable', status, color}}
    if tame ~= false then
        if level and playerLevel and level > playerLevel then
            lines[#lines + 1] = {'Tame now', 'No - above your level', 'bad'}
        elseif read(UnitIsDeadOrGhost, unit) then
            lines[#lines + 1] = {'Tame now', 'No - dead', 'bad'}
        elseif tame == true then
            lines[#lines + 1] = {'Tame now', 'Requires Tame Beast and an available pet slot', 'muted'}
        end
    end
    local family = read(UnitCreatureFamily, unit) or (beast and beast.family)
    if family then lines[#lines + 1] = {'Family', family} end
    local speed = number(read(UnitAttackSpeed, unit))
    lines[#lines + 1] = {'Attack speed (wild)', speed and speed > 0 and string.format('%.2f sec', speed) or 'Unavailable', 'muted'}
    local tamedSpeed = beast and beast.speed
    local observedSpeed = beast and beast.observedSpeed
    if tame ~= false then lines[#lines + 1] = {'Attack speed (tamed)', tamedSpeed and
        string.format('%.2f sec%s', tamedSpeed, beast.speedConfidence == 2 and ' (unconfirmed)' or ' (recorded)') or 'Unknown',
        tamedSpeed and nil or 'muted'} end
    if observedSpeed and not tamedSpeed and tame ~= false then
        lines[#lines + 1] = {'Attack speed (observed pet)', string.format('%.2f sec (may include buffs)', observedSpeed), 'muted'}
    end
    local count = 0
    if tame ~= false then
        for _, skill in ipairs(beast and beast.skills or {}) do
            local spell = D.spells[skill.id]
            -- Never present a rank above this individual creature's level as a teaching source.
            if spell and (not level or level < 1 or not spell.level or level >= spell.level) then
                local label = spellName(skill.id, spell.name) .. (spell.rank and ' (Rank ' .. spell.rank .. ')' or '')
                if ns.IsLearned and ns.IsLearned(skill.id) then label = label .. ' |cff80c080(learned)|r' end
                lines[#lines + 1] = {count == 0 and 'Skills from taming' or ' ', label ..
                    (skill.confidence == 2 and ' - unconfirmed' or ''), skill.confidence == 2 and 'muted' or nil}
                count = count + 1
            end
        end
        if count == 0 then lines[#lines + 1] = {'Skills from taming', 'Unknown - no verified list', 'muted'}
        else lines[#lines + 1] = {'', 'Use the tamed pet to learn its skills.', 'muted'} end
    end
    local expanded = db.details or read(IsShiftKeyDown)
    if expanded then
        lines[#lines + 1] = {'NPC', tostring(id), 'muted'}
        lines[#lines + 1] = {'Data', D.date .. ' | /hl sources', 'muted'}
    else
        local summary = tame == true and 'Tameable' or (tame == false and 'Not tameable' or 'Taming unconfirmed')
        local compact = {}
        if native then
            if family then compact[#compact + 1] = {'', family, 'muted'} end
        else compact[#compact + 1] = {'', (family and family .. ' | ' or '') .. summary, color} end
        if tame ~= false and level and playerLevel and level > playerLevel then
            compact[#compact + 1] = {'', 'Above your level', 'bad'}
        elseif tame ~= false and read(UnitIsDeadOrGhost, unit) then
            compact[#compact + 1] = {'', 'Cannot tame while dead', 'bad'}
        end
        if tamedSpeed and tame ~= false then
            compact[#compact + 1] = {'Attack', string.format('%.2f sec (tamed)%s', tamedSpeed,
                beast.speedConfidence == 2 and ' - unconfirmed' or '')}
        elseif observedSpeed and tame ~= false then
            compact[#compact + 1] = {'Attack', string.format('%.2f sec (observed pet)', observedSpeed)}
        elseif speed and speed > 0 then
            compact[#compact + 1] = {'Attack', string.format('%.2f sec (wild)', speed), 'muted'}
        end
        local skills = {}
        if tame ~= false then
            for _, skill in ipairs(beast and beast.skills or {}) do
                local spell = D.spells[skill.id]
                if spell and (not level or level < 1 or not spell.level or level >= spell.level) then
                    skills[#skills + 1] = spellName(skill.id, spell.name) ..
                        (spell.rank and ' ' .. spell.rank or '') ..
                        (ns.IsLearned and ns.IsLearned(skill.id) and ' |cff80c080(learned)|r' or '') ..
                        (skill.confidence == 2 and ' (unconfirmed)' or '')
                end
            end
        end
        for i, skill in ipairs(skills) do
            compact[#compact + 1] = {i == 1 and 'Teaches' or ' ', skill}
        end
        lines = compact
    end
    return lines, guid
end

local colors = {good = {.3, 1, .3}, bad = {1, .3, .3}, muted = {.65, .65, .65}}
local function append(tooltip, data)
    if tooltip ~= GameTooltip then return end
    local _, unit = tooltip:GetUnit()
    if secret(unit) then return end
    if not unit and data and UnitTokenFromGUID then unit = read(UnitTokenFromGUID, data.guid) end
    if not unit then return end
    local lines, guid = ns.Lines(unit, data, tooltip)
    if not lines then return end
    -- A post-call can repeat without clearing; avoid appending the same section.
    local n = number(read(tooltip.NumLines, tooltip))
    if ns.lastGUID == guid and n and n == ns.lastCount then return end
    if ns.db.details or read(IsShiftKeyDown) then
        tooltip:AddLine(' ')
        tooltip:AddLine('HunterLens', .55, .85, .3)
    end
    for _, line in ipairs(lines) do
        local c = colors[line[3]] or {1, 1, 1}
        if line[1] == '' then
            tooltip:AddLine(line[2], c[1], c[2], c[3], true)
        else
            tooltip:AddDoubleLine(line[1], line[2], .75, .75, .75, c[1], c[2], c[3])
        end
    end
    ns.lastGUID, ns.lastCount = guid, number(read(tooltip.NumLines, tooltip))
    tooltip:Show()
end
local function postCall(tooltip, data)
    local ok, err = pcall(append, tooltip, data)
    if not ok then ns.lastError = tostring(err) end
end
local function printLine(text)
    if DEFAULT_CHAT_FRAME then DEFAULT_CHAT_FRAME:AddMessage('|cff8cd94dHunterLens:|r ' .. text) end
end
function ns.Command(message)
    local cmd = (message or ''):lower():match('^%s*(.-)%s*$')
    if cmd == 'on' then ns.db.enabled = true
    elseif cmd == 'off' then ns.db.enabled = false
    elseif cmd == 'all' then ns.db.huntersOnly = false
    elseif cmd == 'hunters' then ns.db.huntersOnly = true
    elseif cmd == 'details' then ns.db.details = not ns.db.details
    elseif cmd == 'sources' then
        printLine('Data: TrueshotLodge (https://github.com/chazlander/TrueshotLodge) and Forever Hunter Pets (https://github.com/Jazzman1976/Forever-Hunter-Pets), MIT. Snapshot ' .. D.date .. '.')
        return
    elseif cmd == 'debug' then printLine(ns.lastError or 'No tooltip errors recorded.'); return
    else printLine('/hl on | off | all | hunters | details | sources | debug'); return end
    ns.lastGUID, ns.lastCount = nil, nil
    printLine((ns.db.enabled and 'Enabled' or 'Disabled') .. '; ' .. (ns.db.huntersOnly and 'hunters only.' or 'all classes.'))
end
local frame = CreateFrame('Frame')
frame:RegisterEvent('ADDON_LOADED')
frame:RegisterEvent('PLAYER_LOGIN')
frame:SetScript('OnEvent', function(self, event, name)
    if event == 'ADDON_LOADED' and name == addonName then
        if type(HunterLensDB) ~= 'table' then HunterLensDB = {} end
        ns.db = HunterLensDB
        if type(HunterLensCharDB) ~= 'table' then HunterLensCharDB = {} end
        if type(HunterLensCharDB.known) ~= 'table' then HunterLensCharDB.known = {} end
        ns.char = HunterLensCharDB
        if ns.db.enabled == nil then ns.db.enabled = true end
        if ns.db.huntersOnly == nil then ns.db.huntersOnly = true end
        SLASH_HUNTERLENS1, SLASH_HUNTERLENS2 = '/hl', '/hunterlens'
        SlashCmdList.HUNTERLENS = ns.Command
    elseif event == 'PLAYER_LOGIN' and not ns.hooked then
        ns.hooked = true
        GameTooltip:HookScript('OnTooltipCleared', function()
            ns.lastGUID, ns.lastCount = nil, nil
        end)
        if TooltipDataProcessor and TooltipDataProcessor.AddTooltipPostCall and Enum and Enum.TooltipDataType then
            TooltipDataProcessor.AddTooltipPostCall(Enum.TooltipDataType.Unit, postCall)
        else
            GameTooltip:HookScript('OnTooltipSetUnit', postCall)
        end
    end
end)
