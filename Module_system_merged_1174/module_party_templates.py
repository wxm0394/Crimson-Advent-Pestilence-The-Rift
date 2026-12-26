from header_common import *
from header_parties import *
from ID_troops import *
from ID_factions import *
from ID_map_icons import *

pmf_is_prisoner = 0x0001

####################################################################################################################
#  Each party template record contains the following fields:
#  1) Party-template id: used for referencing party-templates in other files.
#     The prefix pt_ is automatically added before each party-template id.
#  2) Party-template name.
#  3) Party flags. See header_parties.py for a list of available flags
#  4) Menu. ID of the menu to use when this party is met. The value 0 uses the default party encounter system.
#  5) Faction
#  6) Personality. See header_parties.py for an explanation of personality flags.
#  7) List of stacks. Each stack record is a tuple that contains the following fields:
#    7.1) Troop-id. 
#    7.2) Minimum number of troops in the stack. 
#    7.3) Maximum number of troops in the stack. 
#    7.4) Member flags(optional). Use pmf_is_prisoner to note that this member is a prisoner.
#     Note: There can be at most 6 stacks.
####################################################################################################################


party_templates = [
  ("none","none",icon_gray_knight,0,fac_commoners,merchant_personality,[]),
  ("rescued_prisoners","Rescued Prisoners",icon_gray_knight,0,fac_commoners,merchant_personality,[]),
  ("enemy","Enemy",icon_gray_knight,0,fac_undeads,merchant_personality,[]),
  ("hero_party","Hero Party",icon_gray_knight,0,fac_commoners,merchant_personality,[]),
####################################################################################################################
# Party templates before this point are hard-wired into the game and should not be changed. 
####################################################################################################################
##  ("old_garrison","Old Garrison",icon_vaegir_knight,0,fac_neutral,merchant_personality,[]),
  ("village_defenders","Village Defenders",icon_peasant,0,fac_commoners,merchant_personality,[(trp_farmer,10,20),(trp_peasant_woman,0,4)]),

  ("cattle_herd","Cattle Herd",icon_cattle|carries_goods(10),0,fac_neutral,merchant_personality,[(trp_cattle,80,120)]),

##  ("vaegir_nobleman","Vaegir Nobleman",icon_vaegir_knight|carries_goods(10)|pf_quest_party,0,fac_commoners,merchant_personality,[(trp_nobleman,1,1),(trp_vaegir_knight,2,6),(trp_vaegir_horseman,4,12)]),
##  ("swadian_nobleman","Swadian Nobleman",icon_gray_knight|carries_goods(10)|pf_quest_party,0,fac_commoners,merchant_personality,[(trp_nobleman,1,1),(trp_swadian_knight,2,6),(trp_swadian_man_at_arms,4,12)]),
# Ryan BEGIN
  ("looters","Looters",icon_axeman|carries_goods(8),0,fac_outlaws,bandit_personality,[(trp_looter,3,45)]),
# Ryan END
  ("manhunters","Manhunters",icon_gray_knight,0,fac_manhunters,soldier_personality,[(trp_manhunter,9,40)]),
##  ("peasant","Peasant",icon_peasant,0,fac_commoners,merchant_personality,[(trp_farmer,1,6),(trp_peasant_woman,0,7)]),

#  ("black_khergit_raiders","Black Khergit Raiders",icon_khergit_horseman_b|carries_goods(2),0,fac_black_khergits,bandit_personality,[(trp_black_khergit_guard,1,10),(trp_black_khergit_horseman,5,5)]),
  ("steppe_bandits","Steppe Bandits",icon_khergit|carries_goods(2),0,fac_outlaws,bandit_personality,[(trp_steppe_bandit,4,58)]),
  ("taiga_bandits","Tundra Bandits",icon_axeman|carries_goods(2),0,fac_outlaws,bandit_personality,[(trp_taiga_bandit,4,58)]),
  ("desert_bandits","Desert Bandits",icon_vaegir_knight|carries_goods(2),0,fac_outlaws,bandit_personality,[(trp_desert_bandit,4,58)]),
  ("forest_bandits","Thieves",icon_axeman|carries_goods(2),0,fac_forest_bandits,bandit_personality,[(trp_forest_bandit,4,52)]),
  ("mountain_bandits","Mountain Bandits",icon_axeman|carries_goods(2),0,fac_mountain_bandits,bandit_personality,[(trp_mountain_bandit,4,60)]),
  ("sea_raiders","Pesky Drunks",icon_axeman|carries_goods(2),0,fac_outlaws,bandit_personality,[(trp_sea_raider,5,50)]),

  ("deserters","Deserters",icon_vaegir_knight|carries_goods(3),0,fac_deserters,bandit_personality,[]),
    
  ("merchant_caravan","Merchant Caravan",icon_gray_knight|carries_goods(20)|pf_auto_remove_in_town|pf_quest_party,0,fac_commoners,escorted_merchant_personality,[(trp_caravan_master,1,1),(trp_caravan_guard,5,25)]),
  ("troublesome_bandits","Troublesome Bandits",icon_axeman|carries_goods(9)|pf_quest_party,0,fac_outlaws,bandit_personality,[(trp_bandit,14,55)]),
  ("bandits_awaiting_ransom","Bandits Awaiting Ransom",icon_axeman|carries_goods(9)|pf_auto_remove_in_town|pf_quest_party,0,fac_neutral,bandit_personality,[(trp_bandit,24,58),(trp_kidnapped_girl,1,1,pmf_is_prisoner)]),
  ("kidnapped_girl","Kidnapped Girl",icon_woman|pf_quest_party,0,fac_neutral,merchant_personality,[(trp_kidnapped_girl,1,1)]),

  ("village_farmers","Village Farmers",icon_peasant|pf_civilian,0,fac_innocents,merchant_personality,[(trp_farmer,5,10),(trp_peasant_woman,3,8)]),

  ("spy_partners", "Unremarkable Travellers", icon_gray_knight|carries_goods(10)|pf_default_behavior|pf_quest_party,0,fac_neutral,merchant_personality,[(trp_spy_partner,1,1),(trp_caravan_guard,5,11)]),
  ("runaway_serfs","Runaway Serfs",icon_peasant|carries_goods(8)|pf_default_behavior|pf_quest_party,0,fac_neutral,merchant_personality,[(trp_farmer,6,7), (trp_peasant_woman,3,3)]),
  ("spy", "Ordinary Townsman", icon_gray_knight|carries_goods(4)|pf_default_behavior|pf_quest_party,0,fac_neutral,merchant_personality,[(trp_spy,1,1)]),
  ("sacrificed_messenger", "Sacrificed Messenger", icon_gray_knight|carries_goods(3)|pf_default_behavior|pf_quest_party,0,fac_neutral,merchant_personality,[]),
##  ("conspirator", "Conspirators", icon_gray_knight|carries_goods(8)|pf_default_behavior|pf_quest_party,0,fac_neutral,merchant_personality,[(trp_conspirator,3,4)]),
##  ("conspirator_leader", "Conspirator Leader", icon_gray_knight|carries_goods(8)|pf_default_behavior|pf_quest_party,0,fac_neutral,merchant_personality,[(trp_conspirator_leader,1,1)]),
##  ("peasant_rebels", "Peasant Rebels", icon_peasant,0,fac_peasant_rebels,bandit_personality,[(trp_peasant_rebel,33,97)]),
##  ("noble_refugees", "Noble Refugees", icon_gray_knight|carries_goods(12)|pf_quest_party,0,fac_noble_refugees,merchant_personality,[(trp_noble_refugee,3,5),(trp_noble_refugee_woman,5,7)]),

  ("forager_party","Foraging Party",icon_gray_knight|carries_goods(5)|pf_show_faction,0,fac_commoners,merchant_personality,[]),
  ("scout_party","Scouts",icon_gray_knight|carries_goods(1)|pf_show_faction,0,fac_commoners,bandit_personality,[]),
  ("patrol_party","Patrol",icon_gray_knight|carries_goods(2)|pf_show_faction,0,fac_commoners,soldier_personality,[]),
#  ("war_party", "War Party",icon_gray_knight|carries_goods(3),0,fac_commoners,soldier_personality,[]),
  ("messenger_party","Messenger",icon_gray_knight|pf_show_faction,0,fac_commoners,merchant_personality,[]),
  ("raider_party","Raiders",icon_gray_knight|carries_goods(16)|pf_quest_party,0,fac_commoners,bandit_personality,[]),
  ("raider_captives","Raider Captives",0,0,fac_commoners,0,[(trp_peasant_woman,6,30,pmf_is_prisoner)]),
  ("kingdom_caravan_party","Caravan",icon_mule|carries_goods(25)|pf_show_faction,0,fac_commoners,merchant_personality,[(trp_caravan_master,1,1),(trp_caravan_guard,12,40)]),
  ("prisoner_train_party","Prisoner Train",icon_gray_knight|carries_goods(5)|pf_show_faction,0,fac_commoners,merchant_personality,[]),
  ("default_prisoners","Default Prisoners",0,0,fac_commoners,0,[(trp_bandit,5,10,pmf_is_prisoner)]),

  ("routed_warriors","Routed Enemies",icon_vaegir_knight,0,fac_commoners,soldier_personality,[]),


# Caravans
  ("center_reinforcements","Reinforcements",icon_axeman|carries_goods(16),0,fac_commoners,soldier_personality,[(trp_townsman,5,30),(trp_watchman,4,20)]),  

  ("kingdom_hero_party","War Party",icon_flagbearer_a|pf_show_faction|pf_default_behavior,0,fac_commoners,soldier_personality,[]),
  
# Reinforcements
  # each faction includes three party templates. One is less-modernised, one is med-modernised and one is high-modernised
  # less-modernised templates are generally includes 7-14 troops in total, 
  # med-modernised templates are generally includes 5-10 troops in total, 
  # high-modernised templates are generally includes 3-5 troops in total

  ("kingdom_1_reinforcements_a", "{!}kingdom_1_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_swadian_recruit,5,10),(trp_swadian_militia,2,4)]),
  ("kingdom_1_reinforcements_b", "{!}kingdom_1_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_swadian_footman,3,6),(trp_swadian_skirmisher,2,4)]),
  ("kingdom_1_reinforcements_c", "{!}kingdom_1_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_swadian_man_at_arms,2,4),(trp_swadian_crossbowman,1,2)]), #Swadians are a bit less-powered thats why they have a bit more troops in their modernised party template (3-6, others 3-5)

  ("kingdom_2_reinforcements_a", "{!}kingdom_2_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_vaegir_recruit,5,10),(trp_vaegir_footman,2,4)]),
  ("kingdom_2_reinforcements_b", "{!}kingdom_2_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_vaegir_veteran,2,4),(trp_vaegir_skirmisher,2,4),(trp_vaegir_footman,1,2)]),
  ("kingdom_2_reinforcements_c", "{!}kingdom_2_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_vaegir_horseman,2,3),(trp_vaegir_infantry,1,2)]),

  ("kingdom_3_reinforcements_a", "{!}kingdom_3_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_khergit_tribesman,3,5),(trp_khergit_skirmisher,4,9)]), #Khergits are a bit less-powered thats why they have a bit more 2nd upgraded(trp_khergit_skirmisher) than non-upgraded one(trp_khergit_tribesman).
  ("kingdom_3_reinforcements_b", "{!}kingdom_3_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_khergit_horseman,2,4),(trp_khergit_horse_archer,2,4),(trp_khergit_skirmisher,1,2)]),
  ("kingdom_3_reinforcements_c", "{!}kingdom_3_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_khergit_horseman,2,4),(trp_khergit_veteran_horse_archer,2,3)]), #Khergits are a bit less-powered thats why they have a bit more troops in their modernised party template (4-7, others 3-5)

  ("kingdom_4_reinforcements_a", "{!}kingdom_4_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_nord_footman,5,10),(trp_nord_recruit,2,4)]),
  ("kingdom_4_reinforcements_b", "{!}kingdom_4_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_nord_huntsman,2,5),(trp_nord_archer,2,3),(trp_nord_footman,1,2)]),
  ("kingdom_4_reinforcements_c", "{!}kingdom_4_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_nord_warrior,3,5)]),

  ("kingdom_5_reinforcements_a", "{!}kingdom_5_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_rhodok_tribesman,5,10),(trp_rhodok_spearman,2,4)]),
  ("kingdom_5_reinforcements_b", "{!}kingdom_5_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_rhodok_crossbowman,3,6),(trp_rhodok_trained_crossbowman,2,4)]),
  ("kingdom_5_reinforcements_c", "{!}kingdom_5_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_rhodok_veteran_spearman,2,3),(trp_rhodok_veteran_crossbowman,1,2)]), 

  ("kingdom_6_reinforcements_a", "{!}kingdom_6_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_sarranid_recruit,5,10),(trp_sarranid_footman,2,4),(trp_k6_bandaged_sister,2,4)]),
  ("kingdom_6_reinforcements_b", "{!}kingdom_6_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_sarranid_skirmisher,2,4),(trp_sarranid_veteran_footman,2,3),(trp_k6_blood_rose_sister,1,3),(trp_k6_resown_sister,1,2)]),
  ("kingdom_6_reinforcements_c", "{!}kingdom_6_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_sarranid_horseman,2,4),(trp_k6_plague_doctor,1,2),(trp_k6_crimson_lion_sister,1,2),(trp_k6_mail_sister,1,2)]),
  ("kingdom_7_reinforcements_a", "{!}kingdom_7_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_rp_k1_recruit,5,10),(trp_rp_k1_militia,2,4)]),
  ("kingdom_7_reinforcements_b", "{!}kingdom_7_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_rp_k1_footman,3,6),(trp_rp_k1_crossbowman,2,4)]),
  ("kingdom_7_reinforcements_c", "{!}kingdom_7_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_rp_k1_infantry,2,4),(trp_rp_k1_man_at_arms,2,3),(trp_rp_k1_knight,1,2)]),

  ("kingdom_8_reinforcements_a", "{!}kingdom_8_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_rp_k2_vaegir_recruit,5,10),(trp_rp_k2_vaegir_footman,2,4)]),
  ("kingdom_8_reinforcements_b", "{!}kingdom_8_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_rp_k2_vaegir_veteran,3,6),(trp_rp_k2_vaegir_archer,2,4)]),
  ("kingdom_8_reinforcements_c", "{!}kingdom_8_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_rp_k2_vaegir_infantry,2,4),(trp_rp_k2_vaegir_horseman,2,3),(trp_rp_k2_vaegir_knight,1,2)]),

  ("kingdom_9_reinforcements_a", "{!}kingdom_9_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_rp_k3_khergit_tribesman,5,10),(trp_rp_k3_khergit_skirmisher,2,4)]),
  ("kingdom_9_reinforcements_b", "{!}kingdom_9_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_rp_k3_khergit_horseman,3,6),(trp_rp_k3_khergit_horse_archer,2,4)]),
  ("kingdom_9_reinforcements_c", "{!}kingdom_9_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_rp_k3_khergit_lancer,2,4),(trp_rp_k3_khergit_veteran_horse_archer,2,3)]),

  ("kingdom_10_reinforcements_a", "{!}kingdom_10_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_rp_k4_nord_recruit,5,10),(trp_rp_k4_nord_footman,2,4)]),
  ("kingdom_10_reinforcements_b", "{!}kingdom_10_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_rp_k4_nord_trained_footman,3,6),(trp_rp_k4_nord_archer,2,4)]),
  ("kingdom_10_reinforcements_c", "{!}kingdom_10_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_rp_k4_nord_warrior,2,4),(trp_rp_k4_nord_veteran,1,3),(trp_rp_k4_nord_champion,1,2)]),

  ("kingdom_11_reinforcements_a", "{!}kingdom_11_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_rp_k5_rhodok_tribesman,5,10),(trp_rp_k5_rhodok_spearman,2,4)]),
  ("kingdom_11_reinforcements_b", "{!}kingdom_11_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_rp_k5_rhodok_trained_spearman,3,6),(trp_rp_k5_rhodok_crossbowman,2,4)]),
  ("kingdom_11_reinforcements_c", "{!}kingdom_11_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_rp_k5_rhodok_veteran_spearman,2,4),(trp_rp_k5_rhodok_sharpshooter,1,3),(trp_rp_k5_rhodok_sergeant,1,2)]),

  ("kingdom_12_reinforcements_a", "{!}kingdom_12_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_rp_k12_recruit,5,10),(trp_rp_k12_footman,2,4)]),
  ("kingdom_12_reinforcements_b", "{!}kingdom_12_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_rp_k12_infantry,3,5),(trp_rp_k12_gunner,2,4)]),
  ("kingdom_12_reinforcements_c", "{!}kingdom_12_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_rp_k12_rider,2,4),(trp_rp_k12_elite_guard,1,3),(trp_rp_k12_wing_knight,1,2)]),

  ("kingdom_13_reinforcements_a", "{!}kingdom_13_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_rp_k13_recruit,5,10),(trp_rp_k13_brawler,2,4)]),
  ("kingdom_13_reinforcements_b", "{!}kingdom_13_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_rp_k13_ronin,3,5),(trp_rp_k13_shotgunner,2,4)]),
  ("kingdom_13_reinforcements_c", "{!}kingdom_13_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_rp_k13_outrider,2,4),(trp_rp_k13_samurai,1,3),(trp_rp_k13_cruiser,1,2)]),

  ("kingdom_14_reinforcements_a", "{!}kingdom_14_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_rp_k14_recruit,5,10),(trp_rp_k14_droid,2,4)]),
  ("kingdom_14_reinforcements_b", "{!}kingdom_14_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_rp_k14_ruster,3,5),(trp_rp_k14_driller,2,4)]),
  ("kingdom_14_reinforcements_c", "{!}kingdom_14_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_rp_k14_cavalry,2,4),(trp_rp_k14_juggernaut,1,3),(trp_rp_k14_rocket_knight,1,2)]),

##  ("kingdom_1_reinforcements_a", "kingdom_1_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_swadian_footman,3,7),(trp_swadian_skirmisher,5,10),(trp_swadian_militia,11,26)]),
##  ("kingdom_1_reinforcements_b", "kingdom_1_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_swadian_man_at_arms,5,10),(trp_swadian_infantry,5,10),(trp_swadian_crossbowman,3,8)]),
##  ("kingdom_1_reinforcements_c", "kingdom_1_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_swadian_knight,2,6),(trp_swadian_sergeant,2,5),(trp_swadian_sharpshooter,2,5)]),
##
##  ("kingdom_2_reinforcements_a", "kingdom_2_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_vaegir_veteran,3,7),(trp_vaegir_skirmisher,5,10),(trp_vaegir_footman,11,26)]),
##  ("kingdom_2_reinforcements_b", "kingdom_2_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_vaegir_horseman,4,9),(trp_vaegir_infantry,5,10),(trp_vaegir_archer,3,8)]),
##  ("kingdom_2_reinforcements_c", "kingdom_2_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_vaegir_knight,3,7),(trp_vaegir_guard,2,5),(trp_vaegir_marksman,2,5)]),
##
##  ("kingdom_3_reinforcements_a", "kingdom_3_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_khergit_horseman,3,7),(trp_khergit_skirmisher,5,10),(trp_khergit_tribesman,11,26)]),
##  ("kingdom_3_reinforcements_b", "kingdom_3_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_khergit_veteran_horse_archer,4,9),(trp_khergit_horse_archer,5,10),(trp_khergit_horseman,3,8)]),
##  ("kingdom_3_reinforcements_c", "kingdom_3_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_khergit_lancer,3,7),(trp_khergit_veteran_horse_archer,2,5),(trp_khergit_horse_archer,2,5)]),
##
##  ("kingdom_4_reinforcements_a", "kingdom_4_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_nord_trained_footman,3,7),(trp_nord_footman,5,10),(trp_nord_recruit,11,26)]),
##  ("kingdom_4_reinforcements_b", "kingdom_4_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_nord_veteran,4,9),(trp_nord_warrior,5,10),(trp_nord_footman,3,8)]),
##  ("kingdom_4_reinforcements_c", "kingdom_4_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_nord_champion,1,3),(trp_nord_veteran,2,5),(trp_nord_warrior,2,5)]),
##
##  ("kingdom_5_reinforcements_a", "kingdom_5_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_rhodok_spearman,3,7),(trp_rhodok_crossbowman,5,10),(trp_rhodok_tribesman,11,26)]),
##  ("kingdom_5_reinforcements_b", "kingdom_5_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_rhodok_trained_spearman,4,9),(trp_rhodok_spearman,5,10),(trp_rhodok_crossbowman,3,8)]),
##  ("kingdom_5_reinforcements_c", "kingdom_5_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_rhodok_sergeant,3,7),(trp_rhodok_veteran_spearman,2,5),(trp_rhodok_veteran_crossbowman,2,5)]),



  ("steppe_bandit_lair" ,"Steppe Bandit Lair",icon_bandit_lair|carries_goods(2)|pf_is_static|pf_hide_defenders,0,fac_neutral,bandit_personality,[(trp_steppe_bandit,15,58)]),
  ("taiga_bandit_lair","Tundra Bandit Lair",icon_bandit_lair|carries_goods(2)|pf_is_static|pf_hide_defenders,0,fac_neutral,bandit_personality,[(trp_taiga_bandit,15,58)]),
  ("desert_bandit_lair" ,"Desert Bandit Lair",icon_bandit_lair|carries_goods(2)|pf_is_static|pf_hide_defenders,0,fac_neutral,bandit_personality,[(trp_desert_bandit,15,58)]),
  ("forest_bandit_lair" ,"Forest Bandit Camp",icon_bandit_lair|carries_goods(2)|pf_is_static|pf_hide_defenders,0,fac_neutral,bandit_personality,[(trp_forest_bandit,15,58)]),
  ("mountain_bandit_lair" ,"Mountain Bandit Hideout",icon_bandit_lair|carries_goods(2)|pf_is_static|pf_hide_defenders,0,fac_neutral,bandit_personality,[(trp_mountain_bandit,15,58)]),
  ("sea_raider_lair","Sea Raider Landing",icon_bandit_lair|carries_goods(2)|pf_is_static|pf_hide_defenders,0,fac_neutral,bandit_personality,[(trp_sea_raider,15,50)]),
  ("looter_lair","Kidnappers' Hideout",icon_bandit_lair|carries_goods(2)|pf_is_static|pf_hide_defenders,0,fac_neutral,bandit_personality,[(trp_looter,15,25)]),
  
  ("bandit_lair_templates_end","{!}bandit_lair_templates_end",icon_axeman|carries_goods(2)|pf_is_static,0,fac_outlaws,bandit_personality,[(trp_sea_raider,15,50)]),

  ("leaded_looters","Band of robbers",icon_axeman|carries_goods(8)|pf_quest_party,0,fac_neutral,bandit_personality,[(trp_looter_leader,1,1),(trp_looter,3,3)]),

  # Three-way merged full-strength roaming armies (DD + RP 4 otherworld kingdoms + mutants)
  ("dd_plague_horde", "Heretic Ascetic Fanatics", icon_axeman|carries_goods(4), 0, fac_outlaws, bandit_personality, [(trp_dd_plague_zealot, 10, 24), (trp_dd_plague_doctor_cultist, 4, 12), (trp_dd_flagellant_fighter, 4, 10), (trp_dd_witch_hunter_crossbowman, 3, 8), (trp_dd_death_reaper, 2, 6)]),
  ("rp_funguian_raiders", "Funguian Expedition", icon_axeman|carries_goods(4), 0, fac_outlaws, bandit_personality, [(trp_rp_k2_vaegir_recruit, 10, 22), (trp_rp_k2_vaegir_footman, 6, 14), (trp_rp_k2_vaegir_archer, 5, 12), (trp_rp_k2_vaegir_guard, 3, 8), (trp_rp_k2_vaegir_knight, 2, 6), (trp_rp_k2_lord, 1, 1)]),
  ("rp_ancestral_horde", "Ancestral Khanate Horde", icon_khergit|carries_goods(4), 0, fac_outlaws, bandit_personality, [(trp_rp_k3_khergit_tribesman, 8, 18), (trp_rp_k3_khergit_skirmisher, 6, 14), (trp_rp_k3_khergit_horseman, 5, 12), (trp_rp_k3_khergit_veteran_horse_archer, 4, 10), (trp_rp_k3_khergit_lancer, 3, 8), (trp_rp_k3_lord, 1, 1)]),
  ("rp_space_federation_patrol", "Space Federation Expedition", icon_gray_knight|carries_goods(4), 0, fac_outlaws, bandit_personality, [(trp_rp_k4_nord_recruit, 8, 18), (trp_rp_k4_nord_warrior, 6, 14), (trp_rp_k4_nord_veteran, 4, 10), (trp_rp_k4_nord_champion, 3, 8), (trp_rp_k4_nord_veteran_archer, 4, 10), (trp_rp_k4_lord, 1, 1)]),
  ("rp_termite_swarm", "Termite Colony Swarm", icon_axeman|carries_goods(4), 0, fac_outlaws, bandit_personality, [(trp_rp_k5_rhodok_tribesman, 10, 24), (trp_rp_k5_rhodok_spearman, 6, 14), (trp_rp_k5_rhodok_veteran_spearman, 4, 10), (trp_rp_k5_rhodok_sergeant, 3, 8), (trp_rp_k5_rhodok_sharpshooter, 4, 10), (trp_rp_k5_lord, 1, 1)]),
  ("rp_red_planet_mutants", "Red Planet Mutants", icon_khergit|carries_goods(4), 0, fac_outlaws, bandit_personality, [(trp_rp_rock_golem, 4, 10), (trp_rp_cactus_bandit, 6, 16), (trp_rp_deadman_bandit, 4, 12), (trp_rp_werewolf_raider, 3, 8), (trp_rp_saddled_bandit, 4, 10), (trp_rp_aquarian_raider, 4, 10)]),

  # Milestone M2: 6 independent RP catastrophe roamer party templates (0 spawns at game start)
  ("rp_rock_golems", "Obsidian Golem Brood", icon_axeman|carries_goods(2), 0, fac_rp_outlaw_golems, bandit_personality, [(trp_rp_boss_golem_king,1,1),(trp_rp_rock_golem,8,20)]),
  ("rp_cactus_bandits", "Cactus Wastelanders", icon_axeman|carries_goods(2), 0, fac_rp_outlaw_cactus, bandit_personality, [(trp_rp_boss_cactus_warlord,1,1),(trp_rp_cactus_bandit,10,24)]),
  ("rp_deadman_bandits", "Deadman Outlaws", icon_khergit_horseman_b|carries_goods(2), 0, fac_rp_outlaw_deadmen, bandit_personality, [(trp_rp_boss_deadman_marshall,1,1),(trp_rp_deadman_bandit,10,22)]),
  ("rp_aquarian_raiders", "Abyssal Aquarians", icon_axeman|carries_goods(2), 0, fac_rp_outlaw_aquarians, bandit_personality, [(trp_rp_boss_aquarian_lord,1,1),(trp_rp_aquarian_raider,10,24)]),
  ("rp_saddled_bandits", "Crimson Banditos", icon_khergit_horseman_b|carries_goods(2), 0, fac_rp_outlaw_banditos, bandit_personality, [(trp_rp_boss_bandito_boss,1,1),(trp_rp_saddled_bandit,10,24)]),
  ("rp_werewolf_pack", "Crimson Werewolf Pack", icon_khergit_horseman_b|carries_goods(2), 0, fac_rp_outlaw_werewolves, bandit_personality, [(trp_rp_boss_alpha_werewolf,1,1),(trp_rp_werewolf_raider,8,18)]),
  # V2.1 M4 Static non-interactive world-map rift corruption visual marker
  ("rp_rift_marker", "{!}Rift Spore", icon_rp_rift_marker|pf_is_static|pf_always_visible|pf_hide_defenders|pf_no_label, 0, fac_neutral, 0, []),
  ("rp_rift_ground_a", "{!}Rift Ground A", icon_rp_rift_ground_a|pf_is_static|pf_always_visible|pf_hide_defenders|pf_no_label, 0, fac_neutral, 0, []),
  ("rp_rift_ground_b", "{!}Rift Ground B", icon_rp_rift_ground_b|pf_is_static|pf_always_visible|pf_hide_defenders|pf_no_label, 0, fac_neutral, 0, []),
  ("rp_rift_ground_c", "{!}Rift Ground C", icon_rp_rift_ground_c|pf_is_static|pf_always_visible|pf_hide_defenders|pf_no_label, 0, fac_neutral, 0, []),
  # M5: 6 Dedicated RP Outlaw Overlord Boss Warband Templates (retinue only; tf_hero added via party_add_leader)
  ("rp_boss_warband_golems",     "Obsidian Colossus Warband", icon_axeman|carries_goods(6),             0, fac_rp_outlaw_golems,     bandit_personality, [(trp_rp_boss_golem_king,2,3),(trp_rp_rock_golem,22,34)]),
  ("rp_boss_warband_cactus",     "Thorn-King Warband",        icon_axeman|carries_goods(6),             0, fac_rp_outlaw_cactus,     bandit_personality, [(trp_rp_boss_cactus_warlord,2,3),(trp_rp_cactus_bandit,24,38)]),
  ("rp_boss_warband_deadmen",    "Marshal Ashbone Posse",     icon_khergit_horseman_b|carries_goods(6), 0, fac_rp_outlaw_deadmen,    bandit_personality, [(trp_rp_boss_deadman_marshall,2,3),(trp_rp_deadman_bandit,24,36)]),
  ("rp_boss_warband_aquarians",  "Abyssal Regent Host",       icon_axeman|carries_goods(6),             0, fac_rp_outlaw_aquarians,  bandit_personality, [(trp_rp_boss_aquarian_lord,2,3),(trp_rp_aquarian_raider,24,38)]),
  ("rp_boss_warband_banditos",   "El Diablo Rojo Cartel",     icon_khergit_horseman_b|carries_goods(6), 0, fac_rp_outlaw_banditos,   bandit_personality, [(trp_rp_boss_bandito_boss,2,3),(trp_rp_saddled_bandit,24,38)]),
  ("rp_boss_warband_werewolves", "Blood-Howler Pack",         icon_khergit_horseman_b|carries_goods(6), 0, fac_rp_outlaw_werewolves, bandit_personality, [(trp_rp_boss_alpha_werewolf,2,3),(trp_rp_werewolf_raider,22,34)]),
]
