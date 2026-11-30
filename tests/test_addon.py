"""Behavior tests running the shipped addon in Lua 5.1, without a WoW client."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / '.tools'))
sys.path.insert(0, str(ROOT / '.tools'))
from lupa.lua51 import LuaRuntime

MOCK = r'''
frames={}; callbacks={}; SlashCmdList={}; chat={}
local supportedEvents={ADDON_LOADED=true,PLAYER_LOGIN=true,PLAYER_ENTERING_WORLD=true,
 UNIT_SPELLCAST_CHANNEL_START=true,UNIT_SPELLCAST_CHANNEL_STOP=true,
 UNIT_SPELLCAST_FAILED=true,UNIT_SPELLCAST_INTERRUPTED=true,UNIT_SPELLCAST_SUCCEEDED=true,
 UNIT_PET=true,SPELLS_CHANGED=true,PET_BAR_UPDATE=true,TRAINER_SHOW=true,
 TRAINER_UPDATE=true,TRAINER_CLOSED=true,CHAT_MSG_SYSTEM=true}
DEFAULT_CHAT_FRAME={AddMessage=function(_,text) chat[#chat+1]=text end}
Enum={TooltipDataType={Unit=1},TooltipDataLineType={UnitOwner=99}}
TooltipDataProcessor={AddTooltipPostCall=function(_,fn) callbacks.post=fn end}
function CreateFrame()
 local f={events={}}; frames[#frames+1]=f
 function f:RegisterEvent(name)
  assert(supportedEvents[name], 'Attempt to register unknown event '..tostring(name))
  self.events[name]=true
 end
 function f:SetScript(event,fn) self[event]=fn end
 return f
end
function fire(event,...) for _,f in ipairs(frames) do if f.events[event] then f.OnEvent(f,event,...) end end end
playerLevel=60; creatureLevel=10; class='HUNTER'; kind='Beast'; typeID=1
id=118; speed=1.5; controlled=false; dead=false; map=1429
function UnitClass() return 'Hunter',class end
function UnitGUID() return 'Creature-0-1-0-1-'..id..'-0000ABCDEF' end
function UnitCreatureType() return kind,typeID end
function UnitCreatureFamily() return 'Wolf' end
function UnitIsPlayer() return false end
function UnitPlayerControlled() return controlled end
function UnitLevel(unit) if unit=='player' then return playerLevel end return creatureLevel end
function UnitAttackSpeed() return speed end
function UnitIsDeadOrGhost() return dead end
C_Map={GetBestMapForUnit=function() return map end}
C_Spell={GetSpellInfo=function(id) if id==17255 then return {name='Localized Bite'} end end}
SECRET={}; function issecretvalue(v) return v==SECRET end
GameTooltip={lines={},unit='mouseover',scripts={}}
function GameTooltip:GetUnit() return 'Prowler',self.unit end
function GameTooltip:NumLines() return #self.lines end
function GameTooltip:GetName() return nil end
function GameTooltip:AddLine(text) self.lines[#self.lines+1]=text end
function GameTooltip:AddDoubleLine(left,right) self.lines[#self.lines+1]=left..': '..right end
function GameTooltip:Show() end
function GameTooltip:HookScript(event,fn) self.scripts[event]=fn end
function clear() GameTooltip.lines={};GameTooltip.scripts.OnTooltipCleared() end
function text() return table.concat(GameTooltip.lines,'\n') end
function hover(data) callbacks.post(GameTooltip,data or {guid=UnitGUID()}) end
'''


class AddonTests(unittest.TestCase):
    def recording_mock(self):
        self.lua.execute(r'''
          clock=100;timers={};pet=nil;petBook={};id=999998;creatureLevel=39
          ns.db.details=false
          local originalGUID=UnitGUID
          function UnitGUID(unit) if unit=='pet' then return pet and pet.guid end return originalGUID(unit) end
          function UnitExists(unit) return unit=='pet' and pet~=nil end
          function UnitLevel(unit)
            if unit=='pet' then return pet and pet.level end
            return unit=='player' and playerLevel or creatureLevel
          end
          function UnitCreatureFamily(unit) return unit=='pet' and pet and pet.family or 'Cat' end
          function UnitName(unit) return unit=='pet' and pet and pet.name or 'Wildplains Patriarch' end
          function UnitAttackSpeed(unit) return unit=='pet' and pet and pet.speed or 1.3 end
          function GetTime() return clock end
          function time() return 100000+clock end
          C_Timer={After=function(delay,fn) timers[#timers+1]={at=clock+delay,fn=fn} end}
          function tick(seconds)
            clock=clock+seconds;local queue=timers;timers={}
            for _,t in ipairs(queue) do if t.at<=clock then t.fn() else timers[#timers+1]=t end end
          end
          Enum.SpellBookSpellBank={Pet=1}
          C_SpellBook={HasPetSpells=function() return #petBook end,
            GetSpellBookItemInfo=function(i) return {spellID=petBook[i]} end}
          function start() fire('UNIT_SPELLCAST_CHANNEL_START','player','Cast-1',1515) end
          function stop() fire('UNIT_SPELLCAST_CHANNEL_STOP','player','Cast-1',1515) end
          function newPet()
            pet={guid='Pet-0-165189-SLOT1',name='Cat',family='Cat',level=39,speed=1.3}
            fire('UNIT_PET','player')
          end
        ''')

    def setUp(self):
        self.lua = LuaRuntime(unpack_returned_tuples=True)
        self.lua.execute(MOCK)
        self.ns = self.lua.table()
        self.lua.globals().ns = self.ns
        for file in ['Data.lua', 'Core.lua', 'Observe.lua', 'Learned.lua']:
            self.lua.execute((ROOT / 'HunterLens' / file).read_text(encoding='utf-8'), 'HunterLens', self.ns)
        self.lua.execute("fire('ADDON_LOADED','HunterLens');fire('PLAYER_LOGIN');ns.db.details=true")

    def test_real_data_localized_skill_rank_and_speed(self):
        self.lua.execute("hover(); assert(text():find('Localized Bite %(Rank 2%)')); assert(text():find('1.50 sec')); assert(text():find('Yes %(tame recorded%)')); assert(not ns.lastError)")

    def test_duplicate_and_recycled_tooltip(self):
        self.lua.execute("hover(); local n=#GameTooltip.lines; hover();assert(#GameTooltip.lines==n);clear();id=999999;hover();assert(text():find('Unknown %- use Beast Lore'));assert(not text():find('Localized Bite')); assert(not ns.lastError)")

    def test_level_dead_and_skill_requirements(self):
        self.lua.execute("creatureLevel=7;hover();assert(not text():find('Localized Bite')); clear();creatureLevel=11;playerLevel=10;hover();assert(text():find('above your level'));clear();playerLevel=60;dead=true;hover();assert(text():find('No %- dead'))")

    def test_beast_lore_overrides_snapshot(self):
        self.lua.execute("hover({guid=UnitGUID(),lines={{leftText='Not tameable'}}});assert(ns.db.beastLore[id][map][creatureLevel].tameable==false);assert(not text():find('Tameable:')); assert(not text():find('Skills from taming')); clear();id=999999;hover({guid=UnitGUID(),lines={{leftText='|cffffffffTameable|r'}}});assert(ns.db.beastLore[id][map][creatureLevel].tameable==true)")

    def test_ownership_type_and_class_filter(self):
        self.lua.execute("controlled=true;hover();assert(#GameTooltip.lines==0);controlled=false;typeID=3;hover();assert(#GameTooltip.lines==0);typeID=1;class='MAGE';hover();assert(#GameTooltip.lines==0);ns.Command('all');hover();assert(#GameTooltip.lines>0); clear();ns.Command('off');hover();assert(#GameTooltip.lines==0)")

    def test_secret_values_and_mismatched_guid(self):
        self.lua.execute("speed=SECRET;creatureLevel=SECRET;hover();assert(text():find('Unavailable'));assert(not ns.lastError);clear();hover({guid='Creature-0-1-0-1-999-ABC'});assert(#GameTooltip.lines==0);hover({guid=SECRET});assert(#GameTooltip.lines>0)")

    def test_uncertain_and_absent_data_are_explicit(self):
        self.lua.execute("id=999998;ns.Data.beasts[id]={skills={{id=17255,confidence=2}}};hover();assert(text():find('Listed; not yet confirmed'));assert(text():find('unconfirmed'));assert(text():find('Attack speed %(tamed%): Unknown'));clear();id=999999;hover();assert(text():find('Unknown %- no verified list'))")

    def test_scoped_untameable_and_owner(self):
        self.lua.execute("id=3939;map=1413;hover();assert(text():find('No %(reported%)'));clear();map=1429;hover();assert(not text():find('No %(reported%)'));clear();id=118;hover({guid=UnitGUID(),lines={{type=99,leftText='Someone else'}}});assert(text():find('No %(owned%)'))")

    def test_saved_options_sources_and_legacy_hook(self):
        self.lua.execute("ns.db.details=false;ns.Command('details');hover();assert(text():find('NPC: 118'));ns.Command('sources');assert(chat[#chat]:find('TrueshotLodge'));clear();ns.hooked=nil;TooltipDataProcessor=nil;fire('PLAYER_LOGIN');assert(GameTooltip.scripts.OnTooltipSetUnit);GameTooltip.scripts.OnTooltipSetUnit(GameTooltip);assert(#GameTooltip.lines>0)")

    def test_new_taming_exclusions_are_scoped_to_map_2521(self):
        self.lua.execute('''
            for _, npc in ipairs({256108, 256518}) do
                id=npc; map=2521; clear(); hover()
                assert(text():find('No %(reported%)'))
                map=1429; clear(); hover()
                assert(not text():find('No %(reported%)'))
            end
        ''')

    def test_snapshot_integrity(self):
        self.lua.execute('''
          local n=0
          for id,b in pairs(ns.Data.beasts) do
            n=n+1;assert(type(id)=='number');assert(type(b.name)=='string')
            if b.speed then assert(b.speed>=0.5 and b.speed<=5) end
            local have={}
            for _,s in ipairs(b.skills) do
              assert(ns.Data.spells[s.id]);assert(not have[s.id]);have[s.id]=true
              assert(s.confidence==1 or s.confidence==2)
            end
          end
          assert(n>=800)
        ''')

    def test_reviewed_juvenile_vuldren_teacher(self):
        self.lua.execute("id=250873;creatureLevel=1;hover();assert(text():find('Bite %(Rank 1%)'));assert(not text():find('Unknown %- no verified list'));assert(not ns.lastError)")
        manifest = json.loads((ROOT / "tools/source_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(self.lua.eval("ns.Data.date"), manifest["checked"])

    def test_compact_missing_data_matches_screenshot_case(self):
        self.lua.execute("ns.db.details=false;id=999998;ns.Data.beasts[id]={skills={}};speed=2;hover();assert(#GameTooltip.lines==2);assert(text():find('Wolf | Taming unconfirmed',1,true));assert(text():find('2.00 sec %(wild%)'));assert(not text():find('HunterLens'));assert(not text():find('Unknown'));assert(not ns.lastError)")

    def test_compact_known_skills_and_shift_details(self):
        self.lua.execute("ns.db.details=false;hover();assert(#GameTooltip.lines==3);assert(text():find('Wolf | Tameable',1,true));assert(text():find('Teaches: Localized Bite 2',1,true));assert(text():find('%(tamed%)'));assert(not text():find('Requires Tame Beast'));clear();function IsShiftKeyDown() return true end;hover();assert(text():find('HunterLens'));assert(text():find('NPC: 118'));assert(text():find('Attack speed %(wild%)'));assert(not ns.lastError)")

    def test_compact_preserves_restrictions_and_uncertainty(self):
        self.lua.execute("ns.db.details=false;playerLevel=1;hover();assert(text():find('Above your level'));clear();hover({guid=UnitGUID(),lines={{leftText='Not tameable'}}});assert(ns.db.beastLore[id][map][creatureLevel].tameable==false);assert(not text():find('Teaches'));clear();id=999998;ns.Data.beasts[id]={skills={{id=17255,confidence=2}}};hover();assert(text():find('Localized Bite 2 %(unconfirmed%)'));assert(not ns.lastError)")

    def test_successful_tame_records_delayed_book_and_persists(self):
        self.recording_mock()
        self.lua.execute("hover();assert(text():find('Taming unconfirmed'));start();stop();newPet();assert(ns.db.observations[id].tamed);petBook={17255,2649};tick(.5);clear();hover();assert(text():find('Cat | Tameable',1,true));assert(text():find('Localized Bite 2',1,true));assert(text():find('1.30 sec %(observed pet%)'));assert(not text():find('Growl'));assert(not ns.Data.beasts[id]);fire('ADDON_LOADED','HunterLens');clear();hover();assert(text():find('Tameable'));assert(not ns.lastError)")

    def test_failed_and_interrupted_tames_never_confirm(self):
        self.recording_mock()
        self.lua.execute("start();fire('UNIT_SPELLCAST_INTERRUPTED','player','Cast-1',1515);stop();petBook={17255};newPet();tick(1);assert(not ns.db.observations);pet=nil;start();fire('UNIT_SPELLCAST_FAILED','player','Cast-1',1515);stop();newPet();assert(not ns.db.observations);assert(not ns.lastError)")

    def test_expired_attempt_wrong_pet_and_summoning_are_ignored(self):
        self.recording_mock()
        self.lua.execute("start();stop();tick(11);newPet();assert(not ns.db.observations);pet=nil;start();stop();pet={guid='Pet-other',name='Wolf',family='Wolf',level=39};fire('UNIT_PET','player');assert(not ns.db.observations);pet=nil;start();stop();fire('UNIT_SPELLCAST_SUCCEEDED','player','Other',883);newPet();assert(not ns.db.observations);assert(not ns.lastError)")

    def test_training_and_later_skill_changes_do_not_pollute_tame(self):
        self.recording_mock()
        self.lua.execute("start();stop();petBook={17255};newPet();petBook={17256};fire('SPELLS_CHANGED');tick(1);assert(ns.db.observations[id].levels[39].skills[1].id==17255);id=999997;pet=nil;petBook={};start();stop();newPet();fire('TRAINER_SHOW');petBook={17256};tick(1);assert(ns.db.observations[id].tamed);assert(not ns.db.observations[id].levels[39].skills);assert(not ns.lastError)")

    def test_local_skills_are_level_scoped_and_live_lore_wins(self):
        self.recording_mock()
        self.lua.execute("start();stop();petBook={17255};newPet();creatureLevel=40;hover();assert(text():find('Tameable'));assert(not text():find('Localized Bite'));clear();creatureLevel=39;hover({guid=UnitGUID(),lines={{leftText='Not tameable'}}});assert(ns.db.beastLore[id][map][creatureLevel].tameable==false);assert(not text():find('Teaches'));assert(not ns.lastError)")

    def test_target_changes_cannot_change_recorded_origin(self):
        self.recording_mock()
        self.lua.execute("start();id=999997;stop();petBook={17255};newPet();assert(ns.db.observations[999998].tamed);assert(not ns.db.observations[999997]);assert(not ns.lastError)")

    def test_forever_event_registration_and_recorder_startup(self):
        self.lua.execute("local ok=pcall(function() CreateFrame():RegisterEvent('CRAFT_SHOW') end);assert(not ok);local recorder=frames[2];assert(recorder.events.TRAINER_SHOW);assert(recorder.events.PLAYER_ENTERING_WORLD);assert(type(recorder.OnEvent)=='function')")
        self.recording_mock()
        self.lua.execute("start();stop();petBook={17255};newPet();assert(ns.db.observations[id].tamed);assert(not ns.lastError)")

    def test_cannot_be_tamed_is_saved_without_duplicate_status(self):
        self.lua.execute("id=263307;creatureLevel=37;hover({guid=UnitGUID(),lines={{leftText='|cffff0000Cannot Be Tamed|r'}}});assert(ns.db.beastLore[id][map][37].tameable==false);assert(not text():find('Tameable:'));assert(not text():find('Attack speed %(tamed%)'));assert(not text():find('Unknown'));clear();fire('ADDON_LOADED','HunterLens');hover();assert(text():find('No %(saved Beast Lore%)'));assert(not text():find('Skills from taming'));assert(not ns.lastError)")

    def test_lore_scope_and_current_result_overrides_saved(self):
        self.lua.execute("id=263307;hover({guid=UnitGUID(),lines={{rightText='Cannot Be Tamed'}}});clear();map=1430;hover();assert(text():find('Unknown %- use Beast Lore'));clear();map=1429;creatureLevel=11;hover();assert(text():find('No %(saved Beast Lore%)'));clear();creatureLevel=10;hover({guid=UnitGUID(),lines={{leftText='Can Be Tamed'}}});assert(ns.db.beastLore[id][map][10].tameable==true);clear();hover();assert(text():find('Yes %(saved Beast Lore%)'));assert(not ns.lastError)")

    def test_ownership_does_not_become_saved_beast_lore(self):
        self.lua.execute("id=999999;hover({guid=UnitGUID(),lines={{type=99,leftText='Owner'}}});assert(not ns.db.beastLore);clear();hover({guid=UnitGUID(),lines={{leftText='Cannot Be Tamed'},{type=99,leftText='Owner'}}});assert(not ns.db.beastLore);assert(not ns.lastError)")

    def test_glade_viper_lore_applies_to_other_spawns_and_levels(self):
        self.lua.execute("id=263307;creatureLevel=37;ns.db.details=false;hover({guid=UnitGUID(),lines={{leftText='Cannot Be Tamed'}}});clear();creatureLevel=38;hover();assert(text():find('Not tameable',1,true));assert(not text():find('unconfirmed'));clear();id=263308;hover();assert(text():find('Taming unconfirmed'));assert(not ns.lastError)")

    def test_old_level_scoped_negative_is_migrated(self):
        self.lua.execute("id=263307;ns.db.beastLore={[id]={[map]={[37]={tameable=false}}}};creatureLevel=38;hover();assert(text():find('No %(saved Beast Lore%)'));assert(ns.db.beastLore[id][map].tameable==false);assert(not ns.lastError)")

    def test_old_conflicting_lore_requires_new_observation(self):
        self.lua.execute("id=263307;ns.db.beastLore={[id]={[map]={[37]={tameable=false},[38]={tameable=true}}}};hover();assert(text():find('Unknown %- use Beast Lore'));clear();hover({guid=UnitGUID(),lines={{leftText='Cannot Be Tamed'}}});clear();creatureLevel=39;hover();assert(text():find('No %(saved Beast Lore%)'));assert(not ns.lastError)")

    def test_reviewed_wowhead_catalog_excludes_confirmed_removals(self):
        ids = [int(line) for line in (ROOT / 'tools/wowhead_catalog_ids.txt').read_text().splitlines()]
        self.assertEqual(len(ids), 685)
        self.assertEqual(len(set(ids)), 685)
        # The archived catalog predates the removal of Broodmother Valraxx.
        self.assertEqual(set(ids) - set(self.ns.Data.beasts.keys()), {264082})

    def test_wildplains_patriarch_reviewed_skills_and_speed(self):
        self.lua.execute("ns.db.details=false;id=259054;creatureLevel=39;hover();assert(text():find('Tameable'));assert(text():find('1.30 sec %(tamed%)'));assert(text():find('Cower 4',1,true));assert(not ns.lastError)")

    def test_review_does_not_import_underlevel_rank_or_family_learn_list(self):
        self.lua.execute("for _,s in ipairs(ns.Data.beasts[255174].skills) do assert(s.id~=1264481) end;ns.db.details=false;id=272401;creatureLevel=60;hover();assert(text():find('Lightning Breath 6',1,true));assert(text():find('Dive 3',1,true));assert(not text():find('Bite'));assert(not ns.lastError)")

    def test_learning_message_tags_exact_rank_and_persists_per_character(self):
        self.lua.execute("ns.db.details=false;hover();assert(not text():find('%(learned%)'));fire('CHAT_MSG_SYSTEM','You have learned a new ability: |Hspell:17255|h[Localized Bite]|h.');clear();hover();assert(text():find('Localized Bite 2 |cff80c080(learned)|r',1,true));assert(ns.IsLearned(17255));assert(not ns.IsLearned(17256));fire('ADDON_LOADED','HunterLens');assert(ns.IsLearned(17255));HunterLensCharDB={};fire('ADDON_LOADED','HunterLens');assert(not ns.IsLearned(17255));assert(not ns.lastError)")

    def test_pet_ability_alone_and_unrelated_chat_never_mark_learned(self):
        self.recording_mock()
        self.lua.execute("petBook={17255};newPet();fire('SPELLS_CHANGED');fire('CHAT_MSG_SYSTEM','Someone mentions |Hspell:17255|h[Bite]|h.');assert(not ns.IsLearned(17255));fire('CHAT_MSG_SYSTEM',SECRET);assert(not ns.IsLearned(17255));assert(not ns.lastError)")

    def test_own_training_window_syncs_visible_ranks_but_npc_offers_do_not(self):
        self.recording_mock()
        self.lua.execute("function GetNumTrainerServices() return 1 end;function GetTrainerServiceInfo() return 'Localized Bite','available',123,8,'Rank 2' end;local oldExists=UnitExists;local npc=true;function UnitExists(unit) if unit=='npc' then return npc end return oldExists(unit) end;fire('TRAINER_SHOW');tick(1.5);assert(not ns.IsLearned(17255));fire('TRAINER_CLOSED');npc=false;fire('TRAINER_SHOW');tick(1.5);assert(ns.IsLearned(17255));assert(not ns.IsLearned(17256));assert(not ns.lastError)")

    def test_training_read_cancels_on_close_and_preserves_other_family_ranks(self):
        self.recording_mock()
        self.lua.execute("function GetNumTrainerServices() return 1 end;local current=17255;function GetTrainerServiceInfo() local s=ns.Data.spells[current];return s.name,'used',123,s.level,'Rank '..s.rank end;fire('TRAINER_SHOW');fire('TRAINER_CLOSED');tick(1.5);assert(not ns.IsLearned(17255));fire('TRAINER_SHOW');tick(1.5);assert(ns.IsLearned(17255));current=16828;fire('TRAINER_UPDATE');tick(1.5);assert(ns.IsLearned(16828));assert(ns.IsLearned(17255));assert(not ns.lastError)")

    def test_localized_learning_spell_link_and_rankless_message(self):
        self.recording_mock()
        self.lua.execute("ERR_LEARN_ABILITY_S='Erlernt: %s.';fire('CHAT_MSG_SYSTEM','Erlernt: |Hspell:999991|h[Localized Bite (Rang 2)]|h.');assert(ns.IsLearned(17255));assert(not ns.IsLearned(17256));petBook={17256};fire('CHAT_MSG_SYSTEM','Erlernt: |Hspell:999992|h[Bite]|h.');assert(ns.IsLearned(17256));assert(not ns.lastError)")



if __name__ == '__main__': unittest.main()
